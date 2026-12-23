"""scripts/refresh_models.py and the committed src/data/models.json behind /en/models/ and /zh/models/.
Offline: the CSV is tests/fixtures/epoch-sample.csv and the articles live in tmp_path. The daily job runs
this file before it writes, so a broken models.json stops the day's article; that is why the script
validates before it writes and why the committed file is checked here."""
import copy
import csv
import json
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import refresh_models as R  # noqa: E402

FIXTURE = REPO / "tests" / "fixtures" / "epoch-sample.csv"
AUTHORS = ("Fakename Alpha", "Fakename Beta", "Fakename Gamma")


def article(folder: Path, stem: str, title: str, summary: str = "x", tags=(), lang: str = "en",
            published: str = "2026-04-01T00:00:00Z", extra: str = "") -> None:
    (folder / f"{stem}.md").write_text(
        f"---\ntitle: {json.dumps(title, ensure_ascii=False)}\nsummary: {json.dumps(summary, ensure_ascii=False)}\n"
        f"category: ai-ml\npublishedAt: '{published}'\nlang: {lang}\n{extra}"
        f"tags: {json.dumps(list(tags))}\n---\n\nBody.\n", "utf-8")


@pytest.fixture
def arts(tmp_path):
    folder = tmp_path / "articles"
    folder.mkdir()
    article(folder, "2026-03-06-zeta-2-pro-launch-en", "Zeta Labs launches Zeta-2 Pro", published="2026-03-06T01:00:00Z")
    article(folder, "2026-03-07-zeta-2-pro-launch-zh", "Zeta Labs 推出 Zeta-2 Pro", lang="zh",
            published="2026-03-06T01:00:00Z")
    for day in ("05-01", "05-02", "05-03"):  # later articles naming Zeta-2 Pro only in passing
        article(folder, f"2026-{day}-other-en", "Another model beats a rival",
                summary="It scored above Zeta-2 Pro on coding.", published=f"2026-{day}T01:00:00Z")
    article(folder, "2026-06-12-boba-no-org-en", "Boba tea chains adopt robots", tags=["Boba"])
    article(folder, "2026-06-13-boba-acme-en", "Acme Labs shows Boba", summary="Acme Labs' new model Boba.")
    article(folder, "2026-05-25-mercury-funding-zh", "Mercury 完成 2 億美元 D 輪融資", lang="zh")
    article(folder, "2026-03-08-zeta-noindex-en", "Zeta-2 Pro noindex copy", extra="noindex: true\n",
            published="2026-03-06T00:00:00Z")
    article(folder, "2026-09-01-zeta-not-public-en", "Zeta-2 Pro unreviewed draft", published="2026-09-01T00:00:00Z")
    article(folder, "2026-09-02-zeta-public-en", "Zeta-2 Pro a year on", extra="safeForPublic: true\n",
            published="2026-09-02T00:00:00Z")
    return folder


def build(arts) -> tuple[dict, int]:
    return R.build(FIXTURE.read_text("utf-8-sig"), R.load_articles(arts))


def by_model(doc: dict) -> dict[str, dict]:
    return {r["model"]: r for r in doc["rows"]}


# ---- what leaves the CSV

def test_output_keeps_only_whitelisted_fields_and_no_author_names(arts):
    doc, _ = build(arts)
    assert set(doc) == {"source", "license", "data_date", "row_count", "rows"}
    for r in doc["rows"]:
        assert tuple(r) == R.ROW_KEYS
    text = R.dump(doc)
    for name in AUTHORS:
        assert name not in text
    assert "abstract" not in text.lower()


def test_link_is_the_first_whole_url_or_null(arts):
    rows = by_model(build(arts)[0])
    assert rows["Orca 4.5"]["link"] is None  # the Link cell holds the author list
    assert rows["Kestrel 3"]["link"] == "https://kestrel.example/blog"
    assert rows["SWE-2 Flash"]["link"] == "https://cognition.com/blog/swe-2-flash"  # hand-checked fix
    assert rows["MiMo Fake Flash"]["link"] is None  # empty
    assert rows["Zeta-2 Pro"]["link"] == "https://zeta.example/zeta-2-pro"


def test_validate_rejects_a_link_that_is_not_a_single_url(arts):
    doc, _ = build(arts)
    bad = copy.deepcopy(doc)
    by_model(bad)["Orca 4.5"]["link"] = ", ".join(AUTHORS)
    with pytest.raises(R.InputError, match="not a single URL"):
        R.validate(bad)
    bad = copy.deepcopy(doc)
    by_model(bad)["Kestrel 3"]["link"] = "https://kestrel.example/blog https://kestrel.example/paper.pdf"
    with pytest.raises(R.InputError, match="not a single URL"):
        R.validate(bad)


def test_model_country_and_organization_are_cleaned(arts):
    r = by_model(build(arts)[0])["MiMo Fake Flash"]
    assert r["country"] == "United States of America"
    assert r["organization"] == "Fake Corp, Other Lab"
    assert r["accessibility"] == "Hosted access (no API)"


def test_rows_before_2026_dropped_undated_skipped_and_counted(arts):
    doc, no_date = build(arts)
    models = [r["model"] for r in doc["rows"]]
    assert "Ancient-1" not in models and "Undated" not in models
    assert no_date == 1 and doc["row_count"] == len(doc["rows"]) == 7
    assert doc["data_date"] == "2026-12-04"  # newest Last modified in the whole CSV, not today


def test_unreadable_publication_date_fails(arts, tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text(FIXTURE.read_text("utf-8").replace("2026-04-09", "April 2026", 1), "utf-8")
    out = tmp_path / "models.json"
    assert R.main(["--csv", str(bad), "--out", str(out), "--articles", str(arts)]) == 1
    assert not out.exists()


def test_rows_newest_first_and_output_stable(arts):
    a, _ = build(arts)
    b, _ = build(arts)
    assert R.dump(a) == R.dump(b)
    days = [r["publication_date"] for r in a["rows"]]
    assert days == sorted(days, reverse=True)
    assert [r["model"] for r in a["rows"] if r["publication_date"] == "2026-04-09"] == ["Orca 4.5", "Kestrel 3"]


def test_parameters_are_numbers_or_null(arts):
    rows = by_model(build(arts)[0])
    assert rows["Zeta-2 Pro"]["parameters"] == 1.1e12 and rows["Orca 4.5"]["parameters"] is None


# ---- writing

def test_write_then_unchanged_rows_exit_10_even_when_only_the_data_date_moved(arts, tmp_path):
    out = tmp_path / "models.json"
    args = ["--csv", str(FIXTURE), "--out", str(out), "--articles", str(arts)]
    assert R.main(args) == 0
    first = out.read_text("utf-8")
    later = tmp_path / "later.csv"
    later.write_text(FIXTURE.read_text("utf-8").replace("2026-12-04 13:01:37", "2026-12-09 08:00:00"), "utf-8")
    assert R.main(["--csv", str(later), "--out", str(out), "--articles", str(arts)]) == 10
    assert out.read_text("utf-8") == first


def test_halved_input_is_refused_and_the_current_file_kept(arts, tmp_path, capsys):
    out = tmp_path / "models.json"
    assert R.main(["--csv", str(FIXTURE), "--out", str(out), "--articles", str(arts)]) == 0
    before = out.read_text("utf-8")
    with FIXTURE.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    half = tmp_path / "half.csv"
    with half.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(rows[:5] + rows[-3:])  # header and 5 of the 7 rows the page keeps
    assert R.main(["--csv", str(half), "--out", str(out), "--articles", str(arts)]) == 1
    assert "fewer than 90%" in capsys.readouterr().err
    assert out.read_text("utf-8") == before


def test_missing_column_fails(arts, tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text(FIXTURE.read_text("utf-8").replace("Model accessibility", "Access", 1), "utf-8")
    assert R.main(["--csv", str(bad), "--out", str(tmp_path / "m.json"), "--articles", str(arts)]) == 1


# ---- related articles

def test_one_word_model_needs_its_organization_in_the_same_article(arts):
    assert by_model(build(arts)[0])["Boba"]["related"]["en"] == ["2026-06-13-boba-acme-en"]


def test_launch_story_comes_before_later_passing_mentions(arts):
    rel = by_model(build(arts)[0])["Zeta-2 Pro"]["related"]
    assert rel["en"][0] == "2026-03-06-zeta-2-pro-launch-en"
    assert len(rel["en"]) == R.RELATED_MAX
    assert rel["zh"] == ["2026-03-07-zeta-2-pro-launch-zh"]


def test_noindex_and_unreviewed_articles_are_never_related(arts):
    rel = by_model(build(arts)[0])["Zeta-2 Pro"]["related"]["en"]
    assert "2026-03-08-zeta-noindex-en" not in rel and "2026-09-01-zeta-not-public-en" not in rel
    ids = {a["id"] for a in R.load_articles(arts)}
    assert "2026-09-02-zeta-public-en" in ids and "2026-09-01-zeta-not-public-en" not in ids


def test_a_name_split_by_chinese_words_is_not_a_match(arts):
    # "Mercury 完成 2 億美元" is a fintech funding story, not the model Mercury 2
    assert by_model(build(arts)[0])["Mercury 2"]["related"] == {"en": [], "zh": []}


def test_a_name_glued_to_its_number_matches_the_spaced_csv_name(tmp_path):
    # Epoch lists "Qwen 3.8 Max"; the articles wrote "Qwen3.8 Max", and /zh/models/ linked neither
    folder = tmp_path / "glued"
    folder.mkdir()
    article(folder, "2026-04-10-kestrel3-en", "Kestrel ships Kestrel3", published="2026-04-10T00:00:00Z")
    article(folder, "2026-04-10-kestrel3-zh", "Kestrel發布Kestrel3開放權重模型", lang="zh",
            published="2026-04-10T00:00:00Z")
    rel = by_model(R.build(FIXTURE.read_text("utf-8-sig"), R.load_articles(folder))[0])["Kestrel 3"]["related"]
    assert rel == {"en": ["2026-04-10-kestrel3-en"], "zh": ["2026-04-10-kestrel3-zh"]}
    assert R.norm("Qwen3.8 Max") == R.norm("Qwen 3.8 Max") == " qwen 3.8 max "
    assert R.norm("Kimi K3") == " kimi k3 " and R.norm("o3.1") == " o3.1 "


# ---- the committed file (what the pages build from)

COMMITTED = REPO / "src" / "data" / "models.json"


def test_committed_models_json_is_valid():
    doc = json.loads(COMMITTED.read_text("utf-8"))
    R.validate(doc)
    assert doc["row_count"] == len(doc["rows"]) > 0


def test_committed_models_json_names_articles_by_id_in_the_right_language():
    # Existence is not required here: the page drops ids that are gone or noindex at build time, and a
    # takedown must not turn the daily job's pytest red.
    doc = json.loads(COMMITTED.read_text("utf-8"))
    for r in doc["rows"]:
        for lang, ids in r["related"].items():
            for i in ids:
                assert re.fullmatch(rf"\d{{4}}-\d{{2}}-\d{{2}}-[a-z0-9-]+-{lang}", i), (r["model"], i)


def test_committed_models_json_has_no_email_or_people_columns():
    text = COMMITTED.read_text("utf-8")
    assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)
    assert '"authors"' not in text.lower() and '"abstract"' not in text.lower()
