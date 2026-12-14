"""Read back public test assets from a GitHub-hosted runner."""
from hashlib import sha256
from http.client import HTTPSConnection
from pathlib import Path
import json
import sys
import time

phase = sys.argv[1]
inventory = json.loads(Path(__file__).with_name("inventory.json").read_text())
hostname = "catalog-staging.relavium.ai"
pointers = {"v1/staging/keys/latest.json", "v1/staging/manifest.json"}


def get(asset, etag=None):
    headers = {"Accept-Encoding": "identity"}
    if etag is not None:
        headers["If-None-Match"] = etag
    connection = HTTPSConnection(hostname, timeout=8)
    try:
        connection.request("GET", "/" + ("" if asset == "index.html" else asset), headers=headers)
        result = connection.getresponse()
        return result.status, result.headers, result.read()
    finally:
        connection.close()


def check():
    for asset, expected in inventory[phase].items():
        status, head, body = get(asset)
        assert status == 200 and sha256(body).hexdigest() == expected, (asset, status)
        assert head.get("Content-Encoding", "identity") == "identity", asset
        assert "noindex" in head.get("X-Robots-Tag", ""), asset
        if asset in pointers:
            assert "no-cache" in head.get("Cache-Control", ""), asset
            etag = head["ETag"]
            assert etag, asset
            conditional, cache, _ = get(asset, etag)
            assert conditional == 304 and "no-cache" in cache.get("Cache-Control", ""), asset
        elif asset.startswith("v1/"):
            assert "immutable" in head.get("Cache-Control", ""), asset
        if asset.endswith(".gz"):
            assert head["Content-Type"] == "application/gzip", asset
    missing = {"v1/stable/manifest.json", "roots.json", "release.json"} | (
        inventory["manifest-pointer"].keys() - inventory[phase].keys()
    )
    for asset in missing:
        status, head, _ = get(asset)
        assert status == 404 and head.get("Cache-Control") == "no-store", (asset, status)


deadline = time.monotonic() + 150
while True:
    try:
        check()
        break
    except (AssertionError, OSError) as error:
        if time.monotonic() >= deadline:
            raise
        print(f"Waiting for {phase}: {error}", flush=True)
        time.sleep(3)
print(f"{phase}: GitHub-hosted HTTPS readback matched {len(inventory[phase])} files")
