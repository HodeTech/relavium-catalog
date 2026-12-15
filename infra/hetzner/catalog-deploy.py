"""Receive one reviewed browser build over SSH and switch the live directory."""

import fcntl
import io
import json
import os
from pathlib import Path
import re
import sys
import tarfile
import tempfile


ROOT = Path("/srv/relavium-catalog")
MAX_ARCHIVE = 16 * 1024 * 1024
INDEX = "index.html"
ROOT_FILES = {INDEX, "providers.json"}
RELEASE_FILES = ROOT_FILES | {"404.html"}
ASSET_FILES = {"app.js", "catalog.js", "catalog.json", "favicon.png", "styles.css"}
ASSET_PATH = re.compile(
    r"assets/([0-9a-f]{24})/([\w-]+\.(?:js|json|css|png|svg)"
    r"|catalog-(?:station|lost-trail)\.jpg|(?:dm-sans|fraunces)(?:\.woff2|-license\.txt))",
    re.ASCII,
)
ASSET_DIR = re.compile(r"assets(?:/[0-9a-f]{24})?")


def stage_file(archive, entry, stage, archive_size):
    name = entry.name
    asset = ASSET_PATH.fullmatch(name)
    if entry.type not in (tarfile.REGTYPE, tarfile.AREGTYPE) or (name not in RELEASE_FILES and not asset):
        raise ValueError(f"Unexpected archive entry {name!r}")
    if entry.issparse() or not 0 <= entry.size <= archive_size:
        raise ValueError("Invalid catalog file size")
    content = archive.extractfile(entry).read()
    if len(content) != entry.size:
        raise ValueError("Truncated catalog file")
    path = stage / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return asset[1] if asset else None


def unpack(data, stage):
    visited = set()
    versions = set()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        for entry in archive:
            name = entry.name
            if name in visited or len(visited) >= 256:
                raise ValueError("Duplicate entry or too many entries")
            visited.add(name)
            if entry.isdir() and ASSET_DIR.fullmatch(name):
                continue
            version = stage_file(archive, entry, stage, len(data))
            if version:
                versions.add(version)
    if not ROOT_FILES <= visited or len(versions) != 1:
        raise ValueError("Expected index, provider directory and one asset version")
    version = versions.pop()
    assets = stage / "assets" / version
    if not ASSET_FILES <= {path.name for path in assets.iterdir()}:
        raise ValueError("Missing browser assets")
    if json.loads((assets / "catalog.json").read_bytes()).get("mode") != "public":
        raise ValueError("Expected the public projection")
    html = (stage / INDEX).read_text()
    if any(f"./assets/{version}/{name}" not in html for name in ("app.js", "styles.css", "favicon.png")):
        raise ValueError("Catalog index must reference this asset version")
    return assets


def activate(root, release, scratch):
    if not (root / "releases" / release / INDEX).is_file():
        raise ValueError("Release is missing")
    pointer = scratch / "pointer"
    pointer.symlink_to(Path("releases") / release)
    pointer.replace(root / "current")


def publish(root, data):
    if not data or len(data) > MAX_ARCHIVE:
        raise ValueError("Invalid catalog archive size")
    # The lock covers both browsing releases and operator rollback.
    with (root / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with tempfile.TemporaryDirectory(dir=root, prefix=".incoming-") as name:
            stage = Path(name)
            assets = unpack(data, stage)
            existing = root / "assets" / assets.name
            if existing.exists():
                incoming = {path.name: path.read_bytes() for path in assets.iterdir()}
                retained = {path.name: path.read_bytes() for path in existing.iterdir()}
                if incoming != retained:
                    raise ValueError("Asset version already exists with different bytes")
            else:
                assets.rename(existing)
            release = "release-" + stage.name.removeprefix(".incoming-")
            directory = stage / release
            directory.mkdir()
            for name in RELEASE_FILES & {path.name for path in stage.iterdir()}:
                (stage / name).rename(directory / name)
            directory.rename(root / "releases" / release)
            activate(root, release, stage)
            return release


def main():
    if os.environ.get("SSH_ORIGINAL_COMMAND") == "publish" and len(sys.argv) == 1:
        release = publish(ROOT, sys.stdin.buffer.read(MAX_ARCHIVE + 1))
        print(f"Published {release}", flush=True)
    elif "SSH_ORIGINAL_COMMAND" not in os.environ and len(sys.argv) == 3 and sys.argv[1] == "rollback":
        release = sys.argv[2]
        if not re.fullmatch(r"release-[a-z0-9_]+", release):
            raise ValueError("Invalid browser release name")
        with (ROOT / ".lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            with tempfile.TemporaryDirectory(dir=ROOT) as scratch:
                activate(ROOT, release, Path(scratch))
        print(f"Restored {release}")
    else:
        raise ValueError("Use the SSH publish command or a local browser rollback")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, tarfile.TarError) as error:
        sys.exit(f"Catalog deployment failed: {error}")
