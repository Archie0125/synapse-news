---
title: AWS Greenlight Wants Agent Rules That Agents Can't Talk Their Way Around
summary: 'AWS has put Greenlight into preview: you write an AI agent''s rules in plain language, and automated reasoning turns them into deterministic guardrails as part of a wider set of agent controls unveiled at re:Invent 2026.'
category: ai-ml
publishedAt: '2026-12-01T23:06:03Z'
lang: en
type: news
safeForPublic: true
featured: false
trending: false
sources:
- name: IT Pro
  url: https://www.itpro.com/it-infrastructure/live/aws-re-invent-2026-all-the-news-updates-and-announcements-from-the-day-one-keynote
- name: About Amazon
  url: https://www.aboutamazon.com/news/aws/aws-re-invent-2026-ai-news-updates
tags:
- AWS
- AWS Greenlight
- re:Invent 2026
- AI agents
- automated reasoning
- agent security
relatedSlugs:
- 2026-11-17-datadog-brings-production-experimentation-to-ai-agent-observ-en
- 2026-11-15-cohere-finding-shows-self-hosted-open-weight-models-still-ne-en
---

AWS announced infrastructure updates and introduced its open-weight Amazon Ergo model on day one of re:Invent, and Garman's keynote also pointed to AWS Quick, the productivity suite announced before the conference. To me, the boldest promise was about rules. AWS says the rules you set for an AI agent can be written in plain language, converted by automated reasoning into deterministic rules, and then followed every time. That is the pitch for AWS Greenlight, which AWS announced in preview.

## What Greenlight does

AWS calls Greenlight a "first-of-its-kind" automated reasoning service, built to keep agents on task and inside their limits so companies can hand them their most complex work. Organisations write the rules their agents must follow in natural language, and Greenlight converts them into deterministic rules.

CEO Matt Garman described how it works in his keynote at the Venetian in Las Vegas. He said Greenlight "starts with a set of baselines rules to prevent things like data sharing or privilege escalation". It then reads a company's business data, processes, standard operating procedures and security policies, and "it will use those to recommend the right set of additional rules for your specific application".

So the default is not a blank policy file. Greenlight starts with baseline rules and then suggests more based on how the business already works.

## Why "deterministic" is the key word

AWS says its broader "trust in depth" approach includes rules an agent cannot get around, backed by automated reasoning that uses mathematical proof to guarantee the agent stays within its limits. My read is that this is the real product. The alternative is asking a model to police itself.

Garman also explained why he thinks this matters now. He said security has shifted a great deal in the past nine months, beginning when Claude Mythos launched. He called agents AWS's new "super users" and said "They break traffic patterns that our existing systems were just never built for". AWS's own write-up says agents already generate most traffic on the public internet.

The adoption numbers point the same way. AWS says tens of thousands of customers use Amazon Bedrock AgentCore, and that their agent deployments on it in the third quarter of 2026 were double the total of the prior three quarters.

## Part of a stack, not a standalone tool

Greenlight came out alongside several other controls that sit around the agent:

- **IAM for Agents** gives every agent and sub-agent its own verifiable identity and credentials.
- **AWS Assurance** is a new service aimed at compliance auditing for agents.
- **Amazon Bedrock Gateway**, in gated preview, sets dollar spending limits per user, group or IAM role. Requests stop before they reach a model once a limit is hit, and every limit change is logged in AWS CloudTrail.
- **AWS Context** is generally available. AWS is making context graphs free to create and store across services including Amazon Aurora, Amazon DynamoDB and Amazon Redshift.

Garman described a principle he calls "Scope". An agent should have "all of the necessary access and tools and systems that it needs to accomplish its task" and nothing more.

To me, the pattern is clear. AWS wants the limits on an agent to live in its infrastructure (identity, budgets, audit trails and now formal rules), not in a prompt. That is a sensible design.

## The catch

First, Greenlight is a preview. Neither source gives pricing, regions or a date for general availability.

Second, "first-of-its-kind" and "followed every time" are AWS's own claims, made in AWS's own announcement. Neither source includes any independent testing.

Third, and I think this is the strongest objection, AWS says the proof guarantees an agent stays within its limits, and those limits are the rules organisations define. Greenlight turns natural language into formal rules and recommends extra rules based on a company's documents. If the translation is wrong, or the operating procedures are out of date, an agent can follow its rules perfectly and still do the wrong thing.

AWS is also applying automated reasoning outside Greenlight. Its Project C2, which pairs agentic AI with automated reasoning, found more than 800 bugs across 22 popular open source projects.

## What to Watch

- **Greenlight leaving preview.** Neither source lists pricing, regions or a general-availability date.
- **Bedrock Gateway and smart routing.** Both are in gated preview. Watch whether spending limits become a standard part of agent setups.
- **Project C2's rollout.** AWS is opening it to a limited number of customers first and plans to expand as companies are onboarded.
- **AgentCore's next deployment figure.** AWS said agents deployed with AgentCore in the third quarter of 2026 were double the prior three quarters combined; watch how the next deployment figure moves.

---

*This article was written by AI from the sources listed on this page. Figures, names and quotes were checked against those sources by software before publishing.*
