---
title: Mistral 5 開放權重模型登場：Flash 獨立評測只輸 DeepSeek 1 分，每項任務成本 0.83 對 0.86 美元
summary: Mistral 與 Nvidia 合作推出 Mistral 5 Flash 和 Nano 開放權重預覽版。其中 Flash 的獨立評測分數逼近 DeepSeek，每項任務成本也差不多，但在目前的獨立程式代理測試中仍然落後，授權條款、硬體需求和基礎模型來源也都還有疑問。
category: ai-ml
publishedAt: '2026-12-19T23:07:37Z'
lang: zh
type: news
safeForPublic: true
featured: false
trending: false
sources:
- name: Mistral
  url: https://mistral.ai/news/mistral-5/
- name: TNW | Artificial-intelligence
  url: https://thenextweb.com/news/mistral-5-nano-flash-open-weight-nvidia
- name: Tech Times
  url: https://www.techtimes.com/articles/332750/20261218/mistral-5-flash-preview-lands-one-point-behind-deepseek-independent-test-similar-task-cost.htm
tags:
- Mistral
- Nvidia
- Mistral 5
- DeepSeek
- open-weight
- Artificial Analysis
relatedSlugs:
- 2026-11-15-cohere-finding-shows-self-hosted-open-weight-models-still-ne-zh
- 2026-11-16-hugging-face-and-openrouter-join-forces-to-make-open-weight-zh
- 2026-11-18-microsoft-mai-code-2-ignite-models-zh
---

Mistral 官方圖表上，Mistral 5 Flash 在 Artificial Analysis 智慧指數拿到 40.4 分，DeepSeek 最新模型是 40.6 分。Artificial Analysis 同一天公布獨立評測結果：Flash 40 分、DeepSeek V4.1 Flash 1214 拿 41 分。Tech Times 指出，獨立評測的整數分數和 Mistral 自家的比較結果一致。更值得看的是每項任務的成本：Flash 0.83 美元，DeepSeek 0.86 美元。

Tech Times 算下來，每項任務只差 3 美分，稱不上價差。

## 這次推出了什麼

Mistral 在 12 月 17 日推出兩款和 Nvidia 合作開發的開放權重預覽模型。Nano 總參數 950 億，啟用 70 億；Flash 總參數 4,220 億，啟用 240 億。兩款都能輸入文字和圖片，上下文視窗達 100 萬 token。預訓練由 Mistral 和 Nvidia 的 Nemotron 團隊合作完成，後訓練則由 Mistral 自己負責。

價格方面，Flash 每百萬 token 輸入 0.21 美元、快取輸入 0.025 美元、輸出 0.60 美元；Nano 每一項都是一半。權重可以從 Hugging Face 下載，也能透過 OpenRouter 和 Mistral 平台使用。

Mistral 說 Nano 用一張 Nvidia Hopper GPU 就能跑。Flash 就沒那麼輕鬆了：權重檔大約 258 GB，官方列出的硬體是 8 張 H100、4 張 H200 或 2 張 Blackwell GPU。這是混合專家（MoE）架構的取捨：每個 token 的運算量看啟用參數，記憶體卻得把全部參數都放進去。

## 獨立數據和官方說法的落差

Artificial Analysis 把 Flash 排在開放權重模型第 3 名、Nano 第 5 名，並指出 Flash 是中國以外得分最高的開放權重模型。Nano 拿 36 分，每項任務成本 0.48 美元。Artificial Analysis 認為它和 Claude Haiku 5.5 程度相近，而 Haiku 每項任務要 1.87 美元。我覺得這組對比，是整次發表裡最有說服力的性價比賣點。

在程式代理（coding agent）任務上，Mistral 自家圖表和獨立測試給出的結論並不一致。在 Artificial Analysis 的 Coding Agent Index 上，Flash 43 分，DeepSeek 49 分；Terminal-Bench 4.1 則是 47% 對 54%。Mistral 自家圖表在困難的代理任務上卻是相反結果，Flash 72.1%、DeepSeek 59.3%。Mistral 還把 200 個沒有用來訓練的已合併 PR 做成內部測驗，Flash 解出 77%，Mistral Large 4 是 60%。根據目前的獨立測試，程式代理任務仍由 DeepSeek 領先。

獨立資安評測的結果則對 Flash 較有利。Flash 在 Artificial Analysis 的 Cyber Index 拿 65 分，贏過各拿 64 分的 Nano 和 Kimi K3.1 Pro；每項任務成本 0.60 美元，Kimi 則要 2.81 美元。

## 安全與主權論述，禁得起檢驗嗎

Mistral 說這是它目前最安全的模型，在多項基準測試中拒絕了 97.7% 到 100% 的惡意資安請求。問題是，拒絕行為是訓練出來的，而權重人人都能下載。Atomic Agent 在發布當天就數到 6 個已經被「去拒絕化」（abliterated）的 Nano 版本。其中 3 個的作者聲稱，100 個有害提示裡最多只有 5 個被拒絕，這些說法還沒有經過獨立查證。Mistral 表示，外部紅隊測試結果預計 1 月初公布。

主權論述也有類似的缺口。Mistral 主打讓資安團隊在自己的硬體上跑模型，不必擔心 API 供應商調價、限制使用地區或中止服務。據 Pivot News 轉述 TechCrunch 的報導，Mistral 科學副總裁 Pierre Stock 表示，公司的目標是「在 2027 年前以我們自己的方式主導前沿的步調」。但 Mistral 列出的部署配置全都用 Nvidia GPU，Nvidia 也參與了 Mistral 的 D 輪融資。權重可以放在自己的機房，晶片卻還是得靠美國廠商。

授權也是一大問題。這是修改版的 MIT 授權：企業集團營收在任何連續 12 個月內超過 10 億美元，或是把模型當成服務、讓第三方取得推論或後訓練的使用權限，都要另外和 Mistral 簽約。據 Atomic Agent 的摘要，不對第三方開放模型的短期內部測試、評估和基準測試可以豁免。根據 TechTimes，DeepSeek 的 V4.1-Flash 採用的是標準 MIT 授權。Tech Times 也提到，這些條款可能讓 Mistral 5 難以適用歐盟 AI 規範中的開源豁免，不過目前還沒有監管機關做出判定。

## 基礎模型到底從哪來

Mistral 在 Hugging Face 的模型卡上說，Flash 是「從零開始預訓練、沒有基礎模型」，訓練資料 91.31% 來自 Mistral、8.69% 來自 Nvidia。但根據 orcarouter 的描述，Nvidia 的貼文說這些模型是以 Nemotron 4 基礎模型訓練的。The New Stack 也報導過，Nemotron 4 Super 總參數 4,220 億、啟用 240 億，和 Flash 一模一樣。規格相同不代表同一個模型來源，但採購方最好直接問兩家公司：拿到的究竟是哪個基礎模型？又適用哪一份授權？

## 值得關注

- Mistral 預計 1 月初出爐的外部紅隊測試結果。
- 工具支援：截至 12 月 17 日，主線 llama.cpp 還無法載入這兩款模型，相關支援只停在 2 個草稿 PR；Ollama 和 LM Studio 也還沒上架。
- 正式版的推出時間：Mistral 還沒給日期，只說後續會再改進。
- Mistral 或 Nvidia 會不會出面說清楚 Flash 和 Nemotron 4 Super 的關係；Nvidia 表示 Nemotron 4 Super 預計 2027 年初推出。

---

*本文由 AI 依本頁列出的來源撰寫；文中的數字、人名與引言在發佈前已由程式逐一對照來源。*
