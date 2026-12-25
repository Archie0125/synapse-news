"""Home pages and /favicon.ico (P12 #14, #17).

/ renders the same English home as /en/. Both used to be self-canonical, both claimed hreflang="en" and
both were in the sitemap, so the two URLs competed. / now points canonical, hreflang and og:url at /en/
and is left out of the sitemap; it still renders (no redirect). Each home page has one h1 (the site name,
visually hidden so the layout does not change).

The source checks always run (no node needed). The built-output checks read `npm run build` output and only
run with FAQ_SITE_BUILD_TESTS=1."""
import os
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
STATIC = REPO / ".vercel" / "output" / "static"
HOME_TEMPLATES = ("src/pages/index.astro", "src/pages/[lang]/index.astro")


def read(rel: str) -> str:
    return (REPO / rel).read_text("utf-8")


def ico_images(data: bytes) -> list[bytes]:
    assert data[:4] == b"\x00\x00\x01\x00", "not an ICO"
    count = int.from_bytes(data[4:6], "little")
    images = []
    for i in range(count):
        entry = data[6 + 16 * i: 22 + 16 * i]
        size = int.from_bytes(entry[8:12], "little")
        offset = int.from_bytes(entry[12:16], "little")
        images.append(data[offset:offset + size])
    return images


# --- source checks (always run) ---

def test_each_home_template_has_one_h1_with_the_site_name():
    for rel in HOME_TEMPLATES:
        src = read(rel)
        assert src.count("<h1") == 1, rel
        assert re.search(r"<h1[^>]*>\s*\{t\(lang, 'site\.name'\)\}", src), rel


def test_root_home_defers_to_en_and_is_not_in_the_sitemap():
    # Kept loose on purpose: this runs in the daily job's pre-flight. The built checks pin the rendered head.
    assert 'canonicalPath="/en/"' in read("src/pages/index.astro")
    assert "canonicalPath" not in read("src/pages/[lang]/index.astro")
    assert "loc: `${SITE.url}/`," not in read("src/pages/sitemap-pages.xml.ts")


def test_favicon_ico_holds_the_existing_png_icons_unchanged():
    images = ico_images((REPO / "public" / "favicon.ico").read_bytes())
    assert images == [(REPO / "public" / f"favicon-{n}x{n}.png").read_bytes() for n in (16, 32)]


# --- built-output checks (FAQ_SITE_BUILD_TESTS=1, after `npm run build`) ---

built = pytest.mark.skipif(
    os.environ.get("FAQ_SITE_BUILD_TESTS") != "1" or not (STATIC / "sitemap-pages.xml").exists(),
    reason="manual only: run `npm run build`, then set FAQ_SITE_BUILD_TESTS=1")


def home(path: str) -> str:
    return (STATIC / path / "index.html").read_text("utf-8")


def head_links(html: str) -> list[str]:
    return re.findall(r'<link rel="(?:canonical|alternate)" (?:hreflang="[^"]+" )?href="[^"]+">', html)


@built
def test_built_home_pages_have_one_h1():
    expected = {"": "FAQ — AI News", "en": "FAQ — AI News", "zh": "FAQ — AI 新聞"}
    for path, text in expected.items():
        html = home(path)
        assert html.count("<h1") == 1, path or "/"
        assert re.findall(r'<h1 class="sr-only">([^<]*)</h1>', html) == [text], path or "/"  # hidden: layout unchanged


@built
def test_built_root_points_canonical_and_hreflang_at_en():
    root, en, zh = home(""), home("en"), home("zh")
    assert '<link rel="canonical" href="https://faq.com.tw/en/">' in root
    assert head_links(root) == head_links(en)
    assert '<link rel="alternate" hreflang="x-default" href="https://faq.com.tw/en/">' in root
    assert '<meta property="og:url" content="https://faq.com.tw/en/">' in root
    assert 'href="https://faq.com.tw/"' not in root
    assert '<link rel="canonical" href="https://faq.com.tw/zh/">' in zh
    assert '<link rel="alternate" hreflang="en" href="https://faq.com.tw/en/">' in zh


@built
def test_built_sitemap_lists_en_and_zh_homes_but_not_root():
    xml = (STATIC / "sitemap-pages.xml").read_text("utf-8")
    assert "<loc>https://faq.com.tw/</loc>" not in xml
    for lang in ("en", "zh"):
        assert f"<loc>https://faq.com.tw/{lang}/</loc>" in xml


@built
def test_built_favicon_ico_is_served_from_the_output():
    assert (STATIC / "favicon.ico").read_bytes() == (REPO / "public" / "favicon.ico").read_bytes()
