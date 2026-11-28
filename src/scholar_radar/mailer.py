"""Daily email dispatcher (stdlib only: urllib.request, smtplib, email.mime).

Transports are tried in this order, using the first one whose secrets are present:

1. Resend API  - RESEND_API_KEY (+ optional RESEND_FROM, default onboarding@resend.dev)
2. Brevo API   - BREVO_API_KEY (+ optional BREVO_SENDER, default RECIPIENT_EMAIL)
3. Gmail SMTP  - GMAIL_USER + GMAIL_APP_PASSWORD (465 SSL, fallback 587 STARTTLS)

RECIPIENT_EMAIL (comma-separated allowed) defaults to GMAIL_USER. If a configured transport fails, the
next configured one is tried. No transport configured -> clear warning, no failure.
"""

from __future__ import annotations

import html
import json
import logging
import os
import re
import smtplib
import ssl
import urllib.error
import urllib.request
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formatdate, make_msgid
from pathlib import Path

from . import USER_AGENT

log = logging.getLogger(__name__)

SMTP_HOST = "smtp.gmail.com"
RESEND_URL = "https://api.resend.com/emails"
BREVO_URL = "https://api.brevo.com/v3/smtp/email"
RESEND_DEFAULT_FROM = "Scholar Radar <onboarding@resend.dev>"


def _inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![*\w])\*([^*]+)\*(?!\*)", r"<i>\1</i>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    return s


def _cells(row: str) -> list[str]:
    row = row.strip().strip("|")
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", row)]


def markdown_to_html(md: str) -> str:
    """Minimal Markdown renderer for the brief: headings, lists, tables, quotes, fenced <pre> blocks."""
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            block = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            out.append('<pre style="background:#f4f6f8;padding:10px;border-radius:6px;white-space:pre;'
                       'overflow-x:auto;font-family:Menlo,Consolas,monospace;font-size:12px">'
                       + html.escape("\n".join(block), quote=False) + "</pre>")
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            n = len(m.group(1))
            out.append(f"<h{n}>{_inline(m.group(2))}</h{n}>")
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            head = "".join(f'<th style="border:1px solid #ccc;padding:4px">{_inline(c)}</th>' for c in _cells(rows[0]))
            body = "".join("<tr>" + "".join(f'<td style="border:1px solid #ccc;padding:4px;vertical-align:top">{_inline(c)}</td>'
                                            for c in _cells(r)) + "</tr>" for r in rows[2:])
            out.append(f'<table style="border-collapse:collapse;font-size:13px"><tr>{head}</tr>{body}</table>')
            continue
        if re.match(r"^\s*([-*]|\d+\.)\s", line):
            ordered = bool(re.match(r"^\s*\d+\.", line))
            items = []
            while i < len(lines) and re.match(r"^\s*([-*]|\d+\.)\s", lines[i]):
                items.append(re.sub(r"^\s*([-*]|\d+\.)\s", "", lines[i]))
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{_inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        if line.startswith(">"):
            out.append(f'<blockquote style="color:#555;border-left:3px solid #ccc;margin:0;padding-left:10px">{_inline(line[1:].strip())}</blockquote>')
        elif line.strip() == "---":
            out.append("<hr>")
        elif line.strip():
            out.append(f"<p>{_inline(line)}</p>")
        i += 1
    return ('<html><body style="font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;max-width:900px;'
            'line-height:1.5;color:#1d1d1f">' + "\n".join(out) + "</body></html>")


def build_message(md: str, sender: str, recipient: str, subject: str) -> MIMEMultipart:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient
    msg["Date"] = formatdate(localtime=False)
    msg["Message-ID"] = make_msgid(domain="scholar-radar.local")
    msg.attach(MIMEText(md, "plain", "utf-8"))
    msg.attach(MIMEText(markdown_to_html(md), "html", "utf-8"))
    return msg


def _env(name: str) -> str:
    return os.environ.get(name, "").strip()


def _recipients() -> list[str]:
    raw = _env("RECIPIENT_EMAIL") or _env("GMAIL_USER")
    return [r.strip() for r in raw.split(",") if r.strip()]


def email_config() -> dict | None:
    """Gmail SMTP settings, or None when the Gmail secrets are absent."""
    user, pwd = _env("GMAIL_USER"), _env("GMAIL_APP_PASSWORD")
    if not user or not pwd:
        return None
    return {"user": user, "password": pwd.replace(" ", ""), "recipient": _env("RECIPIENT_EMAIL") or user}


def available_transports() -> list[str]:
    """Configured transports in priority order."""
    out = []
    if _env("RESEND_API_KEY"):
        out.append("resend")
    if _env("BREVO_API_KEY"):
        out.append("brevo")
    if email_config():
        out.append("gmail")
    return out


def http_post_json(url: str, payload: dict, headers: dict, timeout: float = 30.0) -> dict:
    """POST JSON with the stdlib; raises RuntimeError carrying the API's error body on HTTP errors."""
    hdrs = {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": USER_AGENT}
    hdrs.update(headers)
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=hdrs, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8") or "{}"
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300] if exc.fp else ""
        raise RuntimeError(f"HTTP {exc.code} from {url.split('/')[2]}: {detail}") from exc
    try:
        return json.loads(body)
    except json.JSONDecodeError:
        return {}


def send_via_resend(subject: str, md: str, recipients: list[str], post=http_post_json) -> dict:
    sender = _env("RESEND_FROM") or RESEND_DEFAULT_FROM
    payload = {"from": sender, "to": recipients, "subject": subject,
               "html": markdown_to_html(md), "text": md}
    return post(RESEND_URL, payload, {"Authorization": f"Bearer {_env('RESEND_API_KEY')}"})


def send_via_brevo(subject: str, md: str, recipients: list[str], post=http_post_json) -> dict:
    sender = _env("BREVO_SENDER") or recipients[0]
    payload = {"sender": {"name": "Scholar Radar", "email": sender},
               "to": [{"email": r} for r in recipients], "subject": subject,
               "htmlContent": markdown_to_html(md), "textContent": md}
    return post(BREVO_URL, payload, {"api-key": _env("BREVO_API_KEY")})


def send_via_gmail(subject: str, md: str, recipients: list[str], smtp_ssl_cls=smtplib.SMTP_SSL,
                   smtp_cls=smtplib.SMTP) -> None:
    cfg = email_config()
    msg = build_message(md, cfg["user"], ", ".join(recipients), subject)
    ctx = ssl.create_default_context()
    try:
        with smtp_ssl_cls(SMTP_HOST, 465, context=ctx, timeout=30) as s:
            s.login(cfg["user"], cfg["password"])
            s.sendmail(cfg["user"], recipients, msg.as_string())
        return
    except (smtplib.SMTPException, OSError) as exc:
        log.warning("SMTP SSL on 465 failed (%s); falling back to 587 STARTTLS", exc)
    with smtp_cls(SMTP_HOST, 587, timeout=30) as s:
        s.ehlo()
        s.starttls(context=ctx)
        s.ehlo()
        s.login(cfg["user"], cfg["password"])
        s.sendmail(cfg["user"], recipients, msg.as_string())


def send_brief(brief_path: Path, subject: str | None = None, smtp_ssl_cls=smtplib.SMTP_SSL,
               smtp_cls=smtplib.SMTP, post=http_post_json) -> bool:
    """Send the brief with the first working transport.

    Returns True if sent, False if skipped (nothing configured). Raises only if every configured transport fails.
    """
    transports = available_transports()
    if not transports:
        log.warning("Email skipped: no email transport configured. Add RESEND_API_KEY, BREVO_API_KEY, or "
                    "GMAIL_USER + GMAIL_APP_PASSWORD under Settings → Secrets and variables → Actions.")
        return False
    recipients = _recipients()
    if not recipients:
        log.warning("Email skipped: RECIPIENT_EMAIL is not set (required for Resend/Brevo when GMAIL_USER is absent).")
        return False
    md = Path(brief_path).read_text(encoding="utf-8")
    first = md.splitlines()[0].lstrip("# ").strip() if md else ""
    subject = subject or first or "Scholar Radar Daily Brief"
    errors = []
    for name in transports:
        try:
            if name == "resend":
                send_via_resend(subject, md, recipients, post=post)
            elif name == "brevo":
                send_via_brevo(subject, md, recipients, post=post)
            else:
                send_via_gmail(subject, md, recipients, smtp_ssl_cls=smtp_ssl_cls, smtp_cls=smtp_cls)
            log.info("Brief emailed via %s to %d recipient(s)", name, len(recipients))
            return True
        except Exception as exc:  # noqa: BLE001 - fall through to the next configured transport
            errors.append(f"{name}: {exc}")
            log.warning("Email via %s failed: %s", name, exc)
    raise RuntimeError("All email transports failed: " + " | ".join(errors))
