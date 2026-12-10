---
id: planet-fwd-agentic-development-flow
title: Building our agentic development flow: 1.4 FTE shipping 20–40 tickets a week
when: 2025 – present (major investment from May 2026)
org: Planet FWD
role: CTO
tags: [agentic-ai, hands-on-builder, llm-systems, ai-first-development, context-engineering, verification, independent-review, efficiency, small-team, system-design]
confidential: none
---

## Situation
I started building our agentic development flow in 2025. By May 2026 we were a really tiny team: 1.4 FTE. That's when I invested a lot of time in it, because we still needed to deliver like a much bigger team.

## What I did
I built the whole thing myself.
- It's plugged into Slack and Jira and automatically creates cards for us.
- Agents run locally (or in a self-hosted cloud) in a fully sandboxed harness, so developers can build things quickly in a safe way in a fully agentic flow. They plan the work, implement it, test and QA it, and produce PRs that pass testing.
- Implementation is three agents working in tandem: an **implementer** that writes the code; a **tester** that pushes at the edge cases to make sure it does everything it's supposed to; and a **quality assessor** that checks our coding standards, that it reuses patterns in the codebase instead of reinventing new things, and that it's understandable "not just by machines, but also by humans." That self-critical loop makes it much more efficient and requires far less input from a person.
- Code review is a separate agent that has no context of the work that was done. That's important to get a separate, independent review of the work.
- When creating a PR, the agents record demo videos with Playwright and upload them to the GitHub pull request so I can review the work and make sure it works.
- When I submit review comments, the agent sees them, implements the changes immediately, retriggers testing, and lets me know when tests have passed so I can look again.
- Design principle: use context effectively. Give agents enough information to be effective without overwhelming them with too much information or overly specific instruction.

## Result
- 1.4 FTE delivering 20–40 tickets a week. "That's not something that I would have thought was possible a year ago."
- I typically have anywhere from 3 to 6 or 7 agents working on my laptop at any given time.
- Otherwise: without it, a team this size couldn't deliver at this pace.

## The detail
"The whole flow is highly automated, as though I'm working with other people, but it's really just agents all around."

## Best used for
Hands-on AI builder / "not a manager from a distance"; agentic system design; LLM context and spec writing; verification and independent review; doing more with a small team; AI-first engineering culture.
