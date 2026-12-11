---
title: 'Two AI Release Trackers, Two Different Decembers: Did OpenAI Ship GPT-6.3 Astra or Not?'
summary: LLM Gateway lists OpenAI's GPT-6.3 Astra as released on December 11, while BeevR's vendor-verified log says OpenAI shipped no new models between 1 and 11 December, so check the vendor's page before you switch.
category: ai-ml
publishedAt: '2026-12-11T23:06:47Z'
lang: en
type: news
safeForPublic: true
featured: false
trending: false
sources:
- name: BeevR
  url: https://beevr.ai/blog/ai-model-releases-december-2026
- name: LLM Gateway
  url: https://llmgateway.io/timeline
tags:
- OpenAI
- GPT-6.3 Astra
- LLM Gateway
- BeevR
- Amazon Ergo
- model releases
relatedSlugs:
- 2026-11-20-hebbia-sees-improvements-in-financial-research-with-gpt-6-as-en
- 2026-11-18-microsoft-mai-code-2-ignite-models-en
- 2026-11-16-hugging-face-and-openrouter-join-forces-to-make-open-weight-en
---

LLM Gateway's timeline lists GPT-6.3 Astra from OpenAI as its newest model, with a release date of December 11, 2026. BeevR updated its December log the same day, and that log says OpenAI shipped no new models so far this month, covering 1 to 11 December. It also says that as of 11 December, none of the vendors it tracks had posted a model release dated that day.

The trackers disagree on whether OpenAI released GPT-6.3 Astra on December 11. Whatever the reason, if you choose models from a tracker, check the vendor's own page this week before you change anything.

## How each list decides what counts

BeevR only adds a model after confirming it through a source the vendor controls: its changelog, blog, pricing page or model card on Hugging Face. It leaves out rumours, leaked names and newsletter claims. Its count for 1 to 11 December is 18 releases from 8 vendors.

LLM Gateway counts 14 new models in December so far, from 7 providers, and says you can call every one through its single API. It says each entry carries 2 dates: the day the provider released the model and the day the gateway added support for it. It also says it keeps those dates in sync with provider announcements.

To me, those lists answer two different questions. BeevR asks whether the lab itself published the model. Every model on LLM Gateway's December list can be called through its API. Confusion starts in the space between those two questions.

## Where they agree

A good part of the month matches. Google's Gemini Transcribe 1 and Nano Banana 3, and Alibaba's HappyWan and HappyWan Prime, appear on both lists. BeevR dates the transcription model to 10 December and Nano Banana 3 to 8 December. It reads the image model's paid-tier price as $1.50 for every million input tokens and $30 for every million tokens of image output.

## Where they don't

LLM Gateway's past-week list also has Kimi K3.1 Pro Cyber from Moonshot AI and GLM 5.3 Flash Cybersecurity (HeimdaLLM) from Z.AI. It also has 3 "Abliterated" entries, filed under Amazon, Moonshot AI and DeepSeek. BeevR says it couldn't confirm any December release on DeepSeek's or Moonshot's own pages.

BeevR's Amazon release is Ergo, an open-weight coding model announced on 1 December. BeevR took the details from the AWS product page: weights on Hugging Face, released under the Amazon Ergo Open-Weights License. LLM Gateway's entry is "Amazon Ergo Abliterated", model ID ergo-1.0-abliterated, filed under Amazon.

For OpenAI, BeevR says the most recent model change was healthcare model configurations on 24 November. On 11 December, OpenAI shut down gpt-5 along with its mini, nano and pro variants, plus o3 and o3-pro. The replacements it named are gpt-6-luna, gpt-6.1-terra and gpt-6.2-sol. GPT-6.3 Astra isn't one of the replacements BeevR lists.

## How quickly LLM Gateway adds models

BeevR says it plans to update its log daily. LLM Gateway says new flagship models usually show up on its site within 48 hours of the provider's launch.

## So what

BeevR's view is that December so far has brought cheaper and open options, not a new leader at the frontier. It says the urgent work is defensive: find any calls to retired models such as OpenAI's GPT-5 and o3 family, and re-price any Gemini 4 Carbon workloads at $4 / $20. BeevR also suggests storing model IDs in config and running evals ahead of any switch.

## What to Watch

- Whether OpenAI's own pages, or BeevR's next daily update, confirm GPT-6.3 Astra with an 11 December date.
- On 15 December, OpenAI stops accepting new self-serve fine-tuning jobs and Google starts routing gemini-4-argon to Carbon. Muse Ember 1.1 is free until December 15; after that, it costs $0.07 per million input tokens and $0.35 per million output tokens.
- MiniMax says it will publish M4 weights later, which would move it to the open-weight column.

---

*This article was written by AI from the sources listed on this page. Figures, names and quotes were checked against those sources by software before publishing.*
