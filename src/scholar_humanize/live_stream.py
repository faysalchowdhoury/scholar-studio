"""Zero-key public stream collectors and the four-stage scientific-register gate.

Only the filtered post text, a source name and a content hash are kept. Author
handles, URLs and post ids are never written to state.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

from .common import coefficient_of_variation, flesch_kincaid_grade, split_sentences, words

USER_AGENT = "scholar-humanize/0.1 (+https://github.com/faysalchowdhoury/scholar-humanize)"
SCIENCE_QUERIES = ("science", "research", "engineering", "physics", "biology", "dataset",
                   "experiment", "peer review")


@dataclass
class Post:
    text: str
    source: str

    @property
    def id(self) -> str:
        return hashlib.sha1(normalize(self.text).encode()).hexdigest()[:16]


def normalize(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):  # noqa: ANN001
        if tag in {"br", "p"}:
            self.parts.append(" ")

    def handle_data(self, data):  # noqa: ANN001
        self.parts.append(data)


def html_to_text(raw: str) -> str:
    p = _TextExtractor()
    p.feed(raw or "")
    return html.unescape(" ".join("".join(p.parts).split()))


def _get_json(url: str, timeout: float) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                               "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (fixed hosts)
        return json.loads(resp.read(5_000_000).decode("utf-8", errors="replace"))


# ----------------------------------------------------------------------------- collectors

def fetch_bluesky(query: str, limit: int = 50, timeout: float = 10) -> list[Post]:
    params = urllib.parse.urlencode({"q": query, "limit": limit, "lang": "en", "sort": "latest"})
    last: Exception | None = None
    for host in ("https://public.api.bsky.app", "https://api.bsky.app"):
        try:
            data = _get_json(f"{host}/xrpc/app.bsky.feed.searchPosts?{params}", timeout)
            return [Post(p.get("record", {}).get("text", ""), "bluesky")
                    for p in data.get("posts", [])]
        except Exception as e:  # noqa: BLE001 - try the next host
            last = e
    raise ConnectionError(f"bluesky unavailable: {last}")


def fetch_mastodon(query: str, limit: int = 40, timeout: float = 10) -> list[Post]:
    tag = re.sub(r"\W", "", query.lower()) or "science"
    urls = [f"https://fosstodon.org/api/v1/timelines/tag/{tag}?limit={limit}",
            f"https://mastodon.social/api/v1/timelines/tag/{tag}?limit={limit}",
            f"https://fosstodon.org/api/v1/timelines/public?local=true&limit={limit}"]
    last: Exception | None = None
    for url in urls:
        try:
            data = _get_json(url, timeout)
            posts = [Post(html_to_text(s.get("content", "")), "mastodon") for s in data
                     if s.get("language") in (None, "en")]
            if posts:
                return posts
        except Exception as e:  # noqa: BLE001
            last = e
    raise ConnectionError(f"mastodon unavailable: {last}")


def fetch_hackernews(query: str, limit: int = 50, timeout: float = 10) -> list[Post]:
    params = urllib.parse.urlencode({"tags": "comment", "query": query, "hitsPerPage": limit})
    data = _get_json(f"https://hn.algolia.com/api/v1/search_by_date?{params}", timeout)
    return [Post(html_to_text(h.get("comment_text") or ""), "hackernews")
            for h in data.get("hits", [])]


def fetch_reddit(query: str, limit: int = 50, timeout: float = 10) -> list[Post]:
    sub = {"engineering": "engineering", "physics": "Physics", "biology": "biology"}.get(
        query, "science")
    data = _get_json(f"https://www.reddit.com/r/{sub}/comments.json?limit={limit}&raw_json=1",
                     timeout)
    return [Post(c["data"].get("body", ""), "reddit")
            for c in data.get("data", {}).get("children", [])]


def read_jsonl(path: str | Path) -> list[Post]:
    posts = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            posts.append(Post(rec.get("text", ""), rec.get("source", "file")))
    return posts


COLLECTORS: dict[str, Callable[..., list[Post]]] = {
    "bluesky": fetch_bluesky,
    "mastodon": fetch_mastodon,
    "hackernews": fetch_hackernews,
    "hn": fetch_hackernews,
    "reddit": fetch_reddit,
}
AUTO_ORDER = ("bluesky", "mastodon", "hackernews", "reddit")


def collect(source: str = "auto", batch: int = 0, path: str | Path | None = None,
            timeout: float = 10, log: Callable[[str], None] | None = None,
            ) -> tuple[list[Post], list[str]]:
    """Collect one batch of posts. Returns (posts, sources that answered).

    ``auto`` walks every public source with a rotating query, skipping any that
    fail or rate-limit, so one dead endpoint never breaks a scheduled run.
    """
    log = log or (lambda _m: None)
    if source == "file":
        if not path:
            raise ValueError("--source file requires --path")
        return read_jsonl(path), ["file"]
    query = SCIENCE_QUERIES[batch % len(SCIENCE_QUERIES)]
    names = AUTO_ORDER if source == "auto" else (source,)
    posts: list[Post] = []
    used: list[str] = []
    for name in names:
        fn = COLLECTORS.get(name)
        if fn is None:
            raise ValueError(f"unknown source {name!r}")
        try:
            got = fn(query, timeout=timeout)
            log(f"  {name}: {len(got)} posts (q={query!r})")
            if got:
                posts.extend(got)
                used.append(name)
        except Exception as e:  # noqa: BLE001 - a failed source must not abort the run
            log(f"  {name}: skipped ({type(e).__name__}: {str(e)[:80]})")
    return posts, used


# ----------------------------------------------------------------------------- 4-stage gate

URL_RE = re.compile(r"https?://\S+|www\.\S+|\b\S+\.(?:com|org|net|io|ly|app)/\S*", re.I)
MENTION_RE = re.compile(r"(?<!\w)@[\w.\-]+")
HASHTAG_RE = re.compile(r"(?<!\w)#\w+")
EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF\U00002B00-\U00002BFF"
    "\U0000FE0F\U0000200D\U000020E3\U00002190-\U000021FF\U00003030\U0000303D]+"
)
SLANG = ("tbh", "ngl", "imo", "imho", "idk", "lol", "lmao", "rofl", "btw", "fyi", "afaik",
         "tl;dr", "tldr", "gonna", "wanna", "gotta", "kinda", "sorta", "bro", "dude", "folks",
         "super", "awesome", "crazy", "omg", "wtf", "smh", "yall", "y'all", "lit", "vibe",
         "vibes", "literally", "basically", "totally", "cool", "stuff", "guys", "yeah", "nope",
         "huge", "insane", "mind-blowing", "hype", "fun fact", "goon", "idiot", "idiots",
         "stupid", "moron", "morons", "dumb", "clown", "clowns", "scum", "grifter", "grifters")
PROFANITY = ("fuck", "shit", "damn", "crap", "bitch", "bastard", "asshole", "piss", "dick",
             "bullshit", "hell")
SPAM = ("buy now", "click here", "follow me", "giveaway", "airdrop", "crypto", "promo code",
        "discount", "subscribe", "dm me", "link in bio", "sign up", "limited offer", "nft")
SLANG_RE = re.compile(r"(?<![\w-])(?:" + "|".join(re.escape(s) for s in SLANG) + r")(?![\w-])",
                      re.I)
PROFANITY_RE = re.compile(r"\b(?:" + "|".join(PROFANITY) + r")\w*\b", re.I)
SPAM_RE = re.compile("|".join(re.escape(s) for s in SPAM), re.I)
CONTRACTION_RE = re.compile(r"n['’]t\b|\w['’](?:re|ve|ll|d|m)\b|"
                            r"\b(?:it|that|there|here|what|who|he|she|let)['’]s\b", re.I)
SHOUT_RE = re.compile(r"\b[A-Z]{5,}\b")
FIRST_SINGULAR_RE = re.compile(r"\bI\b|\b(?:me|my|mine|myself)\b", re.I)
SECOND_PERSON_RE = re.compile(r"\b(?:you|your|yours|yourself|yourselves|u|ur)\b", re.I)


@dataclass
class GateResult:
    passed: bool
    stage: int  # 0 = passed, otherwise the stage that rejected it
    reason: str
    text: str


def clean_post(text: str) -> str:
    text = html.unescape(text or "")
    text = URL_RE.sub(" ", text)
    text = MENTION_RE.sub(" ", text)
    text = HASHTAG_RE.sub(" ", text)
    text = EMOJI_RE.sub(" ", text)
    text = re.sub(r"\s+([.,;:?!])", r"\1", " ".join(text.split()))
    return text.strip(" -|•")


def register_gate(raw: str, min_words: int = 4, max_words: int = 60,
                  fk_range: tuple[float, float] = (10.0, 16.0),
                  min_burstiness: float = 0.25) -> GateResult:
    # Stage 1: URL / mention / hashtag / emoji stripping + length window.
    text = clean_post(raw)
    n = len(words(text))
    if n < min_words or n > max_words:
        return GateResult(False, 1, f"length {n} words outside [{min_words}, {max_words}]", text)
    # Stage 2: slang, shorthand, profanity, spam.
    for rx, label in ((SLANG_RE, "slang"), (PROFANITY_RE, "profanity"), (SPAM_RE, "spam")):
        m = rx.search(text)
        if m:
            return GateResult(False, 2, f"{label}: {m.group(0)!r}", text)
    # Stage 3: contractions, exclamations, ??, shouting, 1st-singular / 2nd-person pronouns.
    checks = ((CONTRACTION_RE, "contraction"), (re.compile("!"), "exclamation mark"),
              (re.compile(r"\?\?"), "repeated question marks"), (SHOUT_RE, "all-caps shouting"),
              (re.compile(r"\s&\s|\s\+\s|\bw/"), "shorthand symbol"),
              (FIRST_SINGULAR_RE, "first-person singular"), (SECOND_PERSON_RE, "second person"))
    for rx, label in checks:
        m = rx.search(text)
        if m:
            return GateResult(False, 3, f"{label}: {m.group(0)!r}", text)
    # Stage 4: sentence-final punctuation, FK grade window, cadence.
    if not text.endswith((".", "?")):
        return GateResult(False, 4, "no sentence-final punctuation", text)
    sents = [s for s, _ in split_sentences(text)]
    grade = flesch_kincaid_grade(text, len(sents))
    if not fk_range[0] <= grade <= fk_range[1]:
        return GateResult(False, 4, f"FK grade {grade:.1f} outside {fk_range}", text)
    lengths = [len(words(s)) for s in sents]
    if len(lengths) >= 2 and coefficient_of_variation(lengths) < min_burstiness:
        return GateResult(False, 4, f"flat cadence (CoV {coefficient_of_variation(lengths):.2f})",
                          text)
    return GateResult(True, 0, "passed", text)


def filter_posts(posts: list[Post]) -> Iterator[tuple[Post, GateResult]]:
    seen: set[str] = set()
    for p in posts:
        res = register_gate(p.text)
        key = normalize(res.text)
        if key in seen:
            continue
        seen.add(key)
        yield Post(res.text, p.source), res
