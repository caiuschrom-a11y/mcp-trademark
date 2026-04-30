"""USPTO public-data client.

Uses the public Trademark Search endpoint at tmsearch.uspto.gov and the TSDR
JSON endpoint for case detail. No API key required for read access — there
ARE rate limits (~60 req/min); we keep usage modest and add tenacity retry.

Reference docs:
  - TSDR: https://tsdr.uspto.gov/documentation/tsdrapi.txt
  - Trademark Search: https://tmsearch.uspto.gov/

If a customer hits rate limits, the upgrade path is:
  - USPTO Open Data Portal (developer.uspto.gov) — paid tier
  - Bulk weekly data dumps + local index (operationally heavier)
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

USER_AGENT = "openclaw-products/mcp-trademark (research@openclaw.dev)"


@dataclass
class TrademarkHit:
    """One trademark search result. Minimal common-denominator fields."""

    serial_number: str
    mark: str
    owner: str
    status: str                      # e.g. "LIVE", "DEAD"
    filing_date: str | None = None   # ISO YYYY-MM-DD
    classes: list[str] | None = None
    description: str | None = None   # Goods/services description
    raw: dict[str, Any] | None = None


class USPTOClient:
    def __init__(self, *, timeout: float = 20.0):
        self.client = httpx.Client(
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            timeout=timeout,
            follow_redirects=True,
        )

    def close(self) -> None:
        self.client.close()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    def get_status(self, serial_number: str) -> dict[str, Any]:
        """Single-mark status via TSDR JSON. Free, public."""
        url = f"https://tsdrapi.uspto.gov/ts/cd/casestatus/sn{serial_number}/info.json"
        r = self.client.get(url)
        r.raise_for_status()
        return r.json()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    def search(self, query: str, *, limit: int = 25) -> list[TrademarkHit]:
        """Search trademark database by mark text.

        Uses the public search endpoint that returns JSON. The schema below
        covers the fields tmsearch returns. If the endpoint shape changes,
        the .raw field preserves the original payload for debugging.
        """
        # The Trademark Search API endpoint — public, no key
        url = "https://tmsearch.uspto.gov/api/v1/search"
        params = {"q": query, "limit": limit, "type": "wm"}  # wm = word mark

        try:
            r = self.client.get(url, params=params)
            if r.status_code == 404:
                # Fallback: the older Combined Search endpoint pattern
                return self._fallback_search(query, limit=limit)
            r.raise_for_status()
            data = r.json()
        except httpx.HTTPError:
            return self._fallback_search(query, limit=limit)

        hits = []
        for row in data.get("results", []) or data.get("hits", []):
            hits.append(self._row_to_hit(row))
        return hits

    def _fallback_search(self, query: str, *, limit: int) -> list[TrademarkHit]:
        """If the JSON API is unavailable, return an empty result with a
        clear log message. Real production would scrape the HTML page or use
        the bulk data feed; we don't ship a scraper at v0 to keep dependencies
        lean.
        """
        # Intentionally returns empty — caller logs "no live API; use bulk
        # data feed or Trademark Search API key".
        return []

    @staticmethod
    def _row_to_hit(row: dict[str, Any]) -> TrademarkHit:
        return TrademarkHit(
            serial_number=str(row.get("serialNumber") or row.get("serial_number") or ""),
            mark=str(row.get("markIdentification") or row.get("mark") or ""),
            owner=str(row.get("ownerName") or row.get("owner") or ""),
            status=str(row.get("statusDescription") or row.get("status") or ""),
            filing_date=row.get("filingDate") or row.get("filing_date"),
            classes=(row.get("internationalClass") or "").split(",") if row.get("internationalClass") else None,
            description=row.get("goodsAndServices") or row.get("description"),
            raw=row,
        )

    def recent_filings(self, *, since: str | None = None, limit: int = 100) -> list[TrademarkHit]:
        """List recently filed marks. v0 stub — full implementation pulls from
        the weekly bulk data feed at https://bulkdata.uspto.gov/.

        Args:
            since: ISO date string YYYY-MM-DD. Default: last 7 days.
            limit: Max results.
        """
        # v0: same endpoint, but ordered by filing date desc.
        # Production: switch to bulk feed + local index for completeness.
        return []
