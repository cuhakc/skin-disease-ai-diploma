"""NFR-01: measure server-side latency of POST /diagnoses against a running API.

Usage:
  python scripts/measure_latency.py --base-url http://localhost:8000 --images DIR [--n 30]

Registers a throw-away user, uploads JPEG files from DIR (cycled) and prints
median / p95 wall-clock time per request plus the conditions. Deletes the
user (and its records/images) at the end.
"""

import argparse
import json
import platform
import secrets
import statistics
import time
from pathlib import Path

import httpx


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://localhost:8000")
    ap.add_argument("--images", type=Path, required=True)
    ap.add_argument("--n", type=int, default=30)
    args = ap.parse_args()

    files = sorted(p for p in args.images.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    if not files:
        raise SystemExit("no images found")
    c = httpx.Client(base_url=args.base_url, timeout=60)
    email = f"latency-{secrets.token_hex(4)}@example.com"
    pw = secrets.token_urlsafe(12)
    c.post("/auth/register", json={"email": email, "password": pw, "display_name": "latency",
                                   "consent_data_processing": True}).raise_for_status()
    token = c.post("/auth/login", json={"email": email, "password": pw}).json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}

    times, sizes = [], []
    for i in range(args.n):
        f = files[i % len(files)]
        data = f.read_bytes()
        sizes.append(len(data))
        t = time.perf_counter()
        r = c.post("/diagnoses", headers=h, files={"image": (f.name, data, "image/jpeg")})
        times.append(time.perf_counter() - t)
        r.raise_for_status()
    model = r.json()["model_version"]
    c.delete("/users/me", headers=h)
    times_sorted = sorted(times)
    p95 = times_sorted[max(0, int(round(0.95 * len(times))) - 1)]
    print(json.dumps({
        "requests": len(times), "model_version": model,
        "median_s": round(statistics.median(times), 3), "p95_s": round(p95, 3), "max_s": round(max(times), 3),
        "image_bytes_min_max": [min(sizes), max(sizes)],
        "client": "same host (loopback), sequential requests",
        "host": platform.platform(),
    }, indent=2))


if __name__ == "__main__":
    main()
