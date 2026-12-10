---
id: planet-fwd-ai-generated-lca
title: AI-generated LCAs from a product name, and testing them against 200–300 real ones
when: 2024 (built and backtested; Dean's best recollection); still in the product today
org: Planet FWD
role: CTO
tags: [llm-pipeline, prompt-design, ai-reliability, evaluation, backtesting, hands-on-prototyping, idea-to-deployment, data-quality, ai-product]
confidential: none
---

## Situation
A hand-built LCA takes real work and real data. Many of our customers don't have good data about their products. The question was whether we could produce a credible, full LCA from almost nothing: the name of a product and its weight.

## What I did
- I personally helped prototype and build the LLM prompts. The design has three prompts:
  - one infers the materials in the product from its name and their relative proportions, and from the weight, the mass of each material
  - one infers the production energy required to manufacture the product
  - one infers the packaging materials
- Those three, combined with the defaults we use for customers who don't have better data, produce a full cradle-to-gate or cradle-to-grave LCA from the name of a product alone.
- I oversaw the whole project from start to finish: conception, ideation, prototyping, product delivery, and making sure it was integrated into our product in the right way.
- To test accuracy, we took on the order of 200–300 LCAs that we'd done by hand for our own customers, generated an AI LCA for each of the same products, and compared them. Our data scientist did the more rigorous accuracy analysis.

## Result
- AI LCAs came out generally within ±10–20% of the hand-built, gold-standard LCA for the same product. Emission factors vary by about that much, so that's about as good as you can hope to get anyway. Some products were more accurate and some less.
- The backtest showed where it breaks: material coverage. Materials are usually about 80% of a product's carbon footprint, so if the library doesn't represent the materials well, the LCA is inaccurate. Food, where our library coverage is great, was straightforward. Electronics, where it was weaker, was less accurate.
- We've since expanded the database considerably to meet those use cases. We haven't rerun the analysis since, but I'm pretty sure accuracy is quite a bit better now. (Dean's belief, not measured; don't state it as a result.)
- It's in the product today, and customers and our sales team use it. It's really valuable in demos to show our technology and how far along the curve we are.

## The detail
"Provided we have good material matches in our library, we're able to reproduce the results quite well." Food was easy; electronics showed us exactly where the library had to grow.

## Best used for
Practical LLM use with a rigorous evaluation (Q4-type questions); designing a multi-prompt pipeline; knowing that AI output quality depends on the reference data behind it; idea-to-deployment ownership (possible Q3 candidate). Pairs with planet-fwd-grocery-aisle-photo-to-lca, which feeds this pipeline from a photo.
