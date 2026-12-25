"""About, privacy and corrections pages (P12 #5).

The site loads GA4 and Microsoft Clarity (with session recordings) but had no privacy page, and no page said
how the AI-written articles are made or corrected. /en/ and /zh/ now each have about, privacy and corrections
pages, linked from the footer and listed in sitemap-pages.xml.

The privacy page names the analytics IDs the site really loads, so it is checked against Analytics.astro:
changing an ID without updating the page fails here.

The source checks always run (no node needed). The built-output checks read `npm run build` output and only
run with FAQ_SITE_BUILD_TESTS=1."""
import os
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
STATIC = REPO / ".vercel" / "output" / "static"
PAGES = ("about", "privacy", "corrections")
LANGS = ("en", "zh")
HREFLANG = {"en": "en", "zh": "zh-TW"}


def read(rel: str) -> str:
    return (REPO / rel).read_text("utf-8")


def analytics_ids() -> tuple[str, str]:
    src = read("src/components/Analytics.astro")
    ga = re.search(r"PUBLIC_GA4_ID \?\? '([^']+)'", src).group(1)
    clarity = re.search(r"PUBLIC_CLARITY_ID \?\? '([^']+)'", src).group(1)
    return ga, clarity


# --- source checks (always run) ---

def test_each_page_template_builds_both_languages_with_one_h1():
    for page in PAGES:
        src = read(f"src/pages/[lang]/{page}.astro")
        assert "LANGS.map(lang => ({ params: { lang } }))" in src, page
        assert src.count("<h1") == 1, page


def test_footer_links_all_three_pages_in_the_current_language():
    footer = read("src/components/Footer.astro")
    for page in PAGES:
        assert f"href={{`/${{lang}}/{page}/`}}" in footer, page
    assert 'href="mailto:archie@codecity.com.tw"' in footer


def test_sitemap_lists_the_pages():
    src = read("src/pages/sitemap-pages.xml.ts")
    assert "['about', 'privacy', 'corrections']" in src
    assert "`${SITE.url}/en/${page}/`" in src and "`${SITE.url}/zh/${page}/`" in src


def test_privacy_page_names_what_the_site_actually_loads():
    privacy = read("src/pages/[lang]/privacy.astro")
    layout = read("src/layouts/BaseLayout.astro")
    for analytics_id in analytics_ids():
        assert privacy.count(analytics_id) == 2, analytics_id  # once per language
    if "/_vercel/insights/script.js" in layout:
        assert privacy.count("Vercel Web Analytics") == 2
    if "fonts.googleapis.com" in layout:
        assert privacy.count("fonts.googleapis.com") == 2


def test_organization_schema_points_at_the_policy_pages():
    src = read("src/components/OrganizationSchema.astro")
    assert "publishingPrinciples: `${SITE.url}/en/about/`" in src
    assert "correctionsPolicy: `${SITE.url}/en/corrections/`" in src


# --- built-output checks (FAQ_SITE_BUILD_TESTS=1, after `npm run build`) ---

built = pytest.mark.skipif(
    os.environ.get("FAQ_SITE_BUILD_TESTS") != "1" or not (STATIC / "sitemap-pages.xml").exists(),
    reason="manual only: run `npm run build`, then set FAQ_SITE_BUILD_TESTS=1")


def page(path: str) -> str:
    return (STATIC / path / "index.html").read_text("utf-8")


@built
def test_built_pages_have_one_h1_self_canonical_and_paired_hreflang():
    for name in PAGES:
        for lang in LANGS:
            other = "zh" if lang == "en" else "en"
            html = page(f"{lang}/{name}")
            assert html.count("<h1") == 1, (lang, name)
            assert f'<link rel="canonical" href="https://faq.com.tw/{lang}/{name}/">' in html, (lang, name)
            for code in LANGS:
                assert (f'<link rel="alternate" hreflang="{HREFLANG[code]}" '
                        f'href="https://faq.com.tw/{code}/{name}/">') in html, (lang, name, code)
            assert f'<link rel="alternate" hreflang="x-default" href="https://faq.com.tw/en/{name}/">' in html
            assert "noindex" not in html, (lang, name)
            assert f'href="/{other}/{name}/"' in html, (lang, name)  # language switcher reaches the twin


@built
def test_built_footer_links_the_pages_on_every_layout():
    for path in ("en", "zh", "en/models", "zh/weekly", "en/privacy"):
        lang = path[:2]
        html = page(path)
        footer = html[html.rindex("<footer"):]
        for name in PAGES:
            assert f'href="/{lang}/{name}/"' in footer, (path, name)


@built
def test_built_sitemap_lists_all_six_pages():
    xml = (STATIC / "sitemap-pages.xml").read_text("utf-8")
    for name in PAGES:
        for lang in LANGS:
            assert f"<loc>https://faq.com.tw/{lang}/{name}/</loc>" in xml, (lang, name)


@built
def test_built_privacy_pages_show_the_loaded_analytics_ids():
    ga, clarity = analytics_ids()
    for lang in LANGS:
        html = page(f"{lang}/privacy")
        assert ga in html and clarity in html, lang
