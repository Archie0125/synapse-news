---
category: ai-ml
faqs:
- answer: OpenAI 提議用困惑度（等同交叉熵損失）作為共同指標，比較各家人工智慧開發者的預訓練進展，並作為共同安全標準的參考。第一步，它先公開了自家的內部困惑度數據。
  question: OpenAI 在〈Perplexity and Intelligence〉裡提議了什麼？
- answer: OpenAI 承認，公開困惑度會讓對手更看清它的實力。但它認為，盡快為前沿人工智慧建立全產業共同的安全節奏機制更重要，這點代價值得。
  question: OpenAI 為什麼願意公開對競爭對手有利的數據？
- answer: 困惑度衡量的是預訓練模型預測資料的準確度，但微調或強化學習之後才出現的能力，不一定會反映在這個數字上。跨實驗室比較也需要先統一評估資料集和 tokenization
    方式。
  question: 困惑度當作安全指標有什麼限制？
featured: false
lang: zh
publishedAt: '2026-11-22T00:00:00+00:00'
relatedSlugs: []
safeForPublic: true
noindex: true
sources:
- name: OpenAI Blog
  url: https://openai.com/index/perplexity-and-intelligence
summary: OpenAI 公開內部困惑度（perplexity）數據，是少見的透明之舉；但單一損失指標能否成為全產業安全節奏的依據，仍大有疑問。
tags:
- ai-ml
- policy
- industry
title: 困惑度與智慧
trending: false
type: news
---

OpenAI 公開內部困惑度（perplexity）數據，是少見的透明之舉；但單一損失指標能否成為全產業安全節奏的依據，仍大有疑問。

## 重點

- OpenAI 主張，現代人工智慧的能力主要來自在大量資料上預訓練一個壓縮器（也就是預測器）。
- 文章提議把困惑度（等同交叉熵損失）當作共同指標，用來比較各家模型開發者，並作為共同安全標準的依據。
- OpenAI 公開了內部的預訓練困惑度數據，也承認這會讓競爭對手更清楚自己的實力。
- 公開的理由，是為各實驗室調控前沿模型開發節奏建立共同的科學基礎。
- 還有幾個未解問題：困惑度受評估資料和 tokenizer 影響，也沒辦法直接反映後訓練能激發出多少能力。

## 為什麼值得注意

OpenAI 賭的是：安全節奏需要一塊共同的計分板，而且先把自己的分數攤出來。這步很聰明，但一條損失曲線看不出強化學習之後會激發出什麼能力。

## 資料來源

- [OpenAI Blog](https://openai.com/index/perplexity-and-intelligence)