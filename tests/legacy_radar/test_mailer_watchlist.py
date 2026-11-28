import json
import logging
import smtplib

import pytest

from scholar_radar import mailer, watchlist
from scholar_radar.cli import main

BRIEF = """# Scholar Radar Daily Brief: 2026-11-26

> 3 new works

| A | B |
|---|---|
| x \\| y | [link](https://example.org) |

```latex
\\begin{align}
  x &= y \\\\
  z &< w
\\end{align}
```

```bibtex
@misc{a2026x,
  title = {{X}}
}
```
"""


class FakeSMTP:
    instances = []

    def __init__(self, host, port, context=None, timeout=None, fail=False):
        self.host, self.port, self.sent, self.log = host, port, [], []
        if fail:
            raise smtplib.SMTPConnectError(421, "nope")
        FakeSMTP.instances.append(self)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def ehlo(self):
        self.log.append("ehlo")

    def starttls(self, context=None):
        self.log.append("starttls")

    def login(self, u, p):
        self.log.append(("login", u, p))

    def sendmail(self, frm, to, msg):
        self.sent.append((frm, to, msg))


@pytest.fixture
def brief(tmp_path):
    p = tmp_path / "LATEST_BRIEF.md"
    p.write_text(BRIEF, encoding="utf-8")
    FakeSMTP.instances = []
    return p


def test_skip_without_secrets(brief, caplog):
    with caplog.at_level(logging.WARNING):
        assert mailer.send_brief(brief, smtp_ssl_cls=FakeSMTP, smtp_cls=FakeSMTP) is False
    assert "Email skipped" in caplog.text
    assert FakeSMTP.instances == []


def test_ssl_send_defaults_recipient(monkeypatch, brief):
    monkeypatch.setenv("GMAIL_USER", "bot@example.com")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "abcd efgh ijkl mnop")
    assert mailer.send_brief(brief, smtp_ssl_cls=FakeSMTP, smtp_cls=FakeSMTP) is True
    s = FakeSMTP.instances[0]
    assert (s.host, s.port) == ("smtp.gmail.com", 465)
    assert ("login", "bot@example.com", "abcdefghijklmnop") in s.log
    frm, to, raw = s.sent[0]
    assert to == ["bot@example.com"]
    assert "multipart/alternative" in raw and "text/plain" in raw and "text/html" in raw


def test_fallback_to_starttls(monkeypatch, brief):
    monkeypatch.setenv("GMAIL_USER", "bot@example.com")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "pw")
    monkeypatch.setenv("RECIPIENT_EMAIL", "a@example.com, b@example.com")

    def failing_ssl(*a, **k):
        return FakeSMTP(*a, fail=True, **k)

    assert mailer.send_brief(brief, smtp_ssl_cls=failing_ssl, smtp_cls=FakeSMTP) is True
    s = FakeSMTP.instances[0]
    assert s.port == 587 and "starttls" in s.log
    assert s.sent[0][1] == ["a@example.com", "b@example.com"]


def test_html_preserves_pre_blocks():
    html = mailer.markdown_to_html(BRIEF)
    assert "<pre" in html and "x &amp;= y \\\\\n  z &amp;&lt; w" in html
    assert "@misc{a2026x,\n  title = {{X}}\n}" in html
    assert "<table" in html and "x | y" in html and '<a href="https://example.org">link</a>' in html


def test_parse_issue_commands():
    body = "Please update:\n- add-org: Purdue University\nadd-topic: V2X misbehavior detection\nADD-TOPIC:  `LLM agents for grid ops` \nrandom: x"
    assert watchlist.parse_issue_commands(body) == [
        ("add-org", "Purdue University"), ("add-topic", "V2X misbehavior detection"), ("add-topic", "LLM agents for grid ops")]


def test_apply_commands_and_cli(tmp_path):
    changes = watchlist.apply_commands(tmp_path, [("add-org", "Purdue University"), ("add-topic", "V2X misbehavior detection"),
                                                  ("add-org", "MIT")])
    assert changes[0].startswith("+ org: Purdue University") and changes[2].startswith("= org already")
    orgs = json.loads((tmp_path / "watched_orgs.json").read_text(encoding="utf-8"))["organizations"]
    assert orgs[-1]["name"] == "Purdue University" and "purdue university" in orgs[-1]["matchers"]
    prof = json.loads((tmp_path / "researcher_profile.json").read_text(encoding="utf-8"))
    assert "V2X misbehavior detection" in prof["topics"]
    body = tmp_path / "body.md"
    body.write_text("remove-topic: V2X misbehavior detection", encoding="utf-8")
    assert main(["watchlist", "apply-issue", "--state-dir", str(tmp_path), "--body-file", str(body), "--no-resolve"]) == 0
    prof = json.loads((tmp_path / "researcher_profile.json").read_text(encoding="utf-8"))
    assert "V2X misbehavior detection" not in prof["topics"]


def test_resolve_institution_with_mocked_openalex():
    def get(url, **kw):
        assert "institutions" in url
        return json.dumps({"results": [{"id": "https://openalex.org/I219193219", "ror": "https://ror.org/02dqehb95",
                                        "display_name": "Purdue University West Lafayette"}]}).encode()
    e = watchlist.resolve_institution("Purdue University", get)
    assert e["openalex_id"] == "I219193219" and e["ror"] == "02dqehb95"


def test_default_watchlist_covers_required_orgs():
    names = {o["name"] for o in watchlist.DEFAULT_ORGS}
    for n in ["Google Research", "Google DeepMind", "Meta FAIR", "Microsoft Research", "Amazon Science", "Apple", "NVIDIA",
              "OpenAI", "Anthropic", "IBM Research", "MIT", "Stanford University", "Carnegie Mellon University", "UC Berkeley",
              "ETH Zurich", "University of Oxford", "University of Cambridge", "Georgia Tech", "UIUC", "University of Washington"]:
        assert n in names
    assert all(o["openalex_id"] and o["ror"] for o in watchlist.DEFAULT_ORGS)
    assert watchlist.match_orgs(["Dept. of EECS, Carnegie Mellon University"], watchlist.DEFAULT_ORGS) == ["Carnegie Mellon University"]


# ---------------------------------------------------------------- transactional email APIs
class FakePost:
    def __init__(self, fail_hosts=()):
        self.calls, self.fail_hosts = [], fail_hosts

    def __call__(self, url, payload, headers):
        self.calls.append((url, payload, headers))
        if any(h in url for h in self.fail_hosts):
            raise RuntimeError(f"HTTP 403 from {url}")
        return {"id": "msg_123"}


def test_resend_selected_first(monkeypatch, brief):
    monkeypatch.setenv("RESEND_API_KEY", "re_test")
    monkeypatch.setenv("BREVO_API_KEY", "xkeysib-test")
    monkeypatch.setenv("GMAIL_USER", "bot@example.com")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "pw")
    monkeypatch.setenv("RECIPIENT_EMAIL", "me@example.com")
    post = FakePost()
    assert mailer.available_transports() == ["resend", "brevo", "gmail"]
    assert mailer.send_brief(brief, post=post, smtp_ssl_cls=FakeSMTP, smtp_cls=FakeSMTP) is True
    assert len(post.calls) == 1 and FakeSMTP.instances == []
    url, payload, headers = post.calls[0]
    assert url == "https://api.resend.com/emails"
    assert headers == {"Authorization": "Bearer re_test"}
    assert payload["from"] == "Scholar Radar <onboarding@resend.dev>"
    assert payload["to"] == ["me@example.com"]
    assert payload["subject"] == "Scholar Radar Daily Brief: 2026-11-26"
    assert "<pre" in payload["html"] and payload["text"].startswith("# Scholar Radar")


def test_resend_custom_from(monkeypatch, brief):
    monkeypatch.setenv("RESEND_API_KEY", "re_test")
    monkeypatch.setenv("RESEND_FROM", "Radar <radar@mydomain.org>")
    monkeypatch.setenv("RECIPIENT_EMAIL", "a@example.com,b@example.com")
    post = FakePost()
    assert mailer.send_brief(brief, post=post) is True
    assert post.calls[0][1]["from"] == "Radar <radar@mydomain.org>"
    assert post.calls[0][1]["to"] == ["a@example.com", "b@example.com"]


def test_brevo_payload_and_default_sender(monkeypatch, brief):
    monkeypatch.setenv("BREVO_API_KEY", "xkeysib-test")
    monkeypatch.setenv("RECIPIENT_EMAIL", "me@example.com")
    post = FakePost()
    assert mailer.send_brief(brief, post=post) is True
    url, payload, headers = post.calls[0]
    assert url == "https://api.brevo.com/v3/smtp/email"
    assert headers == {"api-key": "xkeysib-test"}
    assert payload["sender"] == {"name": "Scholar Radar", "email": "me@example.com"}
    assert payload["to"] == [{"email": "me@example.com"}]
    assert "<table" in payload["htmlContent"] and payload["textContent"].startswith("# Scholar Radar")
    monkeypatch.setenv("BREVO_SENDER", "radar@verified.example")
    mailer.send_brief(brief, post=post)
    assert post.calls[1][1]["sender"]["email"] == "radar@verified.example"


def test_falls_through_resend_to_brevo_to_gmail(monkeypatch, brief):
    monkeypatch.setenv("RESEND_API_KEY", "re_test")
    monkeypatch.setenv("BREVO_API_KEY", "xkeysib-test")
    monkeypatch.setenv("GMAIL_USER", "bot@example.com")
    monkeypatch.setenv("GMAIL_APP_PASSWORD", "pw")
    post = FakePost(fail_hosts=("resend", "brevo"))
    assert mailer.send_brief(brief, post=post, smtp_ssl_cls=FakeSMTP, smtp_cls=FakeSMTP) is True
    assert [c[0].split("/")[2] for c in post.calls] == ["api.resend.com", "api.brevo.com"]
    assert FakeSMTP.instances[0].sent[0][1] == ["bot@example.com"]  # recipient defaults to GMAIL_USER


def test_all_transports_fail_raises(monkeypatch, brief):
    monkeypatch.setenv("RESEND_API_KEY", "re_test")
    monkeypatch.setenv("RECIPIENT_EMAIL", "me@example.com")
    with pytest.raises(RuntimeError, match="All email transports failed"):
        mailer.send_brief(brief, post=FakePost(fail_hosts=("resend",)))


def test_api_key_without_recipient_skips(monkeypatch, brief, caplog):
    monkeypatch.setenv("BREVO_API_KEY", "xkeysib-test")
    post = FakePost()
    with caplog.at_level(logging.WARNING):
        assert mailer.send_brief(brief, post=post) is False
    assert post.calls == [] and "RECIPIENT_EMAIL is not set" in caplog.text


def test_http_post_json_uses_urllib(monkeypatch):
    import io
    import urllib.request

    seen = {}

    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def urlopen(req, timeout=0):
        seen.update(url=req.full_url, method=req.get_method(), body=json.loads(req.data),
                    auth=req.get_header("Authorization"), ctype=req.get_header("Content-type"))
        return Resp(b'{"id": "abc"}')

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    out = mailer.http_post_json("https://api.resend.com/emails", {"to": ["x@example.com"]}, {"Authorization": "Bearer k"})
    assert out == {"id": "abc"}
    assert seen == {"url": "https://api.resend.com/emails", "method": "POST", "body": {"to": ["x@example.com"]},
                    "auth": "Bearer k", "ctype": "application/json"}


def test_http_post_json_surfaces_api_error(monkeypatch):
    import io
    import urllib.error
    import urllib.request

    def urlopen(req, timeout=0):
        raise urllib.error.HTTPError(req.full_url, 401, "Unauthorized", {}, io.BytesIO(b'{"message":"bad key"}'))

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    with pytest.raises(RuntimeError, match="HTTP 401 from api.brevo.com.*bad key"):
        mailer.http_post_json("https://api.brevo.com/v3/smtp/email", {}, {"api-key": "k"})
