---
title: 兩份 AI 模型追蹤清單打架：OpenAI 到底有沒有在 12 月 11 日發表 GPT-6.3 Astra？
summary: LLM Gateway 列出 OpenAI 的 GPT-6.3 Astra 於 12 月 11 日發表，但只採信原廠頁面的 BeevR 卻說 OpenAI 在 12 月 1 日到 12 月 11 日之間沒有新模型；換模型前請先查原廠頁面。
category: ai-ml
publishedAt: '2026-12-11T23:06:47Z'
lang: zh
type: news
safeForPublic: true
featured: false
trending: false
sources:
- name: BeevR
  url: https://beevr.ai/blog/ai-model-releases-december-2026
- name: LLM Gateway
  url: https://llmgateway.io/timeline
tags:
- OpenAI
- GPT-6.3 Astra
- LLM Gateway
- BeevR
- Amazon Ergo
- model releases
relatedSlugs:
- 2026-11-20-hebbia-sees-improvements-in-financial-research-with-gpt-6-as-zh
- 2026-11-18-microsoft-mai-code-2-ignite-models-zh
- 2026-11-16-hugging-face-and-openrouter-join-forces-to-make-open-weight-zh
---

LLM Gateway 的模型時間軸把 OpenAI 的 GPT-6.3 Astra 列為最新模型，發表日期是 2026 年 12 月 11 日。BeevR 的 12 月發表紀錄也在同一天更新，內容卻說 OpenAI 本月到目前為止（12 月 1 日到 12 月 11 日）沒有推出新模型。BeevR 還說，截至 12 月 11 日，它追蹤的廠商都還沒貼出當天的模型發表。

兩份清單對 OpenAI 是否在 12 月 11 日推出 GPT-6.3 Astra 的記載有出入。不管原因為何，如果你都靠追蹤網站挑模型，這禮拜換設定之前最好自己去看原廠頁面。

## 兩份清單的收錄標準不同

BeevR 的做法是，必須在廠商自己的 changelog、部落格、價格頁或 Hugging Face 模型卡上確認過，才會收錄。傳聞、外洩的名稱和電子報上的說法一律不收。照這個標準，它算出 12 月 1 日到 12 月 11 日共有 18 個發表，來自 8 家廠商。

LLM Gateway 算出 12 月到目前為止有 14 個新模型，來自 7 家供應商，並強調每一個都能透過它的單一 API 呼叫。它說每筆資料有 2 個日期：一個是原廠發表日，一個是 LLM Gateway 開始支援的日期。它也說這些日期會跟原廠公告保持同步。

我的看法是，這兩份清單回答的是不同問題。BeevR 看的是原廠有沒有在自家頁面公布；LLM Gateway 則強調清單上每個模型都能透過它的 API 使用。混亂就出在這兩者之間的落差。

## 兩邊對得上的部分

本月有不少項目是一致的：Google 的 Gemini Transcribe 1、Nano Banana 3，還有阿里巴巴的 HappyWan 和 HappyWan Prime，兩份清單都有。BeevR 把轉錄模型記在 12 月 10 日，Nano Banana 3 記在 12 月 8 日。後者的付費方案價格是每百萬輸入 token 1.50 美元、每百萬圖片輸出 token 30 美元。

## 對不上的部分

LLM Gateway 近一週的清單還有 Moonshot AI 的 Kimi K3.1 Pro Cyber、Z.AI 的 GLM 5.3 Flash Cybersecurity (HeimdaLLM)。另外還有 3 個名稱帶「Abliterated」的項目，分別掛在 Amazon、Moonshot AI 和 DeepSeek 名下。BeevR 則說，它在 DeepSeek 和 Moonshot 自己的頁面上都找不到 12 月的發表。

BeevR 收錄的 Amazon 新模型是 12 月 1 日公布的開放權重程式模型 Ergo。資料來自 AWS 產品頁：權重放在 Hugging Face，授權是 Amazon Ergo Open-Weights License。LLM Gateway 的那一筆則叫「Amazon Ergo Abliterated」，模型 ID 是 ergo-1.0-abliterated，歸在 Amazon 名下。

OpenAI 這邊，BeevR 說它最近一次的模型異動是 11 月 24 日的醫療模型設定。BeevR 真正提醒大家注意的是下架：gpt-5、gpt-5-mini、gpt-5-nano、gpt-5-pro、o3 和 o3-pro 已在 12 月 11 日停止服務。OpenAI 指定的接替模型是 gpt-6.2-sol、gpt-6.1-terra 和 gpt-6-luna，GPT-6.3 Astra 不在名單裡。

## LLM Gateway 多快收錄新模型

BeevR 表示它打算每天更新這份紀錄。LLM Gateway 則說，新的旗艦模型通常在原廠發表後 48 小時內就會上架。

## 對開發團隊的意義

BeevR 的判斷是，12 月到目前為止帶來的是更便宜、更開放的選項，不是新的前沿龍頭。它認為現在急的是防守：先抓出程式裡還在呼叫已退役模型的地方，例如 OpenAI 的 GPT-5 和 o3 系列；再把 Gemini 4 Carbon 的工作負載用每百萬 token 4 美元輸入、20 美元輸出的新價格重算。BeevR 也建議把模型 ID 放在設定檔裡，每次切換前先跑評測。

## 值得關注

- OpenAI 官方頁面或 BeevR 的下一次每日更新，會不會確認 GPT-6.3 Astra 的 12 月 11 日發表日期。
- 12 月 15 日，OpenAI 停止開放自助建立微調任務，Google 的 gemini-4-argon 也開始轉到 Carbon。Meta 的 Muse Ember 1.1 免費至 12 月 15 日，之後每百萬輸入 token 收 0.07 美元，每百萬輸出 token 收 0.35 美元。
- MiniMax 表示 M4 的權重之後會釋出，屆時它就會成為開放權重模型。

---

*本文由 AI 依本頁列出的來源撰寫；文中的數字、人名與引言在發佈前已由程式逐一對照來源。*
