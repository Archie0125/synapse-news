---
title: AWS 推 Greenlight 預覽版：用白話寫規則，讓 AI 代理繞不過去
summary: AWS 在 re:Invent 2026 推出 Greenlight 預覽版。企業用自然語言寫下代理規則，再由自動推理轉成確定性規則；同場還發表了一整組代理控管工具。
category: ai-ml
publishedAt: '2026-12-01T23:06:03Z'
lang: zh
type: news
safeForPublic: true
featured: false
trending: false
sources:
- name: IT Pro
  url: https://www.itpro.com/it-infrastructure/live/aws-re-invent-2026-all-the-news-updates-and-announcements-from-the-day-one-keynote
- name: About Amazon
  url: https://www.aboutamazon.com/news/aws/aws-re-invent-2026-ai-news-updates
tags:
- AWS
- AWS Greenlight
- re:Invent 2026
- AI agents
- automated reasoning
- agent security
relatedSlugs:
- 2026-11-17-datadog-brings-production-experimentation-to-ai-agent-observ-zh
- 2026-11-15-cohere-finding-shows-self-hosted-open-weight-models-still-ne-zh
---

AWS 在 re:Invent 第一天發表了多項基礎設施更新，並推出開放權重模型 Amazon Ergo，Garman 也在主題演講中提到會前已發表的 AWS Quick 生產力套件。我覺得最大膽的承諾跟規則有關。AWS 說，企業可以用自然語言寫下 AI 代理的規則，系統再用自動推理把它們轉成「確定性規則」，而且每次都會被遵守。這就是 AWS Greenlight 的賣點，目前以預覽版形式推出。

## Greenlight 做什麼

AWS 稱 Greenlight 是「首創」的自動推理服務，目標是讓代理守住分寸、不偏離任務，讓企業敢把最複雜的工作交給它。企業用自然語言寫下代理必須遵守的規則，Greenlight 再轉成確定性規則。

AWS 執行長 Matt Garman 在拉斯維加斯 Venetian 飯店的主題演講中說明了運作方式。他說 Greenlight 一開始會有一組基準規則，「用來防止資料分享或權限提升之類的情況」。接著它會掃過企業的業務資料、流程、標準作業程序和資安政策，「並用這些來為你的特定應用建議一套合適的額外規則」。

換句話說，企業不是從一張白紙開始。Greenlight 先給基本防線，再參考公司現有的做法建議更多規則。

## 重點在「確定性」

AWS 把整體做法稱為「縱深信任」（trust in depth），其中包括設定代理無法繞過的規則，並以自動推理為基礎，用數學證明來保證代理不會越界。我認為這才是真正的產品。

Garman 說過去九個月資安局勢變化很大，起點是 Claude Mythos 的推出。他把代理稱為 AWS 服務的新「超級使用者」，還說它們「打破了我們現有系統從來沒設計過要應付的流量模式」。AWS 官方文章也說，公共網路上的流量大多已經來自代理。

採用數字也說明了同一件事。AWS 表示，有數萬家客戶在用 Amazon Bedrock AgentCore；2026 年第三季透過它部署的代理數量，是前三季加總的兩倍。部署成長得這麼快，我認為治理已經不能事後再補。

## 這是一整套工具，不是單一產品

和 Greenlight 一起亮相的，還有幾項圍繞代理的控管工具：

- **IAM for Agents**：每個代理和子代理都會有可驗證的身分和對應憑證。
- **AWS Assurance**：新服務，協助企業做代理相關的合規稽核。
- **Amazon Bedrock Gateway**（限定預覽）：可以按使用者、群組或 IAM 角色設定美元支出上限。額度用完後，請求會在送到模型之前就被擋下；每次調整上限都會記錄在 AWS CloudTrail。
- **AWS Context**：已正式上線。在 Amazon Aurora、Amazon DynamoDB、Amazon Redshift 等服務上建立和儲存 context graph 都免費。

Garman 用「Scope」原則說明背後的想法：要「定義並確保你的代理擁有完成任務所需的一切存取權限、工具與系統」，但不能更多。

## 需要注意的地方

第一，Greenlight 還是預覽版。兩個來源都沒有提到價格、上線區域，或正式上線的時間。

第二，「首創」和「每次都遵守」都是 AWS 在自家公告裡的說法。來源中沒有任何獨立測試。

第三，也是我認為最有力的質疑：數學證明只能保證寫下來的東西。Greenlight 把自然語言轉成形式化規則，還會根據企業文件建議額外規則。如果轉換時理解錯了，或作業程序本身已經過時，代理就算完全照規則走，還是可能做錯事。

AWS 也把自動推理用在 Greenlight 以外的地方。另一個專案 Project C2 結合代理式 AI 和自動推理，在 22 個熱門開源軟體中找出超過 800 個 bug。

## 值得關注

- **Greenlight 何時結束預覽**：兩份來源都未列出價格、開放區域或正式上線日期。
- **Bedrock Gateway 與智慧路由**：兩者目前都是限定預覽，要看支出上限會不會變成代理部署的標準配備。
- **Project C2 的開放進度**：AWS 先開放給少數客戶，計畫隨著企業陸續加入再擴大。
- **AgentCore 的下一個部署數字**：AWS 公布 2026 年第三季透過 AgentCore 部署的代理數是前三季合計的兩倍，下一期可觀察部署量如何變化。

---

*本文由 AI 依本頁列出的來源撰寫；文中的數字、人名與引言在發佈前已由程式逐一對照來源。*
