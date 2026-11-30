---
category: developer-tools
faqs:
- answer: PostgreSQL 19 adds a REPACK command that reclaims unused table space and
    can reorder data to match an index. With the CONCURRENTLY option it runs without
    blocking reads or writes, which makes it a potential replacement for common uses
    of VACUUM FULL and CLUSTER.
  question: What is the biggest change in PostgreSQL 19?
- answer: PostgreSQL 19 introduces the pg_plan_advice and pg_stash_advice extensions,
    which let administrators influence query plan selection and apply stored advice
    to queries by identifier. This works without changing application code.
  question: How does PostgreSQL 19 help with bad query plans?
- answer: Logical replication now supports sequence values, and PostgreSQL automatically
    raises the effective WAL level to logical when the first logical replication slot
    is created. A new WAIT FOR LSN command lets applications wait for a standby to
    replay a given WAL position, giving read-your-writes consistency.
  question: What does PostgreSQL 19 add for replication?
featured: false
lang: en
publishedAt: '2026-11-22T12:54:00+00:00'
relatedSlugs: []
safeForPublic: true
noindex: true
sources:
- name: InfoQ
  url: https://www.infoq.com/news/2026/11/postgresql-19-released/?utm_campaign=infoq_content&utm_source=infoq&utm_medium=feed&utm_term=global
summary: 'PostgreSQL 19 isn''t flashy, but online REPACK and plan advice address two
  of the most common DBA pain points: maintenance downtime and planner surprises.'
tags:
- open-source
- developer-tools
title: PostgreSQL 19 Released with Online Table Repacking and Query Planning Controls
trending: false
type: news
---

PostgreSQL 19 isn't flashy, but online REPACK and plan advice address two of the most common DBA pain points: maintenance downtime and planner surprises.

## Key points

- The new REPACK command reclaims table space and can reorder data by index; its CONCURRENTLY option avoids blocking reads and writes.
- pg_plan_advice and pg_stash_advice let administrators influence query plans without changing application code.
- Changes to foreign key checks made bulk inserts nearly twice as fast in testing; parallel index vacuuming and better anti-joins also arrive.
- Logical replication now covers sequences, and WAIT FOR LSN gives read-your-writes consistency on standbys.
- Developers get INSERT ... ON CONFLICT DO SELECT, JSON output from COPY and more SQL/JSON functions.

## Why it matters

Postgres keeps winning the boring way: every release removes one more reason to page a DBA at 3 a.m. Online REPACK could retire a lot of risky VACUUM FULL maintenance windows.

## Sources

- [InfoQ](https://www.infoq.com/news/2026/11/postgresql-19-released/?utm_campaign=infoq_content&utm_source=infoq&utm_medium=feed&utm_term=global)