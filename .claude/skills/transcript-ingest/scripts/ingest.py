#!/usr/bin/env python3
"""
ingest.py — Wispr Flow + FluidVoice → vault (nightly, silent)

stdlib + sqlite3 only. No network. No user questions.
Env: VAULT_ROOT (set by launchd) or --vault flag.
"""

import argparse
import datetime
import json
import os
import re
import sqlite3
import sys

WISPR_DB = os.path.expanduser("~/Library/Application Support/Wispr Flow/flow.sqlite")
FLUIDVOICE_DB = os.path.expanduser(
    "~/Library/Application Support/FluidVoice/TranscriptionHistory.sqlite3"
)
CLAUDE_PROJECTS_DIR = os.path.expanduser("~/.claude/projects")

STATE_FILE = "00-inbox/.transcript-ingest-state.json"
MACOS_EPOCH_OFFSET = 978307200  # CoreData epoch: seconds from 1970 to 2001

PROJECT_KEYWORDS = {
    "manava": ["manava", "mānava", "talent partners"],
    "human-field-guide": [
        "human framework", "human field guide", "identity threat",
        "psychological safety", "h.u.m.a.n",
    ],
    "trust-app": ["trust app", "team trust"],
    "cca-f-cohort": ["cca-f", "ccaf", "cca cohort", "claude certification", "claude certified"],
    "yaadein": ["yaadein", "yādein", "memory app", "memories app"],
    "mahfil": ["mahfil"],
}

REFLECTIVE_PATTERNS = [
    r"\bfeeling\b", r"\bfelt\b", r"\bgrateful\b", r"\breflect\b",
    r"\btoday i\b", r"\bi feel\b", r"\bi realized\b", r"\bi noticed\b",
    r"\bi wonder\b", r"\bworreid\b", r"\bworried\b", r"\bhard day\b",
    r"\bgood day\b", r"\bproud of\b", r"\bthis week\b", r"\byesterday\b",
]

SKIP_PATTERNS = [
    r"^password\b", r"^enter.*password", r"^\d{4,}$",
    r"^(username|email|login|sign.?in)\b",
]

SKIP_DIRS = {".git", ".obsidian", "node_modules", ".trash"}


# ─── utilities ────────────────────────────────────────────────────────────────

def slugify(text, words=6):
    slug = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return "-".join(slug.split("-")[:words])[:60].strip("-") or "untitled"


def yaml_safe(text):
    s = str(text) if text is not None else ""
    if any(c in s for c in ':#{}[]|>&!\n"'):
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return s or '""'


def macos_to_utc(ts_float):
    return datetime.datetime.fromtimestamp(
        ts_float + MACOS_EPOCH_OFFSET, tz=datetime.timezone.utc
    )


def parse_wispr_ts(text):
    """Parse Wispr's DATETIME strings, e.g. '2026-02-05 07:51:42.649 +00:00'."""
    text = (text or "").strip()
    # normalise timezone: ' +00:00' → '+0000'
    text = re.sub(r" ([+-])(\d{2}):(\d{2})$", r"\1\2\3", text)
    for fmt in (
        "%Y-%m-%d %H:%M:%S.%f%z",
        "%Y-%m-%d %H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%S.%f%z",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%d %H:%M:%S",
    ):
        try:
            dt = datetime.datetime.strptime(text, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=datetime.timezone.utc)
            return dt
        except ValueError:
            continue
    m = re.match(r"^(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})", text)
    if m:
        return datetime.datetime.strptime(
            m.group(1).replace("T", " "), "%Y-%m-%d %H:%M:%S"
        ).replace(tzinfo=datetime.timezone.utc)
    raise ValueError(f"unrecognised Wispr timestamp: {text!r}")


def unique_path(path):
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    n = 2
    while os.path.exists(f"{base}-{n}{ext}"):
        n += 1
    return f"{base}-{n}{ext}"


def build_ingested_ids(vault):
    """Scan vault for all source_ids already written. Used to skip re-ingest on backfill."""
    ids = set()
    id_re = re.compile(r"^source_id:\s*(.+)$", re.MULTILINE)
    scan_dirs = ["00-inbox", "01-daily", "02-personal", "03-professional", "04-projects"]
    for d in scan_dirs:
        fp = os.path.join(vault, d)
        if not os.path.isdir(fp):
            continue
        for root, dirs, files in os.walk(fp):
            dirs[:] = [dd for dd in dirs if dd not in {".git", ".obsidian", "node_modules"}]
            for fname in files:
                if not fname.endswith(".md"):
                    continue
                try:
                    with open(os.path.join(root, fname), encoding="utf-8", errors="ignore") as f:
                        head = f.read(500)
                    m = id_re.search(head)
                    if m:
                        ids.add(m.group(1).strip())
                except OSError:
                    pass
    return ids


# ─── state ────────────────────────────────────────────────────────────────────

def _default_state():
    return {
        "wispr_history": {"last_timestamp": None, "last_run": None},
        "wispr_meetings": {"last_modifiedAt": None, "seen_ids": [], "last_run": None},
        "fluidvoice": {"last_timestamp": None, "last_run": None},
        "claude_sessions": {"processed_ids": [], "last_run": None},
        "stats": {"total_ingested": 0, "last_counts": {}},
    }


def load_state(vault):
    path = os.path.join(vault, STATE_FILE)
    default = _default_state()
    if not os.path.isfile(path):
        return default
    with open(path) as f:
        saved = json.load(f)
    for k, v in default.items():
        if k not in saved:
            saved[k] = v
    return saved


def save_state(vault, state):
    path = os.path.join(vault, STATE_FILE)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(state, f, indent=2)


# ─── privacy lists ────────────────────────────────────────────────────────────

def load_coachee_names(vault):
    names = set()
    people_dir = os.path.join(vault, "05-knowledge/people")
    if not os.path.isdir(people_dir):
        return names
    for fname in os.listdir(people_dir):
        if not fname.endswith(".md"):
            continue
        path = os.path.join(people_dir, fname)
        try:
            with open(path) as f:
                head = f.read(2048)
            if "#coachee" in head:
                name = fname[:-3].replace("-", " ").strip().lower()
                names.add(name)
                # also look for aliases: field
                for m in re.finditer(r"^aliases?:\s*(.+)$", head, re.MULTILINE | re.IGNORECASE):
                    for alias in re.split(r"[,;]+", m.group(1)):
                        a = alias.strip().strip('"').lower()
                        if a:
                            names.add(a)
        except OSError:
            pass
    return names


def load_manava_clients(vault):
    names = set()
    eng_dir = os.path.join(vault, "04-projects/manava/engagements")
    if not os.path.isdir(eng_dir):
        return names
    for engagement in os.listdir(eng_dir):
        client_file = os.path.join(eng_dir, engagement, "CLIENT.md")
        if not os.path.isfile(client_file):
            continue
        try:
            with open(client_file) as f:
                content = f.read(1024)
            m = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
            if m:
                names.add(m.group(1).strip().lower())
            m2 = re.search(r"^name:\s+(.+)$", content, re.MULTILINE | re.IGNORECASE)
            if m2:
                names.add(m2.group(1).strip().lower())
        except OSError:
            pass
    return names


# ─── classifier ───────────────────────────────────────────────────────────────

def should_skip(text, duration_sec):
    if duration_sec is not None and duration_sec < 3:
        return True
    text = (text or "").strip()
    if len(text) < 10:
        return True
    tl = text.lower()
    for pat in SKIP_PATTERNS:
        if re.match(pat, tl, re.IGNORECASE):
            return True
    return False


def classify(text, duration_sec, coachees, manava_clients, is_meeting=False):
    """Return (route, classifier_tag, confidence, privacy_gated)."""
    tl = (text or "").lower()

    # Rule 2: coaching (private)
    for name in coachees:
        if name and name in tl:
            return "coaching", "coaching", "high", True

    # Rule 3: Mānava (private)
    manava_kw = {"manava", "mānava", "talent partners"} | {c for c in manava_clients if c}
    for kw in manava_kw:
        if kw in tl:
            return "manava", "manava", "high", True

    # Rule 4: meeting
    if is_meeting or (duration_sec and duration_sec > 1200):
        return "meeting", "meeting", "high", False

    # Rule 5: project braindump
    for project, keywords in PROJECT_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in tl:
                return f"project-{project}", f"project-{project}", "medium", False

    # Rule 6: writing draft (> 2 min, long monologue, non-reflective)
    if duration_sec and duration_sec > 120:
        words = text.split()
        i_count = len(re.findall(r"\bI\b", text))
        reflective_hits = sum(1 for pat in REFLECTIVE_PATTERNS if re.search(pat, tl))
        if len(words) > 100 and i_count > 3 and reflective_hits < 2:
            return "writing", "writing", "medium", False

    # Rule 7: journal / reflection
    reflective_hits = sum(1 for pat in REFLECTIVE_PATTERNS if re.search(pat, tl))
    if reflective_hits >= 2:
        return "journal", "journal", "medium", False

    # Rule 8: triage
    return "triage", "triage", "low", False


def route_path(vault, route, timestamp, slug):
    date_str = timestamp.strftime("%Y-%m-%d")
    if route == "coaching":
        return os.path.join(vault, "03-professional/coaching/clients", f"{date_str}-{slug}.md")
    if route == "manava":
        return os.path.join(vault, "04-projects/manava/braindumps", f"{date_str}-{slug}.md")
    if route == "meeting":
        return os.path.join(vault, "03-professional/meetings", f"{date_str}-{slug}.md")
    if route.startswith("project-"):
        project = route[len("project-"):]
        return os.path.join(vault, f"04-projects/{project}/braindumps", f"{date_str}-{slug}.md")
    if route == "writing":
        return os.path.join(vault, "02-personal/writing", f"{date_str}-{slug}.md")
    if route == "journal":
        return os.path.join(vault, "01-daily/journal", f"{date_str}-{slug}.md")
    return os.path.join(vault, "00-inbox/transcripts-to-triage", f"{date_str}-{slug}.md")


def render_note(source_tool, source_id, timestamp, duration_sec, text, route,
                classifier_tag, confidence, privacy_gated, extra=None):
    ts_str = timestamp.strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = [
        "---",
        "source: transcript-ingest",
        f"source_tool: {source_tool}",
        f"source_id: {yaml_safe(str(source_id))}",
        f"source_timestamp: {ts_str}",
        f"duration_sec: {int(duration_sec) if duration_sec else 0}",
        f"classifier_route: {classifier_tag}",
        f"confidence: {confidence}",
        f"privacy_gated: {'true' if privacy_gated else 'false'}",
        f'tags: ["#transcript", "#{classifier_tag}"]',
    ]
    if extra:
        for k, v in extra.items():
            lines.append(f"{k}: {yaml_safe(str(v))}")
    if route == "triage":
        lines.append('triage_note: "classification low-confidence, review"')
    lines += ["---", "", (text or "").strip(), ""]
    return "\n".join(lines)


# ─── sources ──────────────────────────────────────────────────────────────────

def _open_ro(db_path):
    uri = "file:" + db_path.replace("\\", "/") + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


def ingest_wispr_history(vault, state, coachees, manava_clients, dry_run, ingested_ids=None):
    if not os.path.isfile(WISPR_DB):
        return [], "Wispr Flow database not found"

    last_ts = state["wispr_history"].get("last_timestamp")

    try:
        con = _open_ro(WISPR_DB)
        cols = {r[1] for r in con.execute("PRAGMA table_info(History)")}
        required = {"transcriptEntityId", "formattedText", "timestamp", "duration", "isArchived"}
        missing = required - cols
        if missing:
            con.close()
            return [], f"Wispr History schema changed; missing: {missing}"

        if last_ts:
            rows = con.execute(
                "SELECT transcriptEntityId, formattedText, editedText, timestamp, duration, app "
                "FROM History WHERE timestamp > ? AND isArchived=0 AND status!='no_audio' "
                "ORDER BY timestamp",
                (last_ts,),
            ).fetchall()
        else:
            cutoff = (
                datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=90)
            ).strftime("%Y-%m-%d %H:%M:%S")
            rows = con.execute(
                "SELECT transcriptEntityId, formattedText, editedText, timestamp, duration, app "
                "FROM History WHERE timestamp > ? AND isArchived=0 AND status!='no_audio' "
                "ORDER BY timestamp",
                (cutoff,),
            ).fetchall()
        con.close()
    except sqlite3.Error as e:
        return [], f"Wispr History read error: {e}"

    written = []
    new_last_ts = last_ts

    for row_id, formatted, edited, ts_str, duration, app in rows:
        text = (edited or formatted or "").strip()
        if should_skip(text, duration):
            new_last_ts = ts_str
            continue

        if ingested_ids and str(row_id) in ingested_ids:
            new_last_ts = ts_str
            continue

        try:
            ts = parse_wispr_ts(ts_str)
        except ValueError:
            continue

        route, tag, confidence, gated = classify(text, duration, coachees, manava_clients)
        path = unique_path(route_path(vault, route, ts, slugify(text)))
        extra = {"app_context": app} if app else None

        note = render_note("wispr-flow", row_id, ts, duration, text, route, tag, confidence, gated, extra)

        if not dry_run:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(note)

        written.append(os.path.relpath(path, vault).replace(os.sep, "/"))
        new_last_ts = ts_str

    state["wispr_history"]["last_timestamp"] = new_last_ts
    state["wispr_history"]["last_run"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return written, None


def ingest_wispr_meetings(vault, state, coachees, manava_clients, dry_run, ingested_ids=None):
    if not os.path.isfile(WISPR_DB):
        return [], None

    last_modifiedAt = state["wispr_meetings"].get("last_modifiedAt")
    seen_ids = set(state["wispr_meetings"].get("seen_ids", []))

    try:
        con = _open_ro(WISPR_DB)
        cols = {r[1] for r in con.execute("PRAGMA table_info(Meetings)")}
        if not {"id", "createdAt", "modifiedAt"}.issubset(cols):
            con.close()
            return [], None

        if last_modifiedAt:
            rows = con.execute(
                "SELECT id, title, createdAt, notes, summary, participantNames, recordedMs "
                "FROM Meetings WHERE isDeleted=0 AND finalized=1 AND modifiedAt > ? "
                "ORDER BY createdAt",
                (last_modifiedAt,),
            ).fetchall()
        else:
            rows = con.execute(
                "SELECT id, title, createdAt, notes, summary, participantNames, recordedMs "
                "FROM Meetings WHERE isDeleted=0 AND finalized=1 "
                "ORDER BY createdAt"
            ).fetchall()
        # capture latest modifiedAt for cursor
        latest_mod = con.execute("SELECT MAX(modifiedAt) FROM Meetings WHERE isDeleted=0 AND finalized=1").fetchone()
        con.close()
    except sqlite3.Error as e:
        return [], f"Wispr Meetings read error: {e}"

    written = []
    new_seen = []

    for row_id, title, ts_str, notes, summary, participants, recorded_ms in rows:
        if row_id in seen_ids:
            continue
        if ingested_ids and str(row_id) in ingested_ids:
            continue

        text = (notes or summary or "").strip()
        new_seen.append(row_id)
        if not text:
            continue

        duration_sec = (recorded_ms or 0) / 1000.0

        try:
            ts = parse_wispr_ts(ts_str)
        except ValueError:
            continue

        route, tag, confidence, gated = classify(
            text, duration_sec, coachees, manava_clients, is_meeting=True
        )
        slug = slugify(title or text)
        path = unique_path(route_path(vault, route, ts, slug))
        extra = {}
        if title:
            extra["meeting_title"] = title
        if participants:
            extra["participants"] = participants

        note = render_note(
            "wispr-flow-meeting", row_id, ts, duration_sec,
            text, route, tag, confidence, gated, extra or None
        )

        if not dry_run:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(note)

        written.append(os.path.relpath(path, vault).replace(os.sep, "/"))

    all_seen = list((seen_ids | set(new_seen)))[-500:]
    state["wispr_meetings"]["seen_ids"] = all_seen
    if latest_mod and latest_mod[0]:
        state["wispr_meetings"]["last_modifiedAt"] = latest_mod[0]
    state["wispr_meetings"]["last_run"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return written, None


def ingest_fluidvoice(vault, state, coachees, manava_clients, dry_run, ingested_ids=None):
    if not os.path.isfile(FLUIDVOICE_DB):
        return [], None

    last_ts_float = state["fluidvoice"].get("last_timestamp")
    if last_ts_float is not None:
        last_ts_float = float(last_ts_float)

    try:
        con = _open_ro(FLUIDVOICE_DB)
        rows = con.execute("SELECT id, cast(payload as TEXT) FROM history ORDER BY rowid").fetchall()
        con.close()
    except sqlite3.Error as e:
        return [], f"FluidVoice read error: {e}"

    written = []
    max_ts = last_ts_float

    for row_id, payload_text in rows:
        try:
            payload = json.loads(payload_text)
        except (json.JSONDecodeError, TypeError):
            continue

        ts_cd = payload.get("timestamp", 0)
        if last_ts_float is not None and ts_cd <= last_ts_float:
            continue

        if ingested_ids and str(row_id) in ingested_ids:
            max_ts = max(max_ts or 0, ts_cd)
            continue

        text = (payload.get("processedText") or payload.get("rawText") or "").strip()
        char_count = payload.get("characterCount") or len(text)
        # ~12.5 chars/sec of dictation
        duration_sec = char_count / 12.5

        if should_skip(text, duration_sec):
            max_ts = max(max_ts or 0, ts_cd)
            continue

        ts = macos_to_utc(ts_cd)
        route, tag, confidence, gated = classify(text, duration_sec, coachees, manava_clients)
        path = unique_path(route_path(vault, route, ts, slugify(text)))
        app = payload.get("appName")
        extra = {"app_context": app} if app else None

        note = render_note(
            "fluidvoice", row_id, ts, duration_sec,
            text, route, tag, confidence, gated, extra
        )

        if not dry_run:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(note)

        written.append(os.path.relpath(path, vault).replace(os.sep, "/"))
        max_ts = max(max_ts or 0, ts_cd)

    if max_ts != last_ts_float:
        state["fluidvoice"]["last_timestamp"] = max_ts
    state["fluidvoice"]["last_run"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return written, None


def ingest_claude_sessions(vault, state, coachees, manava_clients, dry_run, ingested_ids=None):
    """Ingest Claude Code conversation sessions from this vault's project directory."""
    vault_abs = os.path.abspath(vault)
    vault_hash = vault_abs.replace("/", "-")
    project_dir = os.path.join(CLAUDE_PROJECTS_DIR, vault_hash)

    if not os.path.isdir(project_dir):
        return [], f"Claude sessions directory not found: {project_dir}"

    cs_state = state.setdefault("claude_sessions", {"processed_ids": [], "last_run": None})
    processed_ids = set(cs_state.get("processed_ids", []))

    now_ts = datetime.datetime.now(datetime.timezone.utc).timestamp()
    two_hours_ago = now_ts - 7200

    written = []
    new_processed = []

    for fname in sorted(os.listdir(project_dir)):
        if not fname.endswith(".jsonl"):
            continue
        session_id = fname[:-len(".jsonl")]

        if session_id in processed_ids:
            continue
        if ingested_ids and session_id in ingested_ids:
            new_processed.append(session_id)
            continue

        fpath = os.path.join(project_dir, fname)
        try:
            mtime = os.path.getmtime(fpath)
        except OSError:
            continue

        # Skip sessions modified in last 2 hours — may still be active
        if mtime > two_hours_ago:
            continue

        user_turns = []
        first_ts = None

        try:
            with open(fpath, encoding="utf-8", errors="ignore") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        entry = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    if entry.get("type") != "user":
                        continue

                    msg = entry.get("message", {})
                    content = msg.get("content", "")

                    if isinstance(content, str):
                        text = content.strip()
                    elif isinstance(content, list):
                        parts = []
                        for block in content:
                            if isinstance(block, dict) and block.get("type") == "text":
                                parts.append(block.get("text", "").strip())
                        text = " ".join(parts).strip()
                    else:
                        continue

                    # Skip XML-tagged hook/system injections
                    if not text or text.startswith("<"):
                        continue

                    if first_ts is None:
                        ts_raw = entry.get("timestamp")
                        if ts_raw:
                            try:
                                first_ts = datetime.datetime.fromisoformat(
                                    ts_raw.replace("Z", "+00:00")
                                )
                            except ValueError:
                                pass

                    user_turns.append(text)
        except OSError:
            continue

        # Skip trivially short sessions
        if len(user_turns) < 3:
            new_processed.append(session_id)
            continue

        if first_ts is None:
            first_ts = datetime.datetime.fromtimestamp(mtime, tz=datetime.timezone.utc)

        combined_text = "\n\n".join(user_turns)
        duration_sec = len(user_turns) * 30  # rough proxy: ~30s of thought per turn

        route, tag, confidence, gated = classify(
            combined_text, duration_sec, coachees, manava_clients
        )
        slug = slugify(user_turns[0])
        path = unique_path(route_path(vault, route, first_ts, slug))

        note = render_note(
            "claude-session", session_id, first_ts, duration_sec,
            combined_text, route, tag, confidence, gated,
            extra={"turn_count": len(user_turns)}
        )

        if not dry_run:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(note)

        written.append(os.path.relpath(path, vault).replace(os.sep, "/"))
        new_processed.append(session_id)

    all_processed = list((processed_ids | set(new_processed)))[-1000:]
    cs_state["processed_ids"] = all_processed
    cs_state["last_run"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return written, None


# ─── log ──────────────────────────────────────────────────────────────────────

def write_log(vault, all_written, errors, triage_count, dry_run):
    today = datetime.date.today().isoformat()
    log_dir = os.path.join(vault, "01-daily/ingest-log")
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, f"{today}.md")

    total = sum(len(v) for v in all_written.values())
    lines = [
        f"# Transcript Ingest — {today}",
        "",
        f"**total:** {total}  |  **dry_run:** {dry_run}",
        "",
    ]
    for source, paths in all_written.items():
        if not paths:
            continue
        lines.append(f"## {source} ({len(paths)})")
        for p in paths[:20]:
            lines.append(f"- `{p}`")
        if len(paths) > 20:
            lines.append(f"- _…and {len(paths) - 20} more_")
        lines.append("")

    if errors:
        lines += ["## errors", ""]
        for e in errors:
            lines.append(f"- {e}")
        lines.append("")

    if triage_count >= 5:
        lines += [
            "## triage-flag",
            f"{triage_count} items in triage — batch into next daily brief",
            "",
        ]

    with open(log_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


# ─── main ─────────────────────────────────────────────────────────────────────

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Ingest Wispr Flow + FluidVoice transcripts into the vault."
    )
    ap.add_argument(
        "--vault", default=os.environ.get("VAULT_ROOT", "."),
        help="vault root (default: $VAULT_ROOT or current dir)"
    )
    ap.add_argument("--dry-run", action="store_true", help="classify but write nothing")
    ap.add_argument(
        "--backfill", action="store_true",
        help="reset cursors and re-process last 90 days"
    )
    args = ap.parse_args(argv)

    vault = os.path.abspath(args.vault)
    if not os.path.isdir(vault):
        print(json.dumps({"error": f"vault not found: {vault}"}))
        return 2

    state = load_state(vault)

    ingested_ids: set = set()
    if args.backfill:
        state["wispr_history"]["last_timestamp"] = None
        state["fluidvoice"]["last_timestamp"] = None
        state["wispr_meetings"]["seen_ids"] = []
        state["wispr_meetings"]["last_modifiedAt"] = None
        state.setdefault("claude_sessions", {})["processed_ids"] = []
        ingested_ids = build_ingested_ids(vault)

    coachees = load_coachee_names(vault)
    manava_clients = load_manava_clients(vault)

    all_written = {}
    errors = []

    for label, fn in [
        ("wispr-history", lambda: ingest_wispr_history(vault, state, coachees, manava_clients, args.dry_run, ingested_ids)),
        ("wispr-meetings", lambda: ingest_wispr_meetings(vault, state, coachees, manava_clients, args.dry_run, ingested_ids)),
        ("fluidvoice", lambda: ingest_fluidvoice(vault, state, coachees, manava_clients, args.dry_run, ingested_ids)),
        ("claude-sessions", lambda: ingest_claude_sessions(vault, state, coachees, manava_clients, args.dry_run, ingested_ids)),
    ]:
        written, err = fn()
        all_written[label] = written
        if err:
            errors.append(err)

    triage_count = sum(
        1 for paths in all_written.values()
        for p in paths if "transcripts-to-triage" in p
    )
    total = sum(len(v) for v in all_written.values())

    state["stats"]["total_ingested"] = state["stats"].get("total_ingested", 0) + total
    state["stats"]["last_counts"] = {k: len(v) for k, v in all_written.items()}

    if not args.dry_run:
        save_state(vault, state)
        write_log(vault, all_written, errors, triage_count, dry_run=False)

    result = {
        "written": {k: v for k, v in all_written.items() if v},
        "total": total,
        "triage_count": triage_count,
        "dry_run": args.dry_run,
    }
    if errors:
        result["errors"] = errors

    print(json.dumps(result, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
