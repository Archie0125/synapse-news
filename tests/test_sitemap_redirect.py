"""/sitemap.xml must permanently redirect to the sitemap index that robots.txt declares.

The site has no /sitemap.xml of its own (the index is /sitemap-index.xml), and the a7 weekly health
check requests /sitemap.xml, so without the redirect it reports a 404 red for a sitemap that exists.

The source checks always run (no node needed). The built-output check reads `npm run build` output
and only runs with FAQ_SITE_BUILD_TESTS=1."""
import json
import os
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
STATIC = REPO / ".vercel" / "output" / "static"
INDEX = "/sitemap-index.xml"


def sitemap_redirects() -> list[dict]:
    config = json.loads((REPO / "vercel.json").read_text("utf-8"))
    return [r for r in config.get("redirects", []) if r.get("source") == "/sitemap.xml"]


def test_sitemap_xml_permanently_redirects_to_the_index():
    redirects = sitemap_redirects()
    assert len(redirects) == 1, redirects
    rule = redirects[0]
    assert rule["destination"] == INDEX
    assert rule.get("permanent") is True or rule.get("statusCode") in (301, 308), rule


def test_redirect_target_is_the_sitemap_robots_declares_and_the_build_makes():
    robots = (REPO / "public" / "robots.txt").read_text("utf-8")
    assert f"Sitemap: https://faq.com.tw{INDEX}" in robots.splitlines()
    assert (REPO / "src" / "pages" / "sitemap-index.xml.ts").exists()
    # A real /sitemap.xml next to the redirect would make it unclear which one Vercel serves.
    assert not (REPO / "public" / "sitemap.xml").exists()
    assert not list((REPO / "src" / "pages").glob("sitemap.xml*"))


@pytest.mark.skipif(os.environ.get("FAQ_SITE_BUILD_TESTS") != "1" or not (STATIC / "index.html").exists(),
                    reason="needs `npm run build` output and FAQ_SITE_BUILD_TESTS=1")
def test_built_index_exists_and_lists_child_sitemaps():
    index = (STATIC / INDEX.lstrip("/")).read_text("utf-8")
    locs = re.findall(r"<loc>https://faq\.com\.tw/([^<]+)</loc>", index)
    assert "sitemap-pages.xml" in locs
    for name in locs:
        assert (STATIC / name).exists(), name
    assert not (STATIC / "sitemap.xml").exists()
