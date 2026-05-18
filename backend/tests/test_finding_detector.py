import xml.etree.ElementTree as ET
from unittest.mock import MagicMock

from app.services.finding_detector import (
    _detect_cleartext_traffic,
    _detect_dangerous_permissions,
    _detect_exported_components,
    _detect_hardcoded_secrets,
    _detect_log_leaks,
    detect_all_findings,
)

# Namespace Android utilisé dans les manifests
_NS = "http://schemas.android.com/apk/res/android"


# ── Helpers ─────────────────────────────────────────────────────────────────

def _apk(permissions=None, app_attrs=None, components=None, min_sdk="24"):
    """Construit un APK mock avec un manifest XML minimal."""
    apk = MagicMock()
    apk.get_uses_permissions.return_value = permissions or []
    apk.get_min_sdk_version.return_value = min_sdk

    root = ET.Element("manifest")
    app_attribs = {f"{{{_NS}}}{k}": v for k, v in (app_attrs or {}).items()}
    app = ET.SubElement(root, "application", app_attribs)
    for tag, attrs in (components or []):
        ET.SubElement(app, tag, {f"{{{_NS}}}{k}": v for k, v in attrs.items()})

    apk.get_android_manifest_xml.return_value = root
    return apk


def _dex(strings: list[str]):
    """Construit un DEX mock exposant une liste de chaînes."""
    dex = MagicMock()
    items = []
    for s in strings:
        item = MagicMock()
        item.get_data.return_value = s.encode("utf-8")
        items.append(item)
    dex.get_strings.return_value = items
    return dex


def _analysis(log_call_count: int = 0):
    """Construit un objet analysis mock pour les appels Log.*."""
    analysis = MagicMock()
    if log_call_count > 0:
        meth = MagicMock()
        meth.get_xref_from.return_value = [MagicMock()] * log_call_count
        analysis.find_methods.return_value = [meth]
    else:
        analysis.find_methods.return_value = []
    return analysis


# ── PERM_DANGEROUS ──────────────────────────────────────────────────────────

def test_dangerous_permission_detected():
    apk = _apk(permissions=[("android.permission.CAMERA", None)])
    findings = _detect_dangerous_permissions(apk)
    assert len(findings) == 1
    assert findings[0].category == "PERM_DANGEROUS"
    assert findings[0].severity == "HIGH"
    assert "CAMERA" in findings[0].title


def test_multiple_dangerous_permissions():
    apk = _apk(permissions=[
        ("android.permission.CAMERA", None),
        ("android.permission.SEND_SMS", None),
    ])
    findings = _detect_dangerous_permissions(apk)
    assert len(findings) == 2


def test_safe_permission_not_flagged():
    apk = _apk(permissions=[("android.permission.INTERNET", None)])
    findings = _detect_dangerous_permissions(apk)
    assert findings == []


def test_empty_permissions():
    apk = _apk(permissions=[])
    assert _detect_dangerous_permissions(apk) == []


# ── EXPORTED_COMPONENT ──────────────────────────────────────────────────────

def test_exported_activity_flagged():
    apk = _apk(components=[("activity", {"name": "com.example.AdminActivity", "exported": "true"})])
    findings = _detect_exported_components(apk)
    assert len(findings) == 1
    assert findings[0].category == "EXPORTED_COMPONENT"
    assert findings[0].details["component_type"] == "activity"


def test_not_exported_activity_not_flagged():
    apk = _apk(components=[("activity", {"name": "com.example.MainActivity", "exported": "false"})])
    assert _detect_exported_components(apk) == []


def test_no_components():
    apk = _apk(components=[])
    assert _detect_exported_components(apk) == []


# ── CLEARTEXT_TRAFFIC ───────────────────────────────────────────────────────

def test_cleartext_traffic_flagged():
    apk = _apk(app_attrs={"usesCleartextTraffic": "true"})
    findings = _detect_cleartext_traffic(apk)
    cats = [f.category for f in findings]
    assert "CLEARTEXT_TRAFFIC" in cats


def test_cleartext_false_not_flagged():
    # usesCleartextTraffic="false" avec min_sdk >= 28 → aucun finding
    apk = _apk(app_attrs={"usesCleartextTraffic": "false", "networkSecurityConfig": "@xml/nsc"}, min_sdk="28")
    findings = _detect_cleartext_traffic(apk)
    assert findings == []


def test_missing_network_security_config_low_sdk():
    # Pas de networkSecurityConfig et minSdk < 28 → finding d'avertissement
    apk = _apk(min_sdk="21")
    findings = _detect_cleartext_traffic(apk)
    assert any(f.category == "CLEARTEXT_TRAFFIC" for f in findings)


def test_high_min_sdk_no_cleartext_finding():
    # minSdk >= 28 sans cleartext → pas de problème
    apk = _apk(min_sdk="28")
    assert _detect_cleartext_traffic(apk) == []


# ── HARDCODED_SECRET ────────────────────────────────────────────────────────

def test_hardcoded_google_key_detected():
    dex = _dex(["AIzaSyD_1234567890123456789012345678901"])
    findings = _detect_hardcoded_secrets([dex])
    assert len(findings) == 1
    assert findings[0].category == "HARDCODED_SECRET"
    assert findings[0].severity == "CRITICAL"


def test_hardcoded_aws_key_detected():
    dex = _dex(["AKIAIOSFODNN7EXAMPLE"])
    findings = _detect_hardcoded_secrets([dex])
    assert len(findings) == 1


def test_clean_strings_no_secret():
    dex = _dex(["com.example.app", "android.permission.CAMERA", "MainActivity"])
    assert _detect_hardcoded_secrets([dex]) == []


def test_duplicate_secret_deduplicated():
    # La même chaîne dans plusieurs DEX ne doit donner qu'un seul finding
    secret = "AKIAIOSFODNN7EXAMPLE"
    dex1 = _dex([secret])
    dex2 = _dex([secret])
    findings = _detect_hardcoded_secrets([dex1, dex2])
    assert len(findings) == 1


# ── LOG_LEAK ────────────────────────────────────────────────────────────────

def test_log_leak_detected():
    analysis = _analysis(log_call_count=5)
    findings = _detect_log_leaks(analysis)
    assert len(findings) >= 1
    assert findings[0].category == "LOG_LEAK"
    assert findings[0].severity == "MEDIUM"


def test_no_log_calls_no_finding():
    analysis = _analysis(log_call_count=0)
    assert _detect_log_leaks(analysis) == []


# ── detect_all_findings ─────────────────────────────────────────────────────

def test_detect_all_findings_returns_list():
    apk = _apk(
        permissions=[("android.permission.SEND_SMS", None)],
        app_attrs={"usesCleartextTraffic": "true"},
    )
    dex = _dex(["AKIAIOSFODNN7EXAMPLE"])
    analysis = _analysis(log_call_count=2)

    findings = detect_all_findings(apk, [dex], analysis)
    categories = {f.category for f in findings}
    assert "PERM_DANGEROUS" in categories
    assert "CLEARTEXT_TRAFFIC" in categories
    assert "HARDCODED_SECRET" in categories
    assert "LOG_LEAK" in categories
