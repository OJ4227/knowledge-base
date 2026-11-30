---
type: meta
name: Source candidates 2026-11-29
updated: 2026-11-29
---

# Source candidates (for owner review)

Nothing here is subscribed or accepted. Once decided, accepted rows move to
`meta/sources.md` and this file is deleted.

**Current intake:** of the source notes with a `publication` field, 30 are `tldr.tech`, 5
`substack.com`, 1 Anthropic.

**Volume** is posts per month. `~` means the feed held less than 30 days, so the figure is
extrapolated and rough. Feed checks were run on 2026-11-29. They show the feed responds
with recent posts, not that Reader ingests it well or that full text is free.

## Readwise: wave 1 (recommended, about 130 posts a month)

| Source | Per month | Why | Feed |
|---|---|---|---|
| Import AI | 4 | research and policy | `https://importai.substack.com/feed` |
| Interconnects | 2 | models, post-training | `https://www.interconnects.ai/feed` |
| Ahead of AI | 1 | concept-note material | `https://magazine.sebastianraschka.com/feed` |
| Google DeepMind | 12 | primary tier | `https://deepmind.google/blog/rss.xml` |
| The Robot Report | ~40 | robotics gap | `https://www.therobotreport.com/feed/` |
| IEEE Spectrum Robotics | 9 | robotics gap | `https://spectrum.ieee.org/feeds/topic/robotics.rss` |
| SemiAnalysis | 8 | compute gap | `https://newsletter.semianalysis.com/feed` |
| Chips and Cheese | 4 | compute gap | `https://chipsandcheese.com/feed` |
| Crunchbase News | ~30 | funding | `https://news.crunchbase.com/feed/` |
| TechCrunch venture | ~23 | funding | `https://techcrunch.com/category/venture/feed/` |

## Readwise: later, after measuring wave 1

| Source | Per month | Note | Feed |
|---|---|---|---|
| OpenAI news | 87 | primary, but noisy | `https://openai.com/news/rss.xml` |
| NVIDIA developer blog | 50 | mostly tutorials and product | `https://developer.nvidia.com/blog/feed` |
| Simon Willison | ~75 | high signal, many short posts | `https://simonwillison.net/atom/everything/` |
| Latent Space | ~38 | AI engineering | `https://www.latent.space/feed` |
| Sifted | ~120 | European startups, very high volume | `https://sifted.eu/feed` |
| Hugging Face blog | 28 | not the HF Papers feed | `https://huggingface.co/blog/feed.xml` |
| Next Platform | 22 | compute | `https://www.nextplatform.com/feed/` |
| Google Research | 9 | primary | `https://research.google/blog/rss/` |
| Robohub | 13 | robotics research | `https://robohub.org/feed/` |
| Ben's Bites | 7 | likely overlaps TLDR | `https://www.bensbites.com/feed` |
| Stratechery | ~19 | check paywall | `https://stratechery.com/feed/` |

## Problems with rows in `meta/sources.md`

- smol.ai AI News: `https://news.smol.ai/rss.xml` has nothing newer than 2026-09-09.
- TechCrunch funding tag: nothing newer than 2026-10-22. Use the venture category.
- The Batch: the feed URL tried returned 404. Try the email newsletter.
- Humanoids Daily (new candidate): the URL tried returned no feed items.
- Not checked: The Information, Dealroom, CB Insights, The Humanoid Hub, HF Papers.

## Tavily: starter queries

For topics the feeds cover poorly. Eight daily queries at 1 credit each is about 240 of the
1,000 free monthly credits. Set `search_depth="basic"` explicitly: the docs say
`topic=news` may otherwise raise it to advanced (2 credits).

1. humanoid robot funding round
2. humanoid robot commercial deployment
3. robotics foundation model release
4. China humanoid robot company announcement
5. AI accelerator chip announcement
6. AI startup seed or Series A funding
7. AI company acquisition
8. AI agent reliability production failure

Untested. Run each once and check relevance and duplication before scheduling.

## YouTube

Suggested channels, from model knowledge; upload recency and feeds **not checked**:
Dwarkesh Patel, Latent Space, No Priors, Training Data (Sequoia), Machine Learning Street
Talk. Robotics interview channels still need research.

- Search results say Reader can subscribe to channels and show transcripts (third-party
  sources and the Readwise changelog). **Not verified:** that the Reader API returns the
  transcript to `collect_readwise.py`. Test with one saved video before building anything.
- `youtube-transcript-api` is often blocked from cloud-provider IPs (library docs, as
  reported by search), which conflicts with moving to a cloud runner.

## Twitter/X (Reader List subscription)

The owner's List has no members yet. Starter accounts, from model knowledge; handles and
current activity **not checked**: `@karpathy`, `@simonw`, `@natolambert`, `@jackclarkSF`,
`@dylan522p`, `@DrJimFan`, `@chelseabfinn`, `@svlevine`, `@adcock_brett`,
`@TheHumanoidHub`.

Reader sends two digests a day. The Readwise changelog records breakages and fixes during
2026, so treat it as a bonus feed.

## Before adding volume

`collect_readwise.py` keeps only the first 500 words of each document
(`EXCERPT_WORD_LIMIT`). The handover records 31 of 35 captures truncated. Long essays and
transcripts would lose most of their content. Raising the limit increases Triage input
cost, and `tools/triage.py` sends all captures in one call, so it would also need batching
as volume grows. Neither cost has been estimated.
