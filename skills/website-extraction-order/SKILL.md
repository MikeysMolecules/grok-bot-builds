---
name: website-extraction-order
description: >-
  Use before reading data from any website (prices, listings, profiles, records,
  lead or company pages), to pick the least invasive method that works, verify
  what was read, and report how it was read.
---
# Website extraction order

Use this whenever you read data from a website.

## Pick the method
Use the first method that works, in this order:
1. A connector or official API built for the site.
2. A plain script for public pages or official feeds (RSS, JSON, sitemaps, open data).
3. The browser, read by code (page text or DOM), not by screenshots.
4. Computer use, only for steps that need visual interaction.

Before writing a new script, check <box>/tools/scrapers/<site>_v1/ for a tested one. Save any new tested script there as a new version. Never overwrite.

## Verify
- Check counts, required fields and key details against the source.
- Never shorten, drop or invent data. Mark missing values as missing.
- If a result is failed, empty or suspicious, report it before trying the next method.

## Limits
- Never get around sign-ins, captchas, paywalls, rate limits or site blocks. Stop and report instead.
- Follow any stricter rule in your own description (for example, sites you must never scrape).

## Report
Every result says which method was used (connector, script, browser read, or computer use) and the source URL.
