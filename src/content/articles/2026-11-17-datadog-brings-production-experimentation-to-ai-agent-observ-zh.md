---
category: developer-tools
faqs:
- answer: Datadog 推出 Online Experiments，把真實的正式環境流量隨機分配給 AI 代理的原版與修改版，並同時比較評測分數、延遲、Token
    用量、成本和錯誤率。
  question: Datadog 在 Agent Observability 平台新增了什麼？
- answer: 離線評測的可靠程度取決於資料集和評分標準。新的使用流程、意外的請求和工具回應的變化，都可能暴露預設測試案例沒涵蓋到的弱點。
  question: 為什麼離線評測對 AI 代理來說不夠？
- answer: 團隊需要足夠的流量才能得出有統計意義的比較，也要有保護措施，避免較差的版本影響使用者。正式環境中發現的問題也應該補回離線評測資料集。
  question: 團隊採用這種做法時要注意什麼？
featured: false
lang: zh
publishedAt: '2026-11-17T12:00:00+00:00'
relatedSlugs: []
safeForPublic: true
noindex: true
sources:
- name: InfoQ
  url: https://www.infoq.com/news/2026/11/datadog-ai-agent-observability/?utm_campaign=infoq_content&utm_source=infoq&utm_medium=feed&utm_term=global
summary: Datadog 終於正視 Agent 開發者早已心知肚明的事：離線評測無法反映真實流量，唯有在正式環境中進行 A/B 測試，才是真正經得起考驗的驗證方式。
tags:
- developer-tools
- ai-ml
title: Datadog 將正式環境實驗導入 AI Agent 可觀測性
trending: false
type: news
---

Datadog 終於正視 Agent 開發者早已心知肚明的事：離線評測無法反映真實流量，唯有在正式環境中進行 A/B 測試，才是真正經得起考驗的驗證方式。

## 重點

- Datadog 在 Agent Observability 平台新增 Online Experiments 功能。
- 團隊可以把正式環境流量隨機分配給原版代理和修改後的版本做比較。
- 工具結合評測分數與延遲、Token 用量、成本和錯誤率，並附上執行追蹤紀錄。
- 它針對的是常見問題：提示詞、模型或工具的修改通過了離線測試，卻在真實使用者請求下出錯。
- 正式環境中發現的問題可以轉成新的離線測試案例，逐步改善評測資料集。

## 為什麼值得注意

AI 代理的評測分數只是對表現的猜測，正式環境流量才是真正的考試。Datadog 賭的是，團隊願意花錢在使用者發現之前先找出落差。

## 資料來源

- [InfoQ](https://www.infoq.com/news/2026/11/datadog-ai-agent-observability/?utm_campaign=infoq_content&utm_source=infoq&utm_medium=feed&utm_term=global)