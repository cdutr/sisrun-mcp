"""MCP server exposing the SisRUN training plan (planilha) as tools.

Tools:
  get_current_week()        — every workout row of the week on display
  get_week(date)            — the week containing an ISO date (walks the site)
  get_upcoming(weeks_ahead) — prescribed-but-not-done rows from today forward

All tools return JSON. Credentials come from SISRUN_EMAIL / SISRUN_PASSWORD or
~/.sisrun/credentials (email= / password=, chmod 600).
"""

from __future__ import annotations

import datetime
import json

try:  # MCP SDK >= 2.0
    from mcp.server.mcpserver import MCPServer
except ImportError:  # MCP SDK 1.x named the same class FastMCP
    from mcp.server.fastmcp import FastMCP as MCPServer

from .client import SisrunClient, SisrunError
from .parser import detail_panels_missing, parse_week_html

mcp = MCPServer("sisrun")

_client: SisrunClient | None = None


def _get_client() -> SisrunClient:
    global _client
    if _client is None:
        _client = SisrunClient()
    return _client


def _week_payload(html: str) -> dict:
    rows = parse_week_html(html)
    payload = {
        "week_start": rows[0]["week_start"] if rows else None,
        "workouts": rows,
    }
    if detail_panels_missing(html):
        payload["warning"] = (
            "workouts are present but their detail panels did not render — "
            "prescription structure may be missing from this response"
        )
    return payload


@mcp.tool()
def get_current_week() -> str:
    """The current week's training plan: every workout with status (Proposto =
    prescribed / Feito = done / Feito Avulso = auto-imported, not prescribed),
    modality, prescribed distance (planned_km is the honest number — the raw
    distance_km field is blank on interval days), pace/HR windows, the coach's
    structured session, and what SisRUN matched as delivered."""
    try:
        html = _get_client().current_week_html()
    except SisrunError as e:
        raise RuntimeError(str(e)) from e
    return json.dumps(_week_payload(html), ensure_ascii=False, indent=1)


@mcp.tool()
def get_week(date: str) -> str:
    """The training plan for the week containing `date` (YYYY-MM-DD).
    Navigating far from the current week costs one request per week hop."""
    try:
        day = datetime.date.fromisoformat(date)
    except ValueError:
        raise ValueError(f"`date` must be YYYY-MM-DD, got {date!r}")
    try:
        html = _get_client().week_html(day)
    except SisrunError as e:
        raise RuntimeError(str(e)) from e
    return json.dumps(_week_payload(html), ensure_ascii=False, indent=1)


@mcp.tool()
def get_upcoming(weeks_ahead: int = 1) -> str:
    """Prescribed workouts (status Proposto) from today forward, across the
    current week plus `weeks_ahead` future weeks (default 1, max 8)."""
    weeks_ahead = max(0, min(int(weeks_ahead), 8))
    today = datetime.date.today().isoformat()
    try:
        weeks = _get_client().fetch_weeks(back=0, ahead=weeks_ahead)
    except SisrunError as e:
        raise RuntimeError(str(e)) from e
    upcoming, warnings = [], []
    for start in sorted(weeks):
        html = weeks[start]
        if detail_panels_missing(html):
            warnings.append(f"week {start}: detail panels missing")
        for row in parse_week_html(html):
            if row["status"] == "Proposto" and row["date"] >= today:
                upcoming.append(row)
    payload: dict = {"from": today, "workouts": upcoming}
    if warnings:
        payload["warning"] = "; ".join(warnings)
    return json.dumps(payload, ensure_ascii=False, indent=1)


def selftest() -> int:
    """Fetch and print the current week without any MCP client — for debugging."""
    try:
        html = SisrunClient().current_week_html()
    except SisrunError as e:
        print(f"FAIL: {e}")
        return 1
    print(json.dumps(_week_payload(html), ensure_ascii=False, indent=1))
    return 0


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
