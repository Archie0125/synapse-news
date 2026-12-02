---
title: "AI 時代的雲端定價：AWS vs Azure vs GCP"
summary: "一篇評論：GPU 實例定價、多年承諾合約與託管 AI 服務，如何左右 AWS、Azure 與 Google Cloud 之間的競爭。"
category: "industry"
publishedAt: 2026-04-03T09:05:00Z
modifiedAt: 2026-12-02T00:00:00Z
lang: "zh"
featured: false
trending: false
sources:
  - name: "The Information"
    url: "https://www.theinformation.com"
  - name: "SemiAnalysis"
    url: "https://www.semianalysis.com"
tags:
  - "cloud"
  - "aws"
  - "azure"
  - "gcp"
  - "pricing"
relatedSlugs:
  - "2026-04-03-nvidia-blackwell-supply-zh"
---

客戶鎖定才是真正的遊戲。雲端供應商的主要收入不在 GPU 實例本身，而在周邊服務——儲存、網路、監控、託管資料庫。在某個雲上跑 AI 的客戶，其他東西往往也跑在那裡，所以 GPU 定價是拿下整個客戶的手段。

## 承諾消費的陷阱

每個 CTO 都該小心的做法是：以多年承諾消費合約換取 GPU 運算折扣。

推銷聽起來很棒：「鎖定今天的價格好幾年，拿到大折扣。」問題在於：

- 如果承諾涵蓋所有雲端支出、不只是 GPU，你就被鎖在所有東西上

## 真正的戰場：託管 AI 服務

原始 GPU 定價是入場券。真正的競爭在讓 AI 更容易部署的託管服務上：

- **AWS Bedrock** vs **Azure OpenAI Service** vs **Google Vertex AI** — 哪個託管模型平台會贏？
- **SageMaker** vs **Azure ML** vs **Vertex AI Training** — 哪個讓自訂模型訓練最容易？
- **Inferentia/Trainium** (AWS) vs **TPU** (Google) vs **Maia** (Microsoft) — 自研 AI 晶片 vs NVIDIA

Google 的 TPU 有真正的優勢 — 對很多推理工作負載比 NVIDIA GPU 便宜。AWS 的 Inferentia2 做推理很穩但訓練還不夠成熟。Microsoft 的 Maia 晶片還在早期。

能在自家矽晶片上提供有競爭力 AI 效能的供應商 — 不用付 NVIDIA 的溢價 — 長期在經濟面上就贏了。

## 觀察重點

- GPU 實例的價格競爭能不能持續，還是供應商搶到市場份額就收手
- 自研晶片採用率 — TPU/Inferentia/Trainium 能不能從 NVIDIA 實例搶走有意義的份額
- 對純 GPU 雲端供應商（CoreWeave、Lambda Labs）的衝擊 — 他們無法匹敵超大規模供應商的定價
- 企業多雲策略 — 公司在分散押注還是全押一家？

*雲端定價不是比誰今天最便宜，而是比誰擁有未來十年的 AI 工作負載關係。*

*更正（2026 年 12 月 2 日）：本頁列出的來源只是網站首頁，不是具體報導，依賴它們的數字與事實陳述無法查證，已刪除或改寫 19 處；保留的內容屬於評論。*
