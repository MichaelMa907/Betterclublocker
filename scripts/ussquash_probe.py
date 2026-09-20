"""Best-effort endpoint probe for api.ussquash.com.

Usage:
  python scripts/ussquash_probe.py
  python scripts/ussquash_probe.py --player-id 436126 --max-ngb 50
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from typing import Iterable, Optional

import requests

BASE = "https://api.ussquash.com/resources"


@dataclass
class ProbeResult:
    url: str
    ok: bool
    status: Optional[int]
    content_type: Optional[str]
    sample: str
    error: Optional[str]


def hit(url: str, timeout: int = 15) -> ProbeResult:
    try:
        response = requests.get(url, timeout=timeout)
        content_type = response.headers.get("content-type")
        sample = response.text[:220].replace("\n", " ")
        return ProbeResult(
            url=url,
            ok=response.ok,
            status=response.status_code,
            content_type=content_type,
            sample=sample,
            error=None,
        )
    except Exception as exc:  # network errors are expected in some environments
        return ProbeResult(
            url=url,
            ok=False,
            status=None,
            content_type=None,
            sample="",
            error=str(exc),
        )


def candidates(player_id: int, max_ngb: int) -> Iterable[str]:
    # Confirmed-by-repo patterns
    for status in (1, 3):
        yield f"{BASE}/tournaments?TopRecords=10&ngbId=10142&OrganizerType=1&Sanctioned=1&Status={status}"
        yield f"{BASE}/tournaments?TopRecords=10&Status={status}"

    yield f"{BASE}/rankings/9/current?divisions=1&pageNumber=1"
    yield f"{BASE}/rankings/9/current?divisions=2&pageNumber=1"

    # Candidate player patterns
    yield f"{BASE}/users/{player_id}"
    yield f"{BASE}/user/{player_id}"
    yield f"{BASE}/players/{player_id}"
    yield f"{BASE}/player/{player_id}"
    yield f"{BASE}/matches?playerId={player_id}"
    yield f"{BASE}/matches?ussquashId={player_id}"
    yield f"{BASE}/res/player/{player_id}"
    yield f"{BASE}/res/player/matches?playerId={player_id}"

    # Shallow NGB sweep for discovery
    for ngb in range(1, max_ngb + 1):
        yield f"{BASE}/tournaments?TopRecords=1&ngbId={ngb}&OrganizerType=1&Sanctioned=1&Status=3"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--player-id", type=int, default=436126)
    parser.add_argument("--max-ngb", type=int, default=20)
    parser.add_argument("--out", default="probe_results.json")
    args = parser.parse_args()

    results = [hit(url) for url in candidates(args.player_id, args.max_ngb)]

    print("url,status,ok,content_type,error")
    for r in results:
        print(
            f"{r.url},{r.status},{r.ok},{r.content_type},{(r.error or '').replace(',', ';')}"
        )

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump([r.__dict__ for r in results], f, indent=2)

    print(f"\nWrote {len(results)} probe results to {args.out}")


if __name__ == "__main__":
    main()
