---
title: Google 證實耶誕節遭駭：Gemini 4 Carbon、Hydrogen 程式碼被複製，但模型權重有沒有外流，8-K 一句都沒提
summary: Alphabet 向 SEC 申報的 8-K 指出，攻擊者 12 月 24 日與 25 日利用一個涉及員工憑證的漏洞，從獨立的雲端測試環境複製了 Gemini 4 Hydrogen 與 Carbon 部分版本的程式碼。Google 沒說拿走多少，也沒說模型權重有沒有一起外流。
category: ai-ml
publishedAt: '2026-12-30T23:08:34Z'
lang: zh
type: news
safeForPublic: true
featured: false
trending: false
sources:
- name: sec.gov
  url: https://www.sec.gov/Archives/edgar/data/0001652044/000165204426000091/goog-20261224.htm
- name: Notebookcheck
  url: https://www.notebookcheck.net/Google-confirms-attacker-stole-Gemini-4-Hydrogen-and-more.1491881.0.html
- name: Ultrathink
  url: https://ultrathink.ai/news/google-gemini-4-code-stolen-christmas-testing-environment
tags:
- Google
- Alphabet
- Gemini 4 Carbon
- Gemini 4 Hydrogen
- cybersecurity
- SEC 8-K
- distillation
relatedSlugs:
- 2026-12-19-four-states-sue-ai-labs-high-risk-models-zh
- 2026-12-18-palo-alto-networks-acquires-clutch-security-zh
- 2026-11-24-crowdstrike-buys-zscaler-network-security-zh
---

Alphabet 在 12 月 29 日向美國證券交易委員會提交了 8-K 文件。第一，這起事件歸在 Item 1.05「重大資安事件」項下申報；第二，文件把程式碼被複製的兩款 Gemini 4 模型形容為「廣泛可用」。

## 8-K 說了什麼

12 月 24 日與 25 日，攻擊者入侵了 Google 一個「獨立的雲端測試環境」，這個環境裡放的是 Gemini 模型。攻擊者利用一個涉及員工憑證的漏洞進入，複製了 Gemini 4 Hydrogen 與 Gemini 4 Carbon 部分版本的程式碼。

Google 資安團隊已經切斷攻擊者對測試環境的存取。公司表示，沒有發現模型遭竄改，沒有內部人員參與的跡象，也沒有跡象顯示客戶、使用者或訓練資料遭到未經授權的存取。Google 也說，它沒有看到任何跡象顯示攻擊者碰到其他模型，包括還沒發表的次世代模型；產品與營運都正常。Google 正與執法單位合作調查，並設法查出攻擊者身分。

這份文件由公司秘書 Kent Walker 簽署。同一天，Google 安全工程副總裁 Heather Adkins 與 Google Cloud 資安長 Chris Betz 在 Google 官方部落格發表了相同的說明。兩份聲明都沒有要求 Gemini 使用者採取任何行動。

## 兩款 Gemini 4 模型的程式碼遭竊

Carbon 在 11 月 10 日開放給付費開發者、企業和 Google AI Ultra 訂閱者使用，Google 稱它是自家最強的模型，主打資安與長時間執行的代理式任務。Hydrogen 在 11 月 12 日推出，定位是速度更快、適合日常寫程式與代理式工作的選擇，Gemini app 和 Google Search 裡也用得到。

據 Ultrathink 引述，BBC 報導這兩款模型都在 11 月發表，程式碼原本是保密的。Ultrathink 也特別提醒，這是 BBC 的描述，不是 8-K 的文字。

## 最關鍵的空白：模型權重

Google 的揭露沒有說外流的程式碼有多少、牽涉哪些版本，也沒解釋那個憑證漏洞是怎麼回事。文件也完全沒提模型權重，也就是 AI 模型要跑起來所需的訓練參數，因此外界無從判斷攻擊者能不能架起一套可運作的 Hydrogen 或 Carbon。文件也沒有點名攻擊者，沒說被複製的程式碼是否已經追回。

## 背景：Google 曾發現多次試圖蒸餾或竊取模型的行動

Google 表示，類似的嘗試它看過不只一次：有人試圖存取、蒸餾或竊取 AI 模型背後的程式碼，對象包括 Google 自己和其他 AI 公司。所謂蒸餾，是拿一個模型的輸出去訓練另一個模型。Google 說它用自動化偵測、反蒸餾取樣和快速處置帳號來對付這類攻擊，也打算和業界分享威脅情報。

這次入侵走的是員工憑證、打進測試環境，是另一種破口。Google 至今沒有說明這個憑證漏洞到底是怎麼運作的。

## 不必恐慌的理由

Google 最有說服力的，是那份「沒有發現跡象」的清單：沒有跡象顯示客戶與訓練資料遭未經授權存取或模型遭竄改，也沒看到跡象顯示未發表的模型被碰到，線上產品照常運作。CNBC 報導，Alphabet 股價在 12 月 29 日下跌 1.6%，Ultrathink 註明這是 CNBC 的市場報導，不是公司揭露的資訊。

有些細節還是轉述。BBC 報導 Google 正與 FBI 合作，FBI 不予置評，但 Google 自己的文件只寫「執法單位」。美聯社則報導，Google 表示程式碼是在耶誕夜與耶誕節當天被偷的。

## 值得關注

- Google 或執法單位會不會公布攻擊者身分、說明憑證漏洞的細節。Ultrathink 認為在那之前，耶誕節的日期和兩款模型名稱是這起事件已確認的核心。
- Google 會不會說明被複製的內容是否包含模型權重，這有助於判斷攻擊者能否跑起一套可用的 Hydrogen 或 Carbon。
- 被複製的程式碼是否已經追回。8-K 和部落格都沒有回答這一點。
- Google 表示打算和業界分享威脅情報，分享的內容會包含什麼，會不會提到這次入侵。

---

*本文由 AI 依本頁列出的來源撰寫；文中的數字、人名與引言在發佈前已由程式逐一對照來源。*
