"""Checks from the 12/02 audit: dates frozen at build time, Chinese reading time and word count, the
Threads page showing 0 for data it could not read, and public promises (tagline, category descriptions,
llms.txt) that did not match what the site does.

Source checks always run. The node checks import the TypeScript helpers directly, so they need a node
that strips types itself (22.6+ with it on, 23.6+ by default; the 07:00 Windows runner has 25). Older
node, like the one GitHub's runner has before setup-node, skips them. The built-output checks read
`npm run build` output and only run with FAQ_SITE_BUILD_TESTS=1."""
import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "src"
STATIC = REPO / ".vercel" / "output" / "static"
ARTICLES = SRC / "content" / "articles"
NODE = shutil.which("node")
LEGACY_PUBLIC_CUTOFF = "2026-08-04"  # src/lib/articles.ts
DATE_COMPONENTS = ("Byline", "HeroStory", "StoryCard", "StoryCardCompact")
RELATIVE_WORDS = re.compile(r"天前|小時前|分鐘前|剛剛|\b\d+[dhm] ago\b|Just now")
BOE_ZH = "2026-07-02-bank-of-england-ai-trading-kill-switch-zh"
TAIPEI = timezone(timedelta(hours=8))  # no DST; zoneinfo needs tzdata on Windows



def node_strips_types() -> bool:
    if NODE is None:
        return False
    out = subprocess.run([NODE, "-p", "process.features.typescript"], capture_output=True, text=True, timeout=30)
    return out.returncode == 0 and out.stdout.strip() in ("strip", "transform")


needs_node = pytest.mark.skipif(not node_strips_types(), reason="node missing or cannot import .ts files")
built = pytest.mark.skipif(
    os.environ.get("FAQ_SITE_BUILD_TESTS") != "1" or not (STATIC / "sitemap-pages.xml").exists(),
    reason="manual only: run `npm run build`, then set FAQ_SITE_BUILD_TESTS=1")


def read(rel: str) -> str:
    return (REPO / rel).read_text("utf-8")


def split_doc(path: Path) -> tuple[str, str]:
    _, fm, body = path.read_text("utf-8").split("---", 2)
    return fm, body


def is_public(fm: str) -> bool:
    if re.search(r"^safeForPublic: true$", fm, re.M):
        return True
    published = re.search(r"^publishedAt: ['\"]?(\d{4}-\d{2}-\d{2})", fm, re.M).group(1)
    return published < LEGACY_PUBLIC_CUTOFF


def run_node(script: str, data: object = None) -> object:
    """Run an ES module script; it reads `data` as JSON from stdin and prints JSON."""
    out = subprocess.run([NODE, "--input-type=module", "-e", script], input=json.dumps(data),
                         capture_output=True, text=True, encoding="utf-8", cwd=REPO, timeout=120)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def ts_url(rel: str) -> str:
    return (REPO / rel).resolve().as_uri()


# --- dates: static pages must not carry a relative time computed at build time ---

def test_cards_and_byline_render_the_date_not_a_relative_time():
    for name in DATE_COMPONENTS:
        src = read(f"src/components/{name}.astro")
        assert "getRelativeTime" not in src, name
        assert re.search(r"<time [^>]*datetime=[^>]*>\s*\{formatDateLocalized\(", src), name
    i18n = read("src/lib/i18n.ts")
    assert "getRelativeTimeLocalized" not in i18n
    assert "timeZone: 'Asia/Taipei'" in i18n


# --- reading time and NewsArticle.wordCount ---

READING = f"""
import {{ readFileSync }} from 'node:fs';
import {{ countWords, readingMinutes }} from '{ts_url("src/lib/reading-time.ts")}';
const texts = JSON.parse(readFileSync(0, 'utf-8'));
console.log(JSON.stringify(texts.map((t) => [countWords(t), readingMinutes(t)])));
"""


@needs_node
def test_chinese_text_counts_each_character_and_reads_at_the_english_pace():
    zh = "央行要求交易系統設置緊急停止開關。" * 100  # 16 Han characters + 2 punctuation marks, x100
    en = " ".join(["word"] * 460)
    mixed = "Anthropic 在 2026 年發布 Claude， " * 10
    (zh_words, zh_min), (en_words, en_min), (mixed_words, _) = run_node(READING, [zh, en, mixed])
    assert zh_words == 1600
    assert zh_min == 5  # 1600 / 350
    assert (en_words, en_min) == (460, 2)  # English keeps 230 words a minute
    assert mixed_words == 10 * 7  # Anthropic, 在, 2026, 年, 發, 布, Claude


@needs_node
def test_link_targets_and_bare_urls_are_not_counted():
    text = "NVIDIA 與 Lambda 簽約，見 [ServeTheHome](https://www.servethehome.com/nvidia-lambda-2026/) 與 <https://example.com/x> 及 https://a.b/c 。"
    ((words, _),) = run_node(READING, [text])
    assert words == 9  # NVIDIA 與 Lambda 簽 約 見 [ServeTheHome] 與 及


@needs_node
def test_bank_of_england_zh_article_is_not_one_minute_or_33_words():
    _, body = split_doc(ARTICLES / f"{BOE_ZH}.md")
    ((words, minutes),) = run_node(READING, [body])
    assert words > 1500, words
    assert minutes >= 4, minutes


def test_article_layout_and_reading_time_use_the_shared_counter():
    layout = read("src/layouts/ArticleLayout.astro")
    assert re.search(r"const wordCount = content \? countWords\(", layout)
    assert "readingMinutes(content)" in read("src/lib/i18n.ts")


# --- Threads page: unreadable data is "unavailable", never 0 ---

THREADS = f"""
import {{ readFileSync }} from 'node:fs';
import {{ loadThreadsQueue }} from '{ts_url("src/lib/threads-queue.ts")}';
const paths = JSON.parse(readFileSync(0, 'utf-8'));
console.log(JSON.stringify(paths.map((p) => loadThreadsQueue(p))));
"""


@needs_node
def test_threads_queue_loader_returns_null_for_missing_or_bad_data(tmp_path):
    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{not json", "utf-8")
    no_stats = tmp_path / "no-stats.json"
    no_stats.write_text(json.dumps({"pending": []}), "utf-8")
    good = tmp_path / "good.json"
    good.write_text(json.dumps({"generated_at": "2026-12-01T00:00:00+00:00", "pending": [{"text": "x"}],
                                "stats": {"pending_count": 314, "posted_today": 0, "total_posted": 0}}), "utf-8")
    missing, bad, shape, ok = run_node(THREADS, [str(tmp_path / "missing.json"), str(bad_json), str(no_stats), str(good)])
    assert missing is None and bad is None and shape is None
    assert ok["stats"]["pending_count"] == 314
    assert ok["recent_posted"] == []


def test_threads_page_has_no_zero_default_and_an_unavailable_state():
    page = read("src/pages/[lang]/threads.astro")
    assert "pending_count: 0" not in page
    assert "loadThreadsQueue(" in page
    assert "排程資料暫不可用" in page and "Queue data is not available" in page


# --- public promises ---

PROMISE_FILES = ("src/lib/i18n.ts", "src/data/site.ts", "public/manifest.json", "src/pages/zh/rss.xml.ts",
                 "public/llms.txt")


def test_no_public_text_promises_daily_publishing():
    # The daily job publishes only when a draft passes its checks (3 of the 9 days 11/24-12/02).
    for rel in PROMISE_FILES:
        text = read(rel)
        assert not re.search(r"published daily|written daily|每日自主", text), rel


def test_category_descriptions_promise_listed_sources_not_original_links():
    cats = read("src/lib/categories.ts")
    assert "original sources" not in cats and "原始來源" not in cats
    assert cats.count("each article listing its sources") == 6
    assert cats.count("每篇列出參考來源") == 6


HOMEPAGE = f"""
import {{ readFileSync }} from 'node:fs';
import {{ isHomepageUrl }} from '{ts_url("src/lib/sources.ts")}';
const urls = JSON.parse(readFileSync(0, 'utf-8'));
console.log(JSON.stringify(urls.map(isHomepageUrl)));
"""
HOMEPAGE_NOTE_EN = "The sources listed on this page are site homepages, not specific reports"
HOMEPAGE_NOTE_ZH = "本頁列出的來源只是網站首頁，不是具體報導"


def is_homepage(url: str) -> bool:  # the same rule as src/lib/sources.ts, checked against it below
    m = re.match(r"https?://[^/?#]+(/?)([?#].*)?$", url)
    return bool(m) and not (m.group(2) or "").startswith("?")


@needs_node
def test_homepage_rule_matches_the_site_helper():
    urls = ["https://www.semianalysis.com", "https://x.com/", "https://a.com/news/1", "https://a.com/?q=1",
            "https://www.cnbc.com/2026/05/07/x.html"]
    assert run_node(HOMEPAGE, urls) == [is_homepage(u) for u in urls] == [True, True, False, False, False]


def test_sources_list_marks_homepages_and_json_ld_leaves_them_out():
    assert "isHomepageUrl(source.url)" in read("src/components/SourcesList.astro")
    assert "!isHomepageUrl(s.url)" in read("src/components/SEOHead.astro")
    i18n = read("src/lib/i18n.ts")
    assert "'article.source_homepage'" in i18n and i18n.count("'article.source_homepage'") == 2


def test_homepage_only_articles_carry_the_correction_note():
    # Their figures could not be traced to a report, so they were removed or softened and the page says so.
    unmarked = []
    for path in ARTICLES.glob("*.md"):
        fm, body = split_doc(path)
        urls = re.findall(r"^\s*url: ['\"]?([^'\"\s]+)", fm, re.M)
        if is_public(fm) and urls and all(is_homepage(u) for u in urls):
            note = HOMEPAGE_NOTE_ZH if path.stem.endswith("-zh") else HOMEPAGE_NOTE_EN
            if note not in body:
                unmarked.append(path.name)
    assert not unmarked, unmarked


# Titles and summaries of the homepage-sourced pairs, reviewed on 2026-12-02: each is framed as opinion and
# asserts nothing a source would have to back. A change to any of them, or a new homepage-only article, has to
# be reviewed and added here.
REVIEWED_HOMEPAGE_ARTICLES = {
    "2026-04-03-cloud-pricing-war-en": (
        "Cloud Pricing in the AI Era: AWS vs Azure vs GCP",
        "An opinion piece on how GPU instance pricing, multi-year commitments and managed AI services shape the competition between AWS, Azure and Google Cloud."),
    "2026-04-03-cloud-pricing-war-zh": (
        "AI 時代的雲端定價：AWS vs Azure vs GCP",
        "一篇評論：GPU 實例定價、多年承諾合約與託管 AI 服務，如何左右 AWS、Azure 與 Google Cloud 之間的競爭。"),
    "2026-04-03-nvidia-blackwell-supply-en": (
        "When Blackwell GPUs Are Scarce: Why GPU Allocation Matters for Everyone",
        "An opinion piece on how scarce top-end GPUs can reshape the AI industry's power structure: companies with early allocation pull ahead while everyone else scrambles."),
    "2026-04-03-nvidia-blackwell-supply-zh": (
        "Blackwell GPU 一卡難求時：為什麼 GPU 配額跟所有人都有關",
        "一篇評論：頂級 GPU 一卡難求時，會如何重塑 AI 產業的權力結構——提前取得配額的公司拉開差距，其他人只能搶。"),
    "2026-04-03-riscv-ai-accelerators-en": (
        "RISC-V AI Accelerators: The Dark Horse Nobody's Watching",
        "An opinion piece on AI chips built on the open RISC-V architecture: years from maturity, but potentially important for AI sovereignty."),
    "2026-04-03-riscv-ai-accelerators-zh": (
        "RISC-V AI 加速器：沒人在關注的黑馬",
        "一篇評論：以開源 RISC-V 架構打造的 AI 晶片離成熟還有幾年，但對 AI 主權可能很重要。"),
    "2026-04-03-rust-in-production-en": (
        "Rust in Production: Where the Switch Pays Off and Where It Doesn't",
        "An opinion piece on Rust in production, with Discord's message store, Cloudflare's Pingora proxy and AWS Firecracker as examples of where it pays off, and on the costs that make it a poor fit elsewhere."),
    "2026-04-03-rust-in-production-zh": (
        "Rust 進入生產環境：哪些轉換值得，哪些不值得",
        "一篇評論：以 Discord 的訊息儲存、Cloudflare 的 Pingora 代理與 AWS Firecracker 為例，談 Rust 在生產環境哪裡值得，以及在其他地方不適合的代價。"),
    "2026-04-03-vertical-ai-saas-en": (
        "Vertical AI SaaS Is Eating the World, One Boring Industry at a Time",
        "An opinion piece arguing that AI companies automating unglamorous work such as insurance claims, dental records and freight logistics have an edge over general-purpose tools."),
    "2026-04-03-vertical-ai-saas-zh": (
        "垂直 AI SaaS 正在一個接一個吃掉無聊產業",
        "一篇評論：主張自動化保險理賠、牙科病歷、貨運物流這類不起眼工作的 AI 公司，比通用型工具更有優勢。"),
    "2026-04-04-ai-copyright-court-en": (
        "AI Copyright Goes to Court: The Rulings That Will Shape the Next Decade of Tech",
        "An opinion piece on the copyright lawsuits over AI training data and the outcomes they could lead to, from fair use to compulsory licensing."),
    "2026-04-04-ai-copyright-court-zh": (
        "AI 版權上法庭：將定義下個十年科技發展的判決",
        "一篇評論：談針對 AI 訓練資料的版權訴訟，以及可能的結果——從合理使用到強制授權。"),
    "2026-04-04-ai-startup-funding-bubble-en": (
        "AI Startup Funding in 2026: The Bubble That Refuses to Pop",
        "An opinion piece arguing that AI startup funding looks like a bubble, that many funded companies lack durable economics, and that it is more likely to deflate slowly than to pop."),
    "2026-04-04-ai-startup-funding-bubble-zh": (
        "2026 AI 新創融資潮：這個泡沫怎麼還不破？",
        "一篇評論：主張 AI 新創融資看起來像泡沫，很多拿到錢的公司缺乏站得住的經濟模式，而泡沫比較可能慢慢洩氣，而不是一次破掉。"),
    "2026-04-04-amd-mi300x-enterprise-en": (
        "Can AMD's MI300X Win Enterprise AI Deals? What Has Changed",
        "An opinion piece on AMD's MI300X as a cheaper alternative to NVIDIA for inference, and on the CUDA moat that still limits it."),
    "2026-04-04-amd-mi300x-enterprise-zh": (
        "AMD MI300X 能拿下企業 AI 訂單嗎？哪些事變了",
        "一篇評論：談 AMD MI300X 作為推理用、價格較低的 NVIDIA 替代品，以及仍然限制它的 CUDA 護城河。"),
    "2026-04-04-big-tech-layoffs-ai-hiring-en": (
        "Big Tech's Great Swap: Laying Off Humans, Hiring AI Engineers",
        "An opinion piece on tech companies cutting traditional roles while competing for scarce AI talent with very high pay."),
    "2026-04-04-big-tech-layoffs-ai-hiring-zh": (
        "大科技的大置換：裁掉人類，搶 AI 工程師",
        "一篇評論：科技公司一邊裁撤傳統職位，一邊用極高的薪資爭搶稀缺的 AI 人才。"),
    "2026-04-04-google-gemini-everywhere-en": (
        "Google's Gemini-Everywhere Strategy: Brilliant Distribution or Desperate Dilution?",
        "An opinion piece on Google putting Gemini into its products, from Search to Gmail and Docs, and on whether being everywhere adds value."),
    "2026-04-04-google-gemini-everywhere-zh": (
        "Google 的「Gemini 無所不在」策略：天才佈局還是飢不擇食？",
        "一篇評論：Google 把 Gemini 放進從搜尋到 Gmail、Docs 的各種產品，無處不在究竟有沒有價值。"),
    "2026-04-04-mcp-protocol-explosion-en": (
        "MCP Is the New API: Why Model Context Protocol Is Quietly Reshaping AI Infrastructure",
        "An opinion piece arguing that Anthropic's Model Context Protocol, an open standard for connecting AI models to tools, could matter as much to AI as REST did to web APIs."),
    "2026-04-04-mcp-protocol-explosion-zh": (
        "MCP 是新的 API：為什麼 Model Context Protocol 正在悄悄重塑 AI 基礎設施",
        "一篇評論：主張 Anthropic 的 Model Context Protocol——連接 AI 模型與工具的開放標準——對 AI 的重要性可能如同 REST 之於 Web API。"),
    "2026-04-04-open-source-llm-race-en": (
        "The Open-Source LLM Race: Llama 4 vs Mistral Large vs Qwen 3 — Who's Actually Winning?",
        "An opinion piece on open-weight models from Meta, Mistral and Alibaba narrowing the gap with proprietary models, and on how differently each defines \"open\"."),
    "2026-04-04-open-source-llm-race-zh": (
        "開源 LLM 大戰：Llama 4 vs Mistral Large vs Qwen 3 — 到底誰贏了？",
        "一篇評論：Meta、Mistral 與阿里巴巴的開放權重模型正縮小與閉源模型的差距，而三家對「開放」的定義各不相同。"),
    "2026-04-04-openai-gpt5-leak-en": (
        "If Scaling Slows: Why Narrower Model Gains Could Be Good News",
        "An opinion piece: if bigger pre-training runs stop delivering big jumps, AI companies will have to compete on specialization, post-training and infrastructure — which could be good for the industry."),
    "2026-04-04-openai-gpt5-leak-zh": (
        "如果 Scaling 放緩：為什麼模型進步變窄可能是好消息",
        "一篇評論：如果更大規模的預訓練不再帶來大幅躍進，AI 公司就得在專精化、後訓練和基礎設施上競爭——這對產業可能是好事。"),
    "2026-04-04-solo-founder-ai-stack-en": (
        "The Solo Founder + AI Stack: How Far Can One Person Go?",
        "An opinion piece on founders who use AI tools to run a software business alone — what the stack looks like, and the ceiling they hit."),
    "2026-04-04-solo-founder-ai-stack-zh": (
        "一個人 + AI 工具鏈：一人公司能走多遠？",
        "一篇評論：用 AI 工具獨自經營軟體公司的創辦人——工具鏈長什麼樣子，以及會撞上的天花板。"),
    "2026-04-04-synthetic-data-crisis-en": (
        "Synthetic Data and the Training Data Squeeze: Promise and Risks",
        "An opinion piece on training AI with AI-generated data: how the techniques work, why curation matters, and the risks no one fully understands yet."),
    "2026-04-04-synthetic-data-crisis-zh": (
        "合成資料與訓練資料瓶頸：潛力與風險",
        "一篇評論：用 AI 生成的資料訓練 AI——技術怎麼運作、為什麼策展是關鍵，以及還沒人完全理解的風險。"),
}


def frontmatter_text(fm: str, key: str) -> str:
    return json.loads(re.search(rf'^{key}: (".*")$', fm, re.M).group(1))


def test_homepage_only_articles_have_reviewed_opinion_titles_and_summaries():
    # The correction note alone is not enough: the summary is the card text and NewsArticle.description,
    # so a homepage-sourced page must not assert there what no source backs.
    seen = set()
    for path in ARTICLES.glob("*.md"):
        fm, _ = split_doc(path)
        urls = re.findall(r"^\s*url: ['\"]?([^'\"\s]+)", fm, re.M)
        if not (is_public(fm) and urls and all(is_homepage(u) for u in urls)):
            continue
        seen.add(path.stem)
        assert path.stem in REVIEWED_HOMEPAGE_ARTICLES, f"{path.name}: new homepage-only article, review it"
        title, summary = REVIEWED_HOMEPAGE_ARTICLES[path.stem]
        assert (frontmatter_text(fm, "title"), frontmatter_text(fm, "summary")) == (title, summary), path.name
        assert summary.startswith("一篇評論：" if path.stem.endswith("-zh") else "An opinion piece"), path.name
    assert seen == set(REVIEWED_HOMEPAGE_ARTICLES)


# (article, text that was corrected away, text that must be there now), from the 12/02 audit and its reviews.
AUDITED_CORRECTIONS = [
    ("2026-04-20-china-humanoid-robot-boom-unitree-ipo-zh", "610 億美元", "6.1 億美元 IPO"),
    ("2026-04-20-china-humanoid-robot-boom-unitree-ipo-zh", "全球近八成", "合計預計占總出貨量近八成"),
    ("2026-04-20-china-humanoid-robot-boom-unitree-ipo-zh", "78% 至 80%", "最高可望成長 94%"),
    ("2026-04-20-china-humanoid-robot-boom-unitree-ipo-en", "78 to 80%", "nearly 80% of total shipments"),
    ("2026-04-20-china-humanoid-robot-boom-unitree-ipo-en", "global shipments", "Could Grow Up to 94%"),
    ("2026-07-08-south-korea-880b-ai-chip-plan-zh", "880 億", "8,800 億美元"),
    ("2026-07-30-amazon-q2-2026-earnings-aws-40b-zh", "季增43%", "Azure 與其他雲端服務營收年增43%"),
    ("2026-07-30-amazon-q2-2026-earnings-aws-40b-zh", "1,967億", "1,969億美元"),
    ("2026-07-30-amazon-q2-2026-earnings-aws-40b-zh", "406億", "405億美元，年增31%"),
    ("2026-07-30-amazon-q2-2026-earnings-aws-40b-zh", "凌晨5點", "7月30日（週四）美股收盤後公布 Q2 2026 財報"),
    ("2026-06-20-openai-q1-2026-financials-ipo-path-zh", "年增三倍", "為去年同期的三倍"),
    ("2026-06-20-openai-q1-2026-financials-ipo-path-zh", "獲利等待期", "現金流轉正等待期"),
    ("2026-06-20-openai-q1-2026-financials-ipo-path-en", "runway to profitability", "wait for positive cash flow"),
    ("2026-05-09-ai-layoffs-wave-cloudflare-coinbase-upwork-zh", "GAAP", "股價週五重挫 24%"),
    ("2026-05-09-ai-layoffs-wave-cloudflare-coinbase-upwork-zh", "宣布降低成本", "可能影響近 700 名員工"),
    ("2026-05-09-ai-layoffs-wave-cloudflare-coinbase-upwork-en", "GAAP profitable", "partly due to a crypto downturn"),
    ("2026-06-25-snowflake-summit-2026-agentic-enterprise-anthropic-zh", "6 月 2 日", "6 月 1 日"),
    # round 4: whole-article pass over these pairs against the cached sources
    ("2026-04-20-china-humanoid-robot-boom-unitree-ipo-en", "first ever profitable year", "describes as the company's first profitable year"),
    ("2026-04-20-china-humanoid-robot-boom-unitree-ipo-en", "AliExpress", "Nearly 90% of all humanoid robots sold globally in 2025 were Chinese"),
    ("2026-04-20-china-humanoid-robot-boom-unitree-ipo-zh", "首個盈利年", "2024 年是宇樹首個獲利年度"),
    ("2026-04-20-china-humanoid-robot-boom-unitree-ipo-zh", "出貨量將飆升 94%", "2026 年產量最高可望成長 94%"),
    ("2026-07-30-amazon-q2-2026-earnings-aws-40b-en", "Trainium revenue crossed $20 billion", "Graviton processors, Trainium AI chips and Nitro networking cards together"),
    ("2026-07-30-amazon-q2-2026-earnings-aws-40b-en", "approximately 37%", "said Google Cloud growth accelerated"),
    ("2026-07-30-amazon-q2-2026-earnings-aws-40b-en", "5 p.m. Pacific", "after the market closes on Thursday, July 30"),
    ("2026-07-30-amazon-q2-2026-earnings-aws-40b-zh", "Trainium年化營收衝破200億美元", "Graviton 處理器、Trainium AI 晶片與 Nitro 網路卡合計"),
    ("2026-07-30-amazon-q2-2026-earnings-aws-40b-zh", "年增約37%", "Google Cloud 成長加速"),
    ("2026-06-20-openai-q1-2026-financials-ipo-path-en", "$20-22 billion", "about $23 billion a year"),
    ("2026-06-20-openai-q1-2026-financials-ipo-path-en", "the competitive framing that OpenAI has constructed", "Briefs compares the logic"),
    ("2026-06-20-openai-q1-2026-financials-ipo-path-zh", "200 至 220 億美元", "約為 228 億美元"),
    ("2026-06-20-openai-q1-2026-financials-ipo-path-zh", "幾乎完全由基礎建設驅動", "薪資與研究成本也是一大塊"),
    ("2026-06-20-openai-q1-2026-financials-ipo-path-zh", "公司明確地將自身投入", "Briefs 把這套邏輯比作"),
    ("2026-04-04-google-gemini-everywhere-en", "launches a standalone Gemini product", "Whether the Gemini app can compete"),
    ("2026-04-04-google-gemini-everywhere-zh", "推出獨立的 Gemini 產品", "Gemini app 能不能正面對抗"),
    ("2026-05-09-ai-layoffs-wave-cloudflare-coinbase-upwork-en", "Cloudflare, Coinbase, and Upwork were not the only", "Cloudflare and Coinbase were not the only"),
    ("2026-05-09-ai-layoffs-wave-cloudflare-coinbase-upwork-zh", "Cloudflare、Coinbase、Upwork 只是", "Cloudflare 與 Coinbase 只是這波浪潮"),
]


def test_audited_corrections_stay_fixed():
    for stem, gone, present in AUDITED_CORRECTIONS:
        text = (ARTICLES / f"{stem}.md").read_text("utf-8")
        assert gone not in text, (stem, gone)
        assert present in text, (stem, present)


def test_footer_gives_a_corrections_address():
    footer = read("src/components/Footer.astro")
    assert 'href="mailto:archie@codecity.com.tw"' in footer
    assert "t(lang, 'footer.corrections')" in footer


def test_every_public_article_lists_a_source_url():
    missing = []
    for path in ARTICLES.glob("*.md"):
        fm, _ = split_doc(path)
        if is_public(fm) and not re.search(r"^\s*url: ['\"]?https?://", fm, re.M):
            missing.append(path.name)
    assert not missing, missing


def test_llms_txt_does_not_claim_per_claim_links_or_primary_sources():
    llms = read("public/llms.txt")
    assert "every claim links back" not in llms
    assert "primary sources" not in llms
    assert "archie@codecity.com.tw" in llms
    assert "Every page's" not in llms  # the 404 page has no counterpart in the other language


def test_llms_txt_article_translation_example_is_a_real_pair():
    llms = read("public/llms.txt")
    urls = re.findall(r"https://faq\.com\.tw/(en|zh)/([a-z-]+)/([0-9a-z-]+-(?:en|zh))/", llms)
    assert {lang for lang, _, _ in urls} == {"en", "zh"}, urls
    for lang, category, slug in urls:
        fm, _ = split_doc(ARTICLES / f"{slug}.md")
        assert is_public(fm), slug
        assert re.search(rf"^lang: ['\"]?{lang}['\"]?$", fm, re.M), slug
        assert re.search(rf"^category: ['\"]?{category}['\"]?$", fm, re.M), slug
    (_, _, en_slug), = [u for u in urls if u[0] == "en"]
    (_, _, zh_slug), = [u for u in urls if u[0] == "zh"]
    assert en_slug[:-3] == zh_slug[:-3]


# --- built output (FAQ_SITE_BUILD_TESTS=1) ---

def page(path: str) -> str:
    return (STATIC / path / "index.html").read_text("utf-8")


def expected_date(iso: str, lang: str) -> str:
    d = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(TAIPEI)
    return f"{d.year}年{d.month}月{d.day}日" if lang == "zh" else f"{d:%B} {d.day}, {d.year}"


@built
def test_built_pages_show_taipei_dates_not_relative_times():
    checked = 0
    for path, lang in (("en", "en"), ("zh", "zh"), ("zh/industry", "zh"), ("en/ai-ml", "en"),
                       (f"zh/policy/{BOE_ZH}", "zh")):
        html = page(path)
        for iso, text in re.findall(r'<time[^>]*datetime="([^"]+)"[^>]*>\s*([^<]*?)\s*</time>', html):
            assert not RELATIVE_WORDS.search(text), (path, text)
            assert text == expected_date(iso, lang), (path, iso, text)
            checked += 1
    assert checked > 50


@built
def test_built_zh_article_word_count_and_reading_time():
    html = page(f"zh/policy/{BOE_ZH}")
    word_count = int(re.search(r'"wordCount":(\d+)', html).group(1))
    assert word_count > 1500, word_count
    minutes = int(re.search(r"(\d+) 分鐘閱讀", html).group(1))
    assert minutes >= 4, minutes


@built
def test_built_homepage_sourced_article_marks_its_sources():
    for lang, label in (("en", "(site homepage, not a specific report)"), ("zh", "（網站首頁，非特定報導）")):
        html = page(f"{lang}/hardware/2026-04-03-nvidia-blackwell-supply-{lang}")
        assert html.count(label) == 3
        assert '"citation"' not in html
    html = page("en/policy/2026-07-02-bank-of-england-ai-trading-kill-switch-en")
    assert '"citation"' in html and "(site homepage" not in html


@built
def test_built_footer_has_the_corrections_address():
    for lang in ("en", "zh"):
        assert 'href="mailto:archie@codecity.com.tw"' in page(lang)


@built
def test_built_threads_page_without_export_says_unavailable():
    if (REPO / "src" / "data" / "threads-queue.json").exists():
        pytest.skip("a local Threads export exists; this checks the deployed build, which has none")
    for lang, text in (("zh", "排程資料暫不可用"), ("en", "Queue data is not available")):
        html = page(f"{lang}/threads")
        assert text in html
        assert "目前沒有排程中的發文" not in html and "No scheduled posts yet" not in html
