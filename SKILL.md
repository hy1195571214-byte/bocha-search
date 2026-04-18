# Bocha Search

Web search via 博查AI（Bocha AI）API. A Chinese AI-optimized search engine with data compliance (no overseas data transfer).

## Requirements

- Provide API key via either:
  - environment variable: `BOCHA_API_KEY`, or
  - `~/.openclaw/.env` line: `BOCHA_API_KEY=...`

## Setup

The API key is in your `~/.openclaw/.env` file as:
```
BOCHA_API_KEY=sk-6b2c5a63ef374efc827dbbf053c804c3
```

## Commands

Run from the OpenClaw workspace:

```bash
# raw JSON (default)
python3 {baseDir}/scripts/bocha_search.py --query "..."

# Markdown readable output
python3 {baseDir}/scripts/bocha_search.py --query "..." --format md

# Limit results
python3 {baseDir}/scripts/bocha_search.py --query "..." --max-results 5
```

## Output

### raw (default)
- JSON: `query`, `results: [{title, url, snippet, datePublished, siteName}]`

### md
- Human-readable Markdown list

## Notes

- Keep `max-results` small (3–5) by default.
- Bocha is optimized for Chinese content and data compliance.
- Results include `siteName` and `datePublished` for better context.
