"""Steps 7-8: research the shortlist and write cards (Hydrogen, both keys in parallel).

Hard rule 6 is enforced in code, not just in the prompt: competitor names survive only if their URL is
one of the search results we fetched, and only URLs we actually fetched are listed as sources.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

from scout.llm import prompts, run as ai
from scout.search import format_results, guess_website, homepage_text, site_pages, web_search
from scout.whatsapp.formats import LIMITS, clip, numbered_lines
from scout.markets import MARKETS, CONCEPT, PLAY, LABEL, CARD_HEADING, PROMPT_NAME, present

DHAKA = ZoneInfo("Asia/Dhaka")


def facts_for(conn, sid: int) -> dict:
    s = conn.execute("select * from startups where id = %s", (sid,)).fetchone()
    r = conn.execute(
        "select * from rounds where startup_id = %s order by created_at desc limit 1",
        (sid,),
    ).fetchone()
    sc = conn.execute(
        "select * from scores where startup_id = %s order by created_at desc limit 1",
        (sid,),
    ).fetchone()
    items = conn.execute(
        """select i.title, i.summary, i.url, i.published_at, src.name as source from startup_items si
           join items i on i.id = si.item_id join sources src on src.id = i.source_id
           where si.startup_id = %s order by i.published_at desc nulls last limit 5""",
        (sid,),
    ).fetchall()
    return {"startup": s, "round": r, "score": sc, "items": items}


def research(conn, f: dict) -> dict:
    s, sc = f["startup"], f["score"]
    phrase = (
        (sc["scores_json"].get("search_phrase") or s["category"] or s["name"])
        if sc
        else s["name"]
    )
    bd = web_search(conn, f"{phrase} Bangladesh") + web_search(
        conn, f"{phrase} Dhaka app"
    )
    seen, bd_unique = set(), []
    for r in bd:
        if r["url"] not in seen:
            seen.add(r["url"])
            bd_unique.append(r)
    fail = web_search(conn, f'"{s["name"]}" shut down')
    home_url = s["website"] or (f"https://{s['domain']}" if s["domain"] else None)
    guessed = False
    if not home_url:  # news without a link: look for a site that carries the company's name
        home_url = guess_website(conn, s["name"], s.get("category") or "")
        guessed = bool(home_url)
    if guessed and not same_business(homepage_text(conn, home_url), s.get("description") or "",
                                     s.get("category") or ""):
        home_url, guessed = None, False  # a namesake: better no website than the wrong company
    return {
        "phrase": phrase,
        "search_bd": bd_unique[:8],
        "search_fail": fail[:5],
        "homepage_url": home_url,
        "homepage_guessed": guessed,
        "homepage": homepage_text(conn, home_url),
        "site_pages": site_pages(conn, home_url),
    }


def when_label(d: date | datetime | None, today: date) -> str:
    if d is None:
        return "date unknown"
    if isinstance(d, datetime):
        d = d.astimezone(DHAKA).date()
    days = (today - d).days
    return (
        "today"
        if days <= 0
        else "yesterday"
        if days == 1
        else f"{days} days ago"
        if days < 14
        else d.strftime("%d %b")
    )


def _facts_text(f: dict) -> str:
    s, r = f["startup"], f["round"]
    lines = [
        f"name: {s['name']}",
        f"country: {s['country'] or 'unknown'}",
        f"what they do (from news): {s['description'] or 'unknown'}",
    ]
    if r:
        lines += [
            f"round: {r['stage'] or 'unknown stage'} {r['amount_text'] or ''}".strip(),
            f"investors: {', '.join(r['investors']) or 'unknown'}",
        ]
    if s["yc_batch"]:
        lines.append(f"Y Combinator batch: {s['yc_batch']}")
    return "\n".join(lines)


def material_text(f: dict, res: dict) -> str:
    """Exactly what the card writer sees (used by the writer's prompt and the fact gate)."""
    news = "\n".join(
        f"- {i['source']}: {i['title']} | {i['url']} | {(i['summary'] or '')[:800]}"
        for i in f["items"]
    )
    return (
        f"STARTUP FACTS:\n{_facts_text(f)}\n\nNEWS:\n{news or '(none)'}\n\n"
        f"HOMEPAGE ({res.get('homepage_url') or 'not available'}):\n{(res.get('homepage') or 'unknown')[:5000]}\n\n"
        + _pages_text(res)
        + f"WEB SEARCH RESULTS:\n{format_results(res.get('search_bd', []))}"
    )


_STOP = {"about", "their", "which", "while", "through", "across", "platform", "company", "startup", "provides",
         "offers", "operates", "builds", "develops", "based", "solutions", "services", "products", "using", "users",
         "customers", "businesses", "global", "online", "software", "technology", "powered", "helps", "other"}


def same_business(page: str, description: str, category: str = "") -> bool:
    """A guessed homepage must talk about what the news says the company does: 2+ shared content words."""
    words = {w for w in re.findall(r"[a-z]{5,}", f"{description} {category}".lower()) if w not in _STOP}
    text = (page or "").lower()
    if not text:
        return False
    if len(words) < 2:
        return True  # nothing to compare with; the exact-name rule already applied
    return sum(1 for w in words if w[:6] in text) >= 2


def _pages_text(res: dict) -> str:
    pages = res.get("site_pages") or []
    if not pages:
        return ""
    return "MORE PAGES FROM THE COMPANY WEBSITE:\n" + "\n\n".join(
        f"[{p['url']}]\n{p['text']}" for p in pages) + "\n\n"


_COMMON = {
    "the",
    "a",
    "an",
    "it",
    "its",
    "they",
    "their",
    "this",
    "these",
    "in",
    "on",
    "for",
    "and",
    "with",
    "by",
    "bangladesh",
    "bangladeshi",
    "dhaka",
    "bkash",
    "nagad",
    "facebook",
    "whatsapp",
    "google",
    "ai",
    "seed",
    "series",
    "pre",
    "arr",
    "mrr",
    "ceo",
    "cto",
    "usd",
    "us",
    "unknown",
    "no",
    "local",
    "small",
    "january",
    "february",
    "march",
    "april",
    "may",
    "june",
    "july",
    "august",
    "september",
    "october",
    "november",
    "december",
}


def _norm(t: str) -> str:
    return re.sub(r"[^a-z0-9.]+", " ", t.lower().replace(",", ""))


def unsupported_anchors(sentence: str, material: str, own_name: str) -> list[str]:
    """Numbers and proper names in a factual sentence that do not appear in the writer's material."""
    mat = _norm(material) + " " + _norm(own_name)
    bad = []
    for num in re.findall(r"\d[\d,]*(?:\.\d+)?", sentence):
        n = num.replace(",", "").rstrip(".")
        if len(n) >= 2 and n not in mat:
            bad.append(num)
    words = re.findall(
        r"(?<![.!?]\s)(?<!^)\b([A-Z][A-Za-z0-9&'-]+(?:\s+[A-Z][A-Za-z0-9&'-]+)*)",
        sentence,
    )
    for w in words:
        parts = [p for p in _norm(w).split() if p and p not in _COMMON]
        if parts and not all(p in mat.split() or p in mat for p in parts):
            bad.append(w)
    return bad


# Sentence ends: punctuation, then a capitalised word, but not after common abbreviations
# ("Tk. 1,500", "e.g. Paddle"), so prices and examples stay with their sentence.
_SENT_END = re.compile(
    r"(?<!\bTk\.)(?<!\be\.g\.)(?<!\bi\.e\.)(?<!\bvs\.)(?<!\bInc\.)(?<!\bLtd\.)(?<!\bCo\.)"
    r"(?<!\bapprox\.)(?<!\bSt\.)(?<!\bDr\.)(?<!\bMr\.)(?<!\bMs\.)(?<=[.!?])\s+(?=[A-Z\"'(*_\[])"
)


# Writer remarks about its own inputs are not facts: "the homepage was unavailable", "news reports do not specify".
_REMARK = re.compile(
    r"\b(the material|the sources?|not (?:stated|available|provided|given|specified|disclosed|mentioned)|unknown"
    r"|unavailable|(?:do|does|did) not (?:specify|say|mention|describe|state|list|disclose|detail|provide)"
    r"|no (?:further|additional|other|more) (?:details|information|product details)"
    r"|(?:its|the|company) homepage|news reports?)\b", re.I)
PROFILE_FIELDS = ("what_they_do", "how_it_works", "customers", "business_model", "team_and_traction", "funding")


def sentences(text: str) -> list[str]:
    return [p for p in _SENT_END.split((text or "").strip()) if p]


def fact_gate(
    card: dict, material: str, own_name: str, fallback_what: str | None
) -> tuple[dict, list[str]]:
    """Exact check (no AI): in the factual sections, drop sentences whose numbers/names aren't in the material."""
    fixed, removed = dict(card), []
    if isinstance(card.get("profile"), dict):
        prof = {}
        for field in PROFILE_FIELDS:
            keep = []
            for sent in sentences(card["profile"].get(field) or ""):
                bad = unsupported_anchors(sent, material, own_name)
                if bad:
                    removed.append(f"profile.{field}: {sent} (not in sources: {', '.join(bad)})")
                elif _REMARK.search(sent):
                    continue  # "unknown" or a remark about the material: not a fact, not shown
                else:
                    keep.append(sent)
            prof[field] = " ".join(keep) or "unknown"
        if prof["what_they_do"] == "unknown" and fallback_what:
            prof["what_they_do"] = fallback_what
        fixed["profile"] = prof
    for field in ("what_they_do", "evidence" if "evidence" in card else "why_funded"):
        keep = []
        for sent in sentences(card.get(field) or ""):
            bad = unsupported_anchors(sent, material, own_name) if sent else []
            if bad:
                removed.append(f"{field}: {sent} (not in sources: {', '.join(bad)})")
            elif sent:
                keep.append(sent)
        text = " ".join(keep)
        if not text:
            text = (
                (fallback_what or "unknown") if field == "what_they_do" else "unknown"
            )
        fixed[field] = text
    return fixed, removed


def card_prompt_for(f: dict, res: dict, market: str) -> tuple[str, set[str], set[str]]:
    sc = f["score"]
    scores = sc["scores_json"] if sc else {}
    news = "\n".join(
        f"- {i['source']}: {i['title']} | {i['url']} | {(i['summary'] or '')[:800]}"
        for i in f["items"]
    )
    p = prompts.card_prompt(
        {
            "market": PROMPT_NAME[market],
            "facts": _facts_text(f),
            "scores": json.dumps(scores),
            "news": news or "(none)",
            "homepage_url": res["homepage_url"],
            "homepage": res["homepage"][:5000],
            "more_website_pages": res.get("site_pages") or [],
            "search": format_results(res["search_bd"]),
        }
    )
    allowed_sources = {i["url"] for i in f["items"]} | set(
        f["round"]["source_urls"] if f["round"] else []
    )
    if res["homepage"] and res["homepage_url"]:
        allowed_sources.add(res["homepage_url"])
    allowed_sources |= {p["url"] for p in res.get("site_pages") or []}
    search_urls = {r["url"] for r in res["search_bd"]}
    return p, allowed_sources | search_urls, search_urls


def clean_card(
    data: dict, allowed: set[str], search_urls: set[str], had_search: bool
) -> dict:
    data = dict(data)
    data["competitors"] = [
        c
        for c in data.get("competitors", [])
        if c.get("url") in search_urls and c.get("name")
    ]
    data["source_urls"] = [u for u in data.get("source_urls", []) if u in allowed]
    if not had_search:
        data["already_here"] = "No one found in a quick search."
        data["competitors"] = []
    return data


def _sources(f: dict, data: dict) -> list[str]:
    """Real article links first; a Google News redirect only if there is no other news link."""
    news = [i["url"] for i in f["items"]]
    direct = [u for u in news if "news.google.com" not in u]
    gnews = [u for u in news if "news.google.com" in u]
    out: list[str] = []
    for u in [
        *direct,
        *(gnews[:1] if not direct else []),
        *data.get("source_urls", []),
        *[c["url"] for c in data.get("competitors", [])],
    ]:
        if u and u not in out and not ("news.google.com" in u and direct):
            out.append(u)
    return out[:8]


def _no_version(j, market):
    concept = j.get(CONCEPT[market])
    return concept is not None and concept.strip().lower() in ("", "none")


def score_line(j):
    from scout.score import half_up, shown_verdict as verdict

    parts = []
    for market, label in ((m, LABEL[m]) for m in present(j)):
        if _no_version(j, market):
            parts.append(f"{label}: no version")
        else:
            parts.append(f"{label} {half_up(j[market])} · {verdict(j[market])}")
    return "   |   ".join(parts)


DIM_ORDER = {
    "bangladesh": ["demand", "readiness", "competition_gap", "regulatory_path", "economics"],
    "global": ["demand_abroad", "remote_delivery", "cost_advantage", "trust_burden", "competition_gap"],
    "service": ["buyer_breadth", "pain_budget", "cost_advantage", "reachability", "repeatable_revenue",
                "remote_delivery", "trust_burden", "competition_gap"],
}


def _first_sentence(text: str, n: int) -> str:
    """One sentence within n characters: cut at a clause boundary (comma, "and", "with") before a word cut."""
    if len(text) <= n:
        return text
    head = text[: n - 1]
    for sep in (", ", "; ", " and ", " with ", " that ", " which "):
        i = head.rfind(sep)
        if i >= n // 2:
            return head[:i].rstrip(" ,;") + "."
    return clip(text, n)


PROFILE_HEADINGS = {
    "what_they_do": "What they do",
    "how_it_works": "How it works",
    "customers": "Customers",
    "business_model": "How they make money",
    "team_and_traction": "Team and traction",
    "funding": "Funding",
}


def profile_text(f: dict, data: dict) -> str:
    """The "About the startup" message sent before a card: what the funded company is and how it works."""
    prof = data.get("profile") or {}
    shown = [(PROFILE_HEADINGS[k], prof[k]) for k in PROFILE_FIELDS
             if (prof.get(k) or "").strip() and prof[k].strip().lower() != "unknown"]
    if not shown:
        return ""
    s = f["startup"]
    res = data.get("research") or {}
    site = res.get("homepage_url") if res.get("homepage") else None
    head = f"*About {s['name']}*"
    if site:
        head += f"\n{site.removeprefix('https://').removeprefix('http://').rstrip('/')}"
    pages = len(res.get("site_pages") or []) + (1 if site else 0)
    news = len(f.get("items") or [])
    basis = " and ".join(x for x in (
        f"{pages} page{'s' if pages != 1 else ''} of their website" if pages else "",
        f"{news} news article{'s' if news != 1 else ''}" if news else "") if x)
    body = "\n\n".join(f"*{h}*\n{t}" for h, t in shown)
    return f"{head}\n\n{body}" + (f"\n\n_From {basis}._" if basis else "")


def card_text(f, data, model_id, today, new_round=False):
    s, r, sc = f["startup"], f["round"], f["score"]
    j = data.get("scores_snapshot") or sc["scores_json"]
    round_txt = (
        " ".join(
            x for x in [(r["stage"] if r else ""), (r["amount_text"] if r else "")] if x
        )
        or "round unknown"
    )
    announced = when_label(r.get("announced_at") if r else None, today)
    market = data.get("market", "bangladesh")
    effort = (j.get("service_what_it_takes") if market == "service" else None) or j["what_it_takes"]
    effort_text = f"{effort['build_type'].replace('_', ' ')} · {effort['capital']} · team {effort['team']} · {effort['licence'] if effort['licence'].lower() != 'none' else 'no licence'} · revenue in {effort['time_to_revenue']}"
    play = data.get(PLAY[market]) or ""
    play = " ".join(sentences(play)[:2])
    words = data["one_liner"].split()
    idea = " ".join(words[:18]).rstrip(",;:") + ("…" if len(words) > 18 else "")
    from scout.normalize import place_label

    place = place_label(s["country"], s.get("region"))
    head = f"{clip(place, 40)} · {clip(round_txt, 70)} · announced {announced}\n{score_line(j)}"
    # What the funded startup itself does (fact-gated), so the adapted idea has its source.
    what = ((data.get("profile") or {}).get("what_they_do") or data.get("what_they_do") or "").strip()
    if not what or what.lower() == "unknown":
        what = (s.get("description") or "").strip()
    # Writer remarks about its own inputs ("No company homepage was available in the material") are not facts.
    said = [x for x in sentences(what) if not _REMARK.search(x)]
    if not said:  # e.g. only a remark about the material: use the description from the news instead
        said = [x for x in sentences(s.get("description") or "") if not _REMARK.search(x)]
    startup = _first_sentence(said[0], 200) if said else ""
    label = CARD_HEADING[market]
    risk = data["main_risk"]

    def render():
        top = f"{head}\n\n*The startup*\n{startup}" if startup else head
        return (f"{top}\n\n*The idea*\n{idea}\n\n*{label}*\n{play}\n\n*What it takes*\n{effort_text}"
                f"\n\n*Watch out*\n{risk}")

    # Reduce the play first, then the startup line, then risk. Protect the score and the opportunity.
    # Drop a whole sentence before cutting inside one.
    while len(render()) > 1024 and len(sentences(play)) > 1:
        play = " ".join(sentences(play)[:-1])
    while len(render()) > 1024 and len(play) > 70:
        play = clip(play, max(70, len(play) - (len(render()) - 1024)))
    while len(render()) > 1024 and len(startup) > 80:
        startup = clip(startup, max(80, len(startup) - (len(render()) - 1024)))
    while len(render()) > 1024 and len(risk) > 40:
        risk = clip(risk, max(40, len(risk) - (len(render()) - 1024)))
    if len(render()) > 1024:
        effort_text = clip(
            effort_text, max(80, len(effort_text) - (len(render()) - 1024))
        )
    text = render()
    if len(text) > 1024:
        raise ValueError("Card metadata too long for interactive body")
    return text


def full_analysis(card, deep=None, include_model=False, profile=True):
    """profile=False when the "About" message was already sent with the card (WhatsApp More)."""
    d = card.get("data_json") or {}
    if d.get("schema_version") != 2:
        return card["body"]
    j = d["scores_snapshot"]
    dims = j["dimensions"]
    u = d.get("research_update") or {}
    lines = [f"*{card['title']}: full analysis*", score_line(j)]
    prof = d.get("profile") or {}
    known = [(PROFILE_HEADINGS[k], prof[k]) for k in PROFILE_FIELDS
             if (prof.get(k) or "").strip() and prof[k].strip().lower() != "unknown"]
    if known and profile:
        for title, text in known:
            lines += ["", f"*{title}*", text]
    elif known:
        lines += ["", "*What they do*", prof.get("what_they_do") or "unknown"]
    else:
        lines += ["", "*What they do*", d.get("what_they_do") or "unknown",
                  "", "*Evidence*", d.get("evidence") or "unknown"]
    for title, key in [
        ("In Bangladesh", "bangladesh_play"),
        ("Abroad from Bangladesh", "global_play"),
        ("Service from Bangladesh", "service_play"),
        ("Already in Bangladesh", "already_here"),
    ]:
        if key == "service_play" and (not d.get(key) or _no_version(j, "service")):
            continue
        lines += ["", f"*{title}*", d.get(key) or "unknown"]
        if key == "already_here":
            lines += [f"- {c['name']}: {c['url']}" for c in d.get("competitors", [])]
    lines += ["", "*Why these scores*"]
    from scout.score import half_up

    labels = {
        "demand": "demand",
        "readiness": "readiness",
        "competition_gap": "competition",
        "regulatory_path": "regulation",
        "economics": "economics",
        "demand_abroad": "demand",
        "remote_delivery": "remote",
        "cost_advantage": "cost edge",
        "trust_burden": "trust",
        "buyer_breadth": "buyers",
        "pain_budget": "pain and budget",
        "reachability": "reach",
        "repeatable_revenue": "repeatable",
    }
    for mk in [m for m in present(j) if m in dims]:
        if _no_version(j, mk):
            lines += [f"{LABEL[mk]}: no sensible version for this market."]
            continue
        order = [k for k in DIM_ORDER[mk] if k in dims[mk]] + [
            k for k in dims[mk] if k not in DIM_ORDER[mk]
        ]
        lines += [
            f"{LABEL[mk]} {half_up(j[mk])}: "
            + " · ".join(f"{labels.get(k, k)} {dims[mk][k]['score']}" for k in order)
        ]
        lines += [f"- {labels.get(k, k)}: {dims[mk][k]['reason']}" for k in order]
    lines += [f"Timing {j['timing']['score']}: {j['timing']['reason']}"]
    if u.get("changed"):
        lines += [
            f"After research: competition {u['competition_before']}→{u['competition_after']}, regulation {u['regulation_before']}→{u['regulation_after']} ({u['note']})"
        ]
    if d.get("ai_angle"):
        lines += ["AI angle: " + d["ai_angle"]]
    if deep:
        lines += ["", "*Deep dive*"]
        for key, title in (
            ("landscape", "Landscape"),
            ("failure_check", "Who tried and failed"),
            ("economics", "Economics (estimates)"),
            ("regulatory_route", "Licence route"),
            ("first_customers", "First 100 customers"),
            ("validation_30_days", "30-day test plan"),
            ("risks", "Risks"),
        ):
            v = deep.get(key) or "unknown"
            body = (
                "\n".join("- " + x for x in v)
                if isinstance(v, list)
                else numbered_lines(v)
            )
            lines += [f"_{title}_", body]
    urls = list(
        dict.fromkeys(
            [*card.get("source_urls", []), *(deep or {}).get("source_urls", [])]
        )
    )
    lines += ["", "*Sources*", *[f"{i}. {url}" for i, url in enumerate(urls, 1)]]
    if include_model:
        lines += ["", "Model: " + str(card.get("model_id", "unknown"))]
    return "\n".join(lines)


def apply_update(f, data, market):
    from scout.score import calculate

    old = f["score"]["scores_json"]
    raw = dict(old, **old["dimensions"])
    raw.pop("dimensions", None)
    update = data["update"]
    before = raw[market]
    raw[market] = {k: dict(v) for k, v in before.items()}
    raw[market]["competition_gap"] = {
        "score": update["competition_gap"],
        "reason": (
            update["note"]
            if update["competition_gap"] != before["competition_gap"]["score"]
            else ""
        )
        or before["competition_gap"]["reason"],
    }
    if market == "bangladesh":
        raw[market]["regulatory_path"] = {
            "score": update["regulatory_path"],
            "reason": (
                update["note"]
                if update["regulatory_path"] != before["regulatory_path"]["score"]
                else ""
            )
            or before["regulatory_path"]["reason"],
        }
    d, ranks = calculate(raw, f["startup"]["classification_json"] or {})
    change = {
        "competition_before": before["competition_gap"]["score"],
        "competition_after": update["competition_gap"],
        "regulation_before": before.get("regulatory_path", {}).get("score"),
        "regulation_after": update["regulatory_path"]
        if market == "bangladesh"
        else None,
        "note": update["note"],
    }
    change["changed"] = (
        change["competition_before"] != change["competition_after"]
        or change["regulation_before"] != change["regulation_after"]
    )
    return d, ranks, change


def write_cards(
    conn,
    picks: list[tuple[dict, str]],
    run_date: date,
    new_round_ids: set[int],
    job: str = "card",
) -> dict:
    """picks: [(shortlist row, market)]. Returns {card_ids, failed, models}."""

    def prepare(pair):
        row, market = pair
        f = facts_for(conn, row["startup_id"])
        if not f["score"] or f["score"]["scores_json"].get("schema_version") != 2:
            # Older explore rows remain usable; append a new score instead of replacing history.
            from scout.classify import classify
            from scout.score import score

            eligible, _ = classify(conn, [row["startup_id"]])
            if (
                not eligible
                or eligible[0].get("skip")
                or not eligible[0].get("product_known")
            ):
                return None
            score(conn, [row["startup_id"]], run_date)
            f = facts_for(conn, row["startup_id"])
            if not f["score"] or f["score"]["scores_json"].get("schema_version") != 2:
                return None
        res = research(conn, f)
        p, allowed, search_urls = card_prompt_for(f, res, market)
        return (row, market, f, res, p, allowed, search_urls)

    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=4) as workers:
        prepared = [p for p in workers.map(prepare, picks) if p is not None]
    outs = ai.run_many(
        job,
        [x[4] for x in prepared],
        output_type=prompts.CARD_SCHEMA,
        system=prompts.SYSTEM,
        conn=conn,
    )
    card_ids, failed, models = [], [], []
    ok = [(x, out) for x, out in zip(prepared, outs) if not isinstance(out, Exception)]
    for x, out in zip(prepared, outs):
        if isinstance(out, Exception):
            failed.append((x[0]["startup_id"], str(out)[:200]))
    cleaned = [
        clean_card(out.data, x[5], x[6], had_search=bool(x[3]["search_bd"]))
        for x, out in ok
    ]
    gated = [
        fact_gate(
            d,
            material_text(x[2], x[3]),
            x[2]["startup"]["name"],
            x[2]["startup"]["description"],
        )
        for d, (x, _) in zip(cleaned, ok)
    ]
    for (x, out), (data, removed) in zip(ok, gated):
        row, market, f, res = x[0], x[1], x[2], x[3]
        data["schema_version"] = 2
        data["model_id"] = out.model_id
        data["market"] = market
        data["new_round"] = row["startup_id"] in new_round_ids
        data["fill"] = row.get("fill", False)
        data["fill_reason"] = row.get("fill_reason", "")
        data["diversity_relaxed"] = row.get("diversity_relaxed", False)
        data["score_id"] = f["score"]["id"]
        if not res["search_bd"]:
            data["update"]["competition_gap"] = f["score"]["scores_json"]["dimensions"][
                market
            ]["competition_gap"]["score"]
        updated, ranks, change = apply_update(f, data, market)
        data["scores_before_research"] = f["score"]["scores_json"]
        data["scores_snapshot"] = updated
        data["research_update"] = change
        data["fact_gate_fields"] = ["what_they_do", "evidence"] + [f"profile.{k}" for k in PROFILE_FIELDS]
        data["writer_material"] = material_text(f, res)
        data["fact_gate_removed"] = removed
        data["research"] = {
            "phrase": res["phrase"],
            "search_bd": res["search_bd"],
            "search_fail": res["search_fail"],
            "homepage_url": res["homepage_url"],
            "homepage_guessed": res.get("homepage_guessed", False),
            "homepage": res["homepage"],
            "site_pages": res.get("site_pages") or [],
        }
        text = card_text(
            f,
            data,
            out.model_id,
            datetime.now(DHAKA).date(),
            new_round=row["startup_id"] in new_round_ids,
        )
        cid = conn.execute(
            """insert into cards (startup_id, kind, body, source_urls, model_id, run_date, market, title, data_json)
               values (%s, 'card', %s, %s, %s, %s, %s, %s, %s) returning id""",
            (
                row["startup_id"],
                text,
                _sources(f, data),
                out.model_id,
                run_date,
                market,
                f["startup"]["name"],
                json.dumps(data),
            ),
        ).fetchone()["id"]
        card_ids.append(cid)
        models.append(out.model_id)
    return {"card_ids": card_ids, "failed": failed, "models": models}
