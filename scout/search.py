"""Research helpers: polite web search (ddgs, no key) and homepage text (trafilatura).

ddgs is unofficial: requests are rate-limited, results cached for 7 days in `search_cache`, and any
failure simply means "no results" (cards then say "unknown"). We never bypass paywalls or logins.
"""
from __future__ import annotations

import json
import threading
import time

import httpx

from scout.config import source_defaults

SEARCH_GAP_SECONDS = 2.5
BACKENDS = ("auto", "bing", "brave", "duckduckgo")
_lock = threading.Lock()
_last = [0.0]


def _cached(conn, key: str, days: int = 7):
    row = conn.execute("select results_json from search_cache where query = %s and fetched_at > now() - make_interval(days => %s)",
                       (key, days)).fetchone()
    return row["results_json"] if row else None


def _store(conn, key: str, value) -> None:
    conn.execute("""insert into search_cache (query, results_json) values (%s, %s)
                    on conflict (query) do update set results_json = excluded.results_json, fetched_at = now()""",
                 (key, json.dumps(value)))


def web_search(conn, query: str, max_results: int = 6) -> list[dict]:
    """[{title, url, snippet}], [] on any failure."""
    key = f"ddg:{query}"
    hit = _cached(conn, key)
    if hit is not None:
        return hit
    from ddgs import DDGS

    results: list[dict] = []
    for backend in BACKENDS:
        with _lock:
            wait = _last[0] + SEARCH_GAP_SECONDS - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.monotonic()
        try:
            raw = DDGS(timeout=15).text(query, max_results=max_results, backend=backend)
            results = [{"title": r.get("title", ""), "url": r.get("href", ""), "snippet": (r.get("body") or "")[:300]}
                       for r in raw if r.get("href")]
        except Exception:
            results = []
        if results:
            break
    _store(conn, key, results)
    return results


def homepage_text(conn, url: str | None, limit: int = 6000) -> str:
    """Main text of a public homepage, '' if unavailable."""
    if not url:
        return ""
    if "://" not in url:
        url = "https://" + url
    key = f"home:{url}"
    hit = _cached(conn, key, days=14)
    if hit is not None:
        return hit
    text = ""
    try:
        import trafilatura

        with httpx.Client(headers={"User-Agent": source_defaults()["user_agent"]}, timeout=15,
                          follow_redirects=True) as c:
            r = c.get(url)
        if r.status_code == 200 and "html" in r.headers.get("content-type", ""):
            text = (trafilatura.extract(r.text[:2_000_000], include_comments=False) or "")[:limit]
    except Exception:
        text = ""
    if not text:  # blocked or empty: try Firecrawl (owner's decision), within its free-credit caps
        try:
            from scout import firecrawl

            if firecrawl.available():
                text = firecrawl.scrape(conn, url, "markdown", kind="homepage")[:limit]
        except Exception:
            text = ""
    _store(conn, key, text)
    return text


# Pages that explain a product, in order of usefulness. Matched against the link's path and its visible text.
PAGE_HINTS = (
    ("how-it-works", "how it works"), ("product",), ("platform",), ("features", "feature"),
    ("solution",), ("use-case", "use case"), ("customer", "case-stud", "case stud"), ("pricing", "plans"),
    ("about", "company", "our story", "team"),
)
SKIP_PATHS = ("login", "signin", "sign-in", "signup", "sign-up", "register", "careers", "jobs", "privacy", "terms",
              "legal", "cookie", "blog/", "news/", "press/", "contact", "demo", "status", ".pdf", "mailto:", "#")
SITE_PAGES = 3
PAGE_LIMIT = 3000


def _pick_pages(html: str, base: str, n: int = SITE_PAGES) -> list[str]:
    """Up to n same-site links that most likely explain the product (how it works, product, pricing, about)."""
    from urllib.parse import urljoin, urlsplit

    try:
        import lxml.html

        doc = lxml.html.fromstring(html[:2_000_000])
    except Exception:
        return []
    host = urlsplit(base).hostname or ""
    root = host.removeprefix("www.")
    scored: dict[str, int] = {}
    for a in doc.iter("a"):
        href = (a.get("href") or "").strip()
        if not href:
            continue
        url = urljoin(base, href).split("#")[0].rstrip("/")
        parts = urlsplit(url)
        if (parts.hostname or "").removeprefix("www.") != root or parts.path in ("", "/"):
            continue
        path, text = parts.path.lower(), " ".join((a.text_content() or "").lower().split())
        if any(x in path for x in SKIP_PATHS) or path.count("/") > 2:
            continue
        for rank, words in enumerate(PAGE_HINTS):
            if any(w in path or w in text for w in words):
                scored[url] = min(scored.get(url, 99), rank)
                break
    best, seen_rank = [], set()
    for url, rank in sorted(scored.items(), key=lambda kv: (kv[1], len(kv[0]))):
        if rank in seen_rank and len(scored) > n:
            continue  # prefer variety: one product page, one pricing page, one about page...
        seen_rank.add(rank)
        best.append(url)
        if len(best) == n:
            break
    return best


def site_pages(conn, url: str | None) -> list[dict]:
    """The pages after the homepage that explain the product: [{url, text}]. Plain requests only (free); a site
    that blocks us simply yields no extra pages. Cached 14 days."""
    if not url:
        return []
    if "://" not in url:
        url = "https://" + url
    key = f"site:{url}"
    hit = _cached(conn, key, days=14)
    if hit is not None:
        return hit
    pages: list[dict] = []
    try:
        import trafilatura

        with httpx.Client(headers={"User-Agent": source_defaults()["user_agent"]}, timeout=15,
                          follow_redirects=True) as c:
            r = c.get(url)
            if r.status_code == 200 and "html" in r.headers.get("content-type", ""):
                for link in _pick_pages(r.text, str(r.url)):
                    try:
                        p = c.get(link)
                        if p.status_code == 200 and "html" in p.headers.get("content-type", ""):
                            text = (trafilatura.extract(p.text[:2_000_000], include_comments=False) or "")
                            if len(text) > 200:
                                pages.append({"url": str(p.url), "text": text[:PAGE_LIMIT]})
                    except Exception:
                        continue
    except Exception:
        pages = []
    _store(conn, key, pages)
    return pages


_NOT_A_HOMEPAGE = ("linkedin.", "crunchbase.", "twitter.", "x.com", "facebook.", "instagram.", "youtube.",
                   "wikipedia.", "github.com", "medium.com", "ycombinator.com", "techcrunch.", "pitchbook.",
                   "tracxn.", "f6s.", "wellfound.", "news.google.")


_NAME_SUFFIXES = ("ai", "app", "hq", "labs", "lab", "tech", "inc", "co", "io", "global", "health", "pay")
_NAME_PREFIXES = ("get", "try", "use", "join", "hey", "go", "with", "meet")


def guess_website(conn, name: str, hint: str = "") -> str | None:
    """When the news gave no website: the first search result whose domain carries the company's name
    (e.g. "Now Vision" -> nowvision.ai). Never a news, social or database site."""
    import re
    from urllib.parse import urlsplit

    core = re.sub(r"[^a-z0-9]", "", (name or "").lower())
    core = re.sub(r"(inc|ltd|llc|limited|gmbh|sas|corp)$", "", core)
    if len(core) < 4:
        return None
    # The domain must BE the name (nowvision.ai, getvisium.com, visium-ai.com), not merely contain it:
    # "visiumhealthlink.com" is a different company (seen 2026-12-01).
    names = {core} | {core + x for x in _NAME_SUFFIXES} | {x + core for x in _NAME_PREFIXES}
    for r in web_search(conn, f'"{name}" {hint} official site'.strip()):
        host = (urlsplit(r.get("url") or "").hostname or "").removeprefix("www.")
        label = host.split(".")[0].replace("-", "") if host else ""
        if label in names and not any(x in host for x in _NOT_A_HOMEPAGE):
            return f"https://{host}"
    return None


def format_results(results: list[dict]) -> str:
    if not results:
        return "(no results)"
    return "\n".join(f"- {r['title']} | {r['url']} | {r['snippet']}" for r in results)
