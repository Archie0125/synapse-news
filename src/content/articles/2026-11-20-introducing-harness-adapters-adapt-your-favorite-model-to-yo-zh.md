---
category: ai-ml
faqs:
- answer: Harness adapter 是在特定代理 harness 與特定任務分布中，用強化學習訓練出的 LoRA adapter，基礎模型權重保持凍結不動。Hugging
    Face 表示，它能讓模型在該 harness 與任務組合下更準確、更有效率。
  question: 什麼是 harness adapter？
- answer: 在搭配 pi harness 的 Terminal-Bench 2.1 測試中，Qwen3.8-27B 加上強化學習訓練的 LoRA adapter
    後，pass@1 從 39% 提升到 55%，每個任務平均 token 用量也從約 2.9K 降至 1.5K。
  question: Harness adapter 讓 Qwen3.8-27B 進步多少？
- answer: 這證明把中型開源模型調適到自家 harness，可以同時提升準確率並降低推論成本。Hugging Face 也公開了可重複使用的流程，讓團隊在自己的環境中實測。
  question: 這對打造 AI 代理的團隊有什麼意義？
featured: false
lang: zh
publishedAt: '2026-11-20T00:00:00+00:00'
relatedSlugs: []
safeForPublic: true
noindex: true
sources:
- name: Hugging Face Blog
  url: https://huggingface.co/blog/harness-adapters-at-scale
summary: Hugging Face 推出的 harness adapter 顯示，升級 AI Agent 最省錢的方法未必是換更大的模型。只要用一個小型 LoRA，教模型在你的
  harness 裡別再過度思考，就可能達到效果。
tags:
- ai-ml
- open-source
- developer-tools
title: Hugging Face 推出 Harness Adapter：讓你慣用的模型適配自家 Agent 框架，效能更好、成本更低
trending: false
type: news
---

Hugging Face 推出的 harness adapter 顯示，升級 AI Agent 最省錢的方法未必是換更大的模型。只要用一個小型 LoRA，教模型在你的 harness 裡別再過度思考，就可能達到效果。

## 重點

- Hugging Face 為 Qwen3.8-27B 針對三種代理 harness（Pi、OpenCode、Hermes Agent）各自用強化學習訓練一個 LoRA adapter。
- 搭配 pi harness 時，Terminal-Bench 2.1 的 pass@1 從 39% 提升到 55%，每個任務平均 token 從 2.9K 降到 1.5K。
- 進步主要來自模型推理更精簡、工具呼叫更少，而且第一次就做對。
- 核心論點：通用模型追求整體表現，放在特定 harness 與任務上必然有效能浪費。
- 團隊公開了可重複使用的訓練流程，開發者能套用在自己的模型、harness 與任務組合上。

## 為什麼值得注意

不動基礎權重，27B 模型從 39% 拉到 55%，token 還省一半。前沿模型軍備競賽，剛被一招便宜的開源側翼包抄。

## 資料來源

- [Hugging Face Blog](https://huggingface.co/blog/harness-adapters-at-scale)