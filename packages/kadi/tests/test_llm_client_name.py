"""Groq's edge refuses urllib's default client name (HTTP 403, error code 1010), found 2026-12-05."""

import io
import urllib.request

from kadi.llm.transport import UrllibGroqTransport


def test_the_request_names_its_client_instead_of_urllibs_default(monkeypatch):
    sent = {}

    def fake_urlopen(request, timeout=None):
        sent["agent"] = request.get_header("User-agent")
        return io.BytesIO(b'{"choices": []}')

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    UrllibGroqTransport()({"model": "m"}, "test-key", 5)

    assert sent["agent"]
    assert not sent["agent"].lower().startswith("python-urllib")
