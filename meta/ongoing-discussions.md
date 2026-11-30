---
type: meta
name: Ongoing discussions
updated: 2026-11-29
---

# Ongoing discussions

Unresolved design work shared across Claude Code sessions. Update an existing section as
the reasoning develops. Once the owner accepts a decision, record it in `DESIGN.md` (or the
more specific permanent document) and remove the section from this file.

## One knowledge base or two

**Status:** Open. Owner asked on 2026-11-29 whether startup tracking and AI/robotics
developments should be separate knowledge bases, each sending a digest. `DESIGN.md` §1
(single vault) stands unless the owner changes it.

**Evidence (`inbox/_triage/2026-10-27.json`, one early, narrow source mix):** 32 of 36
`business`-tagged items also carry a technology domain; 11 of 33 cited sources yielded
both deal events (funding, M&A, people moves, shutdowns) and other items; deal events are
11 of 88 items.

**Claude's recommendation:** keep one vault and collection pipeline; produce two digests
(technology, startups). The startup purpose is the weaker one: the ≥2-mentions rule tends
to leave a once-mentioned young company without a note, while several notes created are
large incumbents. A startup digest should read items directly, including single mentions,
and the promotion rule for startups may need its own design (not yet decided). Revisit a
split if startup data needs different access (private deal notes, sharing) or CRM-like
tooling.

**Owner input, 2026-11-29:** startup tracking is for general scouting, so the ≥2-mentions
rule works against it. The owner plans to track startups in other sectors later and asked
whether that is the point to split, or whether an early split is easier.

**Claude's view:** don't split now. The pipeline is still changing, so two copies would
mean every fix made twice. Decide when the next sector is chosen: sectors that share
AI/robotics concepts and sources (e.g. AI in healthcare) fit one vault; unrelated ones
(e.g. non-AI fintech) are the real case for a split. Meanwhile, keep a later split cheap by
making the pipeline's vault-specific inputs (taxonomy, sources, rules) configuration rather
than code. Separately, startups need a first-mention path: Claude's proposal is that a
young private company with a scouting-relevant event (funding, launch, leaving stealth)
gets a company note on first mention, with incumbents still under the ≥2 rule. This would
change `DESIGN.md` §2 and needs a definition of "startup".

**Next step:** Owner names the likely next sectors and decides on the first-mention rule.

## Daily digest prerequisites

**Status:** Open (raised in the 2026-11-29 state review; nothing accepted).

- **Digest input:** Timeline bullets carry event dates, not the date Enrich added them, so
  "today's Enrich output" cannot be read from the notes. Kept opinions with no `key_link`
  are not in any note (both threads' `## Key links` are empty). Claude's recommendation: a
  committed per-run manifest of applied actions plus opinion items, rendered by a
  deterministic script, adding an LLM only if the output needs synthesis (the latter would
  change `DESIGN.md` §7, which specifies an LLM stage).
- **Watchlist ownership:** Enrich-created company notes include seven with
  `watchlist: true` (Amazon, Apptronik, Cognition, Instinct, Meta, NVIDIA, OpenAI), making
  10 of 13 companies watchlisted. No watchlist rule was found in the Enrich instructions.
  Claude's recommendation: owner-only field, new notes default to `false`, owner resets the
  current values.

**Next step:** Owner decides both before the digest is built (now after source expansion).

## Production scheduling / collector hosting

**Status:** Deferred until the local pipeline is stable, but the shape of the eventual
answer is now clearer.

`collect-readwise` is a batch job (wakes up, fetches what's new, writes files, exits), not
a long-running service — it does **not** require leaving a laptop plugged in and running.
Running it locally now (manually, or via `cron`/`launchd` whenever convenient) is fine for
prototyping: if a run is skipped, nothing is lost, since the watermark just picks up a wider
window next time. The committed `meta/collector-state.json` watermark (see `HANDOVER.md`)
was specifically designed so switching from a local machine to an always-on runner later
doesn't require migrating state — whichever runner does a `git pull` picks up exactly where
the last run left off.

**Alternatives for the always-on runner:** GitHub Actions (free scheduled workflows; this
repo already has a GitHub remote) or the "Claude cloud routines" `DESIGN.md` §7/§12 already
names as the target.

**Next step:** Revisit once the collectors, Triage, Enrich, Gardener, and Digest stages have
been exercised locally — then choose between GitHub Actions and Claude cloud routines and
wire up the schedule.

## Collector implementation details

**Status:** Exploring — `collect-readwise` is built and running; these are the remaining
before-code questions for the other collectors.

**Resolved (via `collect-readwise`, see `HANDOVER.md`):**

- API keys live in `tools/.env` (git-ignored, Read-denied for Claude in
  `.claude/settings.json`), loaded as environment variables.
- Watermark/state storage: `meta/collector-state.json`, committed (see "Production
  scheduling / collector hosting" above for why).
- No web.archive.org submission yet — deferred, needs separate S3-style archive.org
  credentials; `archive_url` stays blank (`missing-archive` warning, already tolerated by
  schema/lint).

**Still unresolved:**

- Where source snapshots and failed captures are queued for review (not yet needed —
  `collect-readwise` hasn't hit a failure case).
- The initial Tavily query list: which threads/domains get a daily date-bounded query, kept
  small enough to stay inside the 1,000-credit/month free tier. Tavily connectivity is
  confirmed (manual test); the script itself isn't written.
- The initial YouTube channel/video list to track, and adding `collect-youtube` to
  `meta/sources.md` / `DESIGN.md` §7 as a planned source (owner has requested this; not yet
  done).
- Which public Twitter/X Lists to subscribe to via Readwise (see `DESIGN.md` §7) — needs
  curating (e.g. "AI researchers," "robotics founders"). The List currently has no
  members/digests (checked live via the API); `collect_readwise.py` will pick up this
  content automatically once it starts flowing, no code change needed — but nothing to
  verify against yet.

- Whether to add sources in waves (Claude's recommendation: yes, measuring volume and cost
  after the first) or all at once.
- Whether a separate `collect-youtube` is needed: Reader may supply transcripts through
  the existing collector (unverified). This would change `DESIGN.md` §7 if accepted.
- The 500-word capture limit and unbatched Triage, given more and longer sources.

Candidates for all of these are in `meta/review/source-candidates-2026-11-29.md`.
Expanding sources is the owner's chosen next step (2026-11-29).

**Next step:** Owner reviews the candidates; test one YouTube video through the Reader API.

## Paid company-data APIs

**Status:** Deferred.

Crunchbase or PitchBook may improve deal-sourcing coverage, but their cost is not justified
until real usage demonstrates a coverage gap.

**Next step:** Measure gaps using public sources before evaluating paid APIs.

## Initial tracked set

**Status:** Partially implemented.

The vertical slice exists, but the full starter set of concepts, threads, and seed
companies remains open.

**Next step:** Expand in reviewable batches while exercising the Enrich conventions.

