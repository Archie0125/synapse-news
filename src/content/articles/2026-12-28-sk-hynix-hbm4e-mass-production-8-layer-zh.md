---
title: SK hynix 搶先 Samsung 量產 HBM4E，而且先量產的是 8 層 32GB
summary: SK hynix 宣布全球首家量產 HBM4E，產品是 8 層、32GB、每腳位傳輸速率超過 16 Gbps 的堆疊。量產時程比原訂計畫提前，SK hynix 表示此舉是為了加快客戶驗證；Samsung 則計畫在明年上半年開始量產 HBM4E。
category: hardware
publishedAt: '2026-12-27T23:44:51Z'
lang: zh
type: news
safeForPublic: true
featured: false
trending: false
sources:
- name: The Korea Herald
  url: https://www.koreaherald.com/article/10980844
- name: Seoul Economic Daily
  url: https://en.sedaily.com/business/2026/12/27/sk-hynix-starts-worlds-first-hbm4e-output-targeting-big
- name: Wccftech
  url: https://wccftech.com/sk-hynix-hbm4e-memory-enters-mass-production-8-hi-16-gbps/
tags:
- SK hynix
- HBM4E
- Samsung
- Nvidia
- Rubin Ultra
- memory
- AI chips
relatedSlugs:
- 2026-11-17-nvidia-announces-rubin-hpc-science-focused-server-gpu-to-arr-zh
- 2026-11-20-jedec-previews-ddr6-memory-standard-2-35x-more-bandwidth-44-zh
- 2026-12-27-trump-sign-chip-export-bill-china-countermeasures-zh
---

SK hynix 先拿給客戶看的是 12 層 HBM4E，真正進入量產的卻是容量較小的 8 層 32GB 版本。

## SK hynix 宣布了什麼

SK hynix 週日表示已開始量產 HBM4E。The Korea Herald 轉載 Yonhap 的報導指出，這款 8 層產品是半導體業界第一顆進入量產的 HBM4E。每個堆疊由 8 顆 32 Gb 的 DRAM 晶粒疊成，總容量 32GB。SK hynix 宣稱每腳位傳輸速率超過 16 Gbps，能源效率比上一代 HBM4 高出 20% 以上。

製程方面，SK hynix 用的是第六代 10 奈米級（1c）DRAM 製程、12 奈米基礎晶粒（base die），加上自家的「Advanced MR-MUF」先進封裝。基礎晶粒位於堆疊最底層，負責控制資料傳輸。SK hynix 選擇量產穩定性已經驗證過的 12 奈米製程，效能提升則靠升級設計來取得。我的解讀是，這是降低風險的做法：沿用已知製程、改進設計，而不是同時換新製程又換新標準。

Seoul Economic Daily 報導，Nvidia 下一代 AI 加速器「Rubin Ultra」將採用 HBM4E，而且 SK hynix 把量產時程從原訂計畫往前拉。

## 為什麼先量產 8 層

SK hynix 今年 6 月先把 12 層 48GB 的 HBM4E 樣品送給客戶，同時也在開發 8 層版本，以防市場需求改變。Seoul Economic Daily 指出，大型科技公司的需求集中在 8 層 32GB 產品。該報的解釋是：AI 演算法使用記憶體的效率提高了，大型科技公司又在大規模擴充加速器，所以需求從「單顆容量更大」轉向「拿到更多顆 HBM」。

Wccftech 提出另一種解釋：8 層版本讓客戶更早用上新一代標準，12 層則等製程成熟、良率提升。該站也指出，12 層版本仍規劃用在 scale-up 產品。

## 量產不等於驗證通過

SK hynix 表示，提早量產有助於加快全球客戶的產品驗證。AI Infra 負責人 Justin Kim 表示：「透過提早量產，我們可以向多家全球客戶供應量產等級的產品進行驗證，並加速針對其需求的系統層級最佳化。」 他也表示，公司會和客戶緊密配合，依照客戶的產品上市時程，在對方需要的時候大量供貨。

Wccftech 引述公司說法，稱 SK hynix 在驗證過程中已獲得主要科技客戶的高度肯定。

## Samsung 這條線

這也是一場競賽。Samsung 在 2 月成為業界第一家量產並供應 HBM4 的公司，五月又出貨業界首批 12 層 HBM4E 樣品給主要全球客戶。這比 SK hynix 在 6 月送出 12 層樣品早了一個月。Samsung 在 10 月的法說會上表示，計畫明年上半年開始量產 HBM4E，下半年擴大產量。

所以目前互有領先。Samsung 在 HBM4 和 12 層 HBM4E 樣品上都是第一；SK hynix 則率先量產 HBM4E，而且根據 Seoul Economic Daily 的報導，規格正好是大型科技公司現在要的。SK hynix 自己也說，接下來計畫同時擴大 8 層和 12 層標準 HBM4E 的供貨，並加速開發針對各客戶加速器的客製化 HBM。

開發部門負責人 Cha Seon-Yong 則談領導地位：「我們會持續突破技術極限，主動推出兼具效能、品質與可量產性的產品，進一步鞏固我們在 AI 記憶體的領導地位。」 不過能不能領先，最後要看驗證結果，而不是新聞稿。

## 值得關注

- Samsung 能否照 10 月的說法，在明年上半年開始量產 HBM4E。
- 有沒有客戶公開確認通過 SK hynix 8 層 HBM4E 的驗證；提早量產本來就是為了加快這一步。
- Seoul Economic Daily 指 Nvidia 的 Rubin Ultra 將採用 HBM4E，實際會用哪一種堆疊規格。
- 12 層標準 HBM4E 和首批客製化 HBM 什麼時候從計畫變成實際出貨。

---

*本文由 AI 依本頁列出的來源撰寫；文中的數字、人名與引言在發佈前已由程式逐一對照來源。*
