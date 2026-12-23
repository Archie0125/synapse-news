"""Builds src/data/models.json (the /en/models/ and /zh/models/ timeline) from Epoch AI's
"Data on AI Models" CSV (CC BY 4.0). No model calls; standard library plus PyYAML.

    python scripts/refresh_models.py [--csv all_ai_models.csv] [--out src/data/models.json]

Exit codes: 0 = rows changed and the file was written; 10 = rows unchanged, nothing written;
1 = the input failed a check, nothing written.

Only whitelisted columns are kept. Epoch's Authors and Abstract columns name private people, and its
Link column is not clean (one row holds the author list, many hold several URLs or trailing text),
so a link is the first fragment that is a whole URL, or null."""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "src" / "data" / "models.json"
ARTICLES = REPO / "src" / "content" / "articles"
CSV_URL = "https://epoch.ai/data/all_ai_models.csv"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
SOURCE = {"name": "Epoch AI, Data on AI Models", "url": "https://epoch.ai/data/ai-models"}
LICENSE = {"name": "CC BY 4.0", "url": "https://creativecommons.org/licenses/by/4.0/"}
SINCE = "2026-01-01"
MIN_KEEP = 0.9  # refuse to write if the new list is shorter than this share of the current one
RELATED_MAX = 3
# Same cutoff as src/lib/articles.ts: later articles are public only with safeForPublic: true.
LEGACY_PUBLIC_CUTOFF = datetime(2026, 8, 4, tzinfo=timezone.utc)

ROW_KEYS = ("model", "organization", "country", "publication_date", "accessibility", "parameters", "link",
            "related")
URL = re.compile(r"^https?://\S+$")
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# Checked by hand on 2026-12-07: the CSV glues the page title onto this URL, which then 404s;
# the URL without the title returns 200.
LINK_FIXES = {"https://cognition.com/blog/swe-2-flashIntroducing": "https://cognition.com/blog/swe-2-flash"}


class InputError(Exception):
    pass


def first_url(raw: str) -> str | None:
    for part in raw.split():
        if URL.match(part):
            return LINK_FIXES.get(part, part)
    return None


def unique_list(raw: str) -> str:
    seen = []
    for part in raw.split(","):
        part = " ".join(part.split())
        if part and part not in seen:
            seen.append(part)
    return ", ".join(seen)


def parameters(raw: str) -> float | None:
    raw = raw.strip()
    if not raw:
        return None
    try:
        return float(raw)
    except ValueError:
        raise InputError(f"unreadable Parameters value {raw!r}") from None


def read_csv(text: str) -> tuple[list[dict], int, str]:
    """(rows since SINCE, rows skipped for an empty publication date, newest Last modified day)."""
    reader = csv.DictReader(io.StringIO(text))
    need = {"Model", "Organization", "Publication date", "Link", "Model accessibility",
            "Country (of organization)", "Parameters", "Last modified"}
    missing = need - set(reader.fieldnames or [])
    if missing:
        raise InputError(f"CSV is missing columns: {sorted(missing)}")
    rows, no_date, modified = [], 0, ""
    for line, r in enumerate(reader, start=2):
        modified = max(modified, (r["Last modified"] or "")[:10])
        day = (r["Publication date"] or "").strip()
        if not day:
            no_date += 1
            continue
        if not DAY.match(day):
            raise InputError(f"line {line}: unreadable Publication date {day!r}")
        if day < SINCE:
            continue
        model = " ".join(r["Model"].split())
        if not model:
            raise InputError(f"line {line}: empty Model")
        rows.append({
            "model": model,
            "organization": unique_list(r["Organization"] or ""),
            "country": unique_list(r["Country (of organization)"] or ""),
            "publication_date": day,
            "accessibility": " ".join((r["Model accessibility"] or "").split()),
            "parameters": parameters(r["Parameters"] or ""),
            "link": first_url(r["Link"] or ""),
        })
    if not DAY.match(modified):
        raise InputError("no Last modified date in the CSV")
    rows.sort(key=lambda r: (r["publication_date"], r["model"].lower()), reverse=True)
    return rows, no_date, modified


# ------------------------------------------------------------------ related articles

def norm(s: str) -> str:
    """Lowercase words separated by single spaces. Hyphens and apostrophes join words ("GPT-5.5", "Grok
    4.5's"); any other punctuation or a Chinese character becomes "|", which a name cannot match across
    ("Mercury 完成 2 億美元" must not read as the model "Mercury 2"). A word of two or more letters glued
    to a number is split, because Epoch and the articles disagree on the space ("Qwen 3.8 Max" in the CSV,
    "Qwen3.8 Max" in the titles); one letter stays glued ("K3", "o3", "V4")."""
    s = re.sub(r"['’_\s-]+", " ", s.lower())
    s = re.sub(r"(?<![a-z0-9])\.|\.(?![a-z0-9])", " | ", s)  # keep dots only inside "5.5", "o3.1"
    s = re.sub(r"[^a-z0-9. ]+", " | ", s)
    s = re.sub(r"(?<![a-z0-9.])([a-z]{2,})(?=\d)", r"\1 ", s)
    return " " + " ".join(s.split()) + " "


def load_articles(folder: Path) -> list[dict]:
    """Public, indexable articles: {id, lang, date, title_text, text}."""
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    out = []
    for f in sorted(folder.glob("*.md")):
        parts = f.read_text("utf-8").split("---", 2)
        if len(parts) < 3:
            continue
        try:
            fm = yaml.load(parts[1], Loader=loader) or {}
        except yaml.YAMLError:
            continue
        published = fm.get("publishedAt")
        if isinstance(published, str):
            published = datetime.fromisoformat(published.replace("Z", "+00:00"))
        elif isinstance(published, date) and not isinstance(published, datetime):  # `publishedAt: 2026-06-10`
            published = datetime(published.year, published.month, published.day)
        if not isinstance(published, datetime):
            continue
        if published.tzinfo is None:
            published = published.replace(tzinfo=timezone.utc)
        public = fm.get("safeForPublic") is True or published < LEGACY_PUBLIC_CUTOFF
        if not public or fm.get("noindex") is True:
            continue
        tags = " ".join(str(t) for t in fm.get("tags") or [])
        title = str(fm.get("title") or "")
        out.append({"id": f.stem, "lang": fm.get("lang") or "en", "date": published.isoformat(),
                    "title_text": norm(title), "text": norm(f"{title} {tags} {fm.get('summary') or ''}")})
    return out


def related(model: str, organization: str, released: str, articles: list[dict]) -> dict[str, list[str]]:
    """Article ids per language whose title, tags or summary name the model as a whole phrase. A one-word
    name without digits (Inkling, Boba) also needs the organization in the same article. Articles naming
    the model in the title come first, then the ones closest to the release day, so the launch story is
    not pushed out by later articles that mention the model in passing (GPT-5.5 is named in 18)."""
    name = norm(model)
    single = len(name.split()) == 1 and not re.search(r"\d", name)
    org = norm(re.sub(r"\(.*?\)", "", organization.split(",")[0]))
    day = date.fromisoformat(released)
    out = {"en": [], "zh": []}
    for lang in out:
        hits = [a for a in articles if a["lang"] == lang and name in a["text"]
                and (not single or (org.strip() and org in a["text"]))]
        hits.sort(key=lambda a: (name not in a["title_text"], abs((date.fromisoformat(a["date"][:10]) - day).days),
                                 a["id"]))
        out[lang] = [a["id"] for a in hits[:RELATED_MAX]]
    return out


# ------------------------------------------------------------------ checks and output

def validate(doc: dict) -> None:
    """Raises InputError unless doc is a models.json the pages can trust."""
    if set(doc) != {"source", "license", "data_date", "row_count", "rows"}:
        raise InputError(f"unexpected top-level keys {sorted(doc)}")
    if doc["source"] != SOURCE or doc["license"] != LICENSE:
        raise InputError("source or license changed")
    if not DAY.match(str(doc["data_date"])):
        raise InputError(f"bad data_date {doc['data_date']!r}")
    rows = doc["rows"]
    if doc["row_count"] != len(rows):
        raise InputError(f"row_count {doc['row_count']} but {len(rows)} rows")
    for r in rows:
        if tuple(r) != ROW_KEYS:
            raise InputError(f"{r.get('model')!r}: keys {list(r)}")
        if not r["model"] or r["model"] != " ".join(r["model"].split()):
            raise InputError(f"bad model name {r['model']!r}")
        if not DAY.match(r["publication_date"]) or r["publication_date"] < SINCE:
            raise InputError(f"{r['model']!r}: bad publication_date {r['publication_date']!r}")
        if r["link"] is not None and not URL.match(r["link"]):
            raise InputError(f"{r['model']!r}: link is not a single URL: {r['link'][:80]!r}")
        if r["parameters"] is not None and not isinstance(r["parameters"], (int, float)):
            raise InputError(f"{r['model']!r}: parameters {r['parameters']!r}")
        if set(r["related"]) != {"en", "zh"} or any(len(v) > RELATED_MAX for v in r["related"].values()):
            raise InputError(f"{r['model']!r}: related {r['related']!r}")
    keys = [(r["publication_date"], r["model"].lower()) for r in rows]
    if keys != sorted(keys, reverse=True):
        raise InputError("rows are not newest first")


def build(text: str, articles: list[dict]) -> tuple[dict, int]:
    rows, no_date, modified = read_csv(text)
    for r in rows:
        r["related"] = related(r["model"], r["organization"], r["publication_date"], articles)
    doc = {"source": SOURCE, "license": LICENSE, "data_date": modified, "row_count": len(rows), "rows": rows}
    validate(doc)
    return doc, no_date


def dump(doc: dict) -> str:
    return json.dumps(doc, ensure_ascii=False, indent=1) + "\n"


def refresh(text: str, out: Path, articles_dir: Path) -> int:
    doc, no_date = build(text, load_articles(articles_dir))
    print(f"rows since {SINCE}: {doc['row_count']}; skipped for empty publication date: {no_date}; "
          f"with related articles: {sum(1 for r in doc['rows'] if r['related']['en'] or r['related']['zh'])}")
    if out.exists():
        old = json.loads(out.read_text("utf-8"))
        if len(doc["rows"]) < MIN_KEEP * len(old.get("rows", [])):
            raise InputError(f"{len(doc['rows'])} rows, fewer than {MIN_KEEP:.0%} of the current "
                             f"{len(old['rows'])}; not writing")
        if old.get("rows") == doc["rows"]:
            print("rows unchanged; not writing")
            return 10
    out.write_text(dump(doc), "utf-8", newline="\n")
    print(f"wrote {out}")
    return 0


def download() -> str:
    req = urllib.request.Request(CSV_URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8-sig")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--csv", type=Path, help="local copy of all_ai_models.csv (default: download it once)")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--articles", type=Path, default=ARTICLES)
    args = ap.parse_args(argv)
    try:
        text = args.csv.read_text("utf-8-sig") if args.csv else download()
        return refresh(text, args.out, args.articles)
    except InputError as e:
        print(f"refresh_models: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
