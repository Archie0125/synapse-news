---
category: hardware
faqs:
- answer: Venice 的 CPU 小晶片與 I/O 晶粒之間頻寬達到約 1.6 TB/s，上一代還不到 700 GB/s。AMD 表示，如果用傳統封裝搬運這麼多資料，會吃掉整顆晶片約
    10–15% 的功耗預算。
  question: AMD 為什麼讓 EPYC Venice 改用 2.5D 封裝？
- answer: Venice 採用 2.5D 封裝，把 I/O 晶粒拆成兩顆，CPU 小晶片（CCD）最多到 32 核心，並推出 SP7 和 SP8 兩種平台。
  question: AMD Venice 在設計上有哪些主要改變？
- answer: 這代表小晶片之間搬資料的能耗，已經成為伺服器晶片設計的主要限制。高頻寬的資料中心處理器，未來很可能都會以先進封裝為標準。
  question: Venice 對未來的伺服器 CPU 有什麼意義？
featured: false
lang: zh
publishedAt: '2026-11-16T20:32:28+00:00'
relatedSlugs: []
safeForPublic: true
noindex: true
sources:
- name: AnandTech / Chips and Cheese
  url: https://chipsandcheese.com/p/talking-venice-with-mahesh-subramony
summary: AMD 在 Venice 上改採 2.5D 封裝，說明了晶片間的資料搬移如今已和運算本身同等重要，傳統封裝技術也已觸及極限。
tags:
- hardware
- industry
title: AMD In-Depth：與 Mahesh Subramony 深入聊 Venice
trending: false
type: news
---

AMD 在 Venice 上改採 2.5D 封裝，說明了晶片間的資料搬移如今已和運算本身同等重要，傳統封裝技術也已觸及極限。

## 重點

- Venice 是 AMD 第一款採用 2.5D 先進封裝的 EPYC 伺服器處理器。
- CPU 小晶片（CCD）與 I/O 晶粒之間的頻寬，從不到 700 GB/s 提高到約 1.6 TB/s。
- AMD 表示，如果沿用傳統封裝，光是傳輸資料就會用掉 SoC 約 10–15% 的功耗預算。
- I/O 晶粒拆成兩顆，CCD 擴大到 32 核心，平台也分成 SP7 和 SP8 兩種，各有取捨。
- 在資料中心，互連效率正變得和核心數一樣，是決定競爭力的關鍵。

## 為什麼值得注意

搬資料就要吃掉 15% 的功耗時，封裝已經不是後段的小事，而是架構本身。CPU 大戰現在比的是誰的管線鋪得好。

## 資料來源

- [AnandTech / Chips and Cheese](https://chipsandcheese.com/p/talking-venice-with-mahesh-subramony)