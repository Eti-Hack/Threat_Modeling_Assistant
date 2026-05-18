import pytest
from app.utils.secrets_regex import SECRET_PATTERNS


def _matches(text: str) -> list[str]:
    return [sp.label for sp in SECRET_PATTERNS if sp.pattern.search(text)]


# ── Vrais positifs ──────────────────────────────────────────────────────────

def test_google_api_key():
    # AIza + exactement 35 caractères alphanumériques/-/_  = 39 caractères au total
    assert _matches("AIzaSyD_1234567890123456789012345678901")

def test_aws_access_key():
    assert _matches("AKIAIOSFODNN7EXAMPLE")

def test_github_personal_token():
    assert _matches("ghp_" + "a" * 36)

def test_stripe_live_key():
    assert _matches("sk_live_abcdefghijklmnopqrstuvwx")

def test_pem_rsa_private_key():
    assert _matches("-----BEGIN RSA PRIVATE KEY-----")

def test_pem_ec_private_key():
    assert _matches("-----BEGIN EC PRIVATE KEY-----")

def test_pem_generic_private_key():
    assert _matches("-----BEGIN PRIVATE KEY-----")

def test_cleartext_password():
    assert _matches('password = "supersecret123"')
    assert _matches("passwd: 'MyP@ssw0rd!'")

def test_generic_api_key():
    assert _matches('api_key = "abcdef1234567890"')
    assert _matches("apikey: 'ABCDEF1234567890'")

def test_auth_token():
    assert _matches('access_token = "tok_live_abcdefghij"')

def test_database_connection_string():
    assert _matches("jdbc:mysql://user:password@localhost/db")
    assert _matches("mongodb://admin:secret@mongo:27017/mydb")

def test_jwt_token():
    assert _matches(
        "eyJhbGciOiJIUzI1NiJ9"
        ".eyJzdWIiOiJ1c2VyMTIzIn0"
        ".SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
    )


# ── Vrais négatifs ──────────────────────────────────────────────────────────

def test_normal_class_name_no_match():
    assert not _matches("com.example.MainActivity")

def test_hello_world_no_match():
    assert not _matches("Hello World")

def test_short_string_no_match():
    assert not _matches("ok")

def test_android_permission_no_match():
    assert not _matches("android.permission.CAMERA")

def test_url_without_credentials_no_match():
    assert not _matches("https://api.example.com/v1/users")
