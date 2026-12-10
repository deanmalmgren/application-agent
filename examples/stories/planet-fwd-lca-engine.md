---
id: planet-fwd-lca-engine
title: Building the LCA engine: ~20 messy data sources into one traceable calculation library
when: 2023 (started when Dean joined) – present; v7 releasing Nov 2026
org: Planet FWD
role: CTO (and primary author/maintainer of the engine)
tags: [hands-on-engineering, data-engineering, data-pipelines, data-provenance, reliability, versioning, idea-to-deployment, python, scientific-computing, climate-tech]
confidential: none
---

## Situation
When I started, the science team did LCA calculations in spreadsheets and manually entered the results into a database. There was no traceability for where an emission factor came from, except to point to some obscure spreadsheet that had likely been lost along the way.

## What I did
- One of the first things I built at Planet FWD was what we lovingly call our LCA engine: a computational platform that does all of the calculations behind every LCA and carbon accounting calculation we do.
- The big idea was a Python package that could both serve an API and be used directly in Python.
- It integrates on the order of 20 data sources under one library, including EPA, USLCI, ecoinvent, EXIOBASE, USEEIO, the GHG Protocol, eGRID, Ember for international grids, Green-e, GREET, BLS, US Census, DEFRA, BEA, and various NGO data sources.
- Each agency releases its data as a spreadsheet, an API, a PDF, a locked-down website, and so on. I built pipelines that read the data automatically from the source, so it's easy to upgrade when new data is released, which happens about every year for each dataset.
- The goal was to version our calculations, produce results reliably and consistently, and give ourselves total control over the behavior so we could best meet the needs of customers.
- I built almost everything in the library from start to finish and still maintain it today.
- The hardest part: USLCI and ecoinvent each have their own arcane XML formats (Dean, 2026-11-03: "not proprietary so much as arcane"), with a really archaic way of describing the relationships between components and their relative flows. Just deciphering that was particularly challenging, and we did it before AI coding tools made this kind of work much easier.

## Result
- It's the core of our technology and how we do all calculations at scale on our platform. All of our LCA and corporate inventory calculations use the LCA engine as their backbone, including AI-generated LCAs.
- Every result is reliable and traceable: we can point to exactly where each emission factor came from, instead of a lost spreadsheet.
- Version 7 is being released now.

## The detail
Before: "an obscure spreadsheet that is likely lost along the way." After: an engine where every emission factor traces back to its source. And the USLCI and ecoinvent XML formats, with "this really archaic way of describing the relationships between different components and their relative flows."

## Best used for
Personally built systems, from idea to deployment (Q3-type questions); data engineering and pipelines; turning messy, inconsistent inputs into reliable, traceable data; data standards and provenance; hands-on technical credibility for CTO roles. Foundation for planet-fwd-ai-generated-lca (the AI LCAs run on this engine).
