---
title: Google Says an Attacker Copied Code From 2 Gemini 4 Models Over Christmas. Its Disclosures Say Nothing About Weights
summary: Alphabet's 8-K says an attacker used a vulnerability involving an employee credential to copy code from versions of Gemini 4 Hydrogen and Carbon out of a standalone test environment on December 24 and 25, but Google hasn't said how much was taken or whether model weights were part of it.
category: ai-ml
publishedAt: '2026-12-30T23:08:34Z'
lang: en
type: news
safeForPublic: true
featured: false
trending: false
sources:
- name: sec.gov
  url: https://www.sec.gov/Archives/edgar/data/0001652044/000165204426000091/goog-20261224.htm
- name: Notebookcheck
  url: https://www.notebookcheck.net/Google-confirms-attacker-stole-Gemini-4-Hydrogen-and-more.1491881.0.html
- name: Ultrathink
  url: https://ultrathink.ai/news/google-gemini-4-code-stolen-christmas-testing-environment
tags:
- Google
- Alphabet
- Gemini 4 Carbon
- Gemini 4 Hydrogen
- cybersecurity
- SEC 8-K
- distillation
relatedSlugs:
- 2026-12-19-four-states-sue-ai-labs-high-risk-models-en
- 2026-12-18-palo-alto-networks-acquires-clutch-security-en
- 2026-11-24-crowdstrike-buys-zscaler-network-security-en
---

Alphabet filed its 8-K with the SEC on December 29. It reports the incident under Item 1.05, the 8-K section for material cybersecurity incidents, and it calls the 2 Gemini 4 models whose code was copied "widely available".

## What the filing says

On December 24 and 25, an attacker got into a "standalone cloud testing environment" at Google that hosted Gemini models. The way in was a vulnerability involving an employee credential, and the attacker walked away with copied code from versions of both Gemini 4 Hydrogen and Gemini 4 Carbon.

Google's security teams cut off the attacker's access to the environment. The company says it found no evidence anyone tampered with the models, no sign of insider involvement, and no sign of unauthorized access to customer, user or training data. It also says it has seen no indication the attacker got to its other models, including next-generation ones it hasn't released, and that its products and operations are running normally. Google says it is cooperating with law enforcement on the investigation and on finding out who the attacker is.

The filing carries the signature of Kent Walker, Alphabet's corporate secretary. That same day, the Google blog carried a matching account from Heather Adkins, who is Google's vice president of security engineering, and Chris Betz, Google Cloud's chief information security officer. Neither statement asks Gemini users to take any action.

## Two recently released Gemini 4 models

Carbon opened on November 10 to paying developers, enterprises and Google AI Ultra subscribers, and Google called it its strongest model, built around cybersecurity and agentic tasks that run over long periods. Hydrogen arrived on November 12 as the quicker choice for everyday coding and agentic work, and it also runs in the Gemini app and Google Search.

The BBC reported, according to Ultrathink, that both models came out in November and that their code was kept secret. Ultrathink notes that this is the BBC's description, not wording from the 8-K.

## The missing word is "weights"

The disclosures don't say how much code left, don't identify which versions were hit, and don't explain how the credential flaw worked. They don't mention model weights either, the trained values an AI model needs to run, so there's no way to tell from them whether the attacker could get a functioning Hydrogen or Carbon running. They also don't name the attacker or say whether the copies have been recovered.

## The distillation backdrop

Google says this kind of thing isn't new. It says it has run into several efforts to access, distill or steal AI model code, aimed at Google and at other companies alike. Distillation means training one model on another model's output. Its stated defenses are automated detection, anti-distillation sampling and fast action against accounts, and it intends to pass threat intelligence to the rest of the industry.

This intrusion came through an employee credential into a test environment, which is a different kind of failure. Google hasn't explained how that credential vulnerability actually worked.

## The case for calm

Google's best argument is its list of reassurances: no sign of unauthorized access to customer or training data, no sign of tampering, no indication the unreleased models were reached, and live products still running. CNBC reported that Alphabet shares fell 1.6 percent on December 29, and Ultrathink points out that this is CNBC's market note, not a company disclosure.

Some details are still secondhand. According to the BBC, Google is cooperating with the FBI, which would not comment, while Google's own documents say only "law enforcement". The AP reported Google as saying the theft happened on Christmas Eve and Christmas Day.

## What to Watch

- Whether Google or law enforcement identifies the attacker and describes the credential flaw. Ultrathink says that until then, the Christmas dates and the 2 model names are the confirmed core of the story.
- Any statement on whether model weights were among the copied material, which could help clarify whether someone could run a working Hydrogen or Carbon.
- Whether Google says the copies have been recovered, which neither the 8-K nor the blog post addresses.
- The threat intelligence Google says it plans to share with the wider industry, and whether it says anything about this intrusion.

---

*This article was written by AI from the sources listed on this page. Figures, names and quotes were checked against those sources by software before publishing.*
