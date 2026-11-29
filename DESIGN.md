# AI / Robotics / Startups Knowledge Base — Design & Intent

The design record for this vault. Read it before working on the vault's architecture, its
agents, or its tooling. If you change the design, update this file in the same commit.

**Status: design agreed; vault scaffolded and vertical slice complete (2026-10-01).**
See §11 and §12.

`CLAUDE.md` is the Claude Code entry point. This file remains the permanent source of truth
for accepted design decisions.

---

## 1. Purpose

A markdown knowledge base covering **AI, robotics, and the startups / growing companies**
in those industries. Viewed in **Obsidian**. Populated largely by **automated agents** from
a curated set of trusted sources, plus hand-curated reference material.

Primary uses, in priority order:

1. **Reference knowledge store.** Two kinds:
   - *Evergreen concepts* — how modern AI / LLM systems actually work: MCP, inference and
     serving layers, RAG, agent architectures, context engineering, quantization,
     speculative decoding, eval methods, and so on. This is foundational understanding, not
     news, and much of it is not new.
   - *Current-state lookups* — "what is the latest on technology X / thread Y".
2. **Trend & change tracking** — how companies, technologies, and themes evolve over time.
3. **Deal / opportunity sourcing** — track startups for investment / partnership / scouting.

It must keep the owner up to date on **technological developments**, not just business
events — technical progress is a first-class stream.

Mental model: an **AI wiki** — atomic pages, heavy interlinking, Maps of Content (MOCs),
and "infoboxes" implemented as YAML frontmatter.

**Single vault, not several.** Concepts, tracked technologies, threads, companies, and
people all live in one repo, separated by folder and `type:`. The cross-linking between
them is the core value, and Obsidian has no good cross-vault linking. If concepts ever need
to be published standalone, that is an export problem to solve then, not a reason to
fragment now.

---

## 2. Core principles

These shape every agent and script. Do not violate them without an explicit decision
recorded here.

- **Detect with scripts, repair with LLMs.** Mechanical, deterministic work (link checking,
  schema validation, RSS parsing, structured-data ingestion) is plain code — run often,
  cheap. LLM agents are reserved for judgment: extraction from prose, dedup decisions,
  link suggestions, curated-summary writing, concept drafting.

- **Event ledger vs derived state** (applies to *tracked* notes — companies, technologies,
  threads). Each such note is an append-only event ledger (the `## Timeline`) plus derived
  state (frontmatter + curated prose). Trust lives in the ledger; frontmatter is a rollup
  of it. This is event-sourcing for a wiki.

- **Concepts are the exception** — evergreen explainers, refined in place, no mandatory
  timeline. See §5.

- **Opinion is a second exception to the ledger.** Analysis/commentary with no underlying
  event (taxonomy value `opinion`, §6) is never written to a `## Timeline` — it isn't an
  event to source-of-truth. A kept opinion piece surfaces in the daily digest and, if
  durable, a thread's `## Key links` — never the ledger.

- **LLM pipeline stages call the Anthropic API directly, with a structured-output schema
  — not the Claude Code subscription.** Decided 2026-10-22 for Triage; applies to every
  future LLM stage (Enrich, Gardener, the digests) unless explicitly revisited here.
  `output_config.format` (or `client.messages.parse()`) constrains token generation
  server-side, so malformed JSON, missing required fields, and invalid enum values are
  structurally impossible rather than merely checked after the fact — important for an
  unattended job with no one watching the output. The alternative (shelling out to
  `claude -p` against the owner's Pro subscription, no separate token cost) was
  considered and explicitly deferred, not ruled out: headless mode's own
  `--output-format json` controls the CLI's response envelope, not a schema
  constraint on the model's generated content, so that path would need prompt
  engineering + Pydantic validation + a retry loop to approximate (never match) the same
  guarantee, and risks silently billing as separate API usage anyway if any
  `ANTHROPIC_API_KEY` is ambient in the environment (a reported Claude Code billing
  bug). Estimated at well under $15/month for Triage+Enrich at 3 runs/week on current
  source volume — **revisit if added sources push real cost high enough to matter**; the
  subscription path is the fallback, not dismissed.

- **Triage's default model is `claude-opus-5`, chosen by live measurement, not assumed.**
  Decided 2026-10-27 against the 11-case eval (`tools/evals/`) after multiple live runs:
  Sonnet 5 scored 16/20 twice at default effort and again at `xhigh` (no improvement from
  more thinking depth — ruling out "not enough effort" as the cause), while Opus 5 scored
  20/23 on the full case set at a cost within the same range as Sonnet (~$0.38 vs.
  ~$0.33–0.41 per run) — contrary to the ~2.5×-cost assumption made before any real
  numbers existed. `triage.py --model`/`run_eval.py --model` keep this a flag, not a
  hardcoded choice, so it can be re-measured if either model's behavior or pricing
  changes. One reproducible gap survived model and effort changes (a fan-out item
  intermittently dropped in `fanout-oxide-hardware`) — noted as a likely prompt-level
  issue to revisit, not a reason the model choice is wrong.

- **Enrich emits typed action buckets and runs in bounded, stateful batches.** Decided
  2026-11-23 after the original polymorphic action schema allowed `pending_fact` to omit
  its payload and both models later produced truncated JSON under the expanded sentinel
  schema. The model-facing result has one required array per action type, with required
  action-specific fields; Python normalizes those buckets for validation/application.
  Production calls are bounded to 12 items, 40 entity mentions, and 20,000 output tokens.
  A repeated unresolved entity forces a batch boundary so accepted pending facts and
  previewed new notes update the in-memory resolution state before its next mention.
  Static rules and changing item data are separate prompt blocks so the former can be
  cached. Preview performs every model call and validates all actions before writing
  anything, then persists the accepted actions in a git-ignored review artifact. The plan
  includes input, accepted-action, rejected-proposal, schema, and per-file vault-state
  hashes; rejected proposals remain reviewable but are never applied. Apply fails closed
  if any hash is stale and consumes the exact accepted plan without another model call.
  Entity resolution and its fingerprint cover content notes only (concepts, companies,
  people, technologies, topics), not repository metadata such as `CLAUDE.md`; prompt,
  rule, schema, taxonomy, template, pending-state, and rejected-link inputs are fingerprinted
  separately. The 88-item live preview completed in 14 batches with 263 accepted actions
  and zero hard-guard rejections.
  Opus passed the representative 12-item/37-entity capacity case; Sonnet returned truncated
  JSON, so Opus is required for this backlog shape unless a future eval demonstrates
  otherwise.

- **Immutable timeline.** Timeline entries are never rewritten or silently deleted. They may
  be *moved* to a linked archive note (log rotation — see §9). Corrections are new entries,
  not edits.

- **Additive changes auto-apply; destructive changes are proposed.** Agents may add links,
  aliases, MOC memberships, `related:` entries, and cited timeline bullets on their own
  (logged in the weekly digest). Merges, deletions, content removal, and restructuring go
  to a human review queue (`meta/review/`).

- **Every agent-written fact in a tracked note is cited.** No uncited timeline bullets; no
  frontmatter fact without a supporting cited timeline entry. Lint enforces this.

- **Curated sections are off-limits to agents** except the one designated
  `## State of the art` / `## Current state` block per tracked note. Concept notes are
  curated end to end; agents draft and propose, the owner approves.

- **Grow by relevance, not by target.** A tracked entity gets its own note only when it has
  ≥2 independent mentions or the owner flags it. This is the main defense against bloat.

- **Products and business units do not get tracked notes.** Product-surface events (for
  example ChatGPT or Codex) and business-unit events (for example Google Cloud) are
  ledgered on the owning company's page. Do not add `product` or `business-unit` note
  types: doing so would turn every named organizational/product surface into a candidate
  entity and defeat the anti-bloat rule. `technology` remains for independently useful
  tracked artefacts — notable models, hardware, robots, frameworks, and benchmarks — while
  reusable methods and effective ways of using AI belong in `concepts/` and threads. Two
  Enrich golden cases enforce product→owner and business-unit→owner routing and forbid
  both standalone-note and pending-entity actions for the child entity; Opus passed the
  initial live run 8/8.

---

## 3. Repo / vault structure

```
knowledge-base/
├── concepts/             # evergreen explainers of how modern AI/LLM systems work
├── companies/            # one atomic note per company
│   └── _timeline/         # rotated timeline archives (see §9)
├── people/               # founders, key operators, notable researchers
├── technologies/         # specific tracked things with a lifecycle:
│                         #   models (Claude 4), hardware (GB200), robots (Figure 02),
│                         #   frameworks, benchmarks
├── topics/               # MOCs and "threads" — long-running narratives (see §6)
├── inbox/                # agent drop zone: unprocessed raw captures
├── sources/              # one note per source item (provenance)
│   └── _snapshots/        # local archived copies of source content
├── digests/              # weekly "what changed" summaries
├── dashboards/           # Dataview queries
├── templates/            # static note skeletons (one per type)
└── meta/                 # schema.md, taxonomy.md, agent-instructions/ (one file per
                          # stage), sources.md, rejected-links.md, pending-entities.md,
                          # health/, review/
```

Three reference layers, all in one vault:

- **`concepts/`** — evergreen. "MCP", "inference layer", "KV cache", "RAG". Stable.
- **`technologies/`** — specific tracked artefacts with a lifecycle and a timeline.
- **`topics/`** — threads: narratives that accumulate developments over time.

Everything links back to the concept layer.

The vault **is** the git repo. `.obsidian/` is committed so config is portable.

---

## 4. Note types & schemas

Full schemas will live in `meta/schema.md`. Summary:

**concept** (`type: concept`) — `type, name, aliases, category (protocol|architecture|
technique|infra|eval|primitive|...), related[], maturity (emerging|established|contested|
fading), updated`.
Body, curated end to end: `## Definition` · `## How it works` · `## Why it matters` ·
`## Variants / alternatives` · `## Related concepts` · `## Developments` (optional — just
links out to the threads / technologies where change is tracked) · `## Sources`.
No mandatory `## Timeline`. Refined in place.

**company** — `type, name, aliases, status (active|stealth|acquired|shut-down), founded, hq,
sectors[], stage, total_funding_usd, last_round{type,amount_usd,date,lead[]}, people[],
watchlist, priority, created, updated`.
Body: `## Summary` (curated) · `## What they do` (curated) · `## Timeline` (agent-appended,
cited) · `## Funding history` · `## People` · `## Competitors` · `## Open questions` ·
`## Key milestones` (gardener-curated).

**person** — `type, name, aliases, role, current_company, past_companies[], notable_for`.

**technology** — `type, name, category (model|hardware|robot|framework|benchmark), status,
first_seen, key_orgs[], related[], concepts[], maturity, updated`.
Body: `## What it is` (curated) · `## Why it matters` (curated) ·
`## State of the art` (gardener-maintained) · `## Timeline` · `## Key links`.
Product surfaces and business units are explicitly excluded; their events live on the
owning company note.

**topic / MOC / thread** — `type: moc`. Curated intro + `## Current state`
(gardener-maintained) + running `## Timeline` of linked developments + embedded Dataview.

**source** — `type: source, title, publication, authors[], published, accessed, url,
archive_url, local_copy, tier (primary|secondary|tertiary), superseded_by?`.
Body: `## Extract` with the quoted passage(s). **Immutable once written.**

**capture** (`type: capture`) — raw/classified Stage 1 output living in `inbox/`; no
required fields beyond `type`, never a link target, removed once Triage processes it.

Conventions: ISO 8601 dates everywhere. `[[wikilinks]]` for every entity mention.
Frontmatter lists (not tags) for structured facets; tags only for cross-cutting workflow
state (e.g. `#deal-flow/contacted`). Curated blocks marked `<!-- curated -->`.

---

## 5. Concept notes — how they are populated

Different from the daily pipeline. Concept notes are the stable layer; the pipeline links
*to* them far more than it edits them.

- **On-demand.** The owner asks for a concept note; an agent researches and drafts it
  (cited), the owner curates and approves.
- **Gap detection.** When Triage / Enrich repeatedly encounters a term with no concept
  note, it flags it in `meta/health/report.md` for creation — it does not auto-create.
- **Linking, not editing.** The daily pipeline adds `[[concepts/...]]` links from
  developments; it does not rewrite concept bodies.
- **Refresh.** The gardener updates a concept's curated explanation only when the field
  genuinely shifts, and proposes non-trivial rewrites for review rather than applying them.
- Concept notes are sourced (a `## Sources` section) but not ledgered fact-by-fact — they
  are explainers, not audit trails.

---

## 6. Capture taxonomy

Every capture is classified on two axes (full list will be in `meta/taxonomy.md`):

**Domain:** `ai` · `robotics` · `hardware/compute` · `business`

**Development type:** `model-release` · `research` · `capability-demo` · `product` ·
`hardware` · `benchmark` · `open-source` · `funding` · `m&a` · `people-move` · `shutdown` ·
`policy` · `opinion`

`opinion` is commentary/analysis with no underlying event — kept only when it makes a
non-obvious claim (judged on the body, never the headline; see `meta/taxonomy.md`). It
never produces a `## Timeline` entry (§2); it surfaces in the daily digest and, if
durable, a thread's `## Key links`.

Only ~4 of ~12 types are business events — technical developments dominate by design.

**Threads** are the "stay up to date" mechanism: `topics/` MOCs that are ongoing storylines
(e.g. *Humanoid manipulation*, *Test-time compute*, *Custom silicon vs NVIDIA*,
*On-device models*, *Agent reliability*). A capture links into the specific entity, the
relevant thread, and any concept it touches. To catch up on a subject, read one thread note
top-down.

---

## 7. The agent pipeline

Six stages. Target runtime: **Claude cloud routines committing to a GitHub repo**
(runs unattended; owner pulls into local Obsidian). Prototype prompts locally with
`/schedule` first, migrate once stable.

**Stage 1 — Collectors (one per source modality).** Fetch + light extraction into
`inbox/` as raw captures, each already linked to a freshly created `sources/` note.
- `collect-readwise` — Readwise Reader API (paid subscription; **built and verified against
  a live account**, see `tools/collect_readwise.py`). Newsletters subscribe directly to the
  account's `@feed.readwise.io` address (no Gmail hop, avoids SPF breakage from
  forwarding); RSS/Atom feeds are added in the same Reader inbox. A script pulls every
  document updated since the last run (`GET /api/v3/list/` with `updatedAfter`, paginated
  via `nextPageCursor`) and writes each as a raw capture. Content comes from
  `withHtmlContent=true` (there is no separate "full content" field — HTML is converted to
  plain text locally). Replaces the earlier dedicated-Gmail + Miniflux/Feedbin plan
  outright — one subscription, one API, one auth path for both modalities. Highlights/notes
  (`parent_id` set) are filtered out — only top-level documents become captures.
  - Also covers **curated Twitter/X List subscriptions**: Reader can subscribe to any
    public X List the same way as an RSS feed, delivering two digests a day (AM/PM) of new
    posts from that list — fetched by Readwise's infrastructure, not the owner's X account,
    so none of the ban/scraping risk below applies. Scoped to a small number of
    purpose-built Lists (e.g. "AI researchers," "robotics founders"), never full-timeline or
    whole-platform monitoring. Readwise itself flags the underlying Twitter integration as
    experimental/dependent on X API stability — treat it as a bonus feed, not
    load-bearing.
- `collect-tavily` — Tavily news-search API (free tier: 1,000 credits/month). Daily,
  date-bounded (`since: last_run`) queries per tracked thread/domain using `topic=news`;
  covers topics with no dedicated newsletter or feed. Distinct from the generic web-search
  tool excluded below — Tavily's date-range + news-topic filtering gives a real
  incremental-fetch contract.
- `collect-youtube` — `youtube-transcript-api` (free, open-source, no API key) against a
  curated channel/video list. Pulls full transcripts for keynotes, podcasts, and launch
  videos that exist nowhere else in text form.
- `collect-github-releases` — script
- `collect-filings` — SEC EDGAR Form D, script
- No dedicated research-paper pipeline (see §8). Important papers arrive via newsletters
  and one aggregated pre-ranked feed (e.g. HF Papers weekly top).
- **Direct Twitter/X scraping or API use, and Reddit entirely, are excluded from Stage 1**,
  permanently, not just deferred: neither has a free, stable, ban-safe way for *this
  project's own infrastructure* to answer "what's new since last run" (no free API tier for
  X; Reddit's free API and scraping are both fragile/rate-limited for an unattended daily
  job). The one exception is curated Twitter/X List subscriptions **via Readwise** (above),
  since Readwise's infrastructure does the fetching, not a self-run scraper or API client.
  Beyond that, both platforms remain available as an on-demand web-search tool inside
  Enrich/Gardener for gap-filling a thin note — never as a self-built scheduled collector.

Collectors also trigger archival: submit the URL to web.archive.org, save a local snapshot
to `sources/_snapshots/`.

**Stage 2 — Triage (one LLM agent, daily).** Reads all raw captures, applies the taxonomy
(§6) consistently, dedupes across streams in one context, emits classified items. **Fans
out, not 1:1**: a single newsletter capture commonly bundles several independent
developments, so Triage emits one classified item per development, not one per input file.
Opinion content is classified `opinion`, not blanket-dropped — see §6, §2. Flags unfamiliar
recurring terms as concept-note gaps.

**Stage 3 — Enrich (one LLM agent, daily).** Routes each classified item to the relevant
company / technology / thread note(s) and adds `[[concepts/...]]` links. Appends dated,
cited `## Timeline` bullets tagged `milestone` or `routine` for every non-`opinion` item
(an `opinion` item routes to a thread's `## Key links` instead — never the ledger, §2).
Updates frontmatter rollups. Creates new tracked notes from templates only under the "≥2
mentions or flagged" rule. Never rewrites prose. Never touches curated blocks. Never edits
concept bodies.

**Stage 4 — Daily digest (LLM, daily, after Enrich).** Summarizes only that day's Enrich
output — a short daily read, not a rollup. Writes `digests/YYYY-MM-DD.md`:

```
## Watchlist alerts         (companies with watchlist: true that got a new Timeline entry today)
## Opinion & analysis       (today's kept opinion items, with their recorded reason)
## Technical developments   (AI / Robotics / Compute-hardware)
## Threads that moved
## Business                 (Funding / People / M&A / Shutdowns)
## New entities added today
## Concept gaps flagged
```

**Watchlist alerts** is the change-tracking mechanism for watchlisted companies — the
`watchlist: true` company field (§4) already exists and already drives the `Deal flow` and
`Stale watchlist` dashboards; this adds the missing "notify me" half. Any `## Timeline`
entry Enrich adds today to a `watchlist: true` company surfaces here, `#milestone` and
`#routine` alike — the owner wants routine mentions visible too, not just major events.
There is no separate notification channel (no email/Slack/push): the daily digest file
*is* the alert, read like the rest of the pipeline's output.

**Stage 5 — Gardener (LLM, weekly; deep sweep monthly).** Consumes the lint report and
scans the vault: dedup proposals, unlinked-mention linking, `related:` suggestions, MOC
membership, dead-link repair, refresh of `## State of the art` / `## Current state` blocks,
concept-explanation refresh proposals, timeline rotation (§9), and writes
`meta/health/report.md`. Additive fixes auto-apply and are logged; destructive ones go to
`meta/review/YYYY-WW.md`.

**Stage 6 — Weekly digest (weekly).** Writes `digests/YYYY-WW.md`, a deeper rollup, split so
technical signal is not drowned by business noise:

```
## Technical developments  (AI / Robotics / Compute-hardware)
## Threads that moved
## Business  (Funding / People / M&A / Shutdowns)
## New entities added this week
## Concept gaps flagged
## Gardener changes applied
```

Runs alongside, not instead of, the daily digest (Stage 4) — daily is a quick same-day
read; weekly is the deeper rollup plus gardener output.

**Lint (script, every commit + nightly).** Deterministic detection only — fixes nothing.
Broken internal links, frontmatter schema violations, orphans, stubs, dead external links
(weekly), stale watchlist entries, curated-section tampering, uncited agent-added bullets,
frontmatter facts with no supporting cited entry. Hard errors fail the commit.

Orphans are a weak signal, not a defect: concept notes (lookup targets) and `seed: true`
notes are excluded, and a link is never added just to clear orphan status — see
`meta/agent-instructions/lint.md`.

- **Scraping and the web-search tool are not Stage 1 modalities.** A web-search call is a
  point-in-time query, not a subscription — it can't cheaply answer "what's new since last
  run," and using it on a schedule would reintroduce the cross-agent dedup problem this
  design avoids (see below). RSS/Atom and documented APIs give a free, stable,
  incremental-fetch contract instead. Scraping is reserved for sources with no feed but a
  stable page structure (YC directory, layoffs.fyi — see `meta/sources.md`, `scrape (avoid;
  only if no alternative and ToS permits)`), and only as a last resort. Both scraping and
  web-search remain available for one-off manual backfill and for on-demand gap-filling
  inside Enrich/Gardener when a note is flagged thin — just never as a recurring collector.

### Why the pipeline is shaped this way

- **Split ingest by source modality, never by domain or technical-vs-business.** Sources are
  cross-cutting (one newsletter issue carries model releases, funding, and policy).
  Splitting by output category forces every agent to read every source, worsens cross-agent
  dedup (the same event is AI *and* robotics *and* business), and creates endless boundary
  disputes. Source-modality splits align with how data is actually fetched and parsed.
- **Structured sources (RSS, GitHub releases, EDGAR) need no LLM** for the fetch step — a
  real cost saving. Only newsletter prose needs an extracting agent.
- **One shared Triage context** dedupes better than any number of coordinating agents.
- **A dedicated research-paper agent was considered and rejected** — high volume, and the
  trusted newsletters already do that triage well.

---

## 8. Provenance & trust model

The wiki must be reliable, and every statement in a tracked note must be traceable to its
source.

- **Source notes** are created at ingestion, one per item, immutable, archived
  (web.archive.org + local snapshot in `sources/_snapshots/`). Corrections / retractions →
  a new source note plus `superseded_by:` on the old one.
- **Every timeline bullet cites** one or more `[[sources/...]]`. Frontmatter values must
  each trace to a cited timeline entry (lint cross-checks).
- **Source tiers:** `primary` (filing, press release, official blog), `secondary`
  (reputable journalism), `tertiary` (newsletter summary, aggregator, speculation).
- **Claim status** when not clean: `confirmed` (default) · `reported` · `rumored` ·
  `disputed`. A material claim resting on a single tertiary source is written `rumored` and
  flagged for review.
- **Conflicts** are recorded with attribution, never silently resolved.
- **Concept notes** carry a `## Sources` section but are not ledgered fact-by-fact.
- **Viewing sources in Obsidian:** hover-preview the `[[sources/...]]` link to see the
  extract; the backlinks pane on a source note shows every claim resting on it; audit
  dashboards in `dashboards/` list rumored / disputed / single-source / dead-archive claims.
- Git provides the third leg: which agent run added a claim, and when. Source note = where
  it came from. Ledger = what was claimed. Together = a full chain from any statement back
  to its origin.

**Research papers** are deliberately *not* ingested directly — too high-volume, and the
trusted newsletters already do that triage. Deep dives are pull-on-demand: when a thread
heats up, backfill key references into its `## Key links` section.

---

## 9. Timeline growth / log rotation

Immutable ≠ one file forever. Realistic volume is manageable (a typical company runs ~50
entries over 5 years ≈ 3k words), but hot entities and the enrich agent's per-run context
cost still need bounding.

- Enrich tags each bullet `milestone` or `routine`.
- Gardener rotates: `routine` entries older than ~18–24 months move to
  `companies/_timeline/<slug>-archive.md`, leaving a `→ [[<slug>-archive]]` pointer.
  `milestone` entries and everything recent stay in the main note. Citations survive the
  move (they are links).
- `## Key milestones` (curated, gardener-maintained) at the top is the read path; the full
  timeline is the audit trail consulted occasionally.
- Year subheadings (`### 2026`) for folding.

Net: the main note stays roughly bounded regardless of how long an entity is tracked,
agent context cost stays flat, and nothing is ever actually lost.

---

## 10. Obsidian setup

Obsidian is a **read/browse surface** for the owner. Writing is done by Claude Code and the
pipeline agents (plain markdown, direct to file). The owner pushes ordinary content and
code changes manually. Claude Code automatically commits and pushes only the shared context
documents described below.

One community plugin: **Dataview** — the dashboards and the threads' "Key entities" blocks
are Dataview queries. Nothing else is required.

- **Templater** is not used — `templates/` are static skeletons that Claude/agents copy;
  manual note creation is "duplicate the file".
- **Obsidian Git** is not used — the owner runs git directly. (Revisit only if mobile
  editing against the repo ever becomes a need.)

Vault = repo. Commit `.obsidian/` (config only; plugin code is not vendored — install
Dataview from the community store on each machine).

### Cross-session continuity

The repository, rather than any Claude account, holds shared working context:

- `HANDOVER.md` records current implementation state, verification, blockers, and next
  actions.
- `meta/ongoing-discussions.md` records unresolved design reasoning without preserving raw
  transcripts.
- This file records accepted durable decisions.

`CLAUDE.md` requires these documents to be maintained. Project hooks load current context
at session start, check for missing updates when a turn stops, and commit/push edits to
these three allowlisted documents. The synchronization hook never stages unrelated files,
force-pushes, pulls, or resolves conflicts.

---

## 11. Open decisions

Active reasoning, alternatives, and next questions live in
`meta/ongoing-discussions.md`. Once the owner accepts a decision, its durable outcome and
rationale are incorporated into the relevant section of this document.

---

## 12. Build order

Priority change (owner, 2026-11-29): expanding input sources (the rest of step 5) comes
before the daily digest (step 6), so later stages are built against broader input.

1. ✅ Scaffold the vault: folders, `templates/`, `meta/schema.md`, `meta/taxonomy.md`,
   `meta/agent-instructions/`, `meta/sources.md`, starter dashboards, README, `.obsidian/`.
2. 🚧 Seed by hand: concept notes, ~20–40 companies, core threads. **Vertical slice done**
   (3 concepts, 3 companies, 2 threads, 1 person, 1 source) and validated in Obsidian —
   still to scale up to the full set.
3. ✅ `tools/lint.py` + pytest fixtures. Errors block; warnings inform. Writes
   `meta/health/lint-report.md`.
4. ✅ Write + prototype the Triage and Enrich prompts against a handful of manually-pasted
   captures.
5. Resolve the source-delivery decision; build collectors one at a time (RSS first).
6. Add the daily digest (with watchlist alerts), then Gardener, then the weekly digest.
7. ✅ Write `CLAUDE.md`. Added during scaffolding to provide cross-device continuity while
   explicitly separating owner-directed build work from the pipeline rules in
   `meta/agent-instructions/`.
8. Migrate the stable pipeline to cloud routines + a GitHub remote.

---

## 13. Source shortlist

Kept in full in `meta/sources.md`. Starting points:

- **AI:** Import AI, The Batch, Interconnects (Nathan Lambert), AI News (smol.ai),
  Ben's Bites, Stratechery, The Information; HF Papers weekly top (aggregated feed).
- **Robotics:** The Robot Report, IEEE Spectrum Robotics, The Humanoid Hub.
- **Compute / hardware:** SemiAnalysis, The Next Platform, Chips and Cheese.
- **Startups / funding:** Crunchbase Daily, Dealroom, Sifted, TechCrunch (funding),
  CB Insights, YC directory, **SEC EDGAR Form D**, layoffs.fyi.

Prefer RSS + official APIs + forwarded email over scraping; respect ToS.
