"""Deterministic synthetic traffic generator; no network sockets are used."""
from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

import pandas as pd

ASSETS = [
    ("Station Management Server", "critical"),
    ("Passenger Information Display", "medium"),
    ("Maintenance Workstation", "high"),
    ("Telemetry Gateway", "critical"),
    ("Ticketing Service", "medium"),
]

def generate_traffic(rows: int = 250, seed: int = 42) -> pd.DataFrame:
    """Generate fictional flow records for dashboard demonstrations."""
    rng = random.Random(seed)
    now = datetime.now(timezone.utc)
    records = []
    for i in range(max(1, rows)):
        scenario = rng.choices(
            ["Normal", "DoS", "Probe", "R2L", "U2R"],
            weights=[72, 10, 8, 6, 4],
            k=1,
        )[0]
        asset, criticality = rng.choice(ASSETS)
        protocol = rng.choice(["TCP", "UDP", "ICMP"])
        duration = rng.randint(0, 20)
        src = f"10.20.{rng.randint(1, 8)}.{rng.randint(2, 250)}"
        dst = f"10.30.{rng.randint(1, 4)}.{rng.randint(2, 250)}"
        packets = rng.randint(5, 180)
        failed = 0
        connections = rng.randint(1, 5)
        if scenario == "DoS":
            packets, connections = rng.randint(1200, 6000), rng.randint(80, 400)
        elif scenario == "Probe":
            connections, duration = rng.randint(30, 120), 0
        elif scenario == "R2L":
            failed, protocol = rng.randint(4, 15), "TCP"
        elif scenario == "U2R":
            failed, protocol = rng.randint(1, 5), "TCP"
        records.append({
            "timestamp": now - timedelta(seconds=(rows - i) * 7),
            "source_ip": src,
            "destination_ip": dst,
            "protocol": protocol,
            "duration": duration,
            "packets": packets,
            "connections": connections,
            "failed_logins": failed,
            "asset": asset,
            "criticality": criticality,
            "label": scenario,
        })
    return pd.DataFrame(records)
