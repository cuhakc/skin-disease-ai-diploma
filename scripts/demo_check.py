"""Check the core scenario end to end against a running backend (MTR demo).

    python scripts/demo_check.py [--url http://localhost:8000] [--image photo.jpg]

Run it before the demo, or show it if the app cannot be started. It creates two
throw-away accounts and deletes them at the end. Without --image it sends a
synthetic picture: that proves the pipeline works, not that the result is right.
Standard library + Pillow (already installed with the backend).
"""

import argparse
import io
import json
import secrets
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

for stream in (sys.stdout, sys.stderr):  # Windows consoles are not always UTF-8
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8", errors="replace")

failed = 0


def call(url, method, path, token=None, data=None, ctype="application/json"):
    headers = {"Accept-Language": "en"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if data is not None:
        headers["Content-Type"] = ctype
        if not isinstance(data, bytes):
            data = json.dumps(data).encode()
    req = urllib.request.Request(url + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            code, body = r.status, r.read()
    except urllib.error.HTTPError as e:
        code, body = e.code, e.read()
    try:
        return code, json.loads(body) if body else None
    except ValueError:
        return code, body


def step(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"[{'OK' if ok else 'FAIL'}] {name}" + (f" - {detail}" if detail else ""))
    return ok


def multipart(content, filename, ctype):
    b = "demo" + secrets.token_hex(8)
    head = (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{filename}"\r\n'
            f"Content-Type: {ctype}\r\n\r\n").encode()
    return head + content + f"\r\n--{b}--\r\n".encode(), f"multipart/form-data; boundary={b}"


def synthetic_photo():
    from PIL import Image, ImageDraw

    im = Image.new("RGB", (800, 600), (222, 184, 160))
    ImageDraw.Draw(im).ellipse((320, 220, 470, 360), fill=(110, 70, 55))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8000")
    ap.add_argument("--image", type=Path)
    a = ap.parse_args()
    url = a.url.rstrip("/")
    try:
        code, h = call(url, "GET", "/health")
    except OSError as e:
        print(f"[FAIL] backend is not reachable at {url}: {e}")
        return 1
    if not step("Backend and model are ready", code == 200 and h.get("inference") == "ready", str(h)):
        return 1

    pw = secrets.token_urlsafe(12)
    users = [f"demo-{secrets.token_hex(4)}@example.com" for _ in range(2)]
    reg = {"email": users[0], "password": pw, "display_name": "demo"}
    code, _ = call(url, "POST", "/auth/register", data={**reg, "consent_data_processing": False})
    step("Registration without consent is refused (FR-01)", code == 422, f"HTTP {code}")
    tokens = []
    for u in users:
        call(url, "POST", "/auth/register", data={**reg, "email": u, "consent_data_processing": True})
        code, body = call(url, "POST", "/auth/login", data={"email": u, "password": pw})
        tokens.append(body.get("access_token") if code == 200 else None)
    if not step("Registration with consent and sign-in (FR-01)", all(tokens)):
        return 1
    me, other = tokens
    try:
        data, ct = multipart(b"this is not a photo", "note.jpg", "image/jpeg")
        code, _ = call(url, "POST", "/diagnoses", me, data, ct)
        step("A file that is not a photo is refused (FR-02)", code in (415, 422), f"HTTP {code}")

        if a.image:
            png = a.image.suffix.lower() == ".png"
            photo, ct0 = a.image.read_bytes(), "image/png" if png else "image/jpeg"
        else:
            photo, ct0 = synthetic_photo(), "image/jpeg"
        data, ct = multipart(photo, "photo.png" if ct0 == "image/png" else "photo.jpg", ct0)
        t = time.perf_counter()
        code, d = call(url, "POST", "/diagnoses", me, data, ct)
        dt = time.perf_counter() - t
        if not step("Photo is analysed (FR-03)", code == 201, f"HTTP {code}, {dt:.2f} s"):
            return 1
        p = d["probabilities"]
        step("Seven probabilities, sum 1 (FR-04)", len(p) == 7 and abs(sum(p.values()) - 1) < 0.01)
        step("Recommendation and disclaimer are present (FR-06, FR-07)",
             bool(d["recommendation"]) and bool(d["disclaimer"]))
        print(f"     top class: {d['predicted_class']['code']} ({d['confidence']:.2f}), "
              f"high-risk sum: {d['high_risk_probability']:.2f}, model: {d['model_version']}")
        rid = d["id"]
        code, hist = call(url, "GET", "/diagnoses", me)
        step("Result is in the history (FR-05)", code == 200 and rid in json.dumps(hist))
        code, _ = call(url, "GET", f"/diagnoses/{rid}", other)
        step("Another user cannot open it (NFR-02)", code == 404, f"HTTP {code}")
        code, _ = call(url, "DELETE", f"/diagnoses/{rid}", me)
        code2, _ = call(url, "GET", f"/diagnoses/{rid}", me)
        step("Result is deleted (FR-11)", code == 204 and code2 == 404, f"HTTP {code}, then {code2}")
    finally:
        codes = [call(url, "DELETE", "/users/me", t)[0] for t in tokens]
        after = call(url, "GET", "/users/me", me)[0]
        step("Accounts are deleted (FR-11)", codes == [204, 204] and after == 401,
             f"HTTP {codes}, then {after}")
    print("RESULT:", "all steps passed" if not failed else f"{failed} step(s) failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
