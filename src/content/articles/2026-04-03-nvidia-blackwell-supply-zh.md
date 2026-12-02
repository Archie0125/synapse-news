---
title: "Blackwell GPU 一卡難求時：為什麼 GPU 配額跟所有人都有關"
summary: "一篇評論：頂級 GPU 一卡難求時，會如何重塑 AI 產業的權力結構——提前取得配額的公司拉開差距，其他人只能搶。"
category: "hardware"
publishedAt: 2026-04-03T09:10:00Z
modifiedAt: 2026-12-02T00:00:00Z
lang: "zh"
featured: false
trending: false
sources:
  - name: "Tom's Hardware"
    url: "https://www.tomshardware.com"
  - name: "Semianalysis"
    url: "https://www.semianalysis.com"
  - name: "The Information"
    url: "https://www.theinformation.com"
tags:
  - "nvidia"
  - "gpu"
  - "blackwell"
  - "supply-chain"
  - "hardware"
relatedSlugs:
  - "2026-04-04-openai-gpt5-leak-zh"
---

## 科技界最重要的等待名單

當 NVIDIA 頂級 GPU 的需求超過供給，二階效應會以值得更多關注的方式重塑產業。

## 有 GPU 的人擁有權力

AI 產業有了新的階級制度，而它建立在 GPU 配額上：

**有的人**：Microsoft（OpenAI 的靠山）、Google（Gemini）、Meta（Llama）和 Amazon（Bedrock 加上與 Anthropic 的合作）。手握大量配額的公司可以訓練前沿模型、跑大規模推理叢集，自由實驗。

**沒有的人**：其他所有人。中型 AI 公司、新創、學術研究者和大部分企業。他們要嘛用上一代的 H100（仍然很棒，但開始落後），要嘛靠雲端 API，要嘛排隊等。

**有趣的中間地帶**：像 Anthropic 這樣的公司，不製造硬體，但透過合作夥伴取得配額。地位強，但有依賴性。

## 為什麼這不只是 AI 實驗室的事

GPU 配額正在成為地緣政治和企業策略議題：

**主權 AI**：沙烏地阿拉伯、阿聯酋、法國、日本和印度都在建國家 AI 算力基礎設施。他們在爭搶同樣有限的供應，而 NVIDIA 扮演著造王者的角色。

**新創融資**：「你有多少 GPU 存取權？」現在是 VC 盡職調查的標準問題。確保算力幾乎跟找到 PMF 一樣重要。

**雲端溢價**：雲端供應商可以對最新的 GPU 實例收更高的價格，而當替代方案是等待時，客戶只能照付。

## AMD 和 Intel 的問題

AMD 的 MI300X 和 Intel 的 Gaudi 3 在技術規格上是有競爭力的替代品。但實際上，NVIDIA 的 CUDA 生態系統和軟體工具鏈創造了大多數公司不願支付的轉換成本。

CUDA 護城河是真的。不是 AMD 的晶片不好，而是為了改用它們重寫整個 ML 技術棧是個大工程，多數團隊在競爭對手持續出貨時負擔不起。

話說回來，需求驅動採用。NVIDIA 短缺持續越久，越多公司會認真評估替代方案。AMD 的 ROCm 生態已經大幅改善，而對於推理工作負載，客製化 ASIC（Google TPU、Amazon Trainium）越來越可行。

## 觀察重點

- 台積電 CoWoS 先進封裝產能——夠不夠？
- NVIDIA 下一代 Rubin 架構
- AMD 能不能把「有興趣」轉化為真正的企業規模採用
- 主權 AI 建設 — 哪些國家拿到配額，附帶什麼地緣政治條件

*每次淘金熱，賣鏟子的人最賺。NVIDIA 不只是在賣鏟子 — 他們在賣唯一存在的鏟子。問題是這個壟斷能維持多久。*

*更正（2026 年 12 月 2 日）：本頁列出的來源只是網站首頁，不是具體報導，依賴它們的數字與事實陳述無法查證，已刪除或改寫 16 處；保留的內容屬於評論。*
