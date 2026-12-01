"""2026-12-01: the owner wants to learn what each startup is and how it works (from its website), and more
US and YC startups. Website pages, the profile message, the YC launch board and Google News retries."""

from datetime import datetime, timedelta, timezone

import httpx
import pytest

from scout import cards, collect, search

J = {"what_it_takes": {"build_type": "software", "capital": "bootstrap", "team": "2-5", "licence": "none",
                       "time_to_revenue": "under 3 months"}}


def facts(description="Builds AI site monitoring.", items=2):
    return {"startup": {"name": "Now Vision", "country": "Italy", "region": "europe", "description": description},
            "round": {"stage": "Pre-seed", "amount_text": "€2 million", "announced_at": None},
            "score": {"scores_json": J}, "items": [{"url": f"https://news/{i}"} for i in range(items)]}


HOME = """<html><body>
<a href="/product">Product</a> <a href="/pricing">Pricing</a> <a href="/about-us">About us</a>
<a href="/login">Log in</a> <a href="/blog/post-1">Our product launch</a> <a href="https://other.com/product">x</a>
<a href="/careers">Careers</a> <a href="#top">Top</a> <a href="/">Home</a>
</body></html>"""


def test_site_pages_prefer_product_pricing_and_about_on_the_same_site():
    picked = search._pick_pages(HOME, "https://nowvision.ai/")
    assert picked == ["https://nowvision.ai/product", "https://nowvision.ai/pricing", "https://nowvision.ai/about-us"]


def test_a_missing_website_is_only_guessed_from_a_domain_with_the_name(monkeypatch):
    results = [{"url": "https://www.linkedin.com/company/now-vision"}, {"url": "https://news.example.com/now"},
               {"url": "https://nowvision.ai/"}]
    monkeypatch.setattr(search, "web_search", lambda conn, q, max_results=6: results)
    assert search.guess_website(None, "Now Vision") == "https://nowvision.ai"
    monkeypatch.setattr(search, "web_search", lambda conn, q, max_results=6: results[:2])
    assert search.guess_website(None, "Now Vision") is None
    assert search.guess_website(None, "Nit") is None  # too short to match safely
    other = [{"url": "https://visiumhealthlink.com/"}, {"url": "https://getvisium.com/"}]
    monkeypatch.setattr(search, "web_search", lambda conn, q, max_results=6: other)
    assert search.guess_website(None, "Visium") == "https://getvisium.com"  # not the health company


def test_profile_is_fact_checked_and_remarks_dropped():
    material = "Now Vision makes a site monitoring app used by Webuild. It raised €2 million from 360 Capital."
    card = {"what_they_do": "x", "evidence": "unknown", "profile": {
        "what_they_do": "Now Vision makes a site monitoring app.",
        "how_it_works": "Engineers upload photos. It serves 4,000 sites.",  # 4,000 is not in the material
        "customers": "Its homepage does not specify customers.",  # a remark, not a fact
        "business_model": "unknown",
        "team_and_traction": "Webuild uses it.",
        "funding": "It raised €2 million from 360 Capital.",
    }}
    fixed, removed = cards.fact_gate(card, material, "Now Vision", "Builds AI site monitoring.")
    p = fixed["profile"]
    assert p["how_it_works"] == "Engineers upload photos."
    assert p["customers"] == "unknown" and p["business_model"] == "unknown"
    assert p["funding"] == "It raised €2 million from 360 Capital."
    assert any("4,000" in r for r in removed)


def test_profile_message_shows_known_parts_and_its_basis():
    data = {"profile": {"what_they_do": "Makes a site monitoring app.", "how_it_works": "Engineers upload photos.",
                        "customers": "unknown", "business_model": "unknown", "team_and_traction": "unknown",
                        "funding": "Raised €2 million."},
            "research": {"homepage_url": "https://nowvision.ai", "homepage": "text",
                         "site_pages": [{"url": "https://nowvision.ai/product", "text": "t"}]}}
    text = cards.profile_text(facts(), data)
    assert text.startswith("*About Now Vision*\nnowvision.ai")
    assert "*How it works*\nEngineers upload photos." in text and "Customers" not in text
    assert text.endswith("_From 2 pages of their website and 2 news articles._")
    assert cards.profile_text(facts(), {"profile": {k: "unknown" for k in cards.PROFILE_FIELDS}}) == ""


def test_card_startup_line_never_shows_a_remark(monkeypatch):
    monkeypatch.setattr(cards, "score_line", lambda j: "Global 7 · Promising")
    data = {"market": "global", "global_play": "Sell abroad.", "one_liner": "Ads for shops.", "main_risk": "Rivals.",
            "what_they_do": "Its company homepage was unavailable, and news reports do not specify further details.",
            "scores_snapshot": J}
    text = cards.card_text(facts("Bundles AI advertising tools for small shops."), data, "m", None)
    assert "*The startup*\nBundles AI advertising tools for small shops." in text
    assert "unavailable" not in text


def test_long_startup_sentence_is_cut_at_a_clause_not_mid_word():
    s = ("Runsonwhat tracks 1,419 software tools across 1,571,201 companies to identify which companies use "
         "specific tools and what software a company runs, backed by public evidence from job posts and websites.")
    out = cards._first_sentence(s, 200)
    assert out.endswith("runs.") and len(out) <= 200


def test_opening_a_card_sends_the_about_message_first(monkeypatch):
    from scout.whatsapp import commands

    sent = []
    card = {"id": 5, "startup_id": 9, "title": "Now Vision", "body": "card body",
            "data_json": {"schema_version": 2, "profile": {"what_they_do": "Makes a site monitoring app."}}}
    monkeypatch.setattr(commands, "_card", lambda conn, cid: card)
    monkeypatch.setattr(cards, "facts_for", lambda conn, sid: facts())
    monkeypatch.setattr(commands.outbox, "send_now", lambda conn, payloads, kind: sent.extend(payloads))

    class Conn:
        def execute(self, *a):
            return self

    commands.open_card(Conn(), 5)
    assert sent[0]["type"] == "text" and sent[0]["text"]["body"].startswith("*About Now Vision*")
    assert sent[-1]["type"] == "interactive"


class FakeResponse:
    def __init__(self, data=None, status=200, content=b""):
        self._data, self.status_code, self.content = data, status, content

    def json(self):
        return self._data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise httpx.HTTPStatusError("err", request=None, response=self)


class NoWait:
    def wait(self, url):
        pass


def test_yc_launches_become_structured_yc_items(monkeypatch):
    now = datetime.now(timezone.utc)
    hits = [{"slug": "a-new", "title": "Agentcard launches MCP", "tagline": "Shopping for agents",
             "created_at": now.isoformat().replace("+00:00", "Z"),
             "company": {"name": "Agentcard", "url": "https://agentcard.com", "batch": "Summer 2026",
                         "tags": ["Fintech"]}},
            {"slug": "b-old", "title": "Old", "tagline": "Old", "created_at": (now - timedelta(days=5)).isoformat(),
             "company": {"name": "Old Co", "batch": "Winter 2020"}}]
    calls = []

    class Client:
        def get(self, url, params=None):
            calls.append(url)
            if url.endswith("/a-new"):
                return FakeResponse({"body": "**TL;DR** Cards that let AI agents pay."})
            return FakeResponse({"hits": hits})

    res = collect.fetch_yc_launches(Client(), NoWait(), {"id": "yc_launches"}, now - timedelta(hours=36), {})
    assert len(res.items) == 1 and res.items[0].kind == "yc"
    it = res.items[0]
    assert it.raw["name"] == "Agentcard" and it.raw["website"] == "https://agentcard.com"
    assert it.raw["batch"] == "Summer 2026" and "AI agents pay" in it.summary
    assert sum(1 for u in calls if u == collect.YC_LAUNCHES) == 1  # stopped paging at the old launch


def test_google_news_429_waits_retries_then_uses_firecrawl(monkeypatch):
    from scout import firecrawl

    monkeypatch.setattr(collect, "GNEWS_RETRY_AFTER_S", 0)
    rss = b"""<rss><channel><item><title>Acme raises $5M seed</title><link>https://n/1</link>
    <pubDate>%s</pubDate></item></channel></rss>""" % datetime.now(timezone.utc).strftime(
        "%a, %d %b %Y %H:%M:%S GMT").encode()
    gets = []

    class Client:
        def get(self, url):
            gets.append(url)
            return FakeResponse(status=429)

    monkeypatch.setattr(firecrawl, "available", lambda: True)
    monkeypatch.setattr(firecrawl, "scrape", lambda conn, url, fmt, kind: rss.decode())
    since = datetime.now(timezone.utc) - timedelta(hours=36)
    res = collect.fetch_gnews(Client(), NoWait(), {"id": "gnews_usa", "url": "startup raises"}, since, {})
    assert len(gets) == 2 and [i.title for i in res.items] == ["Acme raises $5M seed"]
    monkeypatch.setattr(firecrawl, "available", lambda: False)
    with pytest.raises(httpx.HTTPStatusError):
        collect.fetch_gnews(Client(), NoWait(), {"id": "gnews_usa", "url": "startup raises"}, since, {})


def test_google_news_gets_its_own_spacing():
    lim = collect.HostLimiter(1.0, {"news.google.com": 6.0})
    lim.wait("https://news.google.com/rss/search?q=a")
    first = lim._next["news.google.com"]
    lim.wait("https://news.google.com/rss/search?q=b")
    assert lim._next["news.google.com"] - first == pytest.approx(6.0, abs=0.1)


def test_new_us_and_yc_sources_are_active():
    from scout.config import sources

    ids = {s["id"]: s for s in sources("active")}
    for sid in ("yc_launches", "gnews_usa_growth", "prnewswire_vc"):
        assert ids[sid]["region"] == "usa" and ids[sid]["priority"] == "high"
    assert collect._fetcher(ids["yc_launches"]) is collect.fetch_yc_launches


def test_a_guessed_namesake_site_is_rejected():
    news = "Agentic AI solutions for life sciences and specialty chemicals"
    assert not cards.same_business("Chronic care management and remote patient monitoring for physicians.", news)
    assert cards.same_business("Visium brings agentic AI to life sciences labs and chemicals R&D.", news)
    assert not cards.same_business("", news)


def test_audit_accepts_the_profile_checks():
    import inspect

    from scout import audit

    assert "<= set(d.get(\"fact_gate_fields\")" in inspect.getsource(audit)
