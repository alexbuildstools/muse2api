"""Offline regression for Muse video cards that expose a poster before <video>."""
import tempfile
from pathlib import Path
from types import SimpleNamespace

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine import MuseEngine


class Page:
    def __init__(self):
        self.calls = []

    def js(self, script):
        self.calls.append(script)
        return '{"ok":true,"hasVideo":false}'


with tempfile.TemporaryDirectory(prefix="muse-video-prime-") as home:
    engine = MuseEngine(SimpleNamespace(profile_dir=home))
    page = Page()
    engine.page = page

    engine._prime_video_attachment({"pendingVideo": True, "src": "blob:poster"})
    assert len(page.calls) == 1
    assert "blob:poster" in page.calls[0]
    assert "m.currentSrc" in page.calls[0]
    assert "media.click()" in page.calls[0]
    assert "data-hatch-media-owner" in engine._ATT_JS
    assert "avatar-layer" in engine._ATT_JS
    assert "document.querySelectorAll('video')" not in engine._ATT_JS

    engine._prime_video_attachment({"pendingVideo": False, "src": "blob:poster"})
    assert len(page.calls) == 1

print("PASS: pending Muse video cards are primed once without accepting posters as videos")
