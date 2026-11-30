"""news-sitemap.xml only lists news published in the last ~2 days, so it is empty on days nothing was
published. The a7 weekly health check reads /sitemap.xml (308 to /sitemap-index.xml) and marks the site
red when any child sitemap listed there has no <url>. So the index lists news-sitemap.xml only when it
has URLs, decided by the same function that fills it; the file itself is always built (a valid empty
urlset) because robots.txt declares it directly.

The source checks always run (no node needed, safe in the daily job's pre-flight pytest). The others
need FAQ_SITE_BUILD_TESTS=1: one reads `npm run build` output, one runs its own Astro build of a copy
with fixture articles that leave the 2-day window empty."""
import os
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
STATIC = REPO / ".vercel" / "output" / "static"
ASTRO_CLI = REPO / "node_modules" / "astro" / "bin" / "astro.mjs"
NODE = shutil.which("node")
NEWS = "news-sitemap.xml"
URLSET = "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset"
# The same pattern the a7 health check counts with (a7seo-mcp health-check.ts countUrlEntries).
URL_ENTRY = re.compile(r"<url\b[^>]*>")
BUILD_TESTS = os.environ.get("FAQ_SITE_BUILD_TESTS") == "1"


def read(rel: str) -> str:
    return (REPO / rel).read_text("utf-8")


def index_locs(static: Path) -> list[str]:
    return re.findall(r"<loc>https://faq\.com\.tw/([^<]+)</loc>", (static / "sitemap-index.xml").read_text("utf-8"))


def url_count(path: Path) -> int:
    xml = path.read_text("utf-8")
    assert ET.fromstring(xml.encode("utf-8")).tag == URLSET, path.name
    return len(URL_ENTRY.findall(xml))


# --- source checks (always run) ---

def test_index_and_news_sitemap_use_one_selection_function():
    lib = read("src/lib/articles.ts")
    index = read("src/pages/sitemap-index.xml.ts")
    news = read("src/pages/news-sitemap.xml.ts")
    assert "export async function getNewsSitemapArticles(" in lib
    assert "getNewsSitemapArticles()" in index
    assert "getNewsSitemapArticles()" in news
    # The 2-day window and the news-type filter live only in the shared function.
    for src in (index, news):
        assert "setUTCDate" not in src
        assert "'news'" not in src


def test_index_lists_news_sitemap_only_behind_the_non_empty_check():
    lines = [line for line in read("src/pages/sitemap-index.xml.ts").splitlines() if f"/{NEWS}" in line]
    assert len(lines) == 1, lines
    assert "news.length > 0 ?" in lines[0]


def test_news_sitemap_stays_declared_and_built():
    assert f"Sitemap: https://faq.com.tw/{NEWS}" in read("public/robots.txt").splitlines()
    assert (REPO / "src" / "pages" / f"{NEWS}.ts").exists()


# --- built-output check (FAQ_SITE_BUILD_TESTS=1, after `npm run build`) ---

@pytest.mark.skipif(not BUILD_TESTS or not (STATIC / "sitemap-index.xml").exists(),
                    reason="manual only: run `npm run build`, then set FAQ_SITE_BUILD_TESTS=1")
def test_built_index_lists_no_empty_child_sitemap():
    locs = index_locs(STATIC)
    assert "sitemap-pages.xml" in locs
    for name in locs:
        assert url_count(STATIC / name) > 0, name
    news_urls = url_count(STATIC / NEWS)  # valid XML even when empty
    assert (NEWS in locs) == (news_urls > 0), (news_urls, locs)


# --- fixture build: nothing in the 2-day window (FAQ_SITE_BUILD_TESTS=1) ---

NOW = datetime.now(timezone.utc)
TODAY = NOW.strftime("%Y-%m-%d")
STALE_DAY = (NOW - timedelta(days=10)).strftime("%Y-%m-%d")
# Each would put a URL in news-sitemap.xml if the index used looser selection than the file:
# stale news (outside the window), today's analysis (not news), today's noindex news (no sitemap).
FIXTURES = {
    "2026-01-01-fixture-stale-news": {"day": STALE_DAY, "type": "news", "noindex": False},
    "2026-01-01-fixture-today-analysis": {"day": TODAY, "type": "analysis", "noindex": False},
    "2026-01-01-fixture-today-noindex": {"day": TODAY, "type": "news", "noindex": True},
}


def fixture_article(slug: str, lang: str, day: str, kind: str, noindex: bool) -> str:
    return (
        "---\n"
        f'title: "Fixture {slug} {lang}"\n'
        'summary: "Fixture summary."\n'
        "category: products\n"
        f"publishedAt: {day}T00:00:00Z\n"
        f"lang: {lang}\n"
        f"type: {kind}\n"
        "safeForPublic: true\n"
        + ("noindex: true\n" if noindex else "")
        + "---\n\nFixture body.\n"
    )


@pytest.fixture(scope="module")
def quiet_site():
    # Inside the repo so the copy resolves packages from the repo's node_modules.
    root = Path(tempfile.mkdtemp(prefix=".pytest-site-", dir=REPO))
    try:
        shutil.copytree(REPO / "src", root / "src",
                        ignore=lambda d, names: ["articles"] if Path(d) == REPO / "src" / "content" else [])
        shutil.copytree(REPO / "public", root / "public")
        for name in ("astro.config.mjs", "tailwind.config.mjs", "tsconfig.json", "package.json"):
            shutil.copy2(REPO / name, root / name)
        articles = root / "src" / "content" / "articles"
        articles.mkdir()
        for slug, f in FIXTURES.items():
            for lang in ("en", "zh"):
                (articles / f"{slug}-{lang}.md").write_text(
                    fixture_article(slug, lang, f["day"], f["type"], f["noindex"]), "utf-8")
        env = {**os.environ, "ASTRO_TELEMETRY_DISABLED": "1"}
        out = subprocess.run([NODE, str(ASTRO_CLI), "build", "--root", str(root)], cwd=root, env=env,
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
        assert out.returncode == 0, (out.stdout + out.stderr)[-3000:]
        yield root / ".vercel" / "output" / "static"
    finally:
        shutil.rmtree(root, ignore_errors=True)


@pytest.mark.skipif(not BUILD_TESTS or NODE is None or not ASTRO_CLI.exists(),
                    reason="manual only: set FAQ_SITE_BUILD_TESTS=1 with node and node_modules installed")
def test_quiet_window_leaves_news_sitemap_out_of_index_but_still_built(quiet_site):
    locs = index_locs(quiet_site)
    assert "sitemap-products.xml" in locs
    assert url_count(quiet_site / "sitemap-products.xml") > 0  # the stale news is still indexed
    assert NEWS not in locs
    assert url_count(quiet_site / NEWS) == 0
