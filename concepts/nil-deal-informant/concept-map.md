# NIL Deal Informant — Concept Map

> **Understand your deal. Protect your worth. Connect with people you can trust.**

A financial- and contract-literacy platform for **NIL athletes** — it decodes their deals in plain
language, teaches them the money basics no one else does, and connects them to **vetted** lawyers,
agents, and financial advisors who can help them progress and protect those deals.

*Working concept map — built to show investors and to spin new ideas from. Last updated 2026-07-16.*

---

## Table of contents

1. [Discussion summary](#1-discussion-summary)
2. [Concept map (the whole idea at a glance)](#2-concept-map)
3. [How it works (the value flow)](#3-how-it-works)
4. [The problem / why now](#4-the-problem--why-now)
5. [Who it's for](#5-who-its-for)
6. [The five pillars](#6-the-five-pillars)
7. [Trust & guardrails](#7-trust--guardrails)
8. [Business model](#8-business-model)
9. [Market (directional)](#9-market-directional)
10. [Competitive positioning](#10-competitive-positioning)
11. [MVP for the investor demo](#11-mvp-for-the-investor-demo)
12. [Roadmap](#12-roadmap)
13. [Open questions & assumptions to test](#13-open-questions--assumptions-to-test)
14. [Glossary](#14-glossary)

---

## 1. Discussion summary

> [!NOTE]
> **This section is a placeholder seeded from the verbal recap — replace it with the real notes.**
> It was written from what was described in-session, not from the meeting record. The Granola
> connector holds the actual investor/planner meeting; it's connected to the account but was toggled
> **off for this chat**, so the notes couldn't be pulled here. See
> [How to finish this section](#finishing-this-section) at the bottom.

**The meeting.** Sat down with a planner/investor to shape an app concept: a **"NIL Deal
Informant."**

**The premise, in their words (paraphrased):**
- The app helps NIL athletes become **financially literate and contract literate** — so they
  actually understand what's happening in their contracts.
- It then helps them **connect with lawyers, attorneys, and agents** who can help them progress
  and protect their NIL deals.
- We need to **stand something up quickly to show investors.**
- First step: a **concept map** to work from later and "spin up new concepts and ideas."

**What this concept map does with that.** It turns the premise into a structured, investor-ready
picture: the problem, who it serves, the product pillars, the trust guardrails that make it
defensible, a business model, the competitive wedge, and a fast MVP to demo — plus open questions to
drive the next working session.

---

## 2. Concept map

The whole idea at a glance — central concept branching to its clusters.

```mermaid
mindmap
  root((NIL Deal Informant))
    Problem
      NIL era since 2021
      House settlement and clearinghouse
      Young first time earners
      Dense confusing contracts
      Surprise tax bills
      Hard to find trustworthy help
    Users
      Athletes college and HS
      Parents and guardians
      Vetted professionals
      Schools and collectives
    Pillars
      Contract Decoder
      Money and Literacy
      Pro Connect
      Deal Hub
      Learn
    Guardrails
      Educate not legal advice
      Privacy and security
      Minors consent
      Bounded AI
    Business model
      Freemium for athletes
      Marketplace take rate
      B2B school licensing
    Roadmap
      Phase 0 investor demo
      Phase 1 analysis and money
      Phase 2 marketplace
      Phase 3 deal hub and B2B
```

---

## 3. How it works

The value flow — how an athlete moves through the product, and where money is made.

```mermaid
flowchart TD
    A["NIL Athlete<br/>age 16-22, first-time earner"]
    B["Contract Decoder<br/>plain-language breakdown"]
    C{"Risk Radar<br/>green / yellow / red"}
    D["Athlete understands the deal"]
    E["Pro Connect<br/>vetted attorney - agent - advisor"]
    F["Deal Hub<br/>deadlines - payments - disclosure"]
    G["Learn + Money<br/>taxes - budgeting - saving"]
    R(["Revenue"])

    A -->|"pastes a deal"| B
    B -->|"explains each clause"| C
    C -->|"looks clean"| D
    C -->|"red flags found"| E
    E -->|"advises and negotiates"| A
    D -->|"signs, then tracks it"| F
    A -.->|"builds literacy"| G
    G -.->|"smarter decisions"| A

    D -->|"free to premium"| R
    E -->|"connection / listing fee"| R
    F -->|"B2B school licensing"| R

    subgraph GUARD["Guardrails on every step"]
        direction LR
        H["Educates, never legal advice — UPL"]
        I["Privacy - minor consent - verify with a pro"]
    end
    B -.-> GUARD
    E -.-> GUARD
```

**Read it in one line:** an athlete pastes a deal → the **Contract Decoder** explains it and the
**Risk Radar** flags trouble → clean deals build confidence, risky ones route to a **vetted pro** →
the signed deal lives in the **Deal Hub** → **Learn + Money** keeps raising the athlete's literacy →
and revenue comes from premium upgrades, pro connection fees, and B2B school licensing — with
**guardrails** (educate-don't-advise, privacy, consent) on every step.

---

## 4. The problem / why now

NIL (Name, Image, Likeness) went from banned to a billion-dollar market almost overnight, and the
people at the center of it — the athletes — are the least equipped to navigate it.

- **A brand-new, fast-moving market.** Since **July 1, 2021** (after *NCAA v. Alston* and a wave of
  state laws), college athletes can profit from their name, image, and likeness. The **House v.
  NCAA settlement (2024–25)** went further: schools can now **pay athletes directly** (a per-school
  revenue-share cap around **$20.5M** for 2025–26), and a **clearinghouse ("NIL Go")** reviews
  third-party deals of **$600+** for fair-market value. The rules are still being written.
- **The users are young and inexperienced.** Most NIL athletes are **16–22**, first-time earners,
  making real money for the first time with little financial or legal background.
- **Contracts are dense and confusing.** Exclusivity, term length, IP/likeness rights, morality
  clauses, payment timing, termination, auto-renewal — athletes routinely **sign what they don't
  understand.**
- **The tax surprise is real.** NIL income is **taxable self-employment income** (1099, ~15.3%
  self-employment tax, quarterly estimated taxes, nothing withheld). Many athletes get blindsided by
  a bill they didn't budget for — and it can affect financial aid.
- **Trustworthy help is hard to find.** Agents, lawyers, and advisors are circling, but the space
  attracts opportunists. Athletes have no easy way to find — and verify — someone on **their** side.

> [!IMPORTANT]
> **Why now:** the money arrived before the guardrails did. Every incremental deal, every new
> revenue-share dollar, and every state-by-state rule change widens the gap between what athletes
> are signing and what they understand. That gap is the opportunity.

---

## 5. Who it's for

### Primary — the athlete
College or high-school NIL athlete, **16–22**, mobile-first, time-poor, socially savvy but
financially and legally green. Some are **minors**.

- **Goals:** get paid fairly, avoid getting burned, look professional, stay eligible/compliant.
- **Frustrations:** contracts read like a foreign language; no idea what's a fair deal; scared of
  taxes; doesn't know who to trust.
- **Jobs to be done (JTBD):**
  - *When a brand sends me a deal, I want to understand exactly what I'm agreeing to, so I can sign
    with confidence and not get taken advantage of.*
  - *When I get paid, I want to know how much to set aside for taxes, so I'm not blindsided in April.*
  - *When I need real help, I want to find a lawyer or agent I can trust, so I don't hand my career
    to the wrong person.*

### Secondary — the parent / guardian
Co-decision-maker, especially for minors. Wants to protect their kid and is often the one who
actually reads the contract. A trust anchor and a natural sharer of the product.

### Supply side — the vetted professional
NIL **attorneys, agents, financial advisors, and tax pros.** Want qualified leads and credibility;
willing to pay for access to athletes who need them. They are the marketplace's other half.

### B2B — the school / athletic department / collective
Wants athletes supported and compliant, wants to reduce its own liability, and wants an
athlete-welfare benefit to offer. The **distribution channel**: onboard a whole roster at once.

---

## 6. The five pillars

### Pillar 1 — Contract Decoder *(the wedge)*
Turns a dense NIL agreement into something an 18-year-old can act on.
- Upload or paste a contract → **plain-language breakdown**, clause by clause.
- **Risk Radar**: green / yellow / red flags on the clauses that matter (exclusivity, term,
  IP/likeness, payment, termination, morality, auto-renewal).
- "**What this means for you**" + "**Questions to ask before you sign**."
- Built-in **glossary** of NIL contract terms.

### Pillar 2 — Money & Financial Literacy
The education no one gives these athletes.
- **NIL tax explainer** + an **estimated-tax "set aside X%" calculator.**
- Budgeting for **irregular income**, saving and investing basics.
- How NIL money affects **financial aid, scholarships, and dependency status.**

### Pillar 3 — Pro Connect *(the marketplace)*
A vetted, athlete-first directory — not a free-for-all.
- Matched by **sport, deal size, state, and need.**
- **Credential verification** (bar membership, certifications), **transparent fees**, reviews.
- Book a consult in-app.

### Pillar 4 — Deal Hub
Where a signed deal lives.
- Track **deliverables, deadlines, and payment status.**
- **Disclosure & compliance reminders** (state law + school policy + the NIL Go clearinghouse).
- Document storage.

### Pillar 5 — Learn
Always-on education and, over time, leverage.
- Short courses/videos/articles on NIL basics, negotiation, taxes, brand-building.
- Later: **deal-benchmark data** ("deals like yours typically pay…") — a data moat.

---

## 7. Trust & guardrails

> [!CAUTION]
> These aren't legal fine print — they're the **product's spine**. They're what makes it
> trustworthy to athletes and defensible to investors. Get them right and they're a moat; get them
> wrong and they're an existential risk.

- **Unauthorized Practice of Law (UPL) — the big one.** The app **educates and connects; it does not
  give legal advice.** Every contract analysis carries a clear disclaimer and a route to a
  **vetted attorney**. This is both a hard design constraint and a liability shield. *(Confirm the
  exact line with counsel — see open questions.)*
- **Investment-advice / RIA limits.** Money content is **general education, not personalized
  financial advice**, unless delivered through a licensed partner.
- **Minors.** Parental/guardian **consent flows** for high-school and under-18 athletes.
- **Data privacy & security.** Contracts are **sensitive PII** — encryption, a clear data policy,
  and athlete-controlled sharing. Trust is the whole business.
- **Bounded AI.** Analysis is **scoped and always "verify with a professional,"** with
  human-in-the-loop for anything high-stakes. Wrong AI output is a liability, so the product is
  designed to be **decision-support, not the decision.**

---

## 8. Business model

Three revenue streams, deliberately structured so the party with the least cash (the athlete) isn't
the one carrying the model.

| Stream | Who pays | Shape |
|---|---|---|
| **Freemium → Premium** | Athletes | Free basic Contract Decoder + literacy; premium unlocks unlimited analyses, Deal Hub, priority matching. |
| **Marketplace** | Professionals | Connection / lead fees or a listing subscription for vetted lawyers, agents, advisors. |
| **B2B licensing** | Schools / collectives | Per-athlete or site license — offered as an athlete-welfare + compliance benefit. |

- **Supply-side (professionals) tiering:** a simple **verified / featured / premium-partner** ladder
  controls quality and creates an upsell — the higher tiers pay for placement and richer profiles.
- **Careful partnerships** (banking, tax software) are possible later, but only where they **don't
  compromise the independent, athlete-first positioning** — that independence is the brand.

> [!TIP]
> **Land through schools and collectives (B2B2C).** Selling the platform to an athletic department
> onboards an entire roster at once and seeds the athlete side of the marketplace — the cleanest
> answer to the classic two-sided chicken-and-egg problem.

---

## 9. Market (directional)

> [!WARNING]
> **The figures below are directional placeholders to validate — not researched numbers.** Do the
> sizing **both top-down AND bottoms-up**, and if the two disagree, investigate the gap rather than
> splitting the difference. Replace these with cited primary/secondary research before any investor
> conversation.

- **TAM — top-down:** total annual NIL spend (widely reported in the low **single-digit $B** range
  and growing as direct revenue-sharing scales). *Validate against current industry trackers.*
- **TAM — bottoms-up:** roughly **~500K NCAA athletes** + **millions of high-school athletes**; the
  addressable slice is those doing (or seeking) deals, plus the professionals and schools serving
  them.
- **SAM:** athletes **actively engaging** in NIL deals, the pros who want them as clients, and the
  schools/collectives buying athlete-support tools.
- **SOM (near-term beachhead):** a realistic first wedge — a handful of schools/collectives and a
  few thousand athletes acquired **B2B2C**, expanding roster by roster.
- **Revenue = (premium athletes × ARPU) + (pro connections × fee) + (school licenses × price).**
  Keep every conversion assumption explicit and stress-test it — don't bury it in a single number.

---

## 10. Competitive positioning

Today's NIL platforms cluster around **deal execution, disclosure, and payments**, sold mostly to
**schools and collectives.** The open lane is **athlete-side, education-and-advisory** — that's the
wedge.

```mermaid
quadrantChart
    title Where NIL Deal Informant sits vs the incumbents
    x-axis Deal execution and payments --> Education and advisory
    y-axis School or collective side --> Athlete side
    quadrant-1 Athlete side advisory
    quadrant-2 Athlete side execution
    quadrant-3 School side execution
    quadrant-4 School side education
    Opendorse: [0.30, 0.42]
    INFLCR Teamworks: [0.22, 0.24]
    Basepath: [0.20, 0.15]
    NIL Deal Informant: [0.78, 0.82]
```

**The white space is the top-right quadrant** (athlete-side + education/advisory) — where no
incumbent really lives.

- **Opendorse** — NIL marketplace, disclosure, and payments; broad but execution-first.
- **INFLCR (Teamworks)** — content + disclosure, embedded inside athletic departments.
- **Basepath** — deal and payment management for collectives and schools.

**Our wedge — a quick SWOT:**
- **Strengths:** athlete-first and independent; education + trust positioning; the Contract Decoder
  is a sharp, demoable hook.
- **Weaknesses:** two-sided marketplace to seed; UPL/AI-accuracy constraints bound how far analysis
  can go.
- **Opportunities:** regulatory complexity keeps rising; incumbents are school-facing, leaving the
  athlete advocate role open; high-school NIL expands the top of funnel.
- **Threats:** an incumbent could add an athlete-education layer; regulatory shifts; building
  trusted professional supply is hard.

---

## 11. MVP for the investor demo

**Goal:** one clickable flow that shows the value, the "wow," and the money hook in under two
minutes.

**Hero flow — the Contract Decoder:**
1. Athlete **pastes a sample NIL contract.**
2. App returns a **plain-language summary** + a **Risk Radar** on ~5 key clauses (exclusivity, term,
   IP/likeness, payment, termination) with green/yellow/red flags and "what this means for you."
3. CTA: **"Connect with a vetted NIL attorney"** → shows 2–3 matched pros.

**Plus a small NIL Tax Estimator widget:** enter total NIL income → see the estimated amount to set
aside for taxes.

**Why this demo:** it proves the **literacy value** (decode), the **AI wow** (instant, clear
analysis), and the **monetization hook** (marketplace connection) — all in one flow, and it's fast
to build as a clickable prototype.

---

## 12. Roadmap

| Phase | Focus | What ships |
|---|---|---|
| **Phase 0 — now** | Investor demo | Clickable prototype: Contract Decoder + Tax Estimator. |
| **Phase 1** | Literacy core | Real contract analysis + Money/financial-literacy hub + waitlist. |
| **Phase 2** | Marketplace | Vetted **Pro Connect** — supply onboarding, matching, booking. |
| **Phase 3** | Management + B2B | **Deal Hub** (tracking, disclosure/compliance) + **B2B school licensing.** |
| **Phase 4** | Moat | **Deal-benchmark data**, insights, and network effects. |

---

## 13. Open questions & assumptions to test

The fuel for the next working session — framed by **risk × certainty** (tackle high-risk /
low-certainty first).

| # | Question / assumption | Risk | Certainty | First move |
|---|---|---|---|---|
| 1 | **How far can AI contract analysis go under UPL?** | High | Low | Get a legal read; define the educate-vs-advise line precisely. |
| 2 | **Can we source, vet, and quality-guarantee professionals?** | High | Low | Recruit 5–10 pilot pros; design the verification bar. |
| 3 | **Does B2B2C (schools) actually seed the athlete side?** | High | Med | Land 1–2 pilot schools/collectives; measure athlete activation. |
| 4 | **How accurate is the Decoder, and what's the human-in-the-loop?** | High | Low | Test on real contracts; set bounds + escalation to a pro. |
| 5 | **Will athletes pay — or only pros and schools?** | Med | Low | Price-test all three streams; expect pros + schools to carry it. |
| 6 | **Can we keep up with regulatory flux** (House settlement, NIL Go, 50-state patchwork)? | Med | Low | Build a compliance-content update process, not a one-time doc. |
| 7 | **What happens if an incumbent adds an education layer?** | Med | Med | Move fast on trust + the vetted-pro network as the moat. |

---

## 14. Glossary

Reinforces the contract-literacy theme — and doubles as seed content for the in-app glossary.

| Term | Plain-language meaning |
|---|---|
| **NIL** | Name, Image, and Likeness — an athlete's right to get paid for their own brand. |
| **Collective** | A booster-funded group that pools money to pay a school's athletes for NIL. |
| **Exclusivity clause** | You can't work with competing brands for the deal's duration. |
| **Term** | How long the contract lasts (and what happens when it ends). |
| **IP / likeness rights** | How, where, and for how long a brand can use your name, image, and content. |
| **Morality / conduct clause** | Lets a brand exit (or claw back pay) if your behavior hurts them. |
| **Auto-renewal** | The deal renews itself unless you cancel in a specific window. |
| **1099 / self-employment tax** | NIL pay is untaxed at source — you owe income + ~15.3% SE tax, often via quarterly estimates. |
| **Disclosure** | Reporting a deal to your school/state/clearinghouse as required. |
| **NIL Go / clearinghouse** | The House-settlement review of third-party deals of $600+ for fair-market value. |
| **Revenue sharing** | Post-House, schools paying athletes directly, up to a per-school cap. |

---

## Finishing this section

**To replace the placeholder [Discussion summary](#1-discussion-summary) with the real meeting
notes**, do either of these:

1. **Pull from Granola (recommended).** Enable the **Granola** connector for the chat (connector /
   plug settings → toggle Granola **on for this chat**), then ask to pull the investor/planner
   meeting. The flow is `list_meetings` → identify the meeting → `get_meeting_transcript` /
   `query_granola` → the summary gets rewritten from the actual notes.
2. **Paste the notes.** Drop the Granola summary or transcript into the chat and it'll be distilled
   into §1 and woven through the rest of the map.

*This is a living document — edit freely. The three Mermaid diagrams render automatically on GitHub,
Notion, and [mermaid.live](https://mermaid.live).*
