#!/usr/bin/env python3
"""
pattern-emergence.py — Scan recent vault captures for recurring themes.

stdlib only. Looks at last N days of captures across public vault folders.
Flags terms appearing 3+ times that aren't already named patterns.
Outputs JSON: {candidates: [...], existing_patterns: [...]}

Usage:
  python3 scripts/pattern-emergence.py --vault /path/to/vault --days 14
"""

import argparse
import datetime
import json
import os
import re
import sys

SCAN_FOLDERS = [
    "00-inbox",
    "01-daily/journal",
    "02-personal/writing",
    "02-personal/braindumps",
    "03-professional/braindumps",
    "03-professional/meetings",
    "04-projects",
]

SKIP_DIRS = {".git", ".obsidian", "node_modules", ".trash", ".claude", "scripts"}

# Terms too common to be meaningful patterns
STOPWORDS = {
    # articles / conjunctions / prepositions
    "the", "and", "for", "that", "this", "with", "are", "not", "have", "been",
    "from", "they", "what", "when", "will", "would", "could", "should", "their",
    "there", "which", "about", "into", "than", "then", "she", "her", "him",
    "his", "who", "how", "but", "one", "all", "can", "was", "had", "has",
    "also", "more", "some", "just", "like", "our", "you", "your", "work",
    "time", "said", "going", "need", "want", "think", "know", "make", "get",
    "use", "see", "way", "out", "new", "good", "much", "very", "even", "back",
    "these", "those", "them", "its", "been", "being", "did", "does", "doing",
    # system metadata terms
    "source", "transcript", "ingest", "wispr", "fluidvoice", "classifier",
    "confidence", "privacy", "gated", "tags", "duration",
    # ultra-common spoken filler (voice transcripts are heavy with these)
    "right", "okay", "yeah", "like", "just", "actually", "basically", "really",
    "because", "where", "every", "everything", "something", "anything", "nothing",
    "people", "things", "stuff", "think", "going", "gonna", "gotta", "kinda",
    "wanna", "maybe", "really", "pretty", "quite", "still", "already", "always",
    "never", "often", "then", "than", "here", "there", "when", "while", "since",
    "until", "after", "before", "during", "about", "above", "below", "between",
    "create", "change", "remove", "update", "added", "adding", "build", "built",
    "click", "open", "close", "start", "stop", "first", "second", "third",
    "other", "another", "every", "each", "both", "between", "through", "across",
    "around", "along", "without", "within", "inside", "outside", "under", "over",
    "again", "often", "might", "could", "should", "would", "which", "whose",
    "where", "there", "their", "these", "those", "being", "having", "doing",
    "making", "taking", "giving", "getting", "putting", "coming", "going",
    "looking", "trying", "using", "saying", "seeing", "knowing", "thinking",
    # common in voice/code dictation
    "section", "perfect", "important", "context", "whatever", "changes",
    "question", "questions", "created", "problem", "problems", "actually",
    "understand", "understanding", "information", "becoming", "character",
    "whatever", "someone", "anyone", "everyone", "somewhere", "anywhere",
    "however", "whenever", "whatever", "wherever", "without", "between",
    "through", "because", "probably", "usually", "already", "another",
    "nothing", "something", "anything", "everything", "everyone", "someone",
}

MIN_TERM_LENGTH = 7
MIN_OCCURRENCES = 3


def extract_noun_phrases(text):
    """
    Simple heuristic: extract 1-3 word phrases that are likely meaningful.
    Capitalised multi-word phrases are likely named things.
    Single words > 5 chars that appear frequently are interesting.
    """
    text = re.sub(r"---.*?---", "", text, flags=re.DOTALL)  # strip frontmatter
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)  # strip code blocks
    text = re.sub(r"[`*#\[\]\(\)]", " ", text)  # strip markdown syntax

    phrases = set()

    # Capitalised 2-3 word phrases (potential named frames)
    for m in re.finditer(r"\b([A-Z][a-z]{2,}(?:\s+[A-Z][a-z]{2,}){1,2})\b", text):
        phrase = m.group(1).strip()
        if len(phrase) > 6:
            phrases.add(phrase.lower())

    # Hyphenated compound terms (like "skill-relevance-anxiety")
    for m in re.finditer(r"\b([a-z]{3,}(?:-[a-z]{3,}){1,3})\b", text):
        phrases.add(m.group(1))

    # Individual significant words
    for word in re.findall(r"\b([a-zA-Z]{5,})\b", text):
        word = word.lower()
        if word not in STOPWORDS:
            phrases.add(word)

    return phrases


def load_existing_patterns(vault):
    """Load known pattern names from 05-knowledge/patterns/."""
    patterns = set()
    patterns_dir = os.path.join(vault, "05-knowledge/patterns")
    if not os.path.isdir(patterns_dir):
        return patterns
    for fname in os.listdir(patterns_dir):
        if fname.endswith(".md"):
            name = fname[:-3].replace("-", " ").lower()
            patterns.add(name)
            # also read file for aliases
            try:
                with open(os.path.join(patterns_dir, fname)) as f:
                    head = f.read(1024)
                m = re.search(r"^#\s+(.+)$", head, re.MULTILINE)
                if m:
                    patterns.add(m.group(1).strip().lower())
            except OSError:
                pass
    return patterns


def scan_recent(vault, days):
    """Return (term, [file_paths]) for all terms in recent captures."""
    cutoff = datetime.datetime.now() - datetime.timedelta(days=days)
    term_hits = {}  # term → list of paths

    for folder in SCAN_FOLDERS:
        folder_path = os.path.join(vault, folder)
        if not os.path.isdir(folder_path):
            continue
        for root, dirs, files in os.walk(folder_path):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for fname in files:
                if not fname.endswith(".md"):
                    continue
                path = os.path.join(root, fname)
                try:
                    mtime = datetime.datetime.fromtimestamp(os.path.getmtime(path))
                    if mtime < cutoff:
                        continue
                    with open(path, encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    rel_path = os.path.relpath(path, vault)
                    phrases = extract_noun_phrases(content)
                    for phrase in phrases:
                        if len(phrase) >= MIN_TERM_LENGTH:
                            term_hits.setdefault(phrase, []).append(rel_path)
                except OSError:
                    pass

    return term_hits


def write_candidates_note(vault, candidates, days):
    today = datetime.date.today().isoformat()
    patterns_dir = os.path.join(vault, "05-knowledge/patterns")
    os.makedirs(patterns_dir, exist_ok=True)
    path = os.path.join(patterns_dir, f"PATTERN-CANDIDATES-{today}.md")

    lines = [
        "---",
        "source: pattern-emergence",
        f"scan_date: {today}",
        f"scan_days: {days}",
        f"candidate_count: {len(candidates)}",
        'tags: ["#pattern-candidates", "#auto-surfaced"]',
        "---",
        "",
        f"# Pattern Candidates — {today}",
        "",
        f"Recurring terms from last {days} days. Review and promote to named patterns if they represent real frames.",
        "",
    ]
    for c in candidates:
        lines.append(f"## `{c['term']}` (×{c['count']})")
        lines.append("")
        lines.append("Appears in:")
        for p in c["paths"][:5]:
            lines.append(f"- `{p}`")
        lines.append("")
        lines.append("→ Is this a named frame? If yes: create `05-knowledge/patterns/{term}.md`")
        lines.append("")

    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))

    return os.path.relpath(path, vault)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Scan vault for emerging patterns.")
    ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", "."))
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--min-count", type=int, default=MIN_OCCURRENCES)
    ap.add_argument("--write", action="store_true", help="write candidates note to vault")
    ap.add_argument("--top", type=int, default=20)
    args = ap.parse_args(argv)

    vault = os.path.abspath(args.vault)
    if not os.path.isdir(vault):
        print(json.dumps({"error": f"vault not found: {vault}"}))
        return 2

    term_hits = scan_recent(vault, args.days)
    existing = load_existing_patterns(vault)

    # filter: N+ occurrences, not already a named pattern
    candidates = []
    for term, paths in term_hits.items():
        if len(paths) < args.min_count:
            continue
        if term in existing:
            continue
        if term in STOPWORDS:
            continue
        candidates.append({
            "term": term,
            "count": len(paths),
            "paths": sorted(set(paths)),
        })

    candidates.sort(key=lambda x: -x["count"])
    candidates = candidates[:args.top]

    result = {
        "candidates": candidates,
        "existing_patterns": sorted(existing),
        "scan_days": args.days,
        "scan_date": datetime.date.today().isoformat(),
    }

    if args.write and candidates:
        note_path = write_candidates_note(vault, candidates, args.days)
        result["candidates_note"] = note_path

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
