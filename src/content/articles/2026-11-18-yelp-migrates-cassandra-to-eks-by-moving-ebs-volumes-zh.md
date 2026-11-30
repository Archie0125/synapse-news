---
category: developer-tools
faqs:
- answer: Yelp 先在 EKS 建立指向既有 EBS volume ID 的 PersistentVolume 與 claim，再逐一刪除舊叢集的 pod，讓
    EKS 上對應的 pod 接手同一顆磁碟。每個節點都帶著相同的資料與 token range 重新加入 Cassandra ring。
  question: Yelp 如何在不複製資料的情況下把 Cassandra 遷到 EKS？
- answer: Yelp 遷移了約 90 個正式環境 Cassandra 叢集，客戶零停機、資料零遺失。最大的 54 個 pod 使用者資料叢集，全程約 12
    小時。
  question: 這次遷移規模有多大？
- answer: 一般做法是在新叢集加節點再串流資料，會暫時需要雙倍運算資源，還要負擔資料傳輸費用。以 Yelp 最大的叢集來說，光是串流就可能花上數週。
  question: 為什麼不用一般做法？
featured: false
lang: zh
publishedAt: '2026-11-18T09:00:00+00:00'
relatedSlugs: []
safeForPublic: true
noindex: true
sources:
- name: InfoQ
  url: https://www.infoq.com/news/2026/11/kubernetes-cassandra-eks/?utm_campaign=infoq_content&utm_source=infoq&utm_medium=feed&utm_term=global
summary: Yelp 這次的 Cassandra 遷移，示範了讀懂抽象層的重要：PersistentVolume 說穿了只是一個指標，因此 Yelp 選擇搬動指標，而不是複製資料。
tags:
- developer-tools
- industry
title: Yelp 直接搬移 EBS 磁碟區，將 Cassandra 遷移至 EKS
trending: false
type: news
---

Yelp 這次的 Cassandra 遷移，示範了讀懂抽象層的重要：PersistentVolume 說穿了只是一個指標，因此 Yelp 選擇搬動指標，而不是複製資料。

## 重點

- Yelp 將約 90 個正式環境 Cassandra 叢集從自建 Kubernetes 遷到 Amazon EKS，客戶零停機、資料零遺失。
- 「Rolling PV Transplant」做法是先在 EKS 建立指向既有 EBS volume ID 的 PV 與 PVC，再逐一搬移 pod。
- 能這樣做，是因為 EBS volume 綁定的是可用區域，而非 Kubernetes 叢集。
- 最大的 54 個 pod 叢集約 12 小時完成，若以串流複製資料可能要花上數週。
- 此法省下了雙倍運算資源與資料傳輸成本，靠 Cassandra 的複寫機制撐過每個節點短暫離線。

## 為什麼值得注意

Kubernetes 本身沒有跨叢集搬 StatefulSet 的方法。Yelp 發現磁碟根本不在乎自己屬於哪個叢集，就把數週的資料串流縮成 12 小時。

## 資料來源

- [InfoQ](https://www.infoq.com/news/2026/11/kubernetes-cassandra-eks/?utm_campaign=infoq_content&utm_source=infoq&utm_medium=feed&utm_term=global)