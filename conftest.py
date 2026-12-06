"""Root pytest hook: keep test runs hermetic.

Settings read ``.env`` from the current directory, so a developer's local ``.env`` (real mail
transport, a Groq key) would otherwise leak into tests run from the repository root. Environment
variables outrank ``.env``, so pin the outward-facing ones before any app module is imported.
Tests that need a specific value set it themselves with ``monkeypatch``.
"""

import os

for _name, _value in (("MAIL_TRANSPORT", "disabled"), ("GROQ_API_KEY", ""), ("GMAIL_SENDER", ""), ("GMAIL_CLIENT_ID", ""), ("GMAIL_CLIENT_SECRET", "")):
    os.environ[_name] = _value
