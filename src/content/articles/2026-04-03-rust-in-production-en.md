---
title: "Rust in Production: Where the Switch Pays Off and Where It Doesn't"
summary: "An opinion piece on Rust in production, with Discord's message store, Cloudflare's Pingora proxy and AWS Firecracker as examples of where it pays off, and on the costs that make it a poor fit elsewhere."
category: "developer-tools"
publishedAt: 2026-04-03T09:20:00Z
modifiedAt: 2026-12-02T00:00:00Z
lang: "en"
featured: false
trending: false
sources:
  - name: "InfoQ"
    url: "https://www.infoq.com"
  - name: "GitHub Blog"
    url: "https://github.blog"
tags:
  - "rust"
  - "systems-programming"
  - "performance"
  - "developer-tools"
relatedSlugs: []
---

## Beyond the Hype

Rust has topped Stack Overflow's "most loved" programming language ranking for years. But loving a language and shipping production code in it are very different things.

In 2026, we finally have enough large-scale production Rust deployments to assess the real tradeoffs — not the theoretical ones, the actual engineering outcomes. The picture is more mixed than either Rust evangelists or skeptics want to admit.

## The Clear Wins

**Discord's message store rewrite** (Go → Rust): This is Rust's home turf — high-throughput, low-latency data processing.

**Cloudflare's Pingora** (written in Rust): Replaced nginx as their proxy layer. New features ship faster because developers aren't debugging memory corruption.

**AWS Firecracker** (purpose-built in Rust): The microVM that powers Lambda and Fargate. The Rust type system prevents entire categories of security vulnerabilities that would be devastating in a multi-tenant VM host.

The pattern is clear: for **systems-level infrastructure** where performance and memory safety both matter, Rust delivers on its promises.

## The Honest Struggles

**Compile times are still painful.** A clean build of a large Rust project can take a long time, and incremental builds are still slower than Go or Java. For developer productivity, this matters more than benchmarks.

**Hiring is hard.** There are far fewer Rust developers than Go developers in the job market, and Rust positions can take longer to fill.

**The learning curve is real.** New Rust developers take time to become productive. The borrow checker, lifetimes, and ownership model are conceptually sound but practically challenging.

**Not everything needs Rust.** For web services and business logic, the safety guarantees may not justify the productivity cost. A CRUD API in Rust is more code, more complexity, and slower to develop than the same API in Go, Python, or TypeScript.

## Where Rust Makes Sense (and Doesn't)

**Strong fit**: Databases, networking infrastructure, embedded systems, crypto/security, game engines, OS components, high-frequency trading.

**Questionable fit**: Web backends, microservices, data pipelines, ML inference, DevOps tooling.

**Bad fit**: Rapid prototyping, short-lived scripts, areas where developer velocity matters more than runtime performance.

The wisdom is settling: Rust is the right tool for the part of software engineering where correctness and performance are non-negotiable. For the rest, faster languages (in developer time, not CPU time) are often the better choice.

## What to Watch

- Linux kernel Rust adoption progress — if the kernel fully embraces Rust, the hiring pool will grow significantly
- AI-assisted Rust development — Claude and Cursor are getting remarkably good at writing Rust, which could lower the barrier
- The Rust Foundation's sustainability — corporate sponsors are critical
- Whether Rust eating into Go's territory in cloud infrastructure or if Go holds the line

*Rust is the best systems programming language ever created. It's also a terrible choice for most software. Both things are true, and accepting both is the beginning of wisdom.*

*Correction (December 2, 2026): The sources listed on this page are site homepages, not specific reports, so the figures and factual claims that relied on them could not be checked. 14 of them were removed or softened; what remains is commentary.*
