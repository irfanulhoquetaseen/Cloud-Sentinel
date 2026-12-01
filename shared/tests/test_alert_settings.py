"""Configuration tests for signed alert delivery."""
import pytest

from shared.config import load_settings


@pytest.mark.parametrize("variable,attribute,expected", [
    ("CS_ALERTS_ENABLED", "alerts_enabled", False),
    ("CS_WEBHOOK_URL", "webhook_url", ""),
    ("CS_WEBHOOK_SECRET", "webhook_secret", ""),
    ("CS_ALERT_MIN_SEVERITY", "alert_min_severity", "warn"),
])
def test_alert_defaults(monkeypatch, variable, attribute, expected):
    monkeypatch.delenv(variable, raising=False)
    assert getattr(load_settings(), attribute) == expected


@pytest.mark.parametrize("variable,attribute,value,expected", [
    ("CS_ALERTS_ENABLED", "alerts_enabled", "true", True),
    ("CS_WEBHOOK_URL", "webhook_url", "https://example.invalid/test", "https://example.invalid/test"),
    ("CS_WEBHOOK_SECRET", "webhook_secret", "synthetic-test-secret", "synthetic-test-secret"),
    ("CS_ALERT_MIN_SEVERITY", "alert_min_severity", "CRITICAL", "critical"),
])
def test_alert_overrides(monkeypatch, variable, attribute, value, expected):
    monkeypatch.setenv(variable, value)
    assert getattr(load_settings(), attribute) == expected
