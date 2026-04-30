"""Command-line interface for tmwatch — usable standalone (no MCP host required).

This is the "I bought the bundle, now I want to use it from the terminal" path.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import click

from . import storage
from .match import class_overlap, score
from .uspto import USPTOClient


@click.group()
def cli() -> None:
    """USPTO Trademark Watcher CLI."""


@cli.command()
@click.argument("query")
@click.option("--limit", default=25, show_default=True)
def search(query: str, limit: int) -> None:
    """Search USPTO for trademarks matching QUERY."""
    client = USPTOClient()
    try:
        hits = client.search(query, limit=limit)
    finally:
        client.close()

    if not hits:
        click.echo("(no results — USPTO API may be rate-limited or unreachable)")
        return
    for h in hits:
        click.echo(f"  {h.serial_number}  {h.mark[:40]:40s}  {h.status:12s}  {h.owner[:30]}")


@cli.command()
@click.argument("mark")
@click.option("--classes", help="Comma-separated international classes, e.g. 009,042")
@click.option("--threshold", default=0.75, show_default=True)
@click.option("--email", help="Where to send daily-scan alerts")
def watch(mark: str, classes: str | None, threshold: float, email: str | None) -> None:
    """Start watching MARK for similar new filings."""
    cls = [c.strip() for c in classes.split(",")] if classes else None
    wid = storage.add_watch(mark, classes=cls, threshold=threshold, notify_email=email)
    click.echo(f"Watch #{wid} added: {mark} (classes={cls}, threshold={threshold})")


@cli.command(name="watches")
def list_watches() -> None:
    """List all current watches."""
    rows = storage.list_watches()
    if not rows:
        click.echo("(no watches yet — add one with `tmwatch watch <MARK>`)")
        return
    for r in rows:
        click.echo(f"  #{r['id']}  {r['mark']:30s}  classes={r['classes'] or '*'}  threshold={r['threshold']}")


@cli.command()
@click.argument("watch_id", type=int)
def remove(watch_id: int) -> None:
    """Remove a watch."""
    if storage.remove_watch(watch_id):
        click.echo(f"removed watch #{watch_id}")
    else:
        click.echo(f"no such watch #{watch_id}", err=True)


@cli.command()
def scan() -> None:
    """Run an on-demand scan against every watched mark."""
    watches = storage.list_watches()
    if not watches:
        click.echo("no watches configured")
        return

    client = USPTOClient()
    new_alerts: list[dict] = []
    try:
        for w in watches:
            click.echo(f"scanning '{w['mark']}'...")
            hits = client.search(w["mark"], limit=50)
            classes = w["classes"].split(",") if w["classes"] else None
            for h in hits:
                if not class_overlap(classes, h.classes):
                    continue
                m = score(w["mark"], h.mark)
                if m.score >= float(w["threshold"]):
                    if storage.record_alert(w["id"], h.serial_number, h.mark, m.score, m.notes):
                        new_alerts.append({
                            "watch": w["mark"], "candidate": h.mark,
                            "serial": h.serial_number, "score": round(m.score, 3),
                            "notes": m.notes,
                        })
    finally:
        client.close()

    if new_alerts:
        click.echo(f"\n{len(new_alerts)} new alert(s):")
        for a in new_alerts:
            click.echo(f"  [{a['score']}] {a['candidate']} (sn:{a['serial']})  vs.  {a['watch']}  — {a['notes']}")
    else:
        click.echo("no new alerts")


@cli.command()
@click.option("--days", default=30, show_default=True, help="Look back this many days")
def alerts(days: int) -> None:
    """Show recent alerts."""
    since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    rows = storage.list_alerts(since=since)
    if not rows:
        click.echo(f"(no alerts in last {days} days)")
        return
    for r in rows:
        click.echo(f"  {r['seen_at'][:10]}  {r['watched_mark']:25s} <- {r['candidate_mark']:25s}  score={r['score']:.2f}")


if __name__ == "__main__":
    cli()
