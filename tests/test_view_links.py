"""Tests for Shareable View Links (?tab=).

Pins the ?tab= contract between the copy control, the one-shot applier
(prefill only — no camera, no audio, no auto-run), the DOM-validated tab
lookup, the chipless-button guard in the tab handler, the direct click
wiring (no new inline handlers), the real control IDs in public/index.html,
plus the 2.6.0 release version pins.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HTML = (REPO / "public" / "index.html").read_text()


def test_share_button_present_and_wired():
    assert 'id="copyViewLinkBtn"' in HTML
    assert 'aria-label="Copy shareable view link"' in HTML
    assert "getElementById('copyViewLinkBtn')" in HTML
    assert "addEventListener('click'" in HTML
    for tid in ("tabBtn-playground", "tabBtn-gesturefx", "tabBtn-presentation",
                "tabBtn-drawing", "tabBtn-architecture", "tabBtn-telemetry",
                "tabBtn-mcp"):
        assert f'id="{tid}"' in HTML, f"missing tab button {tid}"


def test_oneshot_applier_prefill_only():
    assert "function applyViewFromURL()" in HTML
    assert "function copyViewLink(" in HTML
    assert "function buildViewLink()" in HTML
    assert "__viewConsumed" in HTML
    assert "applyViewFromURL();" in HTML
    after = HTML.split("function applyViewFromURL(")[1].split("function buildViewLink(")[0]
    assert "getUserMedia" not in after
    assert "AudioContext" not in after
    assert "startCamera" not in after


def test_values_validated_against_live_dom():
    assert "document.querySelector('.nav-tab-btn[data-tab=\"' + tab + '\"]')" in HTML
    assert "/^[A-Za-z-]+$/.test(tab)" in HTML
    assert "Array.from(params.keys())" in HTML
    assert "querySelectorAll('.tab-content')" in HTML
    for tab in ("tab-playground", "tab-gesturefx", "tab-presentation",
                "tab-drawing", "tab-architecture", "tab-telemetry", "tab-mcp"):
        assert f'data-tab="{tab}"' in HTML, f"missing tab {tab}"


def test_chipless_button_never_hijacks_tabs():
    assert "if (!target) return;" in HTML
    assert HTML.count('id="copyViewLinkBtn"') == 1
    assert "onclick=\"copyViewLink" not in HTML
    assert "onclick=\"buildViewLink" not in HTML
    assert "onclick=\"applyViewFromURL" not in HTML


def test_version_pinned():
    assert "v2.6 SOVEREIGN" in HTML
    assert "v2.5 SOVEREIGN" not in HTML
    assert '"version": "2.6.0"' in (REPO / "package.json").read_text()
