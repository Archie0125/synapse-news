---
category: hardware
faqs:
- answer: Bandwidth between Venice's CPU chiplets and its I/O die rises to about 1.6
    TB/s, up from under 700 GB/s in the previous generation. AMD says moving that
    much data with conventional packaging would have consumed roughly 10–15% of the
    chip's power budget.
  question: Why did AMD move EPYC Venice to 2.5D packaging?
- answer: Venice uses 2.5D packaging, splits the I/O die into two pieces, scales CPU
    chiplets (CCDs) up to 32 cores, and comes in two platforms, SP7 and SP8.
  question: What are the main design changes in AMD Venice?
- answer: It suggests that the energy cost of moving data between chiplets is now
    a main constraint on server chip design. Advanced packaging is likely to become
    standard for high-bandwidth data center processors.
  question: What does Venice signal for future server CPUs?
featured: false
lang: en
publishedAt: '2026-11-16T20:32:28+00:00'
relatedSlugs: []
safeForPublic: true
noindex: true
sources:
- name: AnandTech / Chips and Cheese
  url: https://chipsandcheese.com/p/talking-venice-with-mahesh-subramony
summary: AMD's move to 2.5D packaging for Venice shows that moving data between chiplets
  now costs as much attention as compute, and the old ways of packaging chips have
  hit their limit.
tags:
- hardware
- industry
title: Talking Venice with Mahesh Subramony at AMD In-Depth
trending: false
type: news
---

AMD's move to 2.5D packaging for Venice shows that moving data between chiplets now costs as much attention as compute, and the old ways of packaging chips have hit their limit.

## Key points

- Venice is AMD's first EPYC server CPU to use 2.5D advanced packaging.
- Bandwidth between the CPU chiplets (CCDs) and the I/O die rises from under 700 GB/s to about 1.6 TB/s.
- AMD says conventional packaging would have spent roughly 10–15% of the SoC power budget just moving bits.
- The I/O die is now split in two, CCDs scale up to 32 cores, and AMD offers separate SP7 and SP8 platforms, which adds design tradeoffs.
- For data centers, interconnect efficiency is becoming as important a competitive factor as core count.

## Why it matters

When moving bits would eat 15% of your power budget, packaging is no longer a back-end detail. It has become the architecture, and the CPU fight is now about plumbing.

## Sources

- [AnandTech / Chips and Cheese](https://chipsandcheese.com/p/talking-venice-with-mahesh-subramony)