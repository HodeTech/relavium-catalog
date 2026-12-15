"""Check the release boundary for browser-only SSH uploads."""

import importlib.util
import io
from pathlib import Path
import tarfile
import tempfile
import unittest


spec = importlib.util.spec_from_file_location(
    "hetzner_deploy", Path(__file__).resolve().parents[1] / "infra/hetzner/catalog-deploy.py"
)
deploy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deploy)


def bundle(version, *, script=b"original", extra=None, not_found=None):
    prefix = f"assets/{version}"
    files = {
        "index.html": "".join(f'<a href="./{prefix}/{name}"></a>'
                              for name in ("app.js", "styles.css", "favicon.png")).encode(),
        "providers.json": b"{}",
        f"{prefix}/catalog.json": b'{"mode":"public"}',
        f"{prefix}/app.js": script,
        f"{prefix}/catalog.js": b"",
        f"{prefix}/styles.css": b"",
        f"{prefix}/favicon.png": b"",
    }
    if extra is not None:
        files[extra] = b"unexpected"
    if not_found is not None:
        files["404.html"] = not_found
    with io.BytesIO() as output:
        with tarfile.open(fileobj=output, mode="w") as archive:
            for name, content in files.items():
                entry = tarfile.TarInfo(name)
                entry.size = len(content)
                archive.addfile(entry, io.BytesIO(content))
        return output.getvalue()


class HetznerBrowserRelease(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        (self.root / "releases").mkdir()
        (self.root / "assets").mkdir()
        self.version = "a" * 24
        self.original = deploy.publish(self.root, bundle(self.version))

    def test_new_release_and_rollback_keep_versioned_assets(self):
        version = "b" * 24
        font = f"assets/{version}/fraunces.woff2"
        not_found = b"<h1>Page not found</h1>"
        release = deploy.publish(self.root, bundle(version, extra=font, not_found=not_found))
        self.assertEqual((self.root / "current").readlink(), Path("releases") / release)
        self.assertEqual((self.root / "current" / "404.html").read_bytes(), not_found)
        self.assertTrue((self.root / font).is_file())
        for name in (self.version, version):
            self.assertTrue((self.root / "assets" / name / "app.js").is_file())
        with tempfile.TemporaryDirectory(dir=self.root) as scratch:
            deploy.activate(self.root, self.original, Path(scratch))
        self.assertEqual((self.root / "current").readlink(), Path("releases") / self.original)
        self.assertFalse((self.root / "current" / "404.html").exists())

    def test_rejects_feed_paths_and_existing_asset_conflicts_before_switch(self):
        for candidate in (bundle("b" * 24, extra="v1/stable/manifest.json"),
                          bundle("b" * 24, extra=f"assets/{'b' * 24}/private.txt"),
                          bundle(self.version, script=b"changed")):
            with self.assertRaises(ValueError):
                deploy.publish(self.root, candidate)
            self.assertEqual((self.root / "current").readlink(), Path("releases") / self.original)
        self.assertEqual((self.root / "assets" / self.version / "app.js").read_bytes(), b"original")
