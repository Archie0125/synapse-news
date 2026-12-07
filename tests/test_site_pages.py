"""Site-page checks from the 11/27 audit: category pill contrast, the Threads queue page, category
descriptions, and the AI Week index.

The source checks always run (no node needed, so they are safe in the daily job's pre-flight pytest).
The built-output checks read the output of `npm run build` and only run with FAQ_SITE_BUILD_TESTS=1."""
import os
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "src"
STATIC = REPO / ".vercel" / "output" / "static"
ARTICLES = SRC / "content" / "articles"
LANGS = ("en", "zh")
SITE_DESCRIPTIONS = {
    "en": "AI-powered tech news, autonomously researched and published",
    "zh": "由 AI 驅動的科技新聞，自主研究與發佈",
}
WEEK_FILE = re.compile(r"-ai-week-(\d{4}-\d{2}-\d{2})-(en|zh)\.md$")


def read(rel: str) -> str:
    return (REPO / rel).read_text("utf-8")


def categories() -> dict[str, dict]:
    out = {}
    for block in read("src/lib/categories.ts").split("slug: '")[1:]:
        slug = block.split("'", 1)[0]
        color = re.search(r"color: '(#[0-9A-Fa-f]{6})'", block)
        desc = {lang: re.search(rf"\b{lang}: '([^']*)'", block) for lang in LANGS}
        out[slug] = {
            "color": color and color.group(1),
            "description": {lang: m.group(1) if m else None for lang, m in desc.items()},
        }
    return out


def contrast(a: str, b: str) -> float:
    def luminance(hex_color: str) -> float:
        channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def public_week_starts(lang: str) -> list[str]:
    weeks = []
    for f in ARTICLES.glob(f"*-ai-week-*-{lang}.md"):
        m = WEEK_FILE.search(f.name)
        if m and re.search(r"^safeForPublic: true$", f.read_text("utf-8"), re.M):
            weeks.append(m.group(1))
    return sorted(weeks, reverse=True)


# --- source checks (always run) ---

def test_ai_ml_pill_white_text_meets_wcag_aa():
    assert ".category-pill" in read("src/styles/global.css")
    color = categories()["ai-ml"]["color"]
    assert contrast(color, "#FFFFFF") >= 4.5, color


def test_threads_queue_page_is_noindex_and_not_advertised():
    assert "/threads/" not in read("src/pages/sitemap-pages.xml.ts")
    assert "/threads/" not in read("src/components/Header.astro")
    assert re.search(r"<BaseLayout [^>]*\bnoindex\b", read("src/pages/[lang]/threads.astro"))
    assert '<meta name="robots" content="noindex,follow" />' in read("src/components/SEOHead.astro")


def test_every_category_has_its_own_description_in_both_languages():
    cats = categories()
    assert len(cats) == 7
    texts = [c["description"][lang] for c in cats.values() for lang in LANGS]
    assert all(texts), cats
    assert len(set(texts)) == len(texts)
    assert not set(texts) & set(SITE_DESCRIPTIONS.values())
    assert "description={cat.description[lang]}" in read("src/layouts/CategoryLayout.astro")


def test_ai_week_index_is_in_sitemap_and_header():
    assert (SRC / "pages" / "[lang]" / "weekly" / "index.astro").exists()
    sitemap = read("src/pages/sitemap-pages.xml.ts")
    for lang in LANGS:
        assert f"/{lang}/weekly/" in sitemap
    assert read("src/components/Header.astro").count("href={`/${lang}/weekly/`}") == 2  # desktop + mobile



NEWSLETTER_CODE_DIRS = ("components", "layouts", "pages", "lib")
NEWSLETTER_FORM_URL = "buttondown.com/api/emails"


def newsletter_hits_in_code(src: Path) -> list[str]:
    # Only site code: an article that merely names the company must not turn the daily pytest red.
    return [str(f.relative_to(src)) for d in NEWSLETTER_CODE_DIRS for f in (src / d).rglob("*")
            if f.is_file() and "buttondown" in f.read_text("utf-8", errors="ignore").lower()]


def test_no_newsletter_form_in_the_source():
    # The Buttondown form collected addresses nobody ever mailed and showed the owner's account name on
    # every page; it was removed on 2026-12-07.
    assert newsletter_hits_in_code(SRC) == []


def test_newsletter_check_ignores_articles_but_catches_code(tmp_path):
    for d in NEWSLETTER_CODE_DIRS:
        (tmp_path / d).mkdir()
    (tmp_path / "content" / "articles").mkdir(parents=True)
    (tmp_path / "content" / "articles" / "a.md").write_text("Buttondown raised a round.", "utf-8")
    assert newsletter_hits_in_code(tmp_path) == []
    (tmp_path / "components" / "Form.astro").write_text('<form action="https://buttondown.com/x">', "utf-8")
    assert newsletter_hits_in_code(tmp_path) == [str(Path("components") / "Form.astro")]


def test_models_page_is_in_sitemap_and_header():
    assert (SRC / "pages" / "[lang]" / "models" / "index.astro").exists()
    sitemap = read("src/pages/sitemap-pages.xml.ts")
    for lang in LANGS:
        assert f"/{lang}/models/`, lastmod: models.data_date" in sitemap
    assert read("src/components/Header.astro").count("href={`/${lang}/models/`}") == 2  # desktop + mobile


def test_models_page_says_unreleased_not_undisclosed():
    # 「未公開」reads as "details not disclosed"; Epoch's Unreleased means the model has not shipped.
    assert "'Unreleased': '未釋出'" in read("src/pages/[lang]/models/index.astro")

# --- built-output checks (FAQ_SITE_BUILD_TESTS=1, after `npm run build`) ---

built = pytest.mark.skipif(
    os.environ.get("FAQ_SITE_BUILD_TESTS") != "1" or not (STATIC / "sitemap-pages.xml").exists(),
    reason="manual only: run `npm run build`, then set FAQ_SITE_BUILD_TESTS=1")


def page(path: str) -> str:
    return (STATIC / path / "index.html").read_text("utf-8")


def meta_description(html: str) -> str:
    return re.search(r'<meta name="description" content="([^"]*)"', html).group(1)


@built
def test_built_sitemap_has_weekly_not_threads():
    xml = (STATIC / "sitemap-pages.xml").read_text("utf-8")
    assert "/threads/" not in xml
    for lang in LANGS:
        assert f"<loc>https://faq.com.tw/{lang}/weekly/</loc>" in xml


@built
def test_built_threads_page_is_noindex_and_unlinked():
    for lang in LANGS:
        assert '<meta name="robots" content="noindex,follow">' in page(f"{lang}/threads")
        home = page(lang)
        assert f'href="/{lang}/threads/"' not in home
        assert home.count(f'href="/{lang}/weekly/"') == 2
        assert 'name="robots"' not in home


@built
def test_built_category_pages_have_distinct_descriptions():
    descs = {(lang, slug): meta_description(page(f"{lang}/{slug}")) for lang in LANGS for slug in categories()}
    assert len(set(descs.values())) == 14
    for (lang, slug), desc in descs.items():
        assert desc == categories()[slug]["description"][lang]


@built
def test_built_weekly_index_lists_every_public_recap_newest_first():
    for lang in LANGS:
        html = page(f"{lang}/weekly")
        listed = re.findall(r'<li data-week-start="([\d-]+)"', html)
        assert listed == public_week_starts(lang)
        assert len(listed) >= 29
        for href in re.findall(r'<li data-week-start="[\d-]+"[^>]*>\s*<a href="([^"]+)"', html):
            assert (STATIC / href.strip("/") / "index.html").exists(), href


@built
def test_built_pages_have_no_newsletter_form():
    hits = [str(f.relative_to(STATIC)) for f in STATIC.rglob("*.html")
            if NEWSLETTER_FORM_URL in f.read_text("utf-8", errors="ignore").lower()]
    assert hits == []


def models_json() -> dict:
    import json
    return json.loads(read("src/data/models.json"))


@built
def test_built_models_pages_list_every_row_with_attribution():
    doc = models_json()
    xml = (STATIC / "sitemap-pages.xml").read_text("utf-8")
    for lang in LANGS:
        html = page(f"{lang}/models")
        assert html.count("<h1") == 1
        assert html.count("<tr data-model") == doc["row_count"]
        assert 'href="https://creativecommons.org/licenses/by/4.0/"' in html
        assert 'href="https://epoch.ai/data/ai-models"' in html
        assert doc["data_date"] in html
        assert set(re.findall(r"mailto:([^\"?]+)", html)) <= {"archie@codecity.com.tw"}
        assert f"<loc>https://faq.com.tw/{lang}/models/</loc><lastmod>{doc['data_date']}</lastmod>" in xml


@built
def test_built_models_pages_link_only_pages_that_exist():
    for lang in LANGS:
        html = page(f"{lang}/models")
        internal = set(re.findall(r'href="(/(?:en|zh)/[^"#?]*)"', html))
        assert any(h.startswith(f"/{lang}/") and h.count("/") == 4 for h in internal)  # some related article
        for href in internal:
            target = STATIC / href.strip("/")
            assert target.is_file() or (target / "index.html").exists(), href
        rows = "".join(re.findall(r"<tbody>.*?</tbody>", html, re.S))
        outbound = re.findall(r"<a [^>]*href=\"https?://[^>]*>", rows)
        assert outbound  # the models' own pages, as Epoch lists them
        for a in outbound:
            assert 'rel="nofollow noopener"' in a, a
