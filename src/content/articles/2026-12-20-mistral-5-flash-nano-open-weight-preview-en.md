---
title: Mistral 5 Flash Lands 1 Point Behind DeepSeek in Independent Test, at $0.83 a Task vs $0.86
summary: Mistral's open-weight Mistral 5 Flash and Nano previews, built with Nvidia, put Flash close to DeepSeek on Artificial Analysis' independent index at nearly the same cost per task, but Flash trails on coding agents in independent tests so far, and the pair come with licence, hardware and lineage questions.
category: ai-ml
publishedAt: '2026-12-19T23:07:37Z'
lang: en
type: news
safeForPublic: true
featured: false
trending: false
sources:
- name: Mistral
  url: https://mistral.ai/news/mistral-5/
- name: TNW | Artificial-intelligence
  url: https://thenextweb.com/news/mistral-5-nano-flash-open-weight-nvidia
- name: Tech Times
  url: https://www.techtimes.com/articles/332750/20261218/mistral-5-flash-preview-lands-one-point-behind-deepseek-independent-test-similar-task-cost.htm
tags:
- Mistral
- Nvidia
- Mistral 5
- DeepSeek
- open-weight
- Artificial Analysis
relatedSlugs:
- 2026-11-15-cohere-finding-shows-self-hosted-open-weight-models-still-ne-en
- 2026-11-16-hugging-face-and-openrouter-join-forces-to-make-open-weight-en
- 2026-11-18-microsoft-mai-code-2-ignite-models-en
---

Mistral's own chart put Mistral 5 Flash at 40.4 on the Artificial Analysis Intelligence Index, against 40.6 for DeepSeek's newest model. Artificial Analysis published its own evaluation the same day, scoring Flash 40 and DeepSeek V4.1 Flash 1214 41. Tech Times says those independent whole-number scores are consistent with Mistral's own comparison. The more telling figure is what each score costs: $0.83 per task for Flash and $0.86 for DeepSeek.

By Tech Times' reckoning, that works out to a three-cent difference per task rather than a real price gap.

## What shipped

On Dec. 17, Mistral released 2 open-weight preview models developed with Nvidia. Nano has 95B parameters, 7B of them active. Flash has 422B, with 24B active. Both accept text and images and support a 1M-token context window. Mistral says it pretrained them together with Nvidia's Nemotron team and did the post-training on its own.

Flash costs $0.21 per million input tokens, $0.025 for cached input and $0.60 for output. Nano costs half as much on each line. You can download the weights from Hugging Face or use the models through OpenRouter and Mistral's own platform.

Mistral says Nano runs on a single Nvidia Hopper GPU. Flash is a different matter. Its weight files take up about 258 GB, and Mistral's hardware list calls for eight H100s, four H200s or two Blackwell GPUs. That's the mixture-of-experts trade-off: compute per token depends on the active parameters, but memory has to hold all of them.

## Where the independent numbers diverge

In Artificial Analysis' open-weight rankings, Flash comes in third and Nano fifth. It says Flash is the highest-scoring open-weight model built outside China. Nano scores 36 at $0.48 per task. Artificial Analysis calls it similar to Claude Haiku 5.5, which costs $1.87 per task.

On coding agents, Mistral's own charts and the independent tests point in different directions. On Artificial Analysis' Coding Agent Index, Flash scores 43 to DeepSeek's 49. It also trails on Terminal-Bench 4.1, 47% to 54%. Mistral's own charts show the opposite on hard agentic tasks, with Flash at 72.1% and DeepSeek at 59.3%. Mistral also built an internal test from 200 merged pull requests that were kept out of training. Flash solves 77% of them, compared with 60% for Mistral Large 4. These results come from Mistral's internal evaluation. On independent tests so far, DeepSeek leads Flash on coding agents.

On security tasks the order flips. Flash scores 65 on Artificial Analysis' Cyber Index, ahead of Nano and Kimi K3.1 Pro at 64 each. It costs $0.60 per task there, against $2.81 for Kimi.

## Testing the safety and sovereignty pitch

Mistral calls these its safest models so far. It reports that they refuse 97.7% to 100% of malicious cyber requests across several benchmarks. The catch is that refusal is trained behaviour, and anyone can download the weights. On launch day, Atomic Agent counted 6 "abliterated" Nano builds, meaning versions with the refusal behaviour stripped out. The makers of 3 of them claim their versions refused at most 5 of 100 harmful prompts, and nobody has independently checked those claims. Mistral says results from outside red-teaming are due in early January.

The sovereignty argument has a similar hole. Mistral pitches the models to security teams that want to run them on their own hardware. That way, it argues, they don't depend on API providers who can change prices, restrict access by region or suspend service. Pierre Stock, Mistral's VP of Science, said the company aims to "dictate the pace of the frontier on our own terms by 2027," as Pivot News relayed from TechCrunch. Yet all of the serving setups Mistral lists run on Nvidia GPUs, and Nvidia invested in Mistral's Series D. You can keep the weights in your own data centre. The hardware that runs them comes from a US supplier.

The licence is a modified MIT licence. A separate agreement with Mistral is required for companies whose group revenue tops $1 billion in any 12 consecutive months, or that host the model as a service letting third parties run inference or post-training on it. According to Atomic Agent's summary, as cited by Tech Times, brief internal testing, evaluation and benchmarking are exempt as long as third parties get no access to the model. DeepSeek releases V4.1-Flash under a plain MIT licence, according to TechTimes. Tech Times also says the licence conditions may complicate the open-source exemption in the EU's AI rules, though no regulator has ruled on it.

## Where the base model came from

Mistral's Hugging Face model card says Flash was "pretrained from scratch with no base model," using a data mix of 91.31% Mistral data and 8.69% Nvidia data. But orcarouter describes a post from Nvidia that says the models were trained on Nemotron 4 base models. The New Stack reported that Nemotron 4 Super has 422B total and 24B active parameters, the same as Flash. Matching sizes don't prove the two share a base model. Still, buyers should ask both companies directly which base model they're getting and which licence applies.

## What to Watch

- The external red-team results Mistral expects in early January.
- Tooling support: as of Dec. 17, mainline llama.cpp couldn't load the models, and support sat in 2 draft pull requests. Ollama and LM Studio didn't list them either.
- A date for the non-preview release, which Mistral hasn't given, though it says more improvements are coming.
- Whether Mistral or Nvidia explains how Flash relates to Nemotron 4 Super, which Nvidia says is due in early 2027.

---

*This article was written by AI from the sources listed on this page. Figures, names and quotes were checked against those sources by software before publishing.*
