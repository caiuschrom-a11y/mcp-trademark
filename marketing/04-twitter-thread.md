# Twitter / X launch thread (mcp-trademark)

## Hook tweet

> Built a $149 trademark watcher in 2 days that replaces a $500/mo SaaS
> for indie brand owners.
>
> Stack: 600 lines of Python, USPTO public API, MCP server for Claude.
>
> Here's how it works and the pricing math 🧵

## Tweet 2

> The problem: CompuMark and Corsearch start at $50/mo *per mark*.
> A 12-person startup with 4 trademarks across 3 classes was looking
> at $600/mo. Their alternative was checking the USPTO manually on a
> spreadsheet.

## Tweet 3

> The data is public. TSDR API is free. Trademark search system is
> open. The whole "trademark watching" SaaS market is a curated alerts
> queue with a UI.
>
> So I curated. 600 lines of Python. Three similarity heuristics.

## Tweet 4

> Similarity scoring is the heart of it.
>
> Look-alike: Levenshtein/token-set ratio (catches "Acme" vs "Acmee")
> Sound-alike: Soundex (catches "Pfizer" vs "Phyzer")
> Overlap: Jaccard on salient tokens (catches "Pipely Sales" vs "Sales Pipely")
>
> Max of the three. Class-aware filter on top.

## Tweet 5

> The MCP server is the distribution play.
>
> A brand owner asks Claude:
> "Watch the mark 'Pipely' in classes 9 and 42. Alert me when something
>  scores above 0.75."
>
> Claude calls tm_watch_add. Next morning, tm_watch_scan reports new
> conflicts. Conversational ops, no dashboard.

## Tweet 6

> Pricing:
>
> $149 lifetime self-host (5 marks)
> $299 lifetime Pro (25 marks + Claude semantic similarity)
> $19/mo managed (we run it; email digest)
>
> Sold on Gumroad (KYC'd, takes ~10%, files tax). PyPI free for devs.

## Tweet 7 — call to action

> Distribution: Gumroad bundle, PyPI package, and listed on smithery.ai
> for one-click MCP install in Claude Desktop.
>
> Links + dev.to writeup with the actual code below. Reply with marks
> you're watching and I'll demo it on yours.
>
> [link]

## Image cards

- Card 1: Side-by-side pricing — CompuMark vs ours
- Card 2: 4-line CLI demo screenshot
- Card 3: MCP-in-Claude conversation screenshot

## Hashtags (use 1-2 max in body, never on hook)

#trademark #legaltech #buildinpublic #python #indiehackers #mcp
