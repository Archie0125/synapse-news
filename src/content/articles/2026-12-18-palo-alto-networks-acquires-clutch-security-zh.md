---
title: 一台筆電上的 4 個 AI Agent 使用 29 個工具，工具共持有 88 組憑證：Palo Alto Networks 簽約收購 Clutch Security
summary: Palo Alto Networks 已簽約收購專門追蹤 AI Agent 憑證的 Clutch Security。交易預計在其 2027 會計年度第三季完成，Palo Alto 計畫在完成後將 Clutch 併入 Prisma AIRS 與 Idira。
category: industry
publishedAt: '2026-12-17T23:07:01Z'
lang: zh
type: news
safeForPublic: true
featured: false
trending: false
sources:
- name: Palo Alto Networks Blog
  url: https://www.paloaltonetworks.com/blog/ai-security/prisma-airs-clutch-security/
- name: Pulse 2.0
  url: https://pulse2.com/palo-alto-networks-to-acquire-clutch-security-to-secure-ai-agent-identities/
tags:
- Palo Alto Networks
- Clutch Security
- Prisma AIRS
- Idira
- AI agents
- non-human identity
- acquisitions
relatedSlugs:
- 2026-12-02-aws-greenlight-agent-guardrails-preview-zh
- 2026-11-24-crowdstrike-buys-zscaler-network-security-zh
- 2026-11-15-cohere-finding-shows-self-hosted-open-weight-models-still-ne-zh
---

Clutch Security 檢查了一位開發者的筆電，發現上面有 4 個 AI 程式開發 Agent。它們透過 29 個帶憑證的工具運作，這些工具總共握有 88 組不同的憑證，分布在 12 個服務。加起來，這些 Agent 能碰到正式環境資料庫、雲端身分基礎設施、原始碼管理和企業應用程式。

Palo Alto 表示已簽署最終協議收購 Clutch，並稱它是 AI Agent 安全與非人類身分安全領域的先驅。

## 交易內容

依 Pulse 的報導，交易須符合慣例成交條件，預計在 Palo Alto 2027 會計年度第三季完成。Palo Alto 官方部落格和 Pulse 都沒有公布金額。

成交後，Palo Alto 打算把 Clutch 的能力整合進自家 AI 資安平台 Prisma AIRS，以及身分安全平台 Idira。Pulse 指出，Palo Alto 會繼續支援 Clutch 的既有與新客戶，這些客戶也能使用 Prisma AIRS 的原生整合。

Clutch 結束隱身模式時拿到 850 萬美元種子輪，由 Lightspeed Venture Partners 領投，Merlin Ventures 與天使投資人跟投。Palo Alto Networks 表示，Clutch 有超過 100 個整合，涵蓋雲端基礎設施、SaaS、程式碼儲存庫、CI/CD 管線、機密保管庫和開發環境。根據 Pulse，Clutch 的 Identity Lineage Graph 能把每個 Agent、非人類身分和機密（例如 API 金鑰或 token）連回原始出處。這張圖也標出每一項跟哪些人有關、存放和使用在哪裡、能存取哪些資源。

## 這套論述為什麼有說服力

Palo Alto 的整套說法建立在一個區分上：服務帳號照程式碼行事，Agent 則會自己做決定。Agent 的每個動作都要透過服務帳號、API 金鑰或存取 token 執行，所以它碰得到哪些身分，就決定了它能做什麼。

我認為這是整個收購案最有力的地方。Palo Alto 舉了幾種日常狀況：開發者裝了一個新的 Model Context Protocol（MCP）伺服器、業務團隊把 Agent 接上客戶資料庫，或是有人放寬了一個多個流程共用的服務帳號權限。這些變動都可能擴大 Agent 的存取範圍，而 Agent 本身完全沒被動過。

Palo Alto 產品暨技術長 Lee Klarich 表示，目前多數企業難以掌握旗下所有 AI Agent 的運作位置，或看不清這些 Agent 使用哪些身分完成工作。 Clutch 共同創辦人暨執行長 Ofir Har-Chen 則從自己的角度講同一件事：「AI Agent 是透過賦予它們存取權的非人類身分來行動，它們的能動性就是從這裡來的。」

Palo Alto 自己舉的例子很到位：同一個有漏洞的 Agent，只能進開發沙盒和拿著正式環境憑證，風險完全是兩回事。Palo Alto 表示，有了 Clutch 的身分血緣資料，資安團隊將能撤銷外洩的憑證、移除用不到的權限，並替沒人負責的身分指定擁有者。

## 不是單筆交易，是一張購物清單

根據 Pulse，Palo Alto 今年稍早已完成收購 CyberArk，並把身分安全定位為平台的核心支柱。它也已同意收購 Portkey，Portkey 的 AI Gateway 將成為 Prisma AIRS 裡自主 Agent 的控制平面。Palo Alto 現有的 Agent Identity Security 產品，本來就是以 Idira 為底層，並透過 Prisma AIRS AI Gateway 管理。

Clutch 會運用身分情報找出 AI Agent、描繪它們的相依關係並評估資安態勢。這塊市場也不只 Palo Alto 在買，Cisco 已宣布有意收購另一家非人類身分安全公司 Astrix Security。

## 該保留的懷疑

那組筆電數字來自 Clutch 對單一一台機器的觀察，而且是登在收購方的部落格上。它證明問題確實存在，但說明不了問題有多普遍。

Palo Alto 部落格也寫明，文中提到但尚未推出的功能，可能無法如期交付，甚至可能永遠不會推出。前瞻聲明中還點出，這筆交易和其他近期收購案的整合，可能會分散管理層的心力。

## 值得關注

- **成交時程**：交易能否如預期在 Palo Alto 2027 會計年度第三季完成。
- **發現範圍**：Prisma AIRS 是否真的推出部落格描述的 Agent 發現功能，涵蓋端點、雲端環境、SaaS 應用與自架 Agent 框架。
- **Clutch 客戶**：整合之後，對既有與新的獨立客戶的支援能否持續。
- **Cisco 與 Astrix**：Cisco 收購 Astrix Security 的進展，作為處理同一問題的競爭路線。

---

*本文由 AI 依本頁列出的來源撰寫；文中的數字、人名與引言在發佈前已由程式逐一對照來源。*
