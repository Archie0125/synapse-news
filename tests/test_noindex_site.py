"""Build a copy of the site with four fixture articles (the repo's articles left out) and check
`noindex: true` end to end: the page still builds, it carries robots noindex, and no sitemap
lists it, while the article without the flag stays in the category sitemap and news-sitemap.

Manual only: it runs a real Astro build, and a build of a 4-article site can break on code that
assumes a full article set, which must not stop the daily job's pre-flight pytest.
Run with FAQ_SITE_BUILD_TESTS=1 after npm ci."""
import os
import re
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
ASTRO_CLI = REPO / "node_modules" / "astro" / "bin" / "astro.mjs"
NODE = shutil.which("node")

pytestmark = pytest.mark.skipif(
    os.environ.get("FAQ_SITE_BUILD_TESTS") != "1" or NODE is None or not ASTRO_CLI.exists(),
    reason="manual only: set FAQ_SITE_BUILD_TESTS=1 with node and node_modules installed")

TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")  # inside news-sitemap's 2-day window
MODIFIED = f"{TODAY}T06:00:00.000Z"
SHOWN = "2026-01-01-fixture-indexed"
HIDDEN = "2026-01-01-fixture-noindex"
ROBOTS = re.compile(r'<meta name="robots" content="noindex,follow"\s*/?>')


def fixture_article(lang: str, noindex: bool) -> str:
    return (
        "---\n"
        f'title: "Fixture {"noindex" if noindex else "indexed"} {lang}"\n'
        'summary: "Fixture summary."\n'
        "category: products\n"
        f"publishedAt: {TODAY}T00:00:00Z\n"
        + ("" if noindex else f"modifiedAt: {MODIFIED}\n")
        + f"lang: {lang}\n"
        "type: news\n"
        "safeForPublic: true\n"
        + ("noindex: true\n" if noindex else "")
        + "---\n\nFixture body.\n"
    )


@pytest.fixture(scope="module")
def site():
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
        for lang in ("en", "zh"):
            (articles / f"{SHOWN}-{lang}.md").write_text(fixture_article(lang, False), "utf-8")
            (articles / f"{HIDDEN}-{lang}.md").write_text(fixture_article(lang, True), "utf-8")
        env = {**os.environ, "ASTRO_TELEMETRY_DISABLED": "1"}
        out = subprocess.run([NODE, str(ASTRO_CLI), "build", "--root", str(root)], cwd=root, env=env,
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
        assert out.returncode == 0, (out.stdout + out.stderr)[-3000:]
        yield root / ".vercel" / "output" / "static"
    finally:
        shutil.rmtree(root, ignore_errors=True)


def page(static: Path, lang: str, slug: str) -> str:
    return (static / lang / "products" / f"{slug}-{lang}" / "index.html").read_text("utf-8")


def sitemaps(static: Path) -> dict[str, str]:
    files = sorted(static.glob("sitemap-*.xml")) + [static / "news-sitemap.xml"]
    return {f.name: f.read_text("utf-8") for f in files}


def test_noindex_article_keeps_its_page_with_robots_noindex(site):
    for lang in ("en", "zh"):
        assert ROBOTS.search(page(site, lang, HIDDEN))
        assert 'name="robots"' not in page(site, lang, SHOWN)


def test_noindex_article_is_in_no_sitemap(site):
    maps = sitemaps(site)
    assert {"sitemap-products.xml", "news-sitemap.xml", "sitemap-index.xml"} <= set(maps)
    for name, xml in maps.items():
        assert HIDDEN not in xml, name
    for name in ("sitemap-products.xml", "news-sitemap.xml"):
        for lang in ("en", "zh"):
            assert f"/{lang}/products/{SHOWN}-{lang}/" in maps[name], name


def test_index_lists_news_sitemap_when_it_has_urls(site):
    index = sitemaps(site)["sitemap-index.xml"]
    assert "<loc>https://faq.com.tw/news-sitemap.xml</loc>" in index


def test_category_sitemap_lastmod_is_modified_date(site):
    xml = sitemaps(site)["sitemap-products.xml"]
    entry = re.search(rf"<url><loc>[^<]*/en/products/{SHOWN}-en/</loc><lastmod>([^<]+)</lastmod>", xml)
    assert entry and entry.group(1) == MODIFIED
