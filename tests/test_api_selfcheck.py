"""Self-check of a clean draft before the outside checker (Codex) sees it.

Model calls are simulated; no test here calls the API or the CLI. faq-daily.ps1 runs `pytest tests` before every
daily run, so every test here depends only on the code and on data written in this file: no existing articles,
no data/api-cache, no run logs, no network, no today's date (main() is run with --date and writes to tmp_path).

The two replay tests at the end are the exception: they read the gitignored source cache of the held 2026-11-26 and
2026-11-27 runs (data/api-cache) and so run only when asked for, never in the scheduled run:
    FAQ_REPLAY_TESTS=1 python -m pytest -q tests/test_api_selfcheck.py -k replay
Run them by hand after changing self_check / tag_drift / the gates, on a machine that has that cache."""
import os
from datetime import date
import json
from pathlib import Path

import anthropic
import httpx
import httpx2  # what the installed Anthropic SDK raises from (Codex round 3)
import pytest

from pipeline import api_daily as D
from pipeline import api_gates as G

BODY_EN = ("Moody's moved its outlook to stable [S1]. S&P may cut the rating [S2].\n\n"
           "## What to Watch\n\n"
           "- Whether the board acts [S1].\n- Whether S&P cuts [S2].")
BODY_ZH = "穆迪把展望調為穩定 [S1]。S&P 可能調降評等 [S2]。\n\n## 值得關注\n\n- 董事會是否行動 [S1]。"
GOOD_EDIT = {"field": "body_en", "old": "S&P may cut the rating [S2].", "new": "S&P said it may cut the rating [S2]."}
CHECKS = [{"id": 4, "source": "S&P may cut", "qualifiers": ["may"], "problem": "dropped the source's may"}]


def draft(**kw):
    d = {"title_en": "T", "summary_en": "S.", "body_en": BODY_EN, "title_zh": "標", "summary_zh": "摘。",
         "body_zh": BODY_ZH, "zh_quotes": [], "slug": "sp-nvidia-watch", "category": "industry", "tags": ["a", "b", "c"],
         "related_slugs": []}
    d.update(kw)
    return d


def answer(obj) -> D._CliResponse:
    return D._CliResponse(obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False), "m")


def scripted(monkeypatch, script: dict):
    """call_model stand-in: the first key that the step starts with decides; an exception is raised,
    anything else is the model's text answer. Records the steps called."""
    steps = []

    def fake(client, ledger, step, model, *, system, messages, **kw):
        steps.append(step)
        for prefix, out in script.items():
            if step.startswith(prefix):
                if isinstance(out, BaseException):
                    raise out
                return answer(out(messages) if callable(out) else out)
        raise AssertionError(f"unexpected model call {step}")
    monkeypatch.setattr(D, "call_model", fake)
    return steps


def all_supported(messages):
    """A verifier answer marking every unit it was sent as supported."""
    text = messages[0]["content"][1]["text"]
    ids = [int(line.split(".", 1)[0]) for line in text.splitlines() if line[:1].isdigit()]
    return {"verdicts": [{"id": i, "verdict": "supported", "problem": ""} for i in ids]}


def run_sc(d, log):
    return D.self_checked(None, None, log, d, [], [], [], None, "daily", (1, 9), (1, 9), "c1")


@pytest.fixture
def gates_pass(monkeypatch):
    monkeypatch.setattr(D, "gates", lambda *a, **k: [])


# ------------------------------------------------------------ self_checked on its own

def test_self_check_edits_that_pass_our_checks_are_kept(monkeypatch, gates_pass):
    steps = scripted(monkeypatch, {"selfcheck:": {"checks": [{"id": 4, "source": "s", "qualifiers": ["may"],
                                                             "problem": "dropped may"}], "edits": [GOOD_EDIT]},
                                   "selfcheck-verify": all_supported})
    out = run_sc(draft(), log := {})
    assert "S&P said it may cut" in out["body_en"] and log["self_check"][0]["result"] == "edited"
    assert steps == ["selfcheck:c1", "selfcheck-verify:c1#1.1"]


def test_no_edits_costs_no_further_calls(monkeypatch, gates_pass):
    steps = scripted(monkeypatch, {"selfcheck:": {"checks": [], "edits": []}})
    assert run_sc(draft(), log := {}) == draft() and steps == ["selfcheck:c1"]
    assert log["self_check"][0]["result"] == "no edits applied"


def test_edits_that_keep_failing_our_checks_fall_back_to_the_draft_that_passed(monkeypatch):
    monkeypatch.setattr(D, "gates", lambda *a, **k: ["format: English body is 3 words"])  # real failure kind
    steps = scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]},
                                   "selfcheck-fix": {"edits": []}})
    out = run_sc(draft(), log := {})
    assert out == draft() and log["self_check"][0]["result"].startswith("edits failed")
    assert steps == ["selfcheck:c1", "selfcheck-fix:c1#1", "selfcheck-fix:c1#2"]


def test_a_second_fix_round_keeps_good_edits_when_our_check_flags_an_untouched_sentence(monkeypatch, gates_pass):
    """2026-11-26 replay: after the first fix, our fact check flagged a sentence the self-check never touched."""
    flags = iter([True, True])  # verify flags a sentence the self-check never touched, twice, then passes

    def verify_answer(messages):
        v = all_supported(messages)
        if next(flags, False):
            v["verdicts"][0].update(verdict="unsupported", problem="cites no source")
        return v
    steps = scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]},
                                   "selfcheck-verify": verify_answer,
                                   "selfcheck-fix": {"edits": []}})
    out = run_sc(draft(), log := {})
    assert "S&P said it may cut" in out["body_en"] and log["self_check"][0]["result"] == "edited"
    assert [s.rsplit(".", 1)[0] for s in steps if "verify" in s] == [
        "selfcheck-verify:c1#1", "selfcheck-verify:c1#2", "selfcheck-verify:c1#3"]


def test_self_check_prompt_carries_the_exact_fields_and_every_unit(monkeypatch):
    seen = {}

    def fake(client, ledger, step, model, *, system, messages, **kw):
        seen["system"], seen["user"] = system, messages[0]["content"][1]["text"]
        return answer({"checks": [], "edits": []})
    monkeypatch.setattr(D, "call_model", fake)
    d = draft(body_en=BODY_EN.replace("rating [S2].", "rating. [S2]"))
    D.self_check(None, None, "selfcheck:c1", d, [{"site": "s", "title": "t", "date": None, "url": "u", "text": "x"}])
    article = json.loads(seen["user"].split("ARTICLE (JSON):\n", 1)[1].split("\n\nUNITS", 1)[0])
    assert article == {k: d[k] for k in D.TEXT_FIELDS}  # `old` can be copied from the real field text
    units = seen["user"].split("UNITS (id, language, section heading, sources it cites, text):\n", 1)[1].split("\n")
    assert len(units) == len(G.sentences_for_review(d))
    assert "e.g. LSEG" not in seen["system"] and "only if the source says so" in seen["system"]
    assert "never add a qualifier" in seen["system"]


# ------------------------------------------------------------ which edits are applied

def test_an_edit_that_moves_a_sentence_to_another_source_is_rejected_by_code(monkeypatch, gates_pass):
    """Codex 2026-11-28: English rewritten from S1's "may recall" to S2's "plans to recall", Chinese left on S1."""
    d = draft(body_en="Acme may recall its device [S1].\n\n## What to Watch\n\n- More [S2].",
              body_zh="Acme 可能召回裝置 [S1]。\n\n## 值得關注\n\n- 更多 [S2]。")
    bad = {"field": "body_en", "old": "Acme may recall its device [S1].", "new": "Acme plans to recall its device [S2]."}
    steps = scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [bad]}})
    out = run_sc(d, log := {})
    assert out == d and steps == ["selfcheck:c1"]
    (rej,) = log["self_check"][0]["rejected_edits"]
    assert rej["edit"] == bad and "lost or swapped a source marker (was [1], now [2])" in rej["why"]


def test_only_the_bad_edit_is_rejected_not_the_whole_set():
    dropped = {"field": "body_zh", "old": "穆迪把展望調為穩定 [S1]。", "new": "穆迪把展望調為穩定。"}
    deleted = {"field": "body_en", "old": "Moody's moved its outlook to stable [S1]. ", "new": ""}
    fragment = {"field": "summary_zh", "old": "摘", "new": "摘要"}
    out, rejected = D.screen_self_check_edits(draft(), [dropped, deleted, fragment, GOOD_EDIT])
    assert [r["edit"] for r in rejected] == [dropped, deleted]  # deleting a sentence is not a rewrite
    assert "S&P said it may cut the rating [S2]." in out["body_en"] and out["summary_zh"] == "摘要。"
    assert out["body_en"].startswith("Moody's moved its outlook to stable [S1].")


def test_adding_a_source_marker_is_allowed():
    """2026-11-26 replay: the model put [S1] next to [S2] on a sentence both sources support."""
    added = {"field": "body_en", "old": "S&P may cut the rating [S2].", "new": "S&P may cut the rating [S2][S1]."}
    out, rejected = D.screen_self_check_edits(draft(), [added])
    assert rejected == [] and "S&P may cut the rating [S2][S1]." in out["body_en"]


def test_an_edit_that_cannot_be_placed_is_logged_not_dropped_silently(monkeypatch, gates_pass):
    d = draft(body_en=BODY_EN.replace("rating [S2].", "rating. [S2]"))  # marker after the full stop
    from_unit = {"field": "body_en", "old": "S&P may cut the rating [S2].", "new": "S&P said it may cut the rating [S2]."}
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [from_unit]}})
    out = run_sc(d, log := {})
    assert out == d
    assert "occurs 0 times" in log["self_check"][0]["rejected_edits"][0]["why"]
    from_field = {"field": "body_en", "old": "S&P may cut the rating. [S2]", "new": "S&P said it may cut the rating. [S2]"}
    out, rejected = D.screen_self_check_edits(d, [from_field])
    assert rejected == [] and "S&P said it may cut the rating. [S2]" in out["body_en"]


# ------------------------------------------------------------ run_daily keeps the day's article whatever happens

URLS = ["https://a.example/story", "https://b.example/story"]


class FakeFetcher:
    def fetch(self, url):
        return {"url": url, "final_url": url, "ok": True, "reason": "", "text": "source text " * 500, "words": 1000,
                "date": date(2026, 11, 27), "title": "t", "site": url.split("/")[2]}


@pytest.fixture
def daily(monkeypatch, tmp_path):
    """run_daily with research, fetching, the writing loop and the file write simulated; self_checked() and
    everything below it (self_check, screening, gates, verify, fix, parsing) is the real code."""
    cand = {"headline": "S&P puts Nvidia on watch", "category": "industry", "why": "w", "entities": ["Nvidia"],
            "source_urls": URLS}
    monkeypatch.setattr(D, "research", lambda *a, **k: ({"candidates": [cand]},
                                                         {D._normalize_url(u): {"url": u} for u in URLS}))
    monkeypatch.setattr(D, "load_articles", lambda: [])
    monkeypatch.setattr(D, "ROOT", tmp_path)  # run_daily reads ROOT/data/analytics/hints.json if present
    monkeypatch.setattr(G, "check_sources", lambda *a, **k: [])
    monkeypatch.setattr(G, "fresh_daily", lambda *a, **k: [])

    def clean_draft(client, ledger, log, *a, **k):
        log.setdefault("_cache", {"sources": {}, "drafts": []})
        return draft()
    monkeypatch.setattr(D, "draft_until_clean", clean_draft)
    published = []
    monkeypatch.setattr(D, "publish_spec", lambda spec, *a, **k: published.append(spec["draft"]) or [Path("x-en.md")])

    def run():
        log = {}
        paths = D.run_daily(None, FakeFetcher(), None, log, date(2026, 11, 27))
        return paths, published, log
    return run


def test_run_daily_publishes_the_self_checked_draft(monkeypatch, daily, gates_pass):
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]}, "selfcheck-verify": all_supported})
    paths, published, log = daily()
    assert paths and "S&P said it may cut" in published[0]["body_en"]
    assert log["self_check"][0]["result"] == "edited" and log["_cache"]["publish"]["draft"] == published[0]


def api_error():
    return anthropic.APIConnectionError(request=httpx.Request("POST", "https://api.anthropic.com/v1/messages"))


@pytest.mark.parametrize("script,stage,kind", [
    # the self-check call itself
    ({"selfcheck:": RuntimeError("selfcheck:c1: claude -p (claude2) failed: TimeoutExpired")}, "self-check", "RuntimeError"),
    ({"selfcheck:": RuntimeError("no subscription account is available (claude2: usage limit)")}, "self-check", "RuntimeError"),
    ({"selfcheck:": D.BudgetExceeded("selfcheck:c1: run would exceed US$2.0")}, "self-check", "BudgetExceeded"),
    ({"selfcheck:": api_error()}, "self-check", "APIConnectionError"),
    ({"selfcheck:": OSError("prompts/api_selfcheck.md missing")}, "self-check", "OSError"),
    ({"selfcheck:": ""}, "self-check", "JSONDecodeError"),
    ({"selfcheck:": "{"}, "self-check", "JSONDecodeError"),
    ({"selfcheck:": httpx.RemoteProtocolError("peer closed connection")}, "self-check", "RemoteProtocolError"),
    # the fact check of the edited draft
    ({"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]}, "selfcheck-verify": {"no": "verdicts"}}, "gates/verify#1", "KeyError"),
    ({"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]},
      "selfcheck-verify": RuntimeError("selfcheck-verify:c1#1.1: claude -p (claude2) failed: empty result")}, "gates/verify#1", "RuntimeError"),
    ({"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]}, "selfcheck-verify": api_error()}, "gates/verify#1", "APIConnectionError"),
])
def test_a_failing_self_check_or_verify_keeps_the_clean_draft(monkeypatch, daily, gates_pass, script, stage, kind):
    scripted(monkeypatch, script)
    paths, published, log = daily()
    assert paths and published == [draft()]  # the day's article still goes out, as it was before the self-check
    err = log["self_check"][-1]["error"]
    assert (err["stage"], err["type"]) == (stage, kind)
    assert log["self_check"][-1]["result"] == "self-check failed; kept the draft that passed our checks"


@pytest.mark.parametrize("fix_out,kind", [
    (RuntimeError("selfcheck-fix:c1#1: claude -p (claude2) failed: TimeoutExpired"), "RuntimeError"),
    ("not json", "JSONDecodeError"),
    ({"no": "edits"}, "KeyError"),
])
def test_a_failing_fix_round_keeps_the_clean_draft(monkeypatch, daily, fix_out, kind):
    monkeypatch.setattr(D, "gates", lambda *a, **k: ["format: English body is 3 words"])
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]}, "selfcheck-fix": fix_out})
    paths, published, log = daily()
    assert paths and published == [draft()]
    assert (log["self_check"][-1]["error"]["stage"], log["self_check"][-1]["error"]["type"]) == ("fix#1", kind)


def test_an_error_message_with_a_key_is_masked(monkeypatch, daily):
    scripted(monkeypatch, {"selfcheck:": RuntimeError("bad key sk-ant-api03-abcdefghijklmnop")})
    _, _, log = daily()
    assert "abcdefghijklmnop" not in json.dumps(log, default=str)


@pytest.mark.parametrize("exc", [
    NameError("bug in our own code"),                    # a bug inside the self-check is absorbed on purpose
    AssertionError("empty SSE stream"),                  # Codex round 3: the SDK on an HTTP 200 with no events
    httpx2.RemoteProtocolError("peer closed connection without sending complete message body"),  # SDK's httpx2
    IndexError("x"), ZeroDivisionError("x"),
])
def test_any_exception_in_the_self_check_keeps_the_clean_draft_and_shows_on_the_summary_line(monkeypatch, daily, exc):
    """Owner 2026-11-26: a new step must never block what already works; the summary line makes it visible."""
    scripted(monkeypatch, {"selfcheck:": exc})
    paths, published, log = daily()
    assert paths and published == [draft()]
    assert D.self_check_summary(log) == f"kept original: self-check {type(exc).__name__}"


def test_a_bug_in_the_gates_during_the_self_check_keeps_the_clean_draft(monkeypatch, daily):
    def broken_gates(*a, **k):
        raise TypeError("program gate bug")
    monkeypatch.setattr(D, "gates", broken_gates)
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]}})
    paths, published, log = daily()
    assert paths and published == [draft()]
    assert D.self_check_summary(log) == "kept original: gates/verify#1 TypeError"


def test_keyboard_interrupt_is_not_swallowed(monkeypatch, daily):
    scripted(monkeypatch, {"selfcheck:": KeyboardInterrupt()})
    with pytest.raises(KeyboardInterrupt):
        daily()


@pytest.mark.parametrize("checks", [
    [], [{"id": 1, "source": "s", "qualifiers": [], "problem": ""}], [{"id": 1, "problem": None}], ["x"],
])
def test_edits_without_any_check_naming_a_problem_are_not_used(monkeypatch, daily, checks):
    """Codex round 2: `{"checks": [], "edits": [...]}` skipped the per-sentence part and still had its edits used."""
    steps = scripted(monkeypatch, {"selfcheck:": {"checks": checks, "edits": [GOOD_EDIT]}})
    paths, published, log = daily()
    assert published == [draft()] and steps == ["selfcheck:c1"]
    assert log["self_check"][-1]["result"] == "answer invalid (edits without any check that names a problem)"


@pytest.mark.parametrize("answer_text", [
    "null", "[]", '{"edits": [EDIT]}', '{"checks": null, "edits": [EDIT]}', '{"checks": {}, "edits": [EDIT]}',
    '{"checks": [], "edits": 5}', '{"checks": []}',
])
def test_an_answer_without_its_checks_or_edits_list_is_not_used(monkeypatch, daily, answer_text):
    """Codex 1a: edits with no per-sentence checks behind them are not applied."""
    steps = scripted(monkeypatch, {"selfcheck:": answer_text.replace("EDIT", json.dumps(GOOD_EDIT))})
    paths, published, log = daily()
    assert paths and published == [draft()] and steps == ["selfcheck:c1"]
    assert log["self_check"][-1]["result"].startswith("answer invalid") and "error" not in log["self_check"][-1]


# ------------------------------------------------------------ tag_drift: every way found to move a sentence off its sources

DRIFT_EN = "Acme may recall its device [S1]. Beta said nothing [S2].\n\n## What to Watch\n\n- More [S2]."
DRIFT_ZH = "該公司可能召回裝置 [S1]。另一家公司沒有回應 [S2]。\n\n## 值得關注\n\n- 更多 [S2]。"


def drift_draft():
    return draft(body_en=DRIFT_EN, body_zh=DRIFT_ZH)


def ed(field, old, new):
    return {"field": field, "old": old, "new": new}


@pytest.mark.parametrize("edits,why", [
    ([ed("body_en", "Acme may recall its device [S1].", "Acme plans to recall its device [S2].")], "lost or swapped"),
    ([ed("body_en", "device [S1", "device [S2")], "lost or swapped"),                    # cut through a marker
    ([ed("body_en", "S1]. Beta said", "S2]. Beta said")], "lost or swapped"),            # across two sentences
    ([ed("body_zh", " [S1]", "")], "lost or swapped"),                                   # marker removed, claim kept
    ([ed("body_zh", " [S1]", " ")], "lost or swapped"),
    ([ed("body_en", "Acme may recall its device [S1]. Beta said nothing [S2].",
         "Acme said nothing [S2]. Beta may recall its device [S1].")], "lost or swapped"),  # markers exchanged
    ([ed("title_en", "T", "T [S2]")], "gained a source marker on a title"),
    ([ed("summary_en", "S.", "S [S1].")], "gained a source marker on a summary"),
    ([ed("summary_en", "S.", "[S9]")], "line structure changed"),       # nothing left once markers are stripped          # summary replaced by a marker
    ([ed("body_en", "What to Watch", "What to Watch [S1]")], "gained a source marker on a heading"),
    ([ed("body_en", "Acme may recall its device [S1].", "Acme may recall its device [S1][S.")], "broken source marker"),
    ([ed("body_en", "Acme may recall its device [S1].", "Acme may recall its device S3] [S1].")], "broken source marker"),
    ([ed("body_en", "Acme may recall its device [S1].", "[S1].")], "no text left"),
    ([ed("body_en", "Acme may recall its device [S1]. ", "")], "only rewrites are allowed"),             # deleted
    ([ed("body_en", "Acme may recall its device [S1].", "Acme may recall [S1]. It is a device [S1].")], "only rewrites"),
    ([ed("body_en", "Acme may recall its device [S1]. Beta said nothing [S2].",
         "Acme may recall its device and Beta said nothing [S1][S2].")], "only rewrites"),          # merged
    ([ed("title_en", "T", "")], "line structure changed"),                        # title emptied
])
def test_tag_drift_rejects(edits, why):
    out, rejected = D.screen_self_check_edits(drift_draft(), edits)
    assert out == drift_draft() and len(rejected) == 1 and why in rejected[0]["why"]


@pytest.mark.parametrize("edit", [
    ed("slug", "sp-nvidia-watch", "sp-nvidia-board-watch"), ed("category", "industry", "policy"),
    ed("tags", "a", "b"), {"field": ["body_en"], "old": "Acme", "new": "Acme Corp"}, "not an edit", None,
])
def test_only_the_six_text_fields_can_be_edited(edit):
    out, rejected = D.screen_self_check_edits(drift_draft(), [edit])
    assert out == drift_draft() and "not one of the six text fields" in rejected[0]["why"]


def test_adding_then_dropping_a_marker_in_two_edits_is_caught_on_the_second():
    add = ed("body_en", "Acme may recall its device [S1].", "Acme plans to recall its device [S1][S2].")
    drop = ed("body_en", "[S1][S2]", "[S2]")
    out, rejected = D.screen_self_check_edits(drift_draft(), [add, drop])
    assert [r["edit"] for r in rejected] == [drop] and "Acme plans to recall its device [S1][S2]." in out["body_en"]


@pytest.mark.parametrize("edits", [
    [ed("body_en", "Acme may recall its device [S1].", "Acme said it may recall its device [S1].")],
    [ed("body_en", "Beta said nothing [S2].", "Beta said nothing [S2, S1].")],          # a second source added
    [ed("body_zh", "該公司可能召回裝置 [S1]。", "該公司表示可能召回裝置 [S1]。")],
    [ed("title_en", "T", "Title")],
    [ed("summary_zh", "摘", "摘要")],
])
def test_tag_drift_allows_rewrites_that_keep_their_sources(edits):
    out, rejected = D.screen_self_check_edits(drift_draft(), edits)
    assert rejected == [] and out != drift_draft() and D.tag_drift(drift_draft(), out) == []


def test_tag_drift_is_clean_for_an_unchanged_draft():
    assert D.tag_drift(drift_draft(), drift_draft()) == []


LINES_EN = "Acme may recall its device [S1].\nAcme plans a device update [S2].\n\n## What to Watch\n\n- More [S2]."


def test_making_a_sentence_a_heading_is_caught_even_with_the_same_text():
    """Codex round 3: "## " in front moved the sentence from its own source [1] to any source."""
    d = draft(body_en=LINES_EN)
    head = ed("body_en", "Acme may recall its device [S1].", "## Acme may recall its device [S1].")
    out, rejected = D.screen_self_check_edits(d, [head])
    assert out == d and "body_en: line structure changed" in rejected[0]["why"]
    units = [u for u in G.sentences_for_review(D.G.apply_edits(d, [head])[0]) if "recall" in u["text"]]
    assert units[0]["sources"] == "any"  # what verify() would have been sent


def test_a_fix_round_that_makes_a_sentence_a_heading_is_not_adopted(monkeypatch, gates_pass):
    d = draft(body_en=LINES_EN)
    ok = ed("body_en", "Acme may recall its device [S1].", "Acme said it may recall its device [S1].")
    head = ed("body_en", "Acme said it may recall its device [S1].", "## Acme said it may recall its device [S1].")
    flags = iter([True])

    def verify_answer(messages):
        v = all_supported(messages)
        if next(flags, False):
            v["verdicts"][0].update(verdict="unsupported", problem="x")
        return v
    fixes = iter([{"edits": [head]}, {"edits": []}])
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [ok]}, "selfcheck-verify": verify_answer,
                           "selfcheck-fix": lambda messages: next(fixes)})
    out = run_sc(d, log := {})
    assert out == d and "body_en: line structure changed" in log["self_check"][0]["drift"][0][0]


def test_markers_are_compared_with_their_repeats():
    d = draft(body_en=LINES_EN.replace("device [S1].", "device [S1][S1]."))
    out, rejected = D.screen_self_check_edits(d, [ed("body_en", "device [S1][S1].", "device [S1].")])
    assert out == d and "lost or swapped" in rejected[0]["why"]


def test_two_sentences_swapping_their_text_keep_their_own_markers_and_go_to_verify():
    """By design: each rewritten sentence still cites the source it cited before, so tag_drift lets it through
    and the fact check that runs on every adopted draft decides whether the source supports the new text."""
    d = draft(body_en=LINES_EN)
    swap = ed("body_en", "Acme may recall its device [S1].\nAcme plans a device update [S2].",
              "Acme plans a device update [S1].\nAcme may recall its device [S2].")
    out, rejected = D.screen_self_check_edits(d, [swap])
    assert rejected == [] and D.tag_drift(d, out) == []
    sent = {u["text"]: u["sources"] for u in G.sentences_for_review(out) if u["lang"] == "en"}
    assert sent["Acme plans a device update [S1]."] == [1]  # verify() checks it against S1 alone


# ------------------------------------------------------------ text UTF-8 cannot hold never breaks the run log

@pytest.fixture
def daily_main(monkeypatch, tmp_path, daily):
    """The real main() around the run_daily fixture: it writes the run log and prints the summary line."""
    monkeypatch.setattr(D, "RUNS", tmp_path / "runs")
    monkeypatch.setattr(D, "LEDGER", tmp_path / "runs" / "ledger.json")
    monkeypatch.setattr(D, "CACHE_DIR", tmp_path / "cache")
    monkeypatch.setattr(D.anthropic, "Anthropic", lambda **kw: None)
    monkeypatch.setattr(D, "Fetcher", FakeFetcher)
    monkeypatch.setenv("FAQ_BACKEND", "cli")
    monkeypatch.setattr(D, "CALLS", [])

    def run(capsys):
        code = D.main(["--mode", "daily", "--trial", "--date", "2026-11-27"])
        (path,) = [p for p in (tmp_path / "runs").glob("*.json") if p.name != "ledger.json"]
        line = [l for l in capsys.readouterr().out.splitlines() if l.startswith('{"run"')][-1]
        return code, json.loads(path.read_text("utf-8")), json.loads(line)
    return run


LONE = "\ud800"


def test_a_lone_surrogate_in_the_checks_does_not_break_the_run_log(monkeypatch, daily_main, capsys):
    """Codex round 3: checks[0].source = "\\ud800" made main() fail writing the UTF-8 run log."""
    scripted(monkeypatch, {"selfcheck:": '{"checks": [{"id": 1, "source": "a\\ud800b", "qualifiers": ["\\ud800"], '
                                         '"problem": "p\\ud800"}], "edits": []}'})
    code, log, summary = daily_main(capsys)
    assert code == 0 and log["published"] == ["x-en.md"] and summary["self_check"] == "no edits (rejected 0)"
    assert log["self_check"][0]["flagged"][0]["source"] == "a?b"


def test_an_edit_carrying_a_lone_surrogate_is_rejected_and_logged(monkeypatch, daily_main, capsys):
    bad = dict(GOOD_EDIT, new="S&P said it may" + LONE + " cut the rating [S2].")
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [bad]}})
    code, log, summary = daily_main(capsys)
    assert code == 0 and log["published"] == ["x-en.md"] and summary["self_check"] == "no edits (rejected 1)"
    assert log["self_check"][0]["rejected_edits"][0]["why"] == "contains text UTF-8 cannot hold"


def test_a_lone_surrogate_from_verify_and_fix_does_not_break_the_run_log(monkeypatch, daily_main, capsys):
    def verify_answer(messages):
        v = all_supported(messages)
        v["verdicts"][0].update(verdict="unsupported", problem="bad" + LONE)
        return v
    bad_fix = dict(GOOD_EDIT, old=GOOD_EDIT["new"], new="x" + LONE + " [S2].")
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]}, "selfcheck-verify": verify_answer,
                           "selfcheck-fix": {"edits": [bad_fix]}})
    monkeypatch.setattr(D, "gates", lambda *a, **k: [])
    code, log, summary = daily_main(capsys)
    assert code == 0 and log["published"] == ["x-en.md"]
    assert summary["self_check"].startswith("kept original: edits failed our checks")


def test_a_fix_round_that_swaps_a_marker_is_not_adopted(monkeypatch, gates_pass):
    """Codex round 2: fix() edits freely; the draft to adopt is compared with the clean draft every round."""
    ok = ed("body_en", "Acme may recall its device [S1].", "Acme said it may recall its device [S1].")
    swap = ed("body_en", "Acme said it may recall its device [S1].", "Acme said it may recall its device [S2].")
    flags = iter([True])

    def verify_answer(messages):
        v = all_supported(messages)
        if next(flags, False):
            v["verdicts"][0].update(verdict="unsupported", problem="x")
        return v
    fixes = iter([{"edits": [swap]}, {"edits": []}])
    steps = scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [ok]}, "selfcheck-verify": verify_answer,
                                   "selfcheck-fix": lambda messages: next(fixes)})
    out = run_sc(drift_draft(), log := {})
    entry = log["self_check"][0]
    assert out == drift_draft() and entry["result"].startswith("edits failed")
    assert all("lost or swapped" in x for x in entry["drift"][0])
    assert steps == ["selfcheck:c1", "selfcheck-verify:c1#1.1", "selfcheck-fix:c1#1", "selfcheck-fix:c1#2"]


# ------------------------------------------------------------ the summary line faq-daily-<date>.log shows

@pytest.mark.parametrize("entry,line", [
    ({"result": "edited", "rejected_edits": [1, 2]}, "edited (rejected 2)"),
    ({"result": "no edits applied", "rejected_edits": []}, "no edits (rejected 0)"),
    ({"result": "edits failed our checks; kept the draft that passed before the self-check", "rejected_edits": [1]},
     "kept original: edits failed our checks; kept the draft that passed before the self-check (rejected 1)"),
    ({"result": "answer invalid (checks or edits missing or not a list)"},
     "kept original: answer invalid (checks or edits missing or not a list) (rejected 0)"),
    ({"result": "self-check failed; kept the draft that passed our checks",
      "error": {"stage": "fix#1", "type": "RuntimeError", "message": "m"}}, "kept original: fix#1 RuntimeError"),
])
def test_self_check_summary(entry, line):
    assert D.self_check_summary({"self_check": [entry]}) == line
    assert D.self_check_summary({}) is None


def test_main_prints_the_self_check_result_on_the_summary_line(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(D, "RUNS", tmp_path / "runs")
    monkeypatch.setattr(D, "LEDGER", tmp_path / "runs" / "ledger.json")
    monkeypatch.setattr(D, "CACHE_DIR", tmp_path / "cache")
    monkeypatch.setattr(D.anthropic, "Anthropic", lambda **kw: None)
    monkeypatch.setattr(D, "Fetcher", lambda: None)
    monkeypatch.setenv("FAQ_BACKEND", "cli")

    def fake_daily(client, fetcher, ledger, log, run_date):
        log["self_check"] = [{"result": "self-check failed; kept the draft that passed our checks",
                              "error": {"stage": "self-check", "type": "OSError", "message": "m"}}]
    monkeypatch.setattr(D, "run_daily", fake_daily)
    assert D.main(["--mode", "daily", "--trial", "--date", "2026-11-27"]) == 0
    line = [l for l in capsys.readouterr().out.splitlines() if l.startswith('{"run"')][-1]
    assert json.loads(line)["self_check"] == "kept original: self-check OSError"


# ------------------------------------------------------------ a body sentence may gain a marker (Fable round 3, N4)

def test_a_body_sentence_without_a_marker_may_gain_one():
    d = draft(body_en=LINES_EN.replace("Acme plans a device update [S2].", "That gap matters."))
    out, rejected = D.screen_self_check_edits(d, [ed("body_en", "That gap matters.", "Orders ran ahead of revenue [S1].")])
    assert rejected == [] and D.tag_drift(d, out) == []
    out, rejected = D.screen_self_check_edits(d, [ed("body_en", "- More [S2].", "- More updates [S2][S1].")])
    assert rejected == []  # a list item is a body sentence too


def test_a_rewrite_made_factual_is_adopted_once_fix_adds_its_marker(monkeypatch):
    """N4 in small: the self-check makes an unmarked opinion sentence specific, our gates then want a marker,
    fix() adds one; that draft is adopted instead of falling back."""
    d = draft(body_en=LINES_EN.replace("Acme plans a device update [S2].", "That gap matters."))
    sharper = ed("body_en", "That gap matters.", "Orders ran ahead of revenue.")
    marked = ed("body_en", "Orders ran ahead of revenue.", "Orders ran ahead of revenue [S1].")
    rounds = iter([["en: factual sentence has no [S#] source marker: \"Orders ran ahead of revenue.\""], []])
    monkeypatch.setattr(D, "gates", lambda *a, **k: next(rounds))
    steps = scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [sharper]},
                                   "selfcheck-fix": {"edits": [marked]}, "selfcheck-verify": all_supported})
    out = run_sc(d, log := {})
    assert log["self_check"][0]["result"] == "edited" and "Orders ran ahead of revenue [S1]." in out["body_en"]
    assert steps == ["selfcheck:c1", "selfcheck-fix:c1#1", "selfcheck-verify:c1#2.1"]


def test_a_fix_round_that_drops_a_sentence_falls_back_at_once(monkeypatch):
    monkeypatch.setattr(D, "gates", lambda *a, **k: ["format: x"])
    drop = ed("body_en", "Acme plans a device update [S2].", "")
    steps = scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [
        ed("body_en", "Acme may recall its device [S1].", "Acme said it may recall its device [S1].")]},
        "selfcheck-fix": {"edits": [drop]}})
    out = run_sc(draft(body_en=LINES_EN), log := {})
    assert out == draft(body_en=LINES_EN) and steps == ["selfcheck:c1", "selfcheck-fix:c1#1"]  # no second fix round
    assert log["self_check"][0]["result"].startswith("a fix round added, dropped, merged or split a sentence")
    assert "body_en: line structure changed" in log["self_check"][0]["drift"][-1][0]


# ------------------------------------------------------------ the 2026-11-26 / 11-27 replays, with the real gates

# Recorded in the 2026-11-28 replays (scratchpad exp/out, built by make_replay_fixture.py): the self-check's edits,
# and the fix() answers that turned 11-26's screened draft into the draft the replay adopted. Article text only;
# the source texts stay in the gitignored data/api-cache, so these tests run only where that cache exists.
REAL_PUBLISH_SPEC = D.publish_spec
REPLAY = json.loads(r'''{
 "edits_1126": [
  {
   "field": "summary_en",
   "old": "added $25 billion to its buyback",
   "new": "added $25 billion to its buyback authorization"
  },
  {
   "field": "body_en",
   "old": "In the same 3 months it shipped $22.0 billion of AI-optimized servers, up 291% year over year [S1].",
   "new": "In the same 3 months its AI-optimized server revenue was $22.0 billion, up 291% year over year [S1]."
  },
  {
   "field": "body_en",
   "old": "Put those figures side by side and orders are running far ahead of shipments.",
   "new": "Put those figures side by side and orders are running far ahead of AI server revenue."
  },
  {
   "field": "body_en",
   "old": "CNBC reports the company also lifted its AI-server forecast to $78 billion, versus $74 billion expected [S2].",
   "new": "CNBC reports the company also lifted its AI-server forecast to $78 billion; Dell's release shows its previous guidance was $74 billion [S2][S1]."
  },
  {
   "field": "body_en",
   "old": "CNBC notes the shares are up more than 135% in 2026 [S2].",
   "new": "CNBC notes the shares are up more than 135% so far in 2026 [S2]."
  },
  {
   "field": "body_en",
   "old": "Shareholders will like it.",
   "new": "Shareholders may well like it."
  },
  {
   "field": "summary_zh",
   "old": "並加碼 250 億美元庫藏股",
   "new": "並追加 250 億美元庫藏股買回額度"
  },
  {
   "field": "body_zh",
   "old": "同一季它實際出貨的 AI 最佳化伺服器營收是 220 億美元，年增 291% [S1]。",
   "new": "同一季 AI 最佳化伺服器營收是 220 億美元，年增 291% [S1]。"
  },
  {
   "field": "body_zh",
   "old": "兩個數字放在一起看，訂單進來的速度遠遠快過出貨。",
   "new": "兩個數字放在一起看，訂單進來的速度遠遠快過 AI 伺服器認列營收的速度。"
  },
  {
   "field": "body_zh",
   "old": "CNBC 報導，Dell 也把 AI 伺服器預測調高到 780 億美元，高於預期的 740 億美元 [S2]。",
   "new": "CNBC 報導，Dell 也把 AI 伺服器預測調高到 780 億美元，高於公司先前財測的 740 億美元 [S2][S1]。"
  },
  {
   "field": "body_zh",
   "old": "Dell 另一個賣點是速度：整座機櫃出貨前先完成測試，送達後 6 小時內就能架設上線，讓客戶更快把訂單轉成營收 [S1]。",
   "new": "Dell 另一個賣點是速度：整座機櫃出貨前先完成測試，送達後 6 小時內就能架設上線，Dell 表示這能讓客戶更快把積壓訂單轉成營收 [S1]。"
  },
  {
   "field": "body_zh",
   "old": "股東當然樂見，",
   "new": "股東或許樂見，"
  }
 ],
 "fix1_1126": [
  {
   "field": "body_en",
   "old": "Put those figures side by side and orders are running far ahead of AI server revenue.",
   "new": "That is $60.2 billion of AI orders booked against $22.0 billion of AI-optimized server revenue in the same quarter [S1]."
  },
  {
   "field": "body_zh",
   "old": "兩個數字放在一起看，訂單進來的速度遠遠快過 AI 伺服器認列營收的速度。",
   "new": "也就是說，同一季接下 602 億美元 AI 訂單，AI 最佳化伺服器營收則是 220 億美元 [S1]。"
  }
 ],
 "fix2_1126": [
  {
   "field": "body_en",
   "old": "Clarke brought up customers' access to capital in both the release and the call.",
   "new": "Clarke brought up customers' access to capital in both the release and the call [S1][S2]."
  }
 ],
 "edits_1127": [
  {
   "field": "body_en",
   "old": "In June, S&P Global Ratings raised Nvidia from AA- to AA, and soon afterwards the chipmaker priced $25 billion of investment-grade senior notes maturing between 2028 and 2056 [S1].",
   "new": "S&P Global Ratings raised Nvidia from AA- to AA, and soon afterwards, in June, the chipmaker priced $25 billion of investment-grade senior notes maturing between 2028 and 2056 [S1]."
  },
  {
   "field": "body_en",
   "old": "This is a judgment about governance, not about the business.",
   "new": "For now, at least, this is a judgment about governance rather than about the business."
  },
  {
   "field": "body_en",
   "old": "It also suggested Nvidia's governance has not kept up with how fast the company has grown [S2].",
   "new": "It also suggested Nvidia's governance may not have kept up with how fast the company has grown [S2]."
  },
  {
   "field": "body_en",
   "old": "or if earlier disclosures turned out to understate how exposed it is to China and surrounding regions [S2].",
   "new": "or if there were any sign that earlier disclosures understated how exposed it is to China and surrounding regions [S2]."
  },
  {
   "field": "body_en",
   "old": "On Nov. 18 it changed its Nvidia outlook from positive to stable",
   "new": "On Nov. 18 Moody's Ratings changed its Nvidia outlook from positive to stable"
  },
  {
   "field": "body_en",
   "old": "yet the agency still upgraded Nvidia in June [S1].",
   "new": "yet the agency still upgraded Nvidia shortly before its June bond sale [S1]."
  },
  {
   "field": "body_zh",
   "old": "今年 6 月，S&P Global Ratings 才把輝達（Nvidia）的評等從 AA- 調升到 AA [S1]。",
   "new": "在輝達今年 6 月發債前不久，S&P Global Ratings 才把輝達（Nvidia）的評等從 AA- 調升到 AA [S1]。"
  },
  {
   "field": "body_zh",
   "old": "所以這次是針對公司治理，跟生意本身無關。",
   "new": "所以至少目前看來，這次針對的是公司治理，而不是生意本身。"
  },
  {
   "field": "body_zh",
   "old": "或是過去的揭露低估了在中國及周邊地區的曝險",
   "new": "或是有任何跡象顯示過去的揭露低估了在中國及周邊地區的曝險"
  },
  {
   "field": "body_zh",
   "old": "因為市場對 AI 債務的擔憂又回來了",
   "new": "當時市場對 AI 債務的擔憂又回來了"
  },
  {
   "field": "body_zh",
   "old": "它在 11 月 18 日以治理疑慮為由",
   "new": "Moody's 在 11 月 18 日以治理疑慮為由"
  },
  {
   "field": "body_zh",
   "old": "它卻還是在 6 月調升了輝達的評等 [S1]。",
   "new": "它卻還是在輝達 6 月發債前不久調升了評等 [S1]。"
  },
  {
   "field": "body_zh",
   "old": "S&P 將與輝達董事會及管理層會面",
   "new": "S&P 計畫與輝達董事會及管理層會面"
  }
 ]
}''')
R26, R27 = "2026-11-26-daily-6aa7fa", "2026-11-27-daily-69f1c7"
needs_cache = pytest.mark.skipif(
    os.environ.get("FAQ_REPLAY_TESTS") != "1" or not all((D.CACHE_DIR / f"{r}.json").exists() for r in (R26, R27)),
    reason="manual only: set FAQ_REPLAY_TESTS=1 on a machine with the gitignored source cache of 11-26 and 11-27")


def replay_inputs(run):
    cache = json.loads((D.CACHE_DIR / f"{run}.json").read_text("utf-8"))
    spec = cache["publish"]
    clean = [x for x in cache["drafts"] if not x["failures"] and x["attempt"] != "self-check"][-1]["draft"]
    sources = []
    for u in spec["source_urls"]:
        s = dict(cache["sources"][u])
        s["date"] = date.fromisoformat(s["date"]) if s.get("date") else None
        sources.append(s)
    # Not the repo's articles (Fable N5: a later article sharing a source or tags, or a moved related article,
    # would change what the real gates say): only the related slugs this draft names, which check_format needs.
    articles = [{"slug": slug, "title": "", "lang": "en", "tags": [], "date": None, "category": None, "sources": []}
                for slug in clean.get("related_slugs", [])]
    return clean, sources, spec, articles, date.fromisoformat(spec["run_date"])


@needs_cache
def test_replay_1126_is_adopted_after_fix_rounds_that_add_markers(monkeypatch):
    clean, sources, spec, articles, run_date = replay_inputs(R26)
    flags = iter(["Clarke brought up"])  # round 2: our fact check flagged the unmarked Clarke sentence, as recorded
    fixes = iter([{"edits": REPLAY["fix1_1126"]}, {"edits": REPLAY["fix2_1126"]}])
    steps = []

    def fake(client, ledger, step, model, *, system, messages, **kw):
        steps.append(step)
        if step.startswith("selfcheck:"):
            return answer({"checks": CHECKS, "edits": REPLAY["edits_1126"]})
        if step.startswith("selfcheck-fix"):
            return answer(next(fixes))
        v = all_supported(messages)
        flag = next(flags, None)
        text = messages[0]["content"][1]["text"]
        for line in text.splitlines():
            if flag and flag in line:
                bad = int(line.split(".", 1)[0])
                v["verdicts"] = [dict(x, verdict="unsupported", problem="cites no source") if x["id"] == bad else x
                                 for x in v["verdicts"]]
        return answer(v)
    monkeypatch.setattr(D, "call_model", fake)
    log = {}
    out = D.self_checked(None, None, log, clean, sources, spec["extra_pool"], articles, run_date, "daily",
                         (450, 1100), (700, 2400), "c1")
    e = log["self_check"][0]
    assert e["result"] == "edited" and e["rejected_edits"] == []  # version 3 threw all 12 away here
    assert steps == ["selfcheck:c1", "selfcheck-fix:c1#1", "selfcheck-verify:c1#2.1", "selfcheck-fix:c1#2",
                     "selfcheck-verify:c1#3.1"]
    assert "markers" not in json.dumps(e["failures"])  # no round failed on tag_drift
    assert D.tag_drift(clean, out) == []  # no sentence lost or swapped a marker against the clean draft
    for f in D.TEXT_FIELDS:  # and, spelled out, every unit keeps every marker it had
        for (_, before), (_, after) in zip(D._field_units(f, clean[f]), D._field_units(f, out[f])):
            assert not (D._tag_counts(before) - D._tag_counts(after)), (f, before)
    kept = [x for x in REPLAY["edits_1126"] if x["new"] in out[x["field"]]]
    assert len(kept) == 10  # the other 2 were the sentences fix() then gave their marker
    assert D.gates(out, sources, spec["extra_pool"], articles, run_date, "daily", (450, 1100), (700, 2400)) == []


@needs_cache
def test_replay_1127_edits_all_apply_and_pass_the_gates():
    clean, sources, spec, articles, run_date = replay_inputs(R27)
    out, rejected = D.screen_self_check_edits(clean, REPLAY["edits_1127"])
    assert rejected == [] and D.tag_drift(clean, out) == []
    assert D.gates(out, sources, spec["extra_pool"], articles, run_date, "daily", (450, 1100), (700, 2400)) == []


# ------------------------------------------------------------ round 6 (Codex round 5)

def test_a_heading_marker_is_caught_by_the_line_check():
    before = draft(body_en=LINES_EN)
    after = dict(before, body_en=LINES_EN.replace("Acme may recall its device [S1].", "# Acme may recall its device [S1]."))
    assert D._line_shape(before["body_en"]) != D._line_shape(after["body_en"])  # caught by the line check first
    assert any("line structure changed" in x for x in D.tag_drift(before, after))


@pytest.mark.parametrize("old,new", [
    ("Acme may recall its device [S1].", "Acme may recall its device [S1].\n---"),   # setext h2 once rendered
    ("Acme may recall its device [S1].", "Acme may recall its device [S1].\n==="),   # setext h1
    ("Acme may recall its device [S1].", "Acme may recall\nits device [S1]."),        # one line made two
    ("Acme may recall its device [S1].", "> Acme may recall its device [S1]."),        # quote marker added
    ("Acme may recall its device [S1].", "- Acme may recall its device [S1]."),        # list marker added
    ("- More [S2].", "More [S2]."),                                                   # list item made a paragraph
    ("Acme may recall its device [S1].\nAcme plans", "Acme may recall its device [S1].\n\nAcme plans"),  # blank line
    ("Acme plans a device update [S2].", "    Acme plans a device update [S2]."),     # indented into a code block
])
def test_edits_that_change_the_line_structure_are_rejected(old, new):
    d = draft(body_en=LINES_EN)
    out, rejected = D.screen_self_check_edits(d, [ed("body_en", old, new)])
    assert out == d and "body_en: line structure changed" in rejected[0]["why"]


def test_line_shape_ignores_what_apply_edits_normalises():
    assert D._line_shape("a [S1].\n\n\n\nb [S2].  \n") == D._line_shape("a [S1].\n\nb [S2].")


def test_a_fix_round_that_adds_a_rule_line_is_not_adopted(monkeypatch, gates_pass):
    d = draft(body_en=LINES_EN)
    ok = ed("body_en", "Acme may recall its device [S1].", "Acme said it may recall its device [S1].")
    rule = ed("body_en", "Acme said it may recall its device [S1].", "Acme said it may recall its device [S1].\n---")
    flags = iter([True])

    def verify_answer(messages):
        v = all_supported(messages)
        if next(flags, False):
            v["verdicts"][0].update(verdict="unsupported", problem="x")
        return v
    fixes = iter([{"edits": [rule]}, {"edits": []}])
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [ok]}, "selfcheck-verify": verify_answer,
                           "selfcheck-fix": lambda messages: next(fixes)})
    out = run_sc(d, log := {})
    assert out == d and "line structure changed" in log["self_check"][0]["drift"][0][0]


def test_a_fix_edit_outside_the_text_fields_is_dropped_and_logged(monkeypatch):
    """Codex round 5: fix() renamed the slug to one already published that day; write_pair() then failed."""
    rounds = iter([["format: x"], []])
    monkeypatch.setattr(D, "gates", lambda *a, **k: next(rounds))
    slug = ed("slug", "sp-nvidia-watch", "dell-ai-server-backlog-buyback")
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]},
                           "selfcheck-fix": {"edits": [slug, 1]}, "selfcheck-verify": all_supported})
    out = run_sc(draft(), log := {})
    e = log["self_check"][0]
    assert e["result"] == "edited" and out["slug"] == "sp-nvidia-watch" and e["dropped_fix_edits"] == [slug, 1]


def test_tag_drift_reports_any_non_text_field_that_changed():
    for k, v in (("slug", "other-slug"), ("category", "policy"), ("tags", ["x"]), ("zh_quotes", [{"zh": "a", "original": "b"}]),
                 ("related_slugs", ["x-en"]), ("new_key", 1)):
        assert D.tag_drift(draft(), dict(draft(), **{k: v})) == [f"{k}: changed (only the six text fields may change)"]


def test_a_slug_changed_by_fix_cannot_collide_with_a_published_file(monkeypatch, daily_main, capsys, tmp_path):
    """End to end through main(): the real publish_spec writes into a folder that already holds the other story."""
    monkeypatch.setattr(D, "publish_spec", REAL_PUBLISH_SPEC)
    arts = tmp_path / "articles"
    arts.mkdir()
    monkeypatch.setattr(D, "ARTICLES", arts)
    today = "2026-11-27"  # the --date daily_main passes
    (arts / f"{today}-dell-ai-server-backlog-buyback-en.md").write_text("published earlier", "utf-8")
    rounds = iter([["format: x"], []])
    monkeypatch.setattr(D, "gates", lambda *a, **k: next(rounds))
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]},
                           "selfcheck-fix": {"edits": [ed("slug", "sp-nvidia-watch", "dell-ai-server-backlog-buyback")]},
                           "selfcheck-verify": all_supported})
    code, log, summary = daily_main(capsys)
    assert code == 0 and summary["self_check"] == "edited (rejected 0)"
    assert sorted(p.name for p in arts.glob("*.md")) == [
        f"{today}-dell-ai-server-backlog-buyback-en.md", f"{today}-sp-nvidia-watch-en.md", f"{today}-sp-nvidia-watch-zh.md"]
    assert (arts / f"{today}-dell-ai-server-backlog-buyback-en.md").read_text("utf-8") == "published earlier"


@pytest.mark.parametrize("depth", [494, 3000])
def test_a_deeply_nested_answer_does_not_stop_the_day(monkeypatch, daily_main, capsys, depth):
    """Codex round 5: checks[0].source nested 494 lists deep made the log cleaning raise RecursionError."""
    nested = "[" * depth + '"x"' + "]" * depth
    scripted(monkeypatch, {"selfcheck:": '{"checks": [{"id": 1, "source": ' + nested + ', "qualifiers": [], '
                                         '"problem": "p"}], "edits": []}'})
    code, log, summary = daily_main(capsys)
    assert code == 0 and log["published"] == ["x-en.md"]
    assert summary["self_check"] in ("no edits (rejected 0)", "kept original: self-check RecursionError")


def test_a_failure_while_keeping_the_log_still_publishes_the_clean_draft(monkeypatch, daily_main, capsys):
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]}, "selfcheck-verify": all_supported})
    monkeypatch.setattr(D, "gates", lambda *a, **k: [])

    def broken(x, depth=0):
        raise RecursionError("simulated")
    monkeypatch.setattr(D, "_utf8_clean", broken)
    code, log, summary = daily_main(capsys)
    assert code == 0 and log["published"] == ["x-en.md"]
    assert summary["self_check"] == "kept original: keep the log RecursionError"


def test_a_bug_in_the_summary_line_does_not_fail_main(monkeypatch, daily_main, capsys):
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": []}})

    def broken(log):
        raise KeyError("x")
    monkeypatch.setattr(D, "self_check_summary", broken)
    code, log, summary = daily_main(capsys)
    assert code == 0 and log["published"] == ["x-en.md"] and summary["self_check"] == "summary unavailable: KeyError"


def test_run_self_check_never_raises_an_exception(monkeypatch):
    def boom(*a, **k):
        raise ValueError("x")
    monkeypatch.setattr(D, "self_checked", boom)
    log = {}
    assert D.run_self_check(None, None, log, draft(), [], [], [], None, "c1") == draft()
    assert D.self_check_summary(log) == "kept original: self-check ValueError"


# ------------------------------------------------------------ round 7 (Fable N6, Codex round 6)

@pytest.mark.parametrize("brk", ["\r", "\r\n", "\x0b", "\x0c", "\x1c", "\x85", "\u2028", "\u2029"])
def test_a_line_break_other_than_newline_is_rejected(brk):
    d = draft(body_en=LINES_EN)
    edit = ed("body_en", "Acme may recall its device [S1].", "Acme may recall its device [S1]." + brk + "---")
    out, rejected = D.screen_self_check_edits(d, [edit])
    assert out == d and "line break other than" in rejected[0]["why"]


@pytest.mark.parametrize("tail", ["\r---", "\r===", "\x85---", "\u2028---", "\x0c---", "\r## Extra"])
def test_line_shape_splits_lines_the_way_the_sentence_split_does(tail):
    assert D._line_shape("A [S1]." + tail) != D._line_shape("A [S1].")


@pytest.mark.parametrize("old,new", [
    ("Acme may recall its device [S1].", "[S1] ## Acme may recall its device."),   # marker hides a heading
    ("Acme may recall its device [S1].", "[S1]# Acme may recall its device."),
    ("Acme may recall its device [S1].", "~~~ Acme may recall its device [S1]."),  # fenced code from here on
    ("Acme may recall its device [S1].", "``` Acme may recall its device [S1]."),
    ("Acme may recall its device [S1].", "| Acme may recall its device [S1]. |"),  # table row
    ("Acme may recall its device [S1].", "<div>Acme may recall its device [S1].</div>"),  # HTML block
    ("Acme may recall its device [S1].", "[note]: Acme may recall its device [S1]."),  # link definition
    ("Acme may recall its device [S1].", "= Acme may recall its device [S1]."),
    ("Acme may recall its device [S1].", "_Acme_ may recall its device [S1]."),
    ("Acme may recall its device [S1].", "1. Acme may recall its device [S1]."),
    ("Acme may recall its device [S1].", "Acme may recall its device [S1].\n---"),
])
def test_line_start_structure_is_compared_after_the_markers_are_stripped(old, new):
    d = draft(body_en=LINES_EN)
    out, rejected = D.screen_self_check_edits(d, [ed("body_en", old, new)])
    assert out == d and "body_en: line structure changed" in rejected[0]["why"]


def test_ordinary_rewrites_keep_the_line_structure():
    d = draft(body_en=LINES_EN)
    for old, new in (("Acme may recall its device [S1].", "Acme said it may recall its device [S1]."),
                     ("Acme may recall its device [S1].", "Acme may recall its device [S1][S2]."),
                     ("- More [S2].", "- More updates [S2]."),
                     ("What to Watch", "What to watch")):
        out, rejected = D.screen_self_check_edits(d, [ed("body_en", old, new)])
        assert rejected == [], (old, new, rejected)


@pytest.mark.parametrize("bad", [
    ed("body_en", "Acme said it may recall its device [S1].", "Acme said it may recall its device [S1].\r---"),
    ed("body_en", "Acme said it may recall its device [S1].", "[S1] ## Acme said it may recall its device."),
    ed("body_en", "Acme said it may recall its device [S1].", "~~~ Acme said it may recall its device [S1]."),
])
def test_a_fix_round_cannot_change_the_line_structure_either(monkeypatch, gates_pass, bad):
    d = draft(body_en=LINES_EN)
    ok = ed("body_en", "Acme may recall its device [S1].", "Acme said it may recall its device [S1].")
    flags = iter([True])

    def verify_answer(messages):
        v = all_supported(messages)
        if next(flags, False):
            v["verdicts"][0].update(verdict="unsupported", problem="x")
        return v
    fixes = iter([{"edits": [bad]}, {"edits": []}])
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [ok]}, "selfcheck-verify": verify_answer,
                           "selfcheck-fix": lambda messages: next(fixes)})
    out = run_sc(d, log := {})
    e = log["self_check"][0]
    assert bad["new"] not in out["body_en"]
    if bad in e.get("dropped_fix_edits", []):  # odd line break: dropped before applying; the rest goes on
        assert e["result"] == "edited" and "Acme said it may recall its device [S1]." in out["body_en"]
    else:  # applied, then the whole-draft check refuses it every round
        assert out == d and e["result"].startswith("edits failed") and "line structure changed" in e["drift"][0][0]


def test_the_fix_rounds_log_what_they_applied(monkeypatch):
    rounds = iter([["format: x"]])
    monkeypatch.setattr(D, "gates", lambda *a, **k: next(rounds, []))
    good = ed("body_en", "S&P said it may cut the rating [S2].", "S&P said it may lower the rating [S2].")
    missing = ed("body_en", "not in the article", "x")
    fixes = iter([{"edits": [good, missing]}, {"edits": []}])
    scripted(monkeypatch, {"selfcheck:": {"checks": CHECKS, "edits": [GOOD_EDIT]},
                           "selfcheck-fix": lambda messages: next(fixes), "selfcheck-verify": all_supported})
    out = run_sc(draft(), log := {})
    fr1, fr2 = log["self_check"][0]["fix_rounds"]
    assert fr1["round"] == 1 and fr1["applied"] == [good] and "occurs 0 times" in fr1["problems"][0]
    assert fr2 == {"round": 2, "applied": [], "problems": []} and log["self_check"][0]["result"] == "edited"
    assert "S&P said it may lower the rating [S2]." in out["body_en"]
