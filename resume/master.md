<!--
Dean's master resume: the source of truth for every rendered resume and for LinkedIn.

How it works
- Every fact here traces to the private fact sheet (workspace/resume.md) or a story (workspace/stories/). The source is noted at the end of each section.
- Contact details are not here: the renderer reads them from workspace/contact.md, which stays private.
- Each bullet starts with an {id}. Per-application tailoring refers to these ids.
- Within each role, bullets are listed in priority order. `show: N` is how many the general version includes.
  A tailored version can bold ("emphasize") bullets, which moves them to the top of their role and includes them
  even if they fall below the cutoff.
- Headlines follow the original pattern: "[who I am], [what I'm building toward]". Keep them to 97 characters or fewer so they fit on one line.
- This file can run past two pages. The renderer picks what fits.
-->

# Dean Malmgren

## Headlines

- {default} Hands-on product development executive, building human-centered AI and the teams that ship it
- {original} Experienced technology leader, building a better planet for the next generation
- {climate} Hands-on product development executive, building climate solutions that are also good business
- {civic} Hands-on product development executive, building technology that gives people a voice
- {founder} Two-time founder and hands-on product development executive, taking AI-first products from 0 to 1
- {ai} Hands-on product development executive, building AI-first products and the agents that ship them
- {food-health} Hands-on product development executive, building a better food system for people and planet

## Experience

### Planet FWD | Chief Product & Technology Officer | Jan 2023 – Present
<!-- show: 9 -->
- {pfwd-revenue} Grew revenue from ~$750k to ~$2.5m (~35% per year), retaining >100% of renewal revenue for 3 years running in a challenging climate tech market.
- {pfwd-agentic} Designed and built an agentic development system (Slack and Jira intake, sandboxed implementer, tester, and quality agents, an independent code-review agent, and Playwright demo videos on every PR) that lets a 1.4-FTE team ship 20–40 tickets a week.
- {pfwd-rebuild} Rebuilt a legacy .NET product with 4 separate logins and 20k+ databases into a [single, modern platform](https://www.forbes.com/sites/afdhelaziz/2023/10/05/how-planet-fwd-is-revolutionizing-the-food-industry-with-an-ai-powered-decarbonization-platform/) with one login and one database. Launched the new LCA product at Sustainable Brands 9 months in, on a deadline I set and the leadership team doubted.
- {pfwd-ai-first} Re-designed the product to be AI-first, leading the market in ML material recommendations and AI-generated LCAs. Co-designed the LLM pipeline that builds a full LCA from a product name and weight, backtested against 200–300 hand-built LCAs to within ±10–20%.
- {pfwd-team} Transformed a 4-person, isolated waterfall team into an agile, collaborative 12-person product organization, integrating the science team into engineering.
- {pfwd-lca-engine} Built and maintain the LCA engine behind every calculation in the product: a Python package and API that ingests ~20 data sources (EPA, ecoinvent, USLCI, EXIOBASE, GHG Protocol, eGRID, and more) automatically, with traceable emission factors. Now on version 7.
- {pfwd-roi} Made product calls by ROI: an org-wide, Jira-integrated delivery forecast with revenue assigned to each epic (typically 8–10x ROI per feature), plus a customer council that shaped the roadmap.
- {pfwd-raise} Helped raise >$5m in a Series A+ round.
- {pfwd-expand} Generalized the product from food and beverage to health, beauty, wellness, and other consumer goods.
- {pfwd-soc2} Took Planet FWD through SOC 2 Type II to win an enterprise contract, with continuous compliance monitoring in Vanta and regular penetration testing.
- {pfwd-animal} Held off on animal-system LCAs, an expensive feature, until 10–15 opportunities appeared in two months. Then built it and booked ~$400k that year.
- {pfwd-photo} Built a full-stack photo-to-LCA prototype (phone photo, LLM product identification checked by a second model, AI-generated LCA) and sponsored an MIT student hackathon to test it with shoppers. Shelved it when shoppers told us they wouldn't scan products routinely.
- {pfwd-identity} Moved identity to Auth0 (email/password, social login, and SSO) during the platform consolidation instead of building it in-house.
<!-- sources: resume.md (revenue, Series A+, team 4→12, AI-first, generalized product); stories/planet-fwd-agentic-development-flow, -rebuild-and-operating-cadence, -ai-generated-lca, -lca-engine, -roi-prioritization-animal-systems, -soc2-type-ii-vanta, -grocery-aisle-photo-to-lca, -auth0-identity-build-vs-buy. "9 months in": joined Jan 2023, launched Oct 1 2023. -->

### IDEO | Partner | Jul 2021 – Sep 2022
<!-- show: 4 -->
- {ideo-netzero} Identified and led [IDEO's Net Zero Plan](https://www.ideo.com/journal/estimating-ideos-carbon-footprint), aligned with science-based targets, and took the firm's first steps toward decarbonizing.
- {ideo-climate-offer} Developed strategy for IDEO's own offerings for climate-era businesses.
- {ideo-market-intel} Started and led a market intelligence capability to help the firm navigate the post-pandemic market.
- {ideo-thought} Shared thought leadership on human-centered AI globally, including articles in Harvard Business Review and talks at conferences such as Core 77.

### IDEO | Executive Director | Oct 2017 – Sep 2022
<!-- show: 4 -->
- {ideo-practice} Led IDEO's global AI x Design practice after the Datascope acquisition, a community of 30+ data scientists at its peak, by working through 5–15 studio directors who owned the P&Ls.
- {ideo-revenue} Doubled AI x Design revenue across the firm and led several multi-million-dollar client relationships.
- {ideo-grow} Retained 100% of the Datascope team and doubled the number of data scientists in 3 years, reaching nearly all IDEO markets. Developed several project leads into directors and senior directors.
- {ideo-industries} Worked across healthcare, beauty, CPG, food and beverage, financial services, insurance, furniture, and consumer electronics, with clients in North America, South America, Europe, and Asia.
<!-- sources (both IDEO entries): resume.md, which follows LinkedIn's split of Partner vs. Executive Director bullets; stories/ideo-growing-data-science-through-influence -->

### Datascope | Co-founder & Partner | Jul 2009 – Oct 2017
<!-- show: 4 -->
- {ds-founded} Co-founded and bootstrapped a data science consulting firm to a 15-person team, designing algorithms that are valuable for businesses and useful for people. [Acquired by IDEO](https://www.fastcompany.com/90147010/exclusive-ideos-plan-to-stage-an-ai-revolution) in 2017.
- {ds-growth} Grew the business 50% per year for the last 4 years of operations.
- {ds-hcds} Developed techniques for human-centered data science through client work, writing, and public speaking.
- {ds-culture} Fostered a culture of humility, collaboration, and transparency, and developed data scientists into client-facing project leads.
- {ds-oss} Created and maintained open source packages, including textract and scrubadub.
<!-- sources: resume.md; stories/ideo-growing-data-science-through-influence ("leveling up nerdy data scientists into project leads"); stories/founder-why-found-again -->

### Elemetric | Co-founder & CTO | Sep 2016 – Sep 2017
<!-- show: 2 -->
- {elem-product} Spun off from Datascope to evolve [catcorr.js](https://ideo.github.io/catcorrjs/) into a survey analysis product that automatically highlighted the most significant relationships in the data.
- {elem-techstars} Accepted to Techstars (S17). Wound down when we couldn't resolve product-market fit.
<!-- sources: resume.md; stories/founder-why-found-again -->

### Advisor & Mentor | Formal and informal roles | 2013 – Present
<!-- show: 3 -->
- {adv-metis} Partnered with Kaplan to spin off Metis, a data science bootcamp, and advised on curriculum design and a culture of continuous learning.
- {adv-nuvention} Advised student start-up teams in Northwestern's NUvention Analytics course and chaired its Advisory Board for two academic years.
- {adv-informal} Informally mentored dozens of data and climate tech start-ups.
- {adv-mit} Technical mentor and judge for a Planet FWD-sponsored MIT student hackathon (2024).
- {adv-other} Entrepreneurial Advisory Board, University of Michigan School of Information (2014–2016). Volunteer mentor, Data Science for Social Good (2013).
<!-- sources: resume.md (LinkedIn section); stories/planet-fwd-grocery-aisle-photo-to-lca -->

## Education

### Northwestern University | PhD, Chemical & Biological Engineering | 2004 – 2009
<!-- show: 2 -->
- {nu-pubs} Authored [several publications](https://scholar.google.com/citations?user=phmI3LIAAAAJ&hl=en&oi=ao), including in Nature, Science, and PNAS.
- {nu-teaching} Presented at national and international conferences. Recognized with teaching awards.

### University of Michigan | BSE, Chemical Engineering; BS, Honors Mathematics | 1999 – 2003
<!-- show: 1 -->
- {um-waterpolo} Captained the Big Ten and National Champion Men's Water Polo Club.

## Additional
<!-- show: 9 -->
- {add-clients} Clients and customers include Thomson Reuters, P&G, Google, IKEA, Northwell Health, Athletico, Heidelberg Cement, Compass Group, Thrive Market, and Butcher Box.
- {add-speaking} Spoke at Core 77, Strata, AIChE, INFORMS, and other conferences for general and technical audiences.
- {add-writing} Wrote many pieces on the practice of human-centered AI, for Datascope, IDEO, and Harvard Business Review.
- {add-press} Featured in Forbes, Wired, Time, and Fast Company.
- {add-community} Organized the Chicago Data Science Meetup and supported groups like Chicago Climate Connect.
- {add-oss} Created open source tools including textract and scrubadub, and contributed to several others.
- {add-econudge} Developed prototype tools like EcoNudge to estimate the carbon footprint of food at scale.
- {add-languages} Fluent in English, conversational in Spanish.
- {add-volunteer} US Swimming official and assistant coach for our local swim team.
- {add-early} Earlier: research intern at Yahoo! Research (2008) and Lawrence Livermore National Laboratory (2004).
<!-- sources: resume.md -->
