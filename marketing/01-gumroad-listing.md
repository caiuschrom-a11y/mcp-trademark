# Gumroad listing — USPTO Trademark Watcher (MCP + CLI)

## Title (66 chars max for SEO)
USPTO Trademark Watcher — MCP Server + CLI for Brand Owners

## Subtitle / Tagline
Watch the USPTO daily for new filings similar to your trademarks. Self-host. Pay once. $149.

## Price tiers

| Tier | Price | Includes |
|------|-------|----------|
| Self-Host Lifetime | $149 | Full source, MCP server, CLI, 5 watched marks, lifetime updates |
| Pro Self-Host | $299 | Above + Slack/email alerts, 25 watched marks, semantic similarity (Claude-powered) |
| Managed Plan | $19/mo | We host it, daily scans, email digest |

## Listing description (paste into Gumroad)

```
Stop paying $50–500/month to CompuMark or Corsearch.

This is a one-time-purchase trademark watcher you install yourself. It runs
on your machine, hits the public USPTO API, and alerts you when new filings
come in that look or sound like your marks.

WHO IT'S FOR
• Solo founders defending a brand name
• In-house counsel watching 5–25 brands without an outside-counsel budget
• IP attorneys who want a script, not a SaaS subscription
• Trademark hobbyists / domain investors

WHAT YOU GET
• MCP server — talks to Claude, Cursor, Windsurf, any MCP host
• CLI tool — `tmwatch search/watch/scan/alerts` (cron-friendly)
• Local SQLite watch list — your data never leaves your machine
• Similarity scoring: look-alike (Levenshtein), sound-alike (Soundex),
  salient-token overlap, class-aware filtering
• Full source code (MIT) — modify or extend freely

WHY IT EXISTS
Brand owners with 1–25 marks are stuck. CompuMark/Corsearch start at $50/mo
PER MARK. CT Corporation is enterprise-priced. Free DIY means manually
checking USPTO weekly — you'll miss things. This sits in the middle.

WHAT IT DOESN'T DO (yet)
• EUIPO / WIPO Madrid (US-only at v0.1)
• Image / logo similarity (text marks only)
• Automated email alerts (CLI prints them; pipe to your own mailer)

ROADMAP — included in lifetime
v0.2: Email digest sender
v0.3: Semantic similarity via Claude
v0.4: International (EUIPO, WIPO)
v0.5: Image/logo similarity (CLIP embeddings)

INSTALL (5 minutes)
1. Download the bundle
2. pip install -e .
3. tmwatch watch "Acme Corp" --classes 009,042
4. tmwatch scan
Done. Add to cron for daily.

LICENSE: MIT. Use it commercially, embed in client work, white-label it.
```

## Cover image prompt (for Midjourney / Flux)
> "minimal flat illustration of a magnifying glass over a US trademark
> certificate, dark navy background with off-white accent, 16:9 banner,
> editorial illustration style, no text"

## Tags
trademark, ip, legal, uspto, mcp, claude, cursor, monitoring, alerts,
brand-protection, self-host, python

## Discount codes to seed
- LAUNCH50 — $50 off — first 20 buyers
- INDIE — $30 off — for solo founders / indie hackers
- ATTORNEY — $0 off but adds 5 marks to managed plan free for 3 months

## Refund policy
60-day no-questions refund. Posted on listing. Builds trust at this price.
