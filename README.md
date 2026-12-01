<div align="center">

# Startup Scout

### Turn the world's startup funding news into ready-to-test business ideas for Bangladesh

**Delivered to WhatsApp every morning, researched, scored and fact-checked.**

<img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"> <img alt="Google Gemini" src="https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white"> <img alt="Modal" src="https://img.shields.io/badge/Modal-000000?style=for-the-badge&logo=modal&logoColor=white"> <img alt="Supabase" src="https://img.shields.io/badge/Supabase-3FCF8E?style=for-the-badge&logo=supabase&logoColor=white"> <img alt="WhatsApp Cloud API" src="https://img.shields.io/badge/WhatsApp%20Cloud%20API-25D366?style=for-the-badge&logo=whatsapp&logoColor=white"> <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white"> <img alt="vLLM" src="https://img.shields.io/badge/vLLM-FF6F00?style=for-the-badge&logo=nvidia&logoColor=white">

</div>

<table align="center">
<tr>
<td align="center" valign="top"><img src="docs/screenshots/digest.png" width="260" alt="Morning digest"><br><sub><b>Morning digest</b></sub></td>
<td align="center" valign="top"><img src="docs/screenshots/card.png" width="260" alt="Opportunity card"><br><sub><b>Opportunity card</b></sub></td>
</tr>
</table>

<p align="center"><sub>Illustrative screens. Startups and figures shown are example data.</sub></p>

<br>

> [!IMPORTANT]
> **Every funding round is a signal.** An investor has just validated that a problem is real and worth paying to solve.
> Startup Scout captures those signals from around the world, filters excluded industries and balances the scoring pool, and turns
> the rest into concrete opportunities for the Bangladeshi market and for selling globally from Bangladesh.

## Why it matters

> [!NOTE]
> The best early-stage opportunities are often proven somewhere else first. The evidence exists, but it is scattered
> across many publications, countries and languages, and none of it accounts for local realities: mobile-wallet
> payments, Bangla-first users and Facebook-driven commerce.
>
> Startup Scout does the research and the local adaptation automatically, so each day starts with a short, curated
> list of ideas instead of an endless news feed.

## What it does

### Discover
<table>
<tr><td width="50%" valign="top"><b>Daily intelligence briefing</b><br>A morning WhatsApp digest with the strongest local opportunities, the strongest opportunities to sell abroad, extra ideas from other industries and a snapshot of what was funded worldwide overnight.</td><td width="50%" valign="top"><b>Global coverage</b><br>Y Combinator (directory and the Launch YC board) and the US, Europe, India, Pakistan, the Middle East, Africa, Southeast Asia, China and Bangladesh. Non-English sources are translated automatically.</td></tr>
<tr><td width="50%" valign="top"><b>Balanced results</b><br>Picks come from different industries, with a cap on AI-first companies, so the list reflects the whole market rather than one trend.</td><td width="50%" valign="top"><b>Watchlists and alerts</b><br>Follow a sector, stage, country or company and get notified only when something new happens.</td></tr>
</table>

### Decide
<table>
<tr><td width="50%" valign="top"><b>Opportunity cards</b><br>Each pick opens with a fact-checked profile of the funded startup, read from its website and the news: what it does, how it works, its customers, how it makes money, team, traction and funding. Then a concise brief: the Bangladesh version, the global angle, the AI angle and what it takes to launch. Save, Skip and More are attached to the short card; More opens the evidence, score reasons and a 30-day validation plan.</td><td width="50%" valign="top"><b>Three-track scoring</b><br>Every startup is scored for the Bangladeshi market, for global sales from Bangladesh, and as a service business run from Bangladesh: demand, adoption readiness, competition, regulation, economics, remote delivery, cost advantage, trust, reachability and repeatable revenue. Code computes weighted market scores. Capital, build type, team size and licence route are shown separately.</td></tr>
<tr><td width="50%" valign="top"><b>On-demand deep dives</b><br>Local competitors, comparable startups that failed and why, a revenue model with pricing in taka, key risks and a first-week plan.</td><td width="50%" valign="top"><b>Verified facts only</b><br>Every name and figure is checked against the sources the system actually read. Anything unverified is removed or marked unknown.</td></tr>
</table>

### Validate
<table>
<tr><td width="50%" valign="top"><b>Idea notebook</b><br>Save ideas and move them from exploring to testing to a decision, with your reasons recorded.</td><td width="50%" valign="top"><b>Validation kits</b><br>A customer interview script in Bangla with English translations, landing-page copy, price points to test and a launch plan.</td></tr>
<tr><td width="50%" valign="top"><b>Private field notes</b><br>Notes are processed only by a self-hosted open-source model. The system tracks which assumptions are holding and which are at risk.</td><td width="50%" valign="top"><b>Focused Q&A</b><br>Ask questions about any card or saved idea and get answers grounded in that material.</td></tr>
</table>

### Operate
<table>
<tr><td width="50%" valign="top"><b>Personalised ranking</b><br>Saves and skips refine future recommendations, within limits that keep results broad.</td><td width="50%" valign="top"><b>Weekly and monthly reports</b><br>New Y Combinator companies worth a look every week; funding trends in markets like Bangladesh every month.</td></tr>
<tr><td width="50%" valign="top"><b>Private web archive</b><br>A secure, searchable archive of every card with filters, plus a board view of your notebook. Sign in from your phone with one tap.</td><td width="50%" valign="top"><b>Built for reliability</b><br>Multiple AI models back each other up, including a self-hosted fallback, with budget controls that keep it on free tiers. Overloaded providers are retried patiently, a run that mostly fails stops and retries itself, and if Google cannot be reached at all the bot keeps retrying through the morning and sends the digest late instead of spending GPU budget.</td></tr>
</table>


## Opportunity scoring

Every candidate is first classified cheaply with Flash-Lite (region, sector, AI-first, whether the product is known). The pool is then balanced before scoring: the US is capped at 35%, Europe at 15%, China at 10%, and Bangladesh plus similar markets target at least 40%. Regional caps can relax when other regions run out; shortages are recorded. AI-first startups are capped at 40% of the scored pool and 4 across picks and explore rows.

Every startup is scored on three tracks, each with its own dimensions and no technology or founder-profile bonus: **Bangladesh** (a local version), **global** (a product sold abroad from Bangladesh) and **service** (done-for-you work for clients, delivered through software by a team in Bangladesh, in any industry). The service track weighs how many clients have the need, whether they already pay for it, Bangladesh's cost edge, whether buyers can be reached remotely, and whether it is the same job every month for many clients; work that cannot be delivered online through software has no service version. **Strong** starts at 8, **Promising** at 6.5 and **Watch** at 5; anything lower is **Low**. When a market has no sensible version, the card says so instead of listing scores. Shown scores round half up, and the verdict word always matches the number shown (7 is Promising, 8 is Strong). A funding round is evidence of demand, not traction: without stated users, customers or revenue, demand abroad stays at 7 or below. The digest has 6 picks: 2 per track (change with `mix 2+2+2`). Tracks take turns picking; each pick in a track comes from a different sector, and a sector appears at most twice per digest. On a slow day, Watch ideas fill each track first, then any track up to 6. At least 1 eligible pick comes from outside the US.

Effort is labelled separately: build type, capital (bootstrap, seed or venture), team size, licence route and time to revenue. Use `ambition any|lean|seed|venture` to filter the capital range. Unknown products are never shown, including hidden "stealth" listings and vague labels such as "a digital product". Cards and digest rows share one place label: the country when known, otherwise the news source's region (for example "India news") or "country unknown".

All providers, keys, settings and fallback groups are configured in `config.yaml` and run through Pydantic AI. Both Google keys work in parallel. A "high demand" rejection from Google is retried with backoff and does not count against the daily caps. Private notes stay on the authenticated self-hosted endpoint; those long requests stream so they survive Modal's 150-second limit on silent requests, and the bot waits for the GPU to wake first. `--dev` selects Flash-Lite only, preserving stronger-model quota.

## Architecture

### System overview

One serverless application on Modal runs the schedule, the daily pipeline, the WhatsApp webhook and a self-hosted fallback model; Supabase holds the state.

```text
  DATA SOURCES
  ┌────────────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐
  │ Regional funding   │ │ YC directory │ │ Hacker News  │ │ Google News  │ │ TrustMRR         │
  │ feeds, worldwide   │ │ new batches  │ │ launches     │ │ by region    │ │ verified revenue │
  └─────────┬──────────┘ └──────┬───────┘ └──────┬───────┘ └──────┬───────┘ └────────┬─────────┘
            └───────────────────┴────────────────┼────────────────┴──────────────────┘
                                                 │  Firecrawl reads sites that block crawlers
                                                 │
  MODAL · SERVERLESS APPLICATION                 ▼
  ┌────────────────────┐  spawns  ┌──────────────────────────────┐  calls   ┌───────────────────────────┐
  │ tick               ├─────────►│ pipeline                     ├─────────►│ AI providers              │
  │ scheduler          │          │ collect · extract · classify │          │ Gemini 4 Hydrogen: judge  │
  │ digest timing,     │          │ balance · score · shortlist  │          │ Flash-Lite: bulk reading  │
  │ reports, budget    │          │ research · cards · digest    │          │ Gemma 4: fallback         │
  └─────────┬──────────┘          └──────────────┬───────────────┘          └─────────────┬─────────────┘
            │                                    │ reads / writes                         │ last resort
            │                                    ▼                                        ▼
            │                     ┌──────────────────────────────┐          ┌───────────────────────────┐
            │                     │ Supabase Postgres            │          │ Qwen on dedicated GPU     │
            │                     │ private schema · row-level   │          │ self-hosted · vLLM        │
            │                     │ security · pgvector          │          │ the only model for notes  │
            │                     └──────────────▲───────────────┘          └─────────────▲─────────────┘
            │                                    │ reads / writes                         │ private notes
            │                     ┌──────────────┴───────────────┐  spawns  ┌─────────────┴─────────────┐
            │                     │ web · FastAPI                ├─────────►│ message worker            │
            │                     │ signed webhook               │          │ commands · buttons ·      │
            │                     │ private web archive          │          │ notebook · watches        │
            │                     └──────────────▲───────────────┘          └─────────────┬─────────────┘
            │ morning digest                     │ signed events                          │ replies
            ▼                                    │                                        ▼
  ┌──────────────────────────────────────────────┴────────────────────────────────────────────────────┐
  │                        WHATSAPP CLOUD API  ◄──────────────►  OWNER'S PHONE                        │
  └───────────────────────────────────────────────────────────────────────────────────────────────────┘
```

### Daily pipeline

Every stage is automated; AI is used only where judgement is needed, and two safety checks run before anything is sent.

```text
  ┌──────────────────────────────────────────────────────────────────────┐
  │ COLLECT      polite RSS and API fetching · conditional requests ·    │
  │              per-host rate limits · Firecrawl for blocked sites      │
  └───────────────────────────────────┬──────────────────────────────────┘
                                      ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │ PRE-FILTER   multilingual funding keywords, no AI cost               │
  └───────────────────────────────────┬──────────────────────────────────┘
                                      ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │ EXTRACT      Flash-Lite reads articles in batches on both keys,      │
  │              translates to English, pulls company, round, investors  │
  └───────────────────────────────────┬──────────────────────────────────┘
                                      ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │ MERGE        same website or name = one startup, one round per raise │
  └───────────────────────────────────┬──────────────────────────────────┘
                                      ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │ CLASSIFY     Flash-Lite labels region, sector, AI-first and whether  │
  │              the product is known · skip list applied                │
  └───────────────────────────────────┬──────────────────────────────────┘
                                      ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │ BALANCE      regional and AI-first shares set the scoring pool,      │
  │              up to 120 startups · shortages recorded                 │
  └───────────────────────────────────┬──────────────────────────────────┘
                                      ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │ SCORE        Hydrogen rates dimensions; code weights them into       │
  │              Bangladesh, global and service scores · evidence rules ·│
  │              taste nudge                                             │
  └───────────────────────────────────┬──────────────────────────────────┘
                                      ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │ SHORTLIST    2 Bangladesh · 2 global · 2 service, tracks take turns  │
  │              Watch fills slow days · sectors · AI-first cap · novelty│
  └───────────────────────────────────┬──────────────────────────────────┘
                                      ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │ RESEARCH     live search for local competitors and past failures,    │
  │              the company website (homepage + product, pricing, about)│
  └───────────────────────────────────┬──────────────────────────────────┘
                                      ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │ WRITE CARDS  Hydrogen, one card per pick, in parallel                │◄─────────────────┐
  └───────────────────────────────────┬──────────────────────────────────┘                  │
                                      ▼                                                     │
  ┌──────────────────────────────────────────────────────────────────────┐                  │
  │ FACT GATE    every name and figure must appear in the sources,       │                  │
  │              otherwise the sentence is removed                       │                  │
  └───────────────────────────────────┬──────────────────────────────────┘                  │
                                      ▼                                                     │
  ┌──────────────────────────────────────────────────────────────────────┐  score dropped   │
  │ RE-CHECK     re-score after research, re-run the selection           ├──────────────────┘
  │                                                                      │  swap in reserve
  └───────────────────────────────────┬──────────────────────────────────┘
                                      ▼
  ┌──────────────────────────────────────────────────────────────────────┐
  │ DELIVER      digest · explore rows · worldwide funding snapshot ·    │
  │              watch alerts · quality audit                            │
  └──────────────────────────────────────────────────────────────────────┘
```

### AI routing and fallback

Private data never reaches a third-party provider, and the briefing keeps running when a provider is unavailable.

```text
                                ┌────────────────────────┐
                                │     AI job request     │
                                └────────────┬───────────┘
                                             ▼
                                ┌────────────────────────┐    yes    ┌──────────────────────────────┐
                                │ uses private notes?    ├──────────►│ Qwen on our own GPU          │
                                └────────────┬───────────┘           │ data never leaves our infra  │
                                             │ no                    └──────────────▲───────────────┘
                                             ▼                                      │
  ┌────────────────────────────────────────────────────────────────┐                │
  │ ASSIGNED MODEL                                                 │                │
  │ ┌──────────────────────┐   in parallel  ┌───────────────────┐  │                │
  │ │ main key             │◄──────────────►│ backup key        │  │                │
  │ └──────────────────────┘                └───────────────────┘  │                │
  │ daily caps · rate spacing · schema validation · usage log      │                │
  │ overload backoff: same key, other key, one more pass later     │                │
  └────────────────────────────────┬───────────────────────────────┘                │
                                   │ both keys fail                                 │
                                   ▼                                                │
                      ┌────────────────────────┐                                    │
                      │ Gemini Flash-Lite      │                                    │
                      └────────────┬───────────┘                                    │
                                   │ both keys fail                                 │
                                   ▼                                                │
                      ┌────────────────────────┐                                    │
                      │ Gemma 4                │                                    │
                      └────────────┬───────────┘                                    │
                                   │ both keys fail                                 │
                                   ▼                                                │
                      ┌────────────────────────┐    no: a card or chat              │
                      │ bulk daily job?        ├──────────────────┐                 │
                      └────────────┬───────────┘                  ▼                 │
                                   │ yes              ┌────────────────────────┐    │
                                   ▼                  │ budget guard           ├────┘
                      ┌────────────────────────┐      └────────────────────────┘
                      │ wait for Google: retry │
                      │ every 30 min to 13:00  │
                      └────────────┬───────────┘
                                   │ still unreachable
                                   ▼
                      ┌────────────────────────┐
                      │ "skipped today" notice │
                      └────────────────────────┘
```

### WhatsApp message lifecycle

The webhook answers within seconds; the real work happens in an asynchronous worker, exactly once per message.

```text
Owner        WhatsApp API     web · FastAPI      Postgres          worker          AI router
  │                │                │                │                │                │
  │  message or button tap          │                │                │                │
  ├────────────────►                │                │                │                │
  │                │  POST /webhook, signed          │                │                │
  │                ├────────────────►                │                │                │
  │                │                ├─ verify signature, ignore other numbers          │
  │                │                │                │                │                │
  │                │                │  store once, by message id      │                │
  │                │                ├────────────────►                │                │
  │                │                │  move the 24-hour window        │                │
  │                │                ├────────────────►                │                │
  │                │  200 OK, within seconds         │                │                │
  │                ◄────────────────┤                │                │                │
  │                │                │  spawn async job                │                │
  │                │                ├─────────────────────────────────►                │
  │                │                │                │  claim the message exactly once │
  │                │                │                ◄────────────────┤                │
  │                │  deliver queued digest first    │                │                │
  │                ◄──────────────────────────────────────────────────┤                │
  │                │                │                │                │  deep dive, kit or answer
  │                │                │                │                ├────────────────►
  │                │                │                │                │  validated structured output
  │                │                │                │                ◄────────────────┤
  │                │                │                │  save card, idea, note or signal
  │                │                │                ◄────────────────┤                │
  │                │  reply: text, buttons or list   │                │                │
  │                ◄──────────────────────────────────────────────────┤                │
  │  delivered     │                │                │                │                │
  ◄────────────────┤                │                │                │                │
  │                │                │                │                │                │
```

## Technology and safeguards

<table>
<tr><td width="50%" valign="top"><b>Technology</b><br>
Google Gemini for analysis, with Gemma and a self-hosted Qwen model as fallbacks · serverless application on Modal ·
PostgreSQL on Supabase with row-level security and pgvector · WhatsApp Cloud API · FastAPI · vLLM</td>
<td width="50%" valign="top"><b>Safeguards</b><br>
Messages go only to the owner · signed, idempotent webhooks · WhatsApp's messaging window enforced with a pending
queue · private notes stay on self-hosted infrastructure · budget guard · daily quality audit</td></tr>
</table>

## Getting started

> [!TIP]
> You need free accounts with **Google AI Studio**, **Meta for Developers** (WhatsApp Cloud API), **Supabase** and **Modal**.

```bash
git clone https://github.com/ShahidAhmed7/startup-scout.git && cd startup-scout
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
cp .env.example .env                      # add your credentials
.venv/bin/python -m scout.db.migrate
.venv/bin/modal secret create scout-secrets --from-dotenv .env
.venv/bin/modal deploy app.py
.venv/bin/python -m scout.status          # verify the setup
```

Preview a full run without sending messages or retaining pipeline changes (usage accounting remains):

```bash
.venv/bin/python -m scout.run --dry --dev
.venv/bin/python -m pytest -q             # unit tests; never touch real services
```

> [!TIP]
> Customise ambition, excluded industries, model routing and dimensional scoring weights in `config.yaml`, and the news
> sources in `sources.yaml`.

## License

Licensed under the [Apache License 2.0](LICENSE). Copyright 2026 ShahidAhmed7.
