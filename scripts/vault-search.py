#!/usr/bin/env python3
"""
vault-search.py — BM25 full-text search across the vault.

stdlib only. Outputs JSON: [{path, score, title, excerpt, tags}].
Privacy-aware: private folders excluded from public searches by default.

Usage:
  python3 vault-search.py --vault /path/to/vault --query "psychological safety"
  python3 vault-search.py --vault . --query "HUMAN framework" --top 5 --folder 05-knowledge
"""

import argparse
import datetime
import json
import math
import os
import re
import sys

PRIVATE_FOLDERS = {
    "03-professional/coaching",
    "03-professional/assessments",
    "02-personal/health",
    "04-projects/manava/engagements",
}

SKIP_DIRS = {".git", ".obsidian", "node_modules", ".trash", ".claude", "scripts", "docs"}
SKIP_FILES = {".transcript-ingest-state.json"}

HEALTHCARE_BOOST_TERMS = {
    "healthcare", "medtech", "health system", "hospital", "clinical", "physician",
    "irhythm", "one medical", "kaiser", "patient", "care", "medical",
}


def tokenize(text):
    tokens = re.findall(r"\b[a-zA-Z][a-zA-Z0-9']{1,}\b", text.lower())
    return [t for t in tokens if len(t) > 1]


def parse_frontmatter(text):
    fm = {}
    if not text.startswith("---"):
        return fm, text
    end = text.find("\n---", 3)
    if end == -1:
        return fm, text
    block = text[3:end].strip()
    body = text[end + 4:]
    for line in block.splitlines():
        m = re.match(r"^(\w[\w_-]*):\s*(.+)$", line)
        if m:
            key, val = m.groups()
            fm[key] = val.strip().strip('"')
    return fm, body.strip()


def extract_title(fm, path, body):
    if "title" in fm:
        return fm["title"]
    m = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
    if m:
        return m.group(1).strip()
    return os.path.splitext(os.path.basename(path))[0].replace("-", " ")


def excerpt(body, query_tokens, length=200):
    lower = body.lower()
    best_pos = 0
    best_hit = 0
    for tok in query_tokens:
        pos = lower.find(tok)
        if pos != -1 and lower.count(tok) > best_hit:
            best_pos = max(0, pos - 60)
            best_hit = lower.count(tok)
    snippet = body[best_pos: best_pos + length]
    snippet = re.sub(r"\s+", " ", snippet).strip()
    if best_pos > 0:
        snippet = "…" + snippet
    return snippet


def index_vault(vault, include_private, folder_filter):
    docs = []
    seen_source_ids = set()

    for root, dirs, files in os.walk(vault):
        rel_root = os.path.relpath(root, vault)
        dirs[:] = sorted([
            d for d in dirs
            if d not in SKIP_DIRS and not d.startswith(".")
        ])

        # privacy gate
        if not include_private:
            is_private = any(rel_root.startswith(pf) for pf in PRIVATE_FOLDERS)
            if is_private:
                dirs.clear()
                continue

        if folder_filter and not rel_root.startswith(folder_filter):
            continue

        # sort: shorter names first so base file wins over -2, -3 duplicates
        for fname in sorted(files, key=lambda f: (len(f), f)):
            if not fname.endswith(".md") or fname in SKIP_FILES:
                continue
            path = os.path.join(root, fname)
            rel_path = os.path.relpath(path, vault)
            try:
                with open(path, encoding="utf-8", errors="ignore") as f:
                    raw = f.read()
            except OSError:
                continue
            fm, body = parse_frontmatter(raw)
            sid = fm.get("source_id")
            if sid:
                if sid in seen_source_ids:
                    continue
                seen_source_ids.add(sid)
            title = extract_title(fm, rel_path, body)
            tags = fm.get("tags", "")
            source_ts = fm.get("source_timestamp") or fm.get("captured_at") or ""
            full_text = title + " " + body
            tokens = tokenize(full_text)
            docs.append({
                "path": rel_path,
                "title": title,
                "tags": tags,
                "source_timestamp": source_ts,
                "tokens": tokens,
                "body": body,
                "is_private": any(rel_path.startswith(pf) for pf in PRIVATE_FOLDERS),
            })
    return docs


def bm25_score(query_tokens, doc_tokens, avg_dl, k1=1.5, b=0.75):
    dl = len(doc_tokens)
    tf_map = {}
    for tok in doc_tokens:
        tf_map[tok] = tf_map.get(tok, 0) + 1
    score = 0.0
    for qt in query_tokens:
        tf = tf_map.get(qt, 0)
        if tf == 0:
            continue
        norm = tf * (k1 + 1) / (tf + k1 * (1 - b + b * dl / avg_dl))
        score += norm
    return score


def search(docs, query, top_n, healthcare_boost):
    query_tokens = tokenize(query)
    if not query_tokens:
        return []

    avg_dl = sum(len(d["tokens"]) for d in docs) / max(len(docs), 1)
    scored = []

    for doc in docs:
        score = bm25_score(query_tokens, doc["tokens"], avg_dl)
        if score <= 0:
            continue

        # title match boost (3×)
        title_tokens = tokenize(doc["title"])
        title_hits = sum(1 for qt in query_tokens if qt in title_tokens)
        score *= 1 + title_hits * 2

        # healthcare lens boost
        if healthcare_boost:
            hc_hits = sum(1 for t in HEALTHCARE_BOOST_TERMS if t in doc["path"].lower() or t in doc["title"].lower())
            if hc_hits:
                score *= 1.2

        scored.append((score, doc))

    scored.sort(key=lambda x: -x[0])
    return scored[:top_n]


def main(argv=None):
    ap = argparse.ArgumentParser(description="BM25 vault search.")
    ap.add_argument("--vault", default=os.environ.get("VAULT_ROOT", "."))
    ap.add_argument("--query", required=True)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--folder", default=None, help="restrict to this subfolder")
    ap.add_argument("--include-private", action="store_true")
    ap.add_argument("--no-healthcare-boost", action="store_true")
    ap.add_argument("--excerpt-length", type=int, default=200)
    args = ap.parse_args(argv)

    vault = os.path.abspath(args.vault)
    if not os.path.isdir(vault):
        print(json.dumps({"error": f"vault not found: {vault}"}))
        return 2

    docs = index_vault(vault, args.include_private, args.folder)
    results = search(docs, args.query, args.top, not args.no_healthcare_boost)

    query_tokens = tokenize(args.query)
    output = []
    for score, doc in results:
        output.append({
            "path": doc["path"],
            "score": round(score, 3),
            "title": doc["title"],
            "tags": doc["tags"],
            "source_timestamp": doc["source_timestamp"],
            "excerpt": excerpt(doc["body"], query_tokens, args.excerpt_length),
        })

    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
