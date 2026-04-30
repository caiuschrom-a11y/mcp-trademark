# Reddit launch posts (mcp-trademark)

## r/legaltech

**Title:** Open-source trademark watcher (MCP + CLI) — alternative to CompuMark/Corsearch for small brands

**Body:**
Hey r/legaltech — built this because a friend's startup balked at $250/mo
to watch four marks at CompuMark.

It's a self-hostable USPTO trademark watcher. CLI + MCP server (so it
works inside Claude/Cursor/Windsurf for the conversational use case).

Scoring axes:
- Look-alike (Levenshtein/token-set)
- Sound-alike (Soundex)
- Salient-token overlap (Jaccard)
- Class-aware filtering

It's not a CompuMark replacement at the enterprise level — no image
similarity, no global jurisdictions, no curated alerts queue. But for
the 1–25-mark indie/SMB use case it's a 95% solution at <1% of the cost.

Pricing: $149 lifetime self-host, $19/mo per managed mark. PyPI + smithery
for the dev distribution path.

Source / Gumroad link in comments. Curious what features the in-house
counsel here would want next — semantic similarity via embeddings is
queued, but image/logo CLIP would be heavier work and I want to know if
that's the right next step.

---

## r/IndieHackers

**Title:** Built and launched a $149 SaaS-replacement in 2 days. Here's the math.

**Body:**
TL;DR: I built a USPTO trademark watcher to replace CompuMark/Corsearch
for small brand owners. CompuMark is $50–500/mo per mark; mine is $149
lifetime. Built in ~2 days. Here's the breakdown.

**The opportunity**
CompuMark and Corsearch are great products but priced for AmLaw 100 and
Fortune 500. Indie founders with 1–4 trademarks get stuck. They either
(a) eat the $200–800/mo for marks they could lose if missed, or (b)
DIY-check the USPTO weekly and miss things.

**The build**
- 600 LOC Python
- USPTO TSDR API (free, public, no key)
- Levenshtein + Soundex + Jaccard for similarity
- SQLite for the watch list
- MCP server wrapper so Claude/Cursor/Windsurf users can run it
  conversationally
- Click CLI for cron use

**Distribution**
- Gumroad ($149 lifetime, 10% fee, they handle tax)
- PyPI (free; brings devs into the funnel for the paid Pro tier)
- smithery.ai (MCP marketplace, free listing)

**Pricing tiers**
- $149 self-host lifetime (5 marks) ← entry point
- $299 self-host Pro (25 marks + semantic Claude similarity)
- $19/mo managed (we host, daily scan, email digest)

**Predicted economics at modest traction**
- 100 self-host buyers/year @ $149 = $14.9K (after Gumroad 10% = $13.4K)
- 50 managed @ $19/mo = $11.4K/year
- $25K-ish first year possible from this single niche.

**What I'd love feedback on**
- Pricing — is $149 leaving money on the table for the lifetime tier?
- Discoverability — Gumroad + PyPI + smithery + this post + dev.to.
  What else?
- Should the managed tier use email digest, Slack alerts, or both?

---

## r/Trademark

**Title:** I built a free-to-try trademark watcher (CLI + Claude integration). Looking for IP attorneys to break it.

**Body:**
Long-time r/Trademark lurker. I built a self-hostable USPTO watcher that
scans for marks similar to ones you've added. Free trial via PyPI:

```bash
pip install mcp-trademark
tmwatch watch "your mark" --classes 009,042
tmwatch scan
```

What I'm hoping you'll tell me:
- Does the similarity scoring catch the conflicts you'd actually flag?
- What does it miss vs. how you'd brief an associate?
- The class-overlap filter — too narrow, too loose?

Honest feedback over feature requests. If it doesn't catch the cases
you care about, it's not useful and I want to know.

(Self-promo disclosure: there's a paid bundle on Gumroad for $149 — but
the PyPI version is fully functional. The bundle adds a "lifetime
updates" guarantee + commercial-use license clarity.)
