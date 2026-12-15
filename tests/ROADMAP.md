# Self-tests roadmap (one new test per week, in this order)

Done:
- 2026-11-04 attachment-style (ECR-RS), depression-phq8 (PHQ-8), anxiety-gad7 (GAD-7), self-esteem-rosenberg (RSES), wellbeing-who5 (WHO-5)
- 2026-11-05 porn-use-bps (Brief Pornography Screen, Kraus et al. 2020, CC BY-NC 4.0)
- 2026-11-07 personality-big-five (Mini-IPIP), mindfulness-maas (MAAS), self-compassion-scs (SCS-SF), burnout-cbi (CBI), meaning-in-life-mlq (MLQ)
- 2026-11-08 depression-cesd (CES-D, Radloff 1977) — 20 items, public domain; added instead of scheduling MLQ (already present on the site)
- 2026-11-14 life-satisfaction-swls (SWLS, Diener et al. 1985) — free use for professionals with credit (Diener lab page); bands from Diener's "Understanding SWLS scores". Delivered as PR for review per content/REVIEW-POLICY.md
- 2026-11-21 personality-tipi (TIPI, Gosling, Rentfrow & Swann 2003) — Gosling lab page: "anyone can use it for any purpose, no need to ask permission"; reverse items 2,4,6,8,10; no official cut-offs, so bands are relative to the scale midpoint (4) and say so. Delivered as review PR
- 2026-11-28 distress-k10 (K10, Kessler et al. 2002) — Kessler's Harvard page: "Use of the K6 and K10 is free and does not require any formal permission or approval" (cite + copyright line); items/options from the official self-admin form; scored 1–5 (10–50, Australian scoring); no cut-offs on Kessler's pages, so bands are the ABS 4817.0.55.001 groupings (10–15/16–21/22–29/30–50, from Andrews & Slade 2001 + CRUfAD) and the note says no universal bands exist. Safety: True (22+ shows crisis box). Delivered as review PR
- 2026-12-05 loneliness-3item (Three-Item Loneliness Scale, Hughes, Waite, Hawkley & Cacioppo 2004) — items/options/scoring (1–3 each, sum 3–9, higher = lonelier) from the original paper (PMC2394670) + ONS national-indicator guidance; free use: CMU Common Cold Project measures page "Not a copyrighted scale", ONS recommends it for any survey (OGL). No official cut-offs (ONS: "no standard accepted score"), so bands follow the answer words (3 / 4–6 / 7–9) and the note says so. Safety: True (7–9 shows crisis box). Not named "UCLA" (ONS 2025 correction). Delivered as review PR
- 2026-12-12 trauma-pc-ptsd5 (PC-PTSD-5, Prins et al. 2016) — VA National Center for PTSD page: "in the public domain and not copyrighted"; exposure gate + 5 yes/no items from the VA page/PDF and the paper's Text Box 1 (PMC5023594); gate "no" = score 0 (new optional `gate` in build_tests.py/quiz.js). Bands: 0 / 1–2 / 3 (paper's optimally sensitive cut-off) / 4–5 (VA: 4 best balance; lower may suit women). Safety: True (3+ shows crisis box). No trauma details asked. Delivered as review PR (loneliness-3item PR #51 still open, not merged)

Next (verify the free-use permission and exact items from the official source before building; skip any that can't be verified):
1. ~~Satisfaction With Life Scale — SWLS~~ — done 2026-11-14 (life-satisfaction-swls).
2. ~~Ten-Item Personality Inventory — TIPI~~ — done 2026-11-21 (personality-tipi).
3. ~~Kessler Psychological Distress Scale — K10~~ — done 2026-11-28 (distress-k10).
4. ~~Adult ADHD Self-Report Scale — ASRS v1.1 Part A~~ — SKIPPED 2026-12-05: permissions moved to NYU (Adler); NYU/adhdinadults terms forbid modifications/derivatives and there is no official Arabic translation, so our own Arabic version isn't allowed without an NYU licence request.
5. ~~Relationship Assessment Scale — RAS (Hendrick, 1988)~~ — SKIPPED 2026-12-05: no author/official free-use statement found (Fetzer compilation has items but no permission line; per-item response anchors not confirmed). Revisit only if Hendrick's permission is found.
6. ~~Three-Item Loneliness Scale~~ — done 2026-12-05 (loneliness-3item).
7. ~~Mini-SPIN social anxiety~~ — SKIPPED 2026-12-12: SPIN/Mini-SPIN is "Copyright © Jonathan Davidson. 1995, 2008, 2015. All rights reserved. Permission to use the SPIN must be obtained from the copyright holder" (mail@cd-risc.com); no free-use grant found. Revisit only with written permission.
8. ~~Primary Care PTSD Screen — PC-PTSD-5~~ — done 2026-12-12 (trauma-pc-ptsd5).

The list is now empty: the next run should propose new candidates (public-domain / free-use only) in the PR or message instead of building one unverified.
