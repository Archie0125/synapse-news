"""run_daily: one more research call when every candidate dies before writing (12/04 and 11/30 published
nothing because all three candidates had unreadable or stale sources), held stories kept out, and the
second prompt told which outlets the fetcher can read. Everything lives in tmp_path; no model, no network."""

from datetime import date
import json

import pytest

from pipeline import api_daily as D
from pipeline.ingest.dedup import _normalize_url

RUN_DATE = date(2026, 12, 4)
HELD_TITLE = "Amazon Gives Away a 1.1-Trillion-Parameter Coding Model and Picks Its Rivals Carefully"


def md(title: str, published: str, sources: list[str], tags: list[str], lang: str = "en") -> str:
    src = "".join(f"- name: S\n  url: {u}\n" for u in sources)
    tg = "".join(f"- {t}\n" for t in tags)
    return (f"---\ntitle: {title}\nsummary: x\ncategory: ai-ml\npublishedAt: '{published}'\nlang: {lang}\n"
            f"type: news\nsources:\n{src}tags:\n{tg}---\n\nBody.\n")


def page(url: str, ok: bool, reason: str = "", words: int = 0, day: date | None = None) -> dict:
    return {"url": url, "final_url": url, "ok": ok, "reason": reason, "text": "t" * 400 if ok else "",
            "words": words, "date": day, "title": "", "site": ""}


class FakeFetcher:
    def __init__(self, pages: dict):
        self.pages, self.calls = pages, []

    def fetch(self, url):
        self.calls.append(url)
        return self.pages.get(url) or page(url, False, "HTTP 404")


class FakeResearch:
    def __init__(self, answers: list[list[dict]]):
        self.answers, self.calls = list(answers), []

    def __call__(self, client, ledger, log, user, schema, max_uses, complaint=None, step="research",
                 log_key="research", **kw):
        self.calls.append({"user": user, "step": step, "log_key": log_key})
        cands = self.answers.pop(0)
        log[log_key] = {"queries": []}
        allow = {_normalize_url(u): {"url": u} for c in cands for u in c["source_urls"]}
        return {"candidates": cands}, allow


def cand(headline: str, *urls: str, entities=()) -> dict:
    return {"headline": headline, "why": "w", "source_urls": list(urls), "entities": list(entities)}


@pytest.fixture
def site(tmp_path, monkeypatch):
    arts = tmp_path / "repo" / "src" / "content" / "articles"
    arts.mkdir(parents=True)
    (arts / "2026-11-20-old-story-en.md").write_text(
        md("Some older story about chips", "2026-11-20T01:00:00Z", ["https://old.example/a"], ["Chips"]), "utf-8")
    held = tmp_path / "held"
    (held / "2026-12-03").mkdir(parents=True)
    (held / "2026-12-03" / "2026-12-03-amazon-ergo-en.md").write_text(
        md(HELD_TITLE, "2026-12-02T23:06:21Z", ["https://ppc.land/ergo"], ["Amazon", "Ergo", "AWS", "Bedrock"]),
        "utf-8")
    (held / "2026-11-20").mkdir()
    (held / "2026-11-20" / "2026-11-20-too-old-en.md").write_text(
        md("A held story from two weeks ago", "2026-11-20T01:00:00Z", ["https://x.example/a"], ["X"]), "utf-8")
    runs = tmp_path / "repo" / "data" / "api-runs"
    runs.mkdir(parents=True)
    (runs / "2026-11-30-daily-a9668c.json").write_text(json.dumps({"candidate_checks": [{"fetch": [
        {"url": "https://www.cnn.com/2026/11/27/tech/x", "ok": False, "reason": "page larger than 2000000 bytes"},
        {"url": "https://www.theverge.com/a", "ok": True, "reason": ""},
        {"url": "https://www.geekwire.com/a", "ok": False, "reason": "HTTP 403"},
    ]}]}), "utf-8")
    (runs / "2026-10-01-daily-000000.json").write_text(json.dumps({"candidate_checks": [{"fetch": [
        {"url": "https://ancient.example/a", "ok": False, "reason": "HTTP 403"}]}]}), "utf-8")
    (runs / "ledger.json").write_text("[]", "utf-8")
    monkeypatch.setattr(D, "ROOT", tmp_path / "repo")
    monkeypatch.setattr(D, "ARTICLES", arts)
    monkeypatch.setattr(D, "HELD_DIR", held)
    monkeypatch.setattr(D, "RUNS", runs)
    return tmp_path


# The three candidates of 2026-12-04 (data/api-runs/2026-12-04-daily-9691ad.json), reduced.
DEC4 = [
    cand("Nvidia RTX Spark mini PCs from Asus, Dell and MSI go on sale from $4,399",
         "https://thenextweb.com/news/rtx-spark", "https://www.pcworld.com/article/rtx-spark"),
    cand("AWS Trainium3SR pairs Trainium3 with an SRAM chip",
         "https://www.aboutamazon.com/news/trainium3sr", "https://datacenterdynamics.com/en/news/trainium3sr"),
    cand("Amazon releases Ergo, its first open-weight model",
         "https://techcrunch.com/2026/12/01/ergo", "https://www.constellationr.com/ergo",
         entities=["Amazon", "Ergo", "AWS", "Bedrock"]),
]
DEC4_PAGES = {
    "https://thenextweb.com/news/rtx-spark": page("https://thenextweb.com/news/rtx-spark", True, words=292,
                                                  day=date(2026, 11, 18)),
    "https://www.pcworld.com/article/rtx-spark": page("https://www.pcworld.com/article/rtx-spark", False,
                                                      "robots.txt disallows https://www.pcworld.com/article/rtx-spark"),
    "https://www.aboutamazon.com/news/trainium3sr": page("https://www.aboutamazon.com/news/trainium3sr", False,
                                                         "too little readable text"),
    "https://datacenterdynamics.com/en/news/trainium3sr": page("https://datacenterdynamics.com/en/news/trainium3sr",
                                                               False, "HTTP 403"),
    "https://techcrunch.com/2026/12/01/ergo": page("https://techcrunch.com/2026/12/01/ergo", True, words=655,
                                                   day=date(2026, 12, 1)),
    "https://www.constellationr.com/ergo": page("https://www.constellationr.com/ergo", False,
                                                "robots.txt disallows https://www.constellationr.com/ergo"),
}
GOOD = [
    cand("Ai2 releases Molmo 3 open vision model", "https://www.theverge.com/molmo3", "https://venturebeat.com/molmo3"),
]
GOOD_PAGES = {
    "https://www.theverge.com/molmo3": page("https://www.theverge.com/molmo3", True, words=600, day=date(2026, 12, 3)),
    "https://venturebeat.com/molmo3": page("https://venturebeat.com/molmo3", True, words=700, day=date(2026, 12, 3)),
}


def run(monkeypatch, research, fetcher, draft):
    monkeypatch.setattr(D, "research", research)
    monkeypatch.setattr(D, "draft_until_clean", draft)
    monkeypatch.setattr(D, "run_self_check", lambda client, ledger, log, d, *a: d)
    monkeypatch.setattr(D, "publish_spec", lambda spec, good, articles: [D.ARTICLES / f"{spec['slug_base']}-en.md"])
    log = {"_cache": {"drafts": []}}
    try:
        out = D.run_daily(None, fetcher, None, log, RUN_DATE)
    except RuntimeError as e:
        out = e
    return out, log


def test_all_candidates_dropped_before_writing_asks_research_once_more(site, monkeypatch):
    research = FakeResearch([DEC4, GOOD])
    fetcher = FakeFetcher({**DEC4_PAGES, **GOOD_PAGES})
    drafted = []

    def draft(client, ledger, log, brief, good, *a):
        drafted.append(brief)
        return {"slug": "molmo-3"}

    out, log = run(monkeypatch, research, fetcher, draft)
    assert [c["step"] for c in research.calls] == ["research", "research-retry"]
    assert out == [D.ARTICLES / "2026-12-04-molmo-3-en.md"]
    assert len(drafted) == 1 and "Molmo 3" in drafted[0]
    assert [c["candidate"] for c in log["candidate_checks"]] == ["c1", "c2", "c3", "c4"]
    assert "research_retry" in log and log["retry_candidates"] == GOOD

    second = research.calls[1]["user"]
    # what failed, so it is not proposed again
    assert "Nvidia RTX Spark mini PCs" in second and "freshness" in second
    assert "AWS Trainium3SR" in second and "Amazon releases Ergo" in second
    # held back yesterday, not in the repo
    assert HELD_TITLE in second and "A held story from two weeks ago" not in second
    # outlets the fetcher read / could not read, from history and from this run
    readable = second.split("read successfully lately")[1].split("\n")[1]
    assert readable == "thenextweb.com, theverge.com"  # techcrunch was never fetched: Ergo was held
    assert "- pcworld.com: robots.txt disallows" in second
    assert "- geekwire.com: HTTP 403" in second and "- datacenterdynamics.com: HTTP 403" in second
    assert "cnn.com" not in second  # only ever refused by the old 2 MB cap
    assert "ancient.example" not in second  # older than FETCH_HISTORY_DAYS
    assert "between 2026-12-02 and 2026-12-04" in second
    assert log["unreadable_outlets"]["pcworld.com"] == "robots.txt disallows"


def test_held_story_is_named_in_the_first_prompt_and_skipped_before_fetching(site, monkeypatch):
    research = FakeResearch([DEC4, []])
    fetcher = FakeFetcher(DEC4_PAGES)
    out, log = run(monkeypatch, research, fetcher, lambda *a: pytest.fail("nothing should be drafted"))
    assert HELD_TITLE in research.calls[0]["user"]
    assert "A held story from two weeks ago" not in research.calls[0]["user"]
    assert log["held_titles"] == [HELD_TITLE]
    c3 = log["candidate_checks"][2]
    assert any("duplicate" in s and HELD_TITLE in s for s in c3["skipped"])
    assert "https://techcrunch.com/2026/12/01/ergo" not in fetcher.calls
    assert isinstance(out, RuntimeError) and "no candidate passed" in str(out)


def test_retry_happens_only_once_and_drops_repeats_of_the_failed_stories(site, monkeypatch):
    research = FakeResearch([DEC4, [DEC4[0], DEC4[1]]])
    fetcher = FakeFetcher(DEC4_PAGES)
    out, log = run(monkeypatch, research, fetcher, lambda *a: pytest.fail("nothing should be drafted"))
    assert len(research.calls) == 2
    assert isinstance(out, RuntimeError) and "no candidate passed" in str(out)
    c4, c5 = log["candidate_checks"][3:]
    assert any("duplicate" in s for s in c4["skipped"]) and any("duplicate" in s for s in c5["skipped"])
    assert fetcher.calls.count("https://thenextweb.com/news/rtx-spark") == 1


def test_no_retry_once_a_candidate_reached_writing(site, monkeypatch):
    research = FakeResearch([GOOD + DEC4[:2], GOOD])
    fetcher = FakeFetcher({**DEC4_PAGES, **GOOD_PAGES})
    out, log = run(monkeypatch, research, fetcher, lambda *a: None)  # draft failed the gates
    assert len(research.calls) == 1
    assert isinstance(out, RuntimeError)
    assert log["candidate_checks"][0]["skipped"] == ["failed gates after one rewrite"]
    assert "research_retry" not in log


def test_a_broken_held_file_does_not_stop_the_run(site, monkeypatch):
    (site / "held" / "2026-12-03" / "broken-en.md").write_text("---\ntitle: [unclosed\n---\n", "utf-8")
    assert [a["title"] for a in D.load_held(RUN_DATE)] == [HELD_TITLE]


def test_no_held_folder_is_fine(site, monkeypatch):
    monkeypatch.setattr(D, "HELD_DIR", site / "nowhere")
    assert D.load_held(RUN_DATE) == []


def test_no_candidate_exits_4_so_the_runner_records_no_article(site, monkeypatch, capsys):
    monkeypatch.setenv("FAQ_BACKEND", "cli")
    monkeypatch.setattr(D, "LEDGER", D.RUNS / "ledger.json")
    monkeypatch.setattr(D, "CACHE_DIR", site / "cache")
    monkeypatch.setattr(D.anthropic, "Anthropic", lambda **kw: None)
    monkeypatch.setattr(D, "Fetcher", lambda: FakeFetcher(DEC4_PAGES))
    monkeypatch.setattr(D, "research", FakeResearch([DEC4, []]))
    assert D.main(["--mode", "daily", "--trial", "--date", "2026-12-04"]) == 4
    summary = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert summary["error"].startswith("NoCandidate: no candidate passed the checks today")


def test_other_failures_still_exit_1(site, monkeypatch):
    monkeypatch.setenv("FAQ_BACKEND", "cli")
    monkeypatch.setattr(D, "LEDGER", D.RUNS / "ledger.json")
    monkeypatch.setattr(D, "CACHE_DIR", site / "cache")
    monkeypatch.setattr(D.anthropic, "Anthropic", lambda **kw: None)
    monkeypatch.setattr(D, "Fetcher", lambda: FakeFetcher({}))

    def broken(*a, **k):
        raise RuntimeError("research did not finish (stop_reason=max_tokens)")
    monkeypatch.setattr(D, "research", broken)
    assert D.main(["--mode", "daily", "--trial", "--date", "2026-12-04"]) == 1


# ---- stories dropped for stale sources are named in the first prompt (RTX Spark came back on 11/30, 12/04, 12/06)

def checks(*cands: tuple[str, list[str]]) -> str:
    return json.dumps({"candidate_checks": [{"candidate": f"c{i}", "headline": h, "skipped": sk}
                                            for i, (h, sk) in enumerate(cands, start=1)]})


STALE_RTX = "Nvidia RTX Spark mini PCs from Asus, Dell and MSI go on sale for local AI"
FRESH = "freshness: no source published between 2026-11-28 and 2026-11-30"


@pytest.fixture
def stale_runs(site):
    (D.RUNS / "2026-11-30-daily-a9668c.json").write_text(checks(
        (STALE_RTX, [f"{FRESH} (dates found: 2026-11-18, 2026-11-18)"]),
        ("Unreadable story with no dates", ["sources: 0 readable source(s), need 2", f"{FRESH} (dates found: none)"]),
        ("Story with too few words", ["sources: only 654 words of source text, need 900"]),
    ), "utf-8")
    (D.RUNS / "2026-11-26-daily-111111.json").write_text(checks(
        ("Eight days old stale story", [f"{FRESH} (dates found: 2026-11-20)"])), "utf-8")
    return site


def test_story_dropped_for_stale_sources_is_named_in_the_first_prompt(stale_runs, monkeypatch):
    research = FakeResearch([DEC4, []])
    run(monkeypatch, research, FakeFetcher(DEC4_PAGES), lambda *a: pytest.fail("nothing should be drafted"))
    first = research.calls[0]["user"]
    assert "published before the date range" in first and f"- {STALE_RTX}\n" in first


def test_stale_titles_are_logged(stale_runs, monkeypatch):
    research = FakeResearch([DEC4, []])
    _, log = run(monkeypatch, research, FakeFetcher(DEC4_PAGES), lambda *a: pytest.fail("nothing drafted"))
    assert log["stale_titles"] == [STALE_RTX]


def test_story_dropped_only_for_unreadable_or_thin_sources_is_not_named(stale_runs):
    titles = D.stale_titles(RUN_DATE)
    assert "Story with too few words" not in titles


def test_stale_story_older_than_seven_days_is_not_named(stale_runs):
    assert "Eight days old stale story" not in D.stale_titles(RUN_DATE)
    assert "Eight days old stale story" in D.stale_titles(date(2026, 12, 3))


def test_freshness_with_no_dates_found_means_unreadable_not_stale(stale_runs):
    # 12/04 AWS Trainium3SR: 0 readable sources, so the freshness check saw no dates at all
    assert "Unreadable story with no dates" not in D.stale_titles(RUN_DATE)


def test_stale_titles_are_newest_first_deduplicated_and_capped(stale_runs):
    for day in range(1, 5):
        (D.RUNS / f"2026-12-0{day}-daily-00000{day}.json").write_text(checks(
            *[(f"Stale {day}-{i}", [f"{FRESH} (dates found: 2026-11-20)"]) for i in range(3)],
            (STALE_RTX, [f"{FRESH} (dates found: 2026-11-18)"])), "utf-8")
    titles = D.stale_titles(RUN_DATE)
    assert len(titles) == D.STALE_MAX and titles[:4] == ["Stale 4-0", "Stale 4-1", "Stale 4-2", STALE_RTX]
    assert titles.count(STALE_RTX) == 1


def test_no_stale_section_when_nothing_was_stale(site, monkeypatch):
    research = FakeResearch([DEC4, []])
    _, log = run(monkeypatch, research, FakeFetcher(DEC4_PAGES), lambda *a: pytest.fail("nothing drafted"))
    assert "published before the date range" not in research.calls[0]["user"]
    assert "stale_titles" not in log
