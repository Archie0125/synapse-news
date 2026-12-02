---
title: "Rust 進入生產環境：哪些轉換值得，哪些不值得"
summary: "一篇評論：以 Discord 的訊息儲存、Cloudflare 的 Pingora 代理與 AWS Firecracker 為例，談 Rust 在生產環境哪裡值得，以及在其他地方不適合的代價。"
category: "developer-tools"
publishedAt: 2026-04-03T09:20:00Z
modifiedAt: 2026-12-02T00:00:00Z
lang: "zh"
featured: false
trending: false
sources:
  - name: "InfoQ"
    url: "https://www.infoq.com"
  - name: "GitHub Blog"
    url: "https://github.blog"
tags:
  - "rust"
  - "systems-programming"
  - "performance"
  - "developer-tools"
relatedSlugs: []
---

## 炒作之外

Rust 多年來在 Stack Overflow 的「最被喜愛的程式語言」排名居首。但喜愛一個語言，跟用它出貨生產程式碼，是完全不同的事。

2026 年，我們終於有了足夠多的大規模 Rust 生產部署來評估真實的取捨 — 不是理論上的，是實際的工程結果。這個畫面比 Rust 傳教士或懷疑論者想承認的都更複雜。

## 明確的勝利

**Discord 的訊息儲存重寫**（Go → Rust）：這是 Rust 的主場——高吞吐、低延遲的資料處理。

**Cloudflare 的 Pingora**（以 Rust 撰寫）：取代 nginx 作為代理層。開發者不必再除錯記憶體損毀，新功能出得更快。

**AWS Firecracker**（從零用 Rust 打造）：驅動 Lambda 和 Fargate 的微型 VM。Rust 的型別系統擋掉了一整類在多租戶 VM 主機上會造成重大災難的安全漏洞。

模式很清楚：對於**效能和記憶體安全都重要的系統級基礎設施**，Rust 兌現了它的承諾。

## 誠實的掙扎

**編譯時間仍然很痛。** 大型 Rust 專案的乾淨建構可能很久，增量建構也仍比 Go 或 Java 慢。對開發者生產力來說，這比效能測試更重要。

**招聘很難。** 市場上的 Rust 開發者遠少於 Go 開發者，Rust 職缺可能要更久才補得到人。

**學習曲線是真的。** 新的 Rust 開發者需要一段時間才能上手。借用檢查器、生命週期和所有權模型在概念上合理，實作上卻很有挑戰。

**不是所有東西都需要 Rust。** 對 Web 服務和商業邏輯來說，安全保證未必值得生產力的代價。用 Rust 寫 CRUD API，比用 Go、Python 或 TypeScript 寫同樣的 API 程式碼更多、更複雜，開發也更慢。

## Rust 適合什麼（和不適合什麼）

**很適合**：資料庫、網路基礎設施、嵌入式系統、加密/安全、遊戲引擎、OS 元件、高頻交易。

**要考慮**：Web 後端、微服務、資料管線、ML 推理、DevOps 工具。

**不適合**：快速原型、短命腳本、開發者速度比運行時效能更重要的場景。

共識正在形成：在正確性和效能不可妥協的那部分軟體工程，Rust 是對的工具。其餘的部分，以開發者時間（而非 CPU 時間）計算更快的語言往往是更好的選擇。

## 觀察重點

- Linux kernel Rust 採用進度 — 如果 kernel 完全擁抱 Rust，人才池會大幅擴張
- AI 輔助 Rust 開發 — Claude 和 Cursor 寫 Rust 正在變得非常好，可能降低門檻
- Rust 基金會的永續性——企業贊助者很關鍵
- Rust 會不會侵蝕 Go 在雲端基礎設施的領地，還是 Go 守得住

*Rust 是有史以來最好的系統程式語言。它也是大部分軟體的糟糕選擇。兩件事都是真的，接受兩者才是智慧的開始。*

*更正（2026 年 12 月 2 日）：本頁列出的來源只是網站首頁，不是具體報導，依賴它們的數字與事實陳述無法查證，已刪除或改寫 14 處；保留的內容屬於評論。*
