"""The single-server production Compose file (docker-compose.prod.yml, ADR-035)."""

import pathlib
import re

import pytest
import yaml

REPO = pathlib.Path(__file__).resolve().parents[2]
COMPOSE = REPO / "docker-compose.prod.yml"


@pytest.fixture(scope="module")
def compose():
    return yaml.safe_load(COMPOSE.read_text(encoding="utf-8"))


def test_it_cannot_collide_with_the_local_stack(compose):
    assert compose["name"] == "arogyarakshak-prod"


def test_only_the_tls_proxy_publishes_ports_and_only_on_loopback_unless_asked(compose):
    published = {name: svc["ports"] for name, svc in compose["services"].items() if svc.get("ports")}
    assert list(published) == ["proxy"]
    assert published["proxy"] == [
        "${PUBLIC_BIND_ADDRESS:-127.0.0.1}:80:80",
        "${PUBLIC_BIND_ADDRESS:-127.0.0.1}:443:443",
    ]


def test_the_database_is_not_reachable_from_the_proxy_or_outside(compose):
    assert compose["services"]["postgres"]["networks"] == ["data"]
    assert compose["networks"]["data"]["internal"] is True
    assert "data" not in compose["services"]["proxy"]["networks"]
    assert "data" not in compose["services"]["web"]["networks"]


@pytest.mark.parametrize("variable", ["SITE_DOMAIN", "POSTGRES_PASSWORD", "DOCUMENT_SIGNING_SECRET"])
def test_secrets_and_domain_have_no_default(variable):
    text = COMPOSE.read_text(encoding="utf-8")
    assert f"${{{variable}:?" in text
    assert f"${{{variable}:-" not in text


def test_the_api_settings_pass_the_production_start_up_checks(compose, monkeypatch):
    from app.config import Settings

    values = {
        "SITE_DOMAIN": "arogya.example.org",
        "POSTGRES_PASSWORD": "0f" * 24,
        "DOCUMENT_SIGNING_SECRET": "ab" * 32,
    }

    def render(value):
        def replace(match):
            name, operator, rest = match.group(1), match.group(2), match.group(3)
            return values.get(name, rest if operator == ":-" else "")

        return re.sub(r"\$\{([A-Z_]+)(:-|:\?)?([^}]*)\}", replace, str(value))

    for name, value in compose["services"]["api"]["environment"].items():
        monkeypatch.setenv(name, render(value))

    settings = Settings(_env_file=None)
    assert settings.is_production
    assert settings.production_config_errors() == []
    assert settings.trusted_proxy_count == 1
    assert settings.session_cookie_secure
    assert not settings.clinical_demo_mode


def test_the_api_runs_one_process_without_reload(compose):
    api = compose["services"]["api"]
    assert "command" not in api  # the image default: one uvicorn process, no --reload
    assert "deploy" not in api


def test_the_proxy_routes_the_api_and_does_not_expose_metrics():
    caddyfile = (REPO / "infrastructure" / "proxy" / "Caddyfile").read_text(encoding="utf-8")
    assert "{$SITE_DOMAIN}" in caddyfile
    assert "@api path /api/* /health /health/*" in caddyfile
    assert "/metrics" not in caddyfile
    assert "Strict-Transport-Security" in caddyfile


def test_the_environment_file_with_secrets_is_not_committable():
    import subprocess

    result = subprocess.run(["git", "check-ignore", "-q", ".env.production"], cwd=REPO)
    assert result.returncode == 0
