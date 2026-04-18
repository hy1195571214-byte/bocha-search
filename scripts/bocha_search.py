#!/usr/bin/env python3
import argparse
import json
import os
import pathlib
import re
import sys
import urllib.request

BOCHA_URL = "https://api.bochaai.com/v1/web-search"


def load_key():
    key = os.environ.get("BOCHA_API_KEY")
    if key:
        return key.strip()

    env_path = pathlib.Path.home() / ".openclaw" / ".env"
    if env_path.exists():
        try:
            txt = env_path.read_text(encoding="utf-8", errors="ignore")
            m = re.search(r"^\s*BOCHA_API_KEY\s*=\s*(.+?)\s*$", txt, re.M)
            if m:
                v = m.group(1).strip().strip('"').strip("'")
                if v:
                    return v
        except Exception:
            pass

    return None


def bocha_search(query: str, max_results: int, summary: bool):
    key = load_key()
    if not key:
        raise SystemExit(
            "Missing BOCHA_API_KEY. Set env var BOCHA_API_KEY or add it to ~/.openclaw/.env"
        )

    payload = {
        "query": query,
        "summary": summary,
        "freshness": "noLimit",
        "count": max_results,
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BOCHA_URL,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {key}",
        },
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode("utf-8", errors="replace")

    try:
        obj = json.loads(body)
    except json.JSONDecodeError:
        raise SystemExit(f"Bocha returned non-JSON: {body[:300]}")

    if obj.get("code") != 200:
        raise SystemExit(f"Bocha API error: {obj.get('msg', obj.get('code'))}")

    web_pages = obj.get("data", {}).get("webPages", {})
    results = []
    for r in (web_pages.get("value") or [])[:max_results]:
        results.append(
            {
                "title": r.get("name"),
                "url": r.get("url"),
                "snippet": r.get("snippet"),
                "siteName": r.get("siteName"),
                "datePublished": r.get("datePublished"),
            }
        )

    out = {
        "query": query,
        "results": results,
    }

    return out


def to_markdown(obj: dict) -> str:
    lines = []
    for i, r in enumerate(obj.get("results", []) or [], 1):
        title = (r.get("title") or "").strip() or r.get("url") or "(no title)"
        url = r.get("url") or ""
        snippet = (r.get("snippet") or "").strip()
        site = r.get("siteName") or ""
        date = r.get("datePublished", "")[:10] if r.get("datePublished") else ""
        meta = " | ".join(filter(None, [site, date]))
        lines.append(f"{i}. {title}")
        if meta:
            lines.append(f"   {meta}")
        if url:
            lines.append(f"   {url}")
        if snippet:
            lines.append(f"   - {snippet}")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def main():
    ap = argparse.ArgumentParser(description="Bocha AI Web Search")
    ap.add_argument("--query", required=True, help="Search query")
    ap.add_argument("--max-results", type=int, default=5, help="Max results (1-20)")
    ap.add_argument(
        "--format",
        default="raw",
        choices=["raw", "md"],
        help="Output format: raw (JSON) | md (Markdown)",
    )
    args = ap.parse_args()

    res = bocha_search(
        query=args.query,
        max_results=max(1, min(args.max_results, 20)),
        summary=True,
    )

    if args.format == "md":
        sys.stdout.write(to_markdown(res))
        return

    json.dump(res, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
