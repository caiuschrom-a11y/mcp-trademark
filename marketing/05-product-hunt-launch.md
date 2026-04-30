# ProductHunt launch kit (mcp-trademark)

## Tagline (60 chars)
USPTO trademark watcher — self-host, $149 lifetime

## Description (260 chars)
Watch USPTO daily for marks similar to yours. CLI + MCP server (Claude/Cursor/Windsurf compatible). Look-alike, sound-alike, and token-overlap scoring with class filters. Self-host on a Raspberry Pi. Replaces $50–500/mo SaaS for indie brand owners.

## Maker comment (first comment, post 12:01am PT)

```
Hi PH 👋

Two months ago a friend's seed-stage startup got quoted $600/mo to
watch their 4 marks at one of the legacy trademark-watch services.

They have $0 trademark-watching budget. Their alternative was a
weekly spreadsheet check at the USPTO website.

I checked. The USPTO data is public. The TSDR API is free. The whole
"watching" service is a curated alerts queue. So I built one for indie
brand owners and IP attorneys at small firms.

What it does:
🔎 Searches USPTO daily for marks similar to ones you watch
📊 Three independent scoring axes: look-alike (Levenshtein), sound-alike
   (Soundex), salient-token overlap (Jaccard)
🏷️ Class-aware filtering (don't flag a software mark when watching food)
🛠️ Both CLI (cron-friendly) and MCP server (Claude/Cursor/Windsurf)
💾 Local SQLite — your watch list never leaves your machine
📜 MIT licensed — modify, embed, white-label

Pricing:
$149 — lifetime self-host (5 marks)
$299 — lifetime Pro (25 marks + Claude semantic similarity)
$19/mo — managed plan (we host, email digest)

Free tier: pip install mcp-trademark — fully functional, just BYO ops.

Looking for honest feedback from PH IP attorneys, brand owners, and
fellow indie hackers.

If you want a free lifetime license: I'm giving 10 to the first 10 PH
upvoters who try it and DM feedback. Reply here or DM @[handle].
```

## Hunter outreach (DM template)

> Hi {name} — launching this on PH on {date}: a self-hostable USPTO
> trademark watcher for indie brand owners. Replaces ~$500/mo SaaS at
> $149 lifetime. MCP-server compatible with Claude. You've hunted
> [their last hunt] which is why I think this fits your audience.
> Would you be willing to be the hunter? Happy to give you a free
> lifetime + a 30-min walkthrough.

## Launch-day checklist
- [ ] Schedule launch for Tue/Wed (PH peak)
- [ ] Notify hunter 48h before
- [ ] Post maker comment within 5 min of going live
- [ ] First 5 upvotes: from clearly-real accounts, NOT bots
- [ ] Reply to every comment same-day (PH ranks engagement)
- [ ] Post to ProductHunt's Telegram + Discord
- [ ] Cross-post to LinkedIn, Twitter, Reddit at 9am PT
- [ ] Have a "What's Next" post ready for 4pm PT engagement bump

## Common PH-comment responses prepared

Q: "How is this different from BrandShield / Corsearch?"
A: We don't compete with enterprise. CompuMark and Corsearch are the
right answer for AmLaw firms watching 500+ marks across 30+ countries.
We're for the SaaS founder watching their company name + 2 product
names in 3 classes. Different segment, different price point.

Q: "Why MCP?"
A: Because for 1–10 marks, the conversational UX is actually better
than a dashboard. Brand owners aren't IP power-users. They want to ask
"anything new on Pipely?" and get an answer.

Q: "Is the USPTO API stable?"
A: TSDR is documented and stable. The Trademark Search endpoint we
use for fuzzy queries is documented but less guaranteed; v0.2 will
have a bulk-data-feed fallback for resilience.

Q: "Open-sourced?"
A: MIT license on PyPI. The Gumroad bundle adds the "lifetime updates"
contractual guarantee and a commercial-use clarification. The code is
the same.
