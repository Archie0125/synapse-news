---
category: developer-tools
faqs:
- answer: Datadog added Online Experiments, which randomly splits real production
    traffic between a control version and a modified version of an AI agent. It compares
    evaluation scores alongside latency, token usage, cost, and errors.
  question: What did Datadog add to its Agent Observability platform?
- answer: Offline evaluations are only as good as their datasets and scoring criteria.
    New user workflows, unexpected requests, and changing tool responses can expose
    weaknesses that predefined test cases never covered.
  question: Why aren't offline evaluations enough for AI agents?
- answer: Teams need enough traffic for statistically meaningful comparisons and safeguards
    so a weaker variant doesn't harm users. Production findings should also be fed
    back into offline evaluation datasets.
  question: What should teams watch for with this approach?
featured: false
lang: en
publishedAt: '2026-11-17T12:00:00+00:00'
relatedSlugs: []
safeForPublic: true
noindex: true
sources:
- name: InfoQ
  url: https://www.infoq.com/news/2026/11/datadog-ai-agent-observability/?utm_campaign=infoq_content&utm_source=infoq&utm_medium=feed&utm_term=global
summary: 'Datadog is admitting what agent builders already know: offline evals don''t
  reflect real traffic, and A/B testing in production is the only check that holds
  up.'
tags:
- developer-tools
- ai-ml
title: Datadog Brings Production Experimentation to AI Agent Observability
trending: false
type: news
---

Datadog is admitting what agent builders already know: offline evals don't reflect real traffic, and A/B testing in production is the only check that holds up.

## Key points

- Datadog added Online Experiments to its Agent Observability platform.
- Teams can randomly split production traffic between a control agent and a modified version.
- The tool combines evaluation scores with latency, token use, cost, and error rates, alongside execution traces.
- It targets a common failure: changes to prompts, models, or tools that pass offline tests but break on real user requests.
- Production findings can be turned into new offline test cases, gradually improving eval datasets.

## Why it matters

Your agent's eval score is a guess about how it will do, and production traffic is the actual test. Datadog is betting teams will pay to find out the difference before users do.

## Sources

- [InfoQ](https://www.infoq.com/news/2026/11/datadog-ai-agent-observability/?utm_campaign=infoq_content&utm_source=infoq&utm_medium=feed&utm_term=global)