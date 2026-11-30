---
category: developer-tools
faqs:
- answer: PostgreSQL 19 新增 REPACK 指令，可以回收資料表的閒置空間，也能依索引重排資料。搭配 CONCURRENTLY 選項時不會阻擋讀寫，有機會取代
    VACUUM FULL 和 CLUSTER 的常見用途。
  question: PostgreSQL 19 最大的改變是什麼？
- answer: PostgreSQL 19 推出 pg_plan_advice 與 pg_stash_advice 兩個擴充套件，讓管理者能影響查詢計畫的選擇，並依查詢識別碼套用預先儲存的建議。整個過程不需要修改應用程式碼。
  question: PostgreSQL 19 怎麼處理查詢計畫選錯的問題？
- answer: 邏輯複寫開始支援序列值，而且建立第一個邏輯複寫 slot 時，PostgreSQL 會自動把有效 WAL 等級提高到 logical。新的 WAIT
    FOR LSN 指令讓應用程式等備援節點重播到指定的 WAL 位置後再查詢，達成 read-your-writes 一致性。
  question: PostgreSQL 19 在複寫方面新增了什麼？
featured: false
lang: zh
publishedAt: '2026-11-22T12:54:00+00:00'
relatedSlugs: []
safeForPublic: true
noindex: true
sources:
- name: InfoQ
  url: https://www.infoq.com/news/2026/11/postgresql-19-released/?utm_campaign=infoq_content&utm_source=infoq&utm_medium=feed&utm_term=global
summary: PostgreSQL 19 這次改版不算亮眼，但新增的線上 REPACK 與查詢計畫建議（plan advice）功能，正好解決 DBA 最常遇到的兩大痛點：維護時的停機時間，以及查詢規劃器出乎意料的執行計畫。
tags:
- open-source
- developer-tools
title: PostgreSQL 19 正式釋出：支援線上資料表重整與查詢計畫控制
trending: false
type: news
---

PostgreSQL 19 這次改版不算亮眼，但新增的線上 REPACK 與查詢計畫建議（plan advice）功能，正好解決 DBA 最常遇到的兩大痛點：維護時的停機時間，以及查詢規劃器出乎意料的執行計畫。

## 重點

- 新的 REPACK 指令能回收資料表空間並依索引重排資料，加上 CONCURRENTLY 選項時不會阻擋讀寫。
- pg_plan_advice 和 pg_stash_advice 讓管理者不必改應用程式碼，就能影響查詢計畫的選擇。
- 外鍵檢查經過調整，測試中批次寫入速度快了將近一倍；另外也加入平行索引清理和更有效率的 anti-join。
- 邏輯複寫開始支援序列值，WAIT FOR LSN 則讓備援節點也能做到 read-your-writes 一致性。
- 開發者多了 INSERT ... ON CONFLICT DO SELECT、COPY 的 JSON 輸出，以及更多 SQL/JSON 函式。

## 為什麼值得注意

Postgres 一直用最無聊的方式贏：每一版都少一個讓 DBA 半夜被叫醒的理由。線上 REPACK 可能讓很多高風險的 VACUUM FULL 維護時段走入歷史。

## 資料來源

- [InfoQ](https://www.infoq.com/news/2026/11/postgresql-19-released/?utm_campaign=infoq_content&utm_source=infoq&utm_medium=feed&utm_term=global)