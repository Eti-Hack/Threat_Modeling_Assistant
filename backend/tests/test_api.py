"""
Tests d'intégration API — utilise le provider LLM mock (défini dans conftest.py).
L'analyse APK réelle (androguard) est mockée car elle nécessite un vrai APK.
"""
import io
import zipfile
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from main import app
from app.models.finding import Finding
from app.models.session import Session
from app.models.test_case import TestCase as AppTestCase

client = TestClient(app)

# Session de test réutilisable
_FINDING = Finding(
    id="f1",
    category="PERM_DANGEROUS",
    severity="HIGH",
    title="Permission dangereuse : CAMERA",
    description="L'application demande android.permission.CAMERA.",
    details={"permission": "android.permission.CAMERA"},
)
_SESSION = Session(
    id="test-session-id",
    apk_path="/tmp/secregen/test-session-id/app.apk",
    package_name="com.example.testapp",
    app_name="Test App",
    findings=[_FINDING],
)
_TEST_CASE = AppTestCase(
    id="tc1",
    finding_id="f1",
    class_name="CameraPermissionRegressionTest",
    code="public class CameraPermissionRegressionTest { @Test public void test() {} }",
    priority_rank=1,
    rationale="Permission critique donnant accès à la caméra.",
)


# ── /api/analyze ────────────────────────────────────────────────────────────

def test_analyze_rejects_non_apk():
    resp = client.post("/api/analyze", files={"file": ("app.txt", b"data", "text/plain")})
    assert resp.status_code == 400


def test_analyze_rejects_empty_file():
    resp = client.post("/api/analyze", files={"file": ("app.apk", b"", "application/octet-stream")})
    assert resp.status_code == 400


def test_analyze_success():
    with patch("app.services.apk_analyzer.analyze_apk", new_callable=AsyncMock) as mock_analyze:
        mock_analyze.return_value = _SESSION
        resp = client.post(
            "/api/analyze",
            files={"file": ("app.apk", b"PK\x03\x04fake", "application/octet-stream")},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert data["session_id"] == "test-session-id"
    assert data["package_name"] == "com.example.testapp"
    assert len(data["findings"]) == 1
    assert data["findings"][0]["category"] == "PERM_DANGEROUS"


# ── /api/session/{id} ───────────────────────────────────────────────────────

def test_get_session_not_found():
    resp = client.get("/api/session/nonexistent-id")
    assert resp.status_code == 404


def test_get_session_success():
    with patch("app.services.apk_analyzer.get_session", return_value=_SESSION):
        resp = client.get("/api/session/test-session-id")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == "test-session-id"
    assert data["findings_count"] == 1


# ── /api/generate-tests ─────────────────────────────────────────────────────

def test_generate_tests_session_not_found():
    resp = client.post("/api/generate-tests", json={"session_id": "bad-id", "finding_ids": ["f1"]})
    assert resp.status_code == 404


def test_generate_tests_no_valid_findings():
    with patch("app.services.apk_analyzer.get_session", return_value=_SESSION):
        resp = client.post(
            "/api/generate-tests",
            json={"session_id": "test-session-id", "finding_ids": ["nonexistent"]},
        )
    assert resp.status_code == 400


def test_generate_tests_success():
    session_with_tests = _SESSION.model_copy(update={"tests": [_TEST_CASE]})
    with (
        patch("app.services.apk_analyzer.get_session", return_value=_SESSION),
        patch("app.services.test_generator.generate_tests", new_callable=AsyncMock, return_value=[_TEST_CASE]),
    ):
        resp = client.post(
            "/api/generate-tests",
            json={"session_id": "test-session-id", "finding_ids": ["f1"]},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["tests"]) == 1
    assert data["tests"][0]["class_name"] == "CameraPermissionRegressionTest"


# ── /api/download/{id} ──────────────────────────────────────────────────────

def test_download_session_not_found():
    resp = client.get("/api/download/nonexistent")
    assert resp.status_code == 404


def test_download_no_tests():
    # Copie fraîche avec tests=[] pour éviter la mutation par test_generate_tests_success
    empty_session = _SESSION.model_copy(update={"tests": []})
    with patch("app.services.apk_analyzer.get_session", return_value=empty_session):
        resp = client.get("/api/download/test-session-id")
    assert resp.status_code == 400


def test_download_returns_zip():
    session_with_tests = _SESSION.model_copy(update={"tests": [_TEST_CASE]})
    with patch("app.services.apk_analyzer.get_session", return_value=session_with_tests):
        resp = client.get("/api/download/test-session-id")
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/zip"
    # Vérifier que c'est un ZIP valide
    buf = io.BytesIO(resp.content)
    assert zipfile.is_zipfile(buf)


# ── /api/llm/info ───────────────────────────────────────────────────────────

def test_llm_info_returns_provider():
    resp = client.get("/api/llm/info")
    assert resp.status_code == 200
    data = resp.json()
    assert "provider" in data
    assert data["provider"] == "mock"


# ── /api/session DELETE ─────────────────────────────────────────────────────

def test_delete_session_not_found():
    resp = client.delete("/api/session/nonexistent")
    assert resp.status_code == 404


def test_delete_session_success():
    with patch("app.services.apk_analyzer.delete_session", return_value=True):
        resp = client.delete("/api/session/test-session-id")
    assert resp.status_code == 200
    assert resp.json()["deleted"] is True
