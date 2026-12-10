"""Save-free smoke checks suitable for public CI; only stdlib is required."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src") and value:
                url = urlsplit(value)
                if not url.scheme and not url.netloc and url.path:
                    self.targets.append(url.path)


class DemoTests(unittest.TestCase):
    def test_reference_provenance(self):
        references = ROOT / "data" / "reference"
        for entry in json.loads((references / "reference-sources.json").read_text()):
            with self.subTest(file=entry["file"]):
                actual = hashlib.sha256((references / entry["file"]).read_bytes()).hexdigest()
                self.assertEqual(actual, entry["sha256"])

    def test_demo_from_unrelated_directory_without_network(self):
        with tempfile.TemporaryDirectory(prefix="coral demo tests ") as temp:
            directory = Path(temp)
            guard = directory / "guard"
            guard.mkdir()
            (guard / "sitecustomize.py").write_text(
                'import socket\n'
                'def denied(*a, **k): raise RuntimeError("NETWORK FORBIDDEN DURING TEST")\n'
                'socket.socket = denied\n'
                'socket.create_connection = denied\n'
                'socket.getaddrinfo = denied\n'
            )
            pages = directory / "demo pages"
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts/build_demo.py"), "--output", str(pages)],
                cwd=directory, env={**os.environ, "PYTHONPATH": str(guard)},
                capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for name in ("index.html", "planner.html", "story.html", "reference.html"):
                with self.subTest(page=name):
                    content = (pages / name).read_text()
                    self.assertIn("Fictional farm and progress", content)
                    self.assertNotIn("__DATA__", content)
                    self.assertNotIn("__FARM__", content)
                    links = Links()
                    links.feed(content)
                    for target in links.targets:
                        self.assertTrue((pages / target).is_file(), target)
            meta = json.loads((pages / "data.json").read_text())["meta"]
            self.assertEqual(meta["sha256"], "fictional-demo-no-save-file-used")


if __name__ == "__main__":
    unittest.main()
