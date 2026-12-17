---
title: 'Palo Alto Networks to Buy Clutch Security: 4 AI Agents, 88 Credentials, 1 Laptop'
summary: Palo Alto Networks has signed a deal to buy Clutch Security, which maps the credentials AI agents actually use, and plans to fold it into Prisma AIRS and Idira once the deal closes, expected in its fiscal third quarter of 2027.
category: industry
publishedAt: '2026-12-17T23:07:01Z'
lang: en
type: news
safeForPublic: true
featured: false
trending: false
sources:
- name: Palo Alto Networks Blog
  url: https://www.paloaltonetworks.com/blog/ai-security/prisma-airs-clutch-security/
- name: Pulse 2.0
  url: https://pulse2.com/palo-alto-networks-to-acquire-clutch-security-to-secure-ai-agent-identities/
tags:
- Palo Alto Networks
- Clutch Security
- Prisma AIRS
- Idira
- AI agents
- non-human identity
- acquisitions
relatedSlugs:
- 2026-12-02-aws-greenlight-agent-guardrails-preview-en
- 2026-11-24-crowdstrike-buys-zscaler-network-security-en
- 2026-11-15-cohere-finding-shows-self-hosted-open-weight-models-still-ne-en
---

Clutch Security looked at the laptop of one developer and found 4 AI coding agents. They worked through 29 credentialed tools, and those tools held 88 distinct credentials across 12 services. Between them, those agents could get into production databases, cloud identity systems, source control and enterprise applications.

Palo Alto says it has signed a definitive agreement to acquire Clutch, which it calls a pioneer in AI agent security and non-human identity security.

## The deal, as announced

Pulse reports that the transaction is expected to close in Palo Alto's fiscal third quarter of 2027, subject to customary closing conditions. Neither the Palo Alto blog nor Pulse gives a price.

After closing, Palo Alto plans to build Clutch's capabilities into Prisma AIRS, its AI security platform, and into Idira, its identity security platform. Pulse says Palo Alto will keep supporting existing and new Clutch customers, who will also be able to use the native Prisma AIRS integration.

Clutch came out of stealth backed by an $8.5 million seed round, which Lightspeed Venture Partners led, and Merlin Ventures and angel investors also took part. Palo Alto Networks says Clutch has more than 100 integrations covering cloud infrastructure, SaaS apps, code repositories, CI/CD pipelines, secrets vaults and developer environments. Pulse describes Clutch's Identity Lineage Graph as tying each agent, non-human identity and secret back to where it came from. The graph also shows who is linked to each item, where it lives and gets used, and what resources it can get to.

## Why the argument works

A service account carries out what its code tells it to, while an agent chooses what to do. Every action an agent takes runs through a service account, an API key or an access token, so the identities an agent can reach set the limits of what it can do.

To me, this is the strongest part of the pitch. Palo Alto gives examples: a developer adds a new Model Context Protocol (MCP) server, a business team hooks an agent up to a customer database, or an owner widens a service account that several workflows share. Any of these can widen what an agent can reach, and nobody has to touch the agent itself. If that's right, approving an agent and giving it a verified identity tells you very little about what it can actually touch.

Lee Klarich, Palo Alto's Chief Product and Technology Officer, said that "most enterprises lack visibility into where all their AI agents are running or which identities they're using to get work done". Clutch co-founder and CEO Ofir Har-Chen made the same point from his side: "AI agents act through the non-human identities that give them access, and that is where their agency comes from".

A vulnerable agent that can only reach a development sandbox is a very different risk from the same agent holding production credentials. Palo Alto says that with Clutch's lineage data, security teams will be able to revoke exposed credentials, strip unused access and give owners to identities that have none.

## A shopping list, not a one-off

According to Pulse, Palo Alto finished buying CyberArk earlier this year and treats identity security as a core platform pillar. It has also agreed to buy Portkey, whose AI Gateway is set to act as a control plane for autonomous agents inside Prisma AIRS. Its existing Agent Identity Security product already runs on Idira and is administered through the Prisma AIRS AI Gateway.

Clutch uses identity intelligence to find AI agents, chart what they depend on and judge their security posture. Cisco has announced its intent to acquire Astrix Security, another non-human identity company.

## The case for scepticism

The laptop numbers come from Clutch's own observation of a single machine, as reported on the buyer's blog. They show the problem exists. They don't show how common it is.

Palo Alto's blog also says that unreleased features it describes may not be delivered when expected, or ever. Its forward-looking statements name the risk of management being distracted by this deal and by the integration of other recent acquisitions.

## What to Watch

- **Closing:** whether the deal closes in Palo Alto's fiscal third quarter of 2027 as expected.
- **Discovery reach:** whether Prisma AIRS actually ships the agent discovery the blog describes, spanning endpoints, cloud and SaaS environments and self-hosted agent frameworks.
- **Clutch customers:** whether support for existing and new standalone customers holds up after integration.
- **Cisco and Astrix:** how Cisco's planned purchase of Astrix Security develops as a competing approach to the same problem.

---

*This article was written by AI from the sources listed on this page. Figures, names and quotes were checked against those sources by software before publishing.*
