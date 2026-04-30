# I built a $149 trademark watcher because CompuMark wanted $500/mo

Cross-post-ready for: dev.to, hashnode, medium, indiehackers.com.
Length: ~1100 words. Keep code blocks for SEO.

---

## Title (A/B test these)
- I built a $149 trademark watcher because CompuMark wanted $500/mo
- Self-host trademark watching: an MCP server you can run on a Raspberry Pi
- Replacing a $500/mo SaaS with 600 lines of Python and an MCP server

## Cover image
Same as Gumroad cover.

## Body

A few months ago a friend at a 12-person YC company asked me how to watch
their trademark. They had filed for a name (let's call it "Pipely"). They
wanted to know if anyone else filed something close — a sound-alike, a
look-alike, a typo-squat — so their attorney could oppose it.

I started looking at trademark-watch services. The cheapest reasonable
option was around **$50/month per mark** at CompuMark and Corsearch.
Enterprise-tier offerings like CT Corporation start in the low four
figures. For a 12-person startup with 4 trademarks across 3 international
classes, that's $200–$2400/month before they have a single watcher
configured properly.

I checked the USPTO. Their data is **public**. The Trademark Status &
Document Retrieval (TSDR) API is **free**. The Trademark Search system
is open. Why is "watching" a $5K/year SaaS?

So I built it.

## What it does

```bash
# Add a watch
tmwatch watch "Pipely" --classes 009,042 --threshold 0.75

# Scan now (or cron this)
tmwatch scan
> scanning 'Pipely'...
> 1 new alert(s):
>   [0.87] PYPELY (sn:9876543) vs. Pipely — strong look-alike, phonetically similar

# Or use it from Claude / Cursor / Windsurf via MCP
```

It hits the USPTO public endpoints, scores incoming marks for similarity
(Levenshtein for typos, Soundex for sound-alikes, Jaccard token overlap
for word-order swaps), filters by international class, and stores
de-duplicated alerts in a local SQLite.

## Architecture

```
┌──────────────────┐      ┌──────────────────┐
│ tmwatch CLI      │      │ MCP server       │
│ (cron-friendly)  │      │ (stdio, Claude)  │
└────────┬─────────┘      └─────────┬────────┘
         │                          │
         ▼                          ▼
   ┌─────────────────────────────────────┐
   │ shared core: search, score, store    │
   ├─────────────────────────────────────┤
   │ uspto.py    — TSDR + search HTTP     │
   │ match.py    — fuzz + soundex + jaccard │
   │ storage.py  — SQLite watch + alert    │
   └─────────────────────────────────────┘
```

The whole thing is ~600 lines of Python. Two test files. One pyproject.toml.

## The one part I'm proud of: similarity scoring

Trademark similarity isn't string distance. The USPTO and case law care
about three independent things:

1. **Look-alike** — would a consumer reading them confuse them?
   "Acme" vs "Acmee" — yes. Levenshtein/token-set ratio handles this.
2. **Sound-alike** — would a consumer *hearing* them confuse them?
   "Pfizer" vs "Phyzer" are spelled different but Soundex codes match.
3. **Token overlap** — even with reordering, do the salient words match?
   "Pipely Sales" vs "Sales Pipely" — yes, modulo stop-words.

I score all three independently, take the max, and call out *which*
dimension fired in the alert notes. That last part is what attorneys
care about — they need to brief their associate on *why* this filing
flagged.

```python
def score(senior_mark: str, candidate_mark: str) -> Match:
    look = fuzz.token_set_ratio(s, c) / 100.0
    s_codes = [_soundex(t) for t in s.split() if t]
    c_codes = [_soundex(t) for t in c.split() if t]
    sound = 1.0 if (set(s_codes) & set(c_codes)) else 0.0
    overlap = jaccard(_tokens(senior_mark), _tokens(candidate_mark))
    return Match(score=max(look, sound, overlap), look_alike=look,
                 sound_alike=sound, token_overlap=overlap)
```

## Why an MCP server?

The CLI is the workhorse. The MCP server is *distribution*.

When a brand owner asks Claude:
> "Has anyone filed something close to my mark 'Pipely' recently?"

Claude can call `tm_search` directly. When they say:
> "Watch this one for me and tell me if anything new shows up."

Claude calls `tm_watch_add` and the next time the user asks for an
update, `tm_watch_scan` runs and reports.

That's a much better UX than a dashboard, for a small enough number of
marks. For people watching 200+ marks, the CLI + cron + email digest is
the better fit.

## Pricing decision

- $19/mo per managed mark, OR
- **$149 lifetime** for the self-host bundle (5 marks)
- $299 lifetime Pro (25 marks + Claude semantic similarity)

The math at 5 marks:
- CompuMark/Corsearch: $250–$2500/mo = $3K–$30K/year
- This: $149 once. Break-even week 3.

## What's next

- Email digest sender (currently just CLI; need SES/Resend integration)
- Semantic similarity via Claude embeddings (catches "Apple" vs "Apple
  Music" type expansions that string-match misses)
- EUIPO / WIPO Madrid for non-US watches
- Image / logo similarity via CLIP

## Where to get it

- Gumroad (lifetime self-host): [link]
- PyPI (free, bring-your-own-tooling): `pip install mcp-trademark`
- smithery.ai (one-click MCP install): [link]
- GitHub source: [link]

If you build something with it, reply here or DM me on Twitter — I'd love
to see it.

---

## Tags
#mcp #trademark #python #legaltech #indiehackers #saas #buildinpublic
