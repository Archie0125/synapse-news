---
category: developer-tools
faqs:
- answer: Uber 把 Go 的 sync.Map 換成以 RWMutex 保護的一般 map[string]string，並改用混合架構：key 和常用值留在記憶體，其餘的值存到磁碟。兩項改動合起來，讓初始記憶體用量下降超過九成。
  question: Uber 對翻譯快取做了哪些改動？
- answer: sync.Map 會替每筆資料建立多個物件和指標，加重垃圾回收的負擔。這個工作負載以讀取為主、很少更新，也不會刪除個別項目，用讀寫鎖保護的簡單
    map 反而更合適。換掉之後，受影響服務的 CPU 使用率改善超過三成。
  question: 為什麼 sync.Map 不適合這個場景？
- answer: 根據 Uber 的說法，不會。新快取每秒處理數百萬次翻譯請求，cache miss 的 p99 延遲仍低於 1 毫秒，命中率維持在 99.9%
    以上。
  question: 把資料放到磁碟會不會拖慢速度？
featured: false
lang: zh
publishedAt: '2026-11-20T14:38:00+00:00'
relatedSlugs: []
safeForPublic: true
noindex: true
sources:
- name: InfoQ
  url: https://www.infoq.com/news/2026/11/uber-go-translation-cache/?utm_campaign=infoq_content&utm_source=infoq&utm_medium=feed&utm_term=global
summary: Uber 能省下 90% 記憶體，靠的不是什麼黑科技，而是扎實的基本功：先做效能分析，把花俏的並行 map 換成普通 map，再把冷資料移到磁碟上。
tags:
- developer-tools
- industry
title: Uber 翻譯快取記憶體用量最多砍九成，P99 延遲仍壓在 1 毫秒以下
trending: false
type: news
---

Uber 能省下 90% 記憶體，靠的不是什麼黑科技，而是扎實的基本功：先做效能分析，把花俏的並行 map 換成普通 map，再把冷資料移到磁碟上。

## 重點

- Uber 重新設計以 Go 撰寫的翻譯快取，初始記憶體用量降低九成以上，cache miss 的 p99 延遲仍低於 1 毫秒，命中率維持在 99.9% 以上。
- 記憶體 profiling 發現，部分服務的垃圾回收（GC）吃掉超過兩成 CPU，而翻譯資料約占所有配置物件的七成。
- 把 sync.Map 換成用 RWMutex 保護的一般 map[string]string 後，物件配置大幅減少，受影響服務的 CPU 使用率改善超過三成。
- 每個服務其實只用到兩、三百萬個 key 中的一小部分，所以新架構把 key 和熱門值留在記憶體，其餘的值放到磁碟。
- 舊的刷新機制會先在背景建好整份新快取再原子替換，期間兩份資料同時占用記憶體，導致部分服務 OOM。這是讀多寫少系統很常見的陷阱。

## 為什麼值得注意

Uber 省下九成記憶體，靠的不是換資料庫，而是認真看 profiler，承認 sync.Map 用錯地方。多數「規模問題」，其實是沒量測清楚的問題換了件衣服。

## 資料來源

- [InfoQ](https://www.infoq.com/news/2026/11/uber-go-translation-cache/?utm_campaign=infoq_content&utm_source=infoq&utm_medium=feed&utm_term=global)