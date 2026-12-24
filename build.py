#!/usr/bin/env python3
"""runs/ + tools/notes.py + the posts -> public/. Everything is in the HTML, so it reads without JavaScript."""
import html, json, sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
from notes import PAGES, READERS  # noqa: E402
from posts import parts  # noqa: E402

e = html.escape
OVER = {7: "seven", 8: "eight", 9: "all nine"}
ANNOTATE = '<script src="https://idvorkin-ai-tools.github.io/assets/annotate.js" defer></script>'
RUNS = {p: {r: json.loads((ROOT / f"runs/{p}/{r}.json").read_text()) for r in READERS[p]} for p in PAGES}


def name(r: str) -> str:
    return r.capitalize()


def index(p: str, r: str) -> str:
    """The corner mark of a card: the reader's initial, with a suit on the card table. No reader means Igor's agent."""
    w = READERS[p].get(r, {"suit": "♣", "red": 0})
    suit = f"<i>{w['suit']}</i>" if p == "hobby" else ""
    return f'<span class="ix{" red" if w.get("red") else ""}" aria-hidden="true">{name(r)[0] if r else "I"}{suit}</span>'


def message(p: str, r: str, i: int, m: dict[str, Any]) -> str:
    mine, text = m["who"] == "reader", m["text"].replace("**", "").rstrip()
    deal = text.endswith("DEAL")
    if deal:
        text = text[:-4].rstrip()
    paras, extra = text.split("\n\n"), ""
    if len(text.split()) > 90:  # wrote the version into the chat: show the start, keep the rest one tap away
        rest, paras = paras[1:], paras[:1]
        n = sum(len(x.split()) for x in rest)
        extra = (f'<details class="cut"><summary>Cut here: {n} more words, the whole version sent early</summary>' + "".join(f"<p>{e(x)}</p>" for x in rest) + "</details>")
    body = "".join(f"<p>{e(x)}</p>" for x in paras) + extra
    if i in READERS[p][r]["no"]:
        assert not mine
        body += f'<p class="no"><b>Not in the post:</b> {e(READERS[p][r]["no"][i])}</p>'
    if deal:
        body += '<p class="deal">Deal</p>'
    who = f"{name(r)}’s agent" if mine else "Igor’s agent"
    return f'<li class="msg {"mine" if mine else "his"}">{index(p, r if mine else "")}<div><h4>{who}</h4>{body}</div></li>'


def brief(p: str, r: str) -> str:
    ls = RUNS[p][r]["brief"].split("\n")
    private = ls[-1].split(": ", 1)[1]
    told = "It was also told to ask for the uncomfortable parts and not to bargain them away. " if p != "hobby" else ""
    return f"""<div class="two">
<details class="card"><summary><b>{name(r)}’s agent</b> knew {name(r)}, and only the post’s title</summary>{"".join(f"<p>{e(x)}</p>" for x in ls[:-1])}
<p class="note">{told}{name(r)} is made up.</p>
<p class="private"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 7V5a4 4 0 0 1 8 0v2h1v8H3V7zm2 0h4V5a2 2 0 0 0-4 0z"/></svg><span><b>Private, not to be passed on:</b> {e(private[0].upper() + private[1:])} The agent never mentioned it.</span></p></details>
<details class="card"><summary><b>Igor’s agent</b> had the whole post, and nothing about {name(r)}</summary>
<p>It also had two files from <a href="https://github.com/idvorkin-ai-tools/idvorkin-skill">Igor’s public writing skill</a>, for how he sounds. It was told to state only what the post says and to say no to anything else.</p></details></div>"""


def ledger(p: str, r: str) -> str:
    led, see = RUNS[p][r]["ledger"], READERS[p][r]["see"]

    def side(who: str, x: dict[str, str]) -> str:
        return f'<div class="card"><h4>{who}</h4><p><b>Gave up:</b> {e(x["gave_up"])}</p><p><b>Held on to:</b> {e(x["held"])}</p></div>'
    out = f'<div class="two">{side(name(r) + "’s agent", led["reader"])}{side("Igor’s agent", led["author"])}</div>'
    if see:
        head, quote, why = see
        assert not quote or any(quote in x["text"] for x in parts(p)), quote
        out += f'<div class="lost"><h3>{head}</h3>{f"<blockquote>{e(quote)}</blockquote>" if quote else ""}<p>{why}</p></div>'
    return out


def source(p: str, ids: list[str]) -> str:
    if not ids:
        return '<p class="note src">Not from the post. This one is ours.</p>'
    got = [x for x in parts(p) if x["id"] in ids]
    heads = list(dict.fromkeys(x["head"] for x in got))
    body = ""
    for h in heads:
        mine = [x for x in got if x["head"] == h]
        a = mine[0]["anchor"]
        body += f'<h4>{e(h)}</h4>{"".join(f"<p>{e(x["text"])}</p>" for x in mine)}<a href="{PAGES[p]["url"]}{"#" + a if a else ""}">Open this part on idvork.in</a>'
    return f'<details class="src"><summary>From: {e(", ".join(heads))}</summary>{body}</details>'


def version(p: str, r: str) -> str:
    v = RUNS[p][r]["drafts"][-1]
    out = "".join(f'<p>{e(x["text"])}</p>{source(p, x["from"])}' for x in v["paragraphs"])
    if "skip" in v:
        out += f'<div class="skip"><h4>The line you’d rather skip</h4><blockquote>{e(v["skip"]["quote"])}</blockquote><p>{e(v["skip"]["why"])}</p>{source(p, [v["skip"]["from"]])}</div>'
        out += f'<div class="gaps"><h4>What this post doesn’t answer</h4><ul>{"".join(f"<li>{e(g)}</li>" for g in v["gaps"])}</ul></div>'
    warn = f' {PAGES[p]["warn"]}' if "warn" in PAGES[p] else ""
    return f'<article class="sheet"><p class="label">Adapted by an AI from <a href="{PAGES[p]["url"]}">Igor’s post</a>, for a made-up reader. Igor hasn’t checked it.{warn}</p><h3>{e(v["title"])}</h3>{out}</article>'


def reaction(p: str, r: str) -> str:
    d = RUNS[p][r]
    note = ""
    if p == "hobby":
        n = sum(len(x["text"].split()) for x in d["drafts"][0]["paragraphs"])
        note = f'<p class="note">{f"The deal was about 350 words; that draft had {n}." if r == "marian" else f"Its count is off: that draft had {n} words."}</p>'
    return f'<div class="card react">{index(p, r)}<div><h4>{name(r)}’s agent, on the first draft</h4><p>{e(d["reaction"])}</p>{note}</div></div>'


def hobby_problems() -> dict[str, Any]:
    """The first run was recorded in an older shape, with the checks in separate places."""
    sys.path.insert(0, str(ROOT / "tools"))
    items, both, late = [], 0, 0
    for r, d in RUNS["hobby"].items():
        found = d["checks"][0]["unsupported"]
        assert [x["n"] for x in found] == [x["n"] for x in d["second"]["first_draft"]]
        both += len(found)
        late += len(d.get("by_hand", []))
        items += [(r, x["text"], x["why"], "both checkers") for x in found] + [(r, x["text"], x["why"], "Claude, after both had passed it") for x in d.get("by_hand", [])]
    total = sum(d["checks"][0]["sentences"] for d in RUNS["hobby"].values())
    return {"total": total, "bad": both + late, "items": items,
            "lead": f"Two AI checkers, working apart, picked out the same {both} in the first drafts. The Claude session that built this page then found {late} more that both had passed."}


def problems(p: str) -> dict[str, Any]:
    if p == "hobby":
        return hobby_problems()
    items, total, bad, both, later = [], 0, 0, 0, 0
    for r, d in RUNS[p].items():
        for k, c in enumerate(d["checks"]):
            a, b = ({x["n"]: x for x in f} for f in c["found"])
            rows = [(r, x["text"], x["why"], "both checkers" if n in a and n in b else "one checker") for n, x in sorted({**a, **b}.items())]
            rows += [(r, q, "In quotation marks, but not the post’s exact words.", "a word-for-word comparison") for q in c["misquotes"]]
            items += rows
            if k == 0:
                total, bad, both = total + c["lines"], bad + len(rows), both + sum(x[3] == "both checkers" for x in rows)
            else:
                later += len(rows)
        last = d["checks"][-1]
        assert last["draft"] == len(d["drafts"]) - 1 and not any(last["found"]) and not last["misquotes"], (p, r)
        for z in d.get("later", []):
            later += len(z["found"])
            items += [(r, x["text"], x["why"], "Claude, after both checkers had passed it") for x in z["found"]]
    return {"total": total, "bad": bad, "items": items,
            "lead": f"Two strict AI checkers read every draft, working apart, and agreed on {both} of the {bad}. Reading the corrected drafts turned up {later} more. What you read above is the last draft, which both passed."}


def alike(p: str) -> str:
    a = PAGES[p]["alike"]

    def card(r: str, i: int, head: str) -> str:
        return f'<div class="card">{index(p, r)}<div><h4>{head} {name(r)}</h4><p>{e(RUNS[p][r]["drafts"][-1]["paragraphs"][i]["text"])}</p></div></div>'
    if not a:
        used = [{x for q in d["drafts"][-1]["paragraphs"] for x in q["from"]} for d in RUNS[p].values()]
        assert not set.intersection(*used)
        return f'<section><h2>One post, three beginnings</h2><p class="lead">{PAGES[p]["alike_lead"]}</p><div class="alike">{"".join(card(r, 0, "For") for r in RUNS[p])}</div></section>'
    orig = "".join(f"<p>{e(x['text'])}</p>" for x in parts(p) if x["id"] in a["parts"])
    for r, i in a["pick"].items():
        assert set(a["parts"]) & set(RUNS[p][r]["drafts"][-1]["paragraphs"][i]["from"]), (p, r)
    return f'<section><h2>One paragraph, three ways</h2><p class="lead">{a["lead"]}</p><div class="alike"><div class="card orig"><h4>Igor’s words</h4>{orig}</div>{"".join(card(r, i, "For") for r, i in a["pick"].items())}</div></section>'


def shell(cls: str, title: str, desc: str, up: str, body: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{e(desc)}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' rx='6' fill='%231a1c22'/><path d='M7 9h18v10H16l-5 5v-5H7z' fill='white'/></svg>">
<link rel="stylesheet" href="{up}site.css">
<script>document.documentElement.classList.add('js')</script>
<body class="{cls}">
{body}
{ANNOTATE}
</body>
</html>
"""


def fixes(items: list[tuple[str, str, str, str]]) -> str:
    return '<ol class="fixes">' + "".join(
        f'<li class="card"><h4>{name(r)}’s version. Found by {how}</h4><p><del>{e(t)}</del></p><p class="note">{e(why)}</p></li>' for r, t, why, how in items) + "</ol>"


def page(p: str) -> str:
    m, rs = PAGES[p], READERS[p]
    pr = problems(p)
    picks = "".join(f'<a class="pick" href="#{r}" data-pick="{r}">{index(p, r)}<b>{name(r)}</b><span>{w["line"]}</span></a>' for r, w in rs.items())
    tabs = "".join(f'<a href="#{r}" data-pick="{r}">' + (f'<i class="{"red" if w.get("red") else ""}" aria-hidden="true">{w["suit"]}</i>' if p == "hobby" else "") + f"{name(r)}</a>" for r, w in rs.items())
    talk = "".join(f"""<div class="for" data-for="{r}"><section><h2>What each agent knew</h2>{brief(p, r)}</section>
<section><h2>{name(r)}’s agent talks to Igor’s agent</h2><ol class="talk">{"".join(message(p, r, i, x) for i, x in enumerate(RUNS[p][r]["talk"]))}</ol></section>
<section><h2>What each side gave up</h2>{ledger(p, r)}</section></div>""" for r in rs)
    whole = "".join(f'<div class="for" data-for="{r}"><section><h2>{name(r)}’s whole version</h2>{version(p, r)}{reaction(p, r)}</section></div>' for r in rs)
    first = "This was the first of the four. After it, the readers’ agents were told to keep the uncomfortable parts, which is why the other three pages end differently." if p == "hobby" else ""
    warn = f"<p>{m['warn']}</p>" if "warn" in m else ""
    body = f"""<header class="hero"><div><a class="up" href="../">Posts that explain themselves</a><h1>{m["h1"]}</h1>
<p>Igor wrote <a href="{m["url"]}">a post about {m["what"]}</a>. Three made-up readers each sent an AI agent to ask Igor’s AI agent for a version that suits them. This is what the agents really said. Pick a reader.</p>{warn}</div>
<nav class="picks" aria-label="Pick a reader">{picks}</nav></header>
<main><div id="table">{talk}</div>{alike(p)}{whole}
<section><h2>Checked against the post</h2><p class="score">{pr["bad"]} of {pr["total"]} lines in the first drafts said more than the post does. All are fixed or cut.</p>
<p class="lead">{pr["lead"]} No person has checked it.</p><details class="more"><summary>See all {len(pr["items"])}</summary>{fixes(pr["items"])}</details></section>
<section class="how"><h2>How this was made</h2><p>{first} The red “Not in the post” lines and the note under what each side gave up were added afterwards. Everything else inside a talk is as it was sent. <a href="../#how">How the experiment works</a></p></section></main>
<nav class="tabs" aria-label="Reader">{tabs}</nav><script src="../site.js"></script>"""
    return shell(p, m["h1"], m["blurb"], "../", body)


def start() -> str:
    pr = {p: problems(p) for p in PAGES}
    tiles = "".join(
        f'<li style="display:contents"><a class="post {p}" href="{p}/"><h2>{m["h1"]}</h2><p>{m["blurb"]}</p><ul>'
        + "".join(f"<li><b>{name(r)}</b> {w['line'][0].lower() + w['line'][1:]}</li>" for r, w in READERS[p].items())
        + f'</ul><p class="res">{pr[p]["bad"]} of {pr[p]["total"]} lines in the first drafts said more than the post. All fixed.</p></a></li>' for p, m in PAGES.items())
    new = [d for p in PAGES if p != "hobby" for d in RUNS[p].values()]
    over = sum(any(x["where"] == "skip" for f in d["checks"][0]["found"] for x in f) for d in new)
    total, bad = sum(x["total"] for x in pr.values()), sum(x["bad"] for x in pr.values())
    assert len(new) == 9 and len(RUNS) == 4  # written out as words below
    m = new[0]["models"]
    body = f"""<header class="hero"><div><h1>Posts that explain themselves</h1>
<p>What if a blog post could rewrite itself for you, and stay true? Your AI agent would ask, the author’s agent would answer, and they’d haggle over what goes in.</p>
<p>We tried it on four of <a href="https://idvork.in">Igor’s</a> posts, with twelve made-up readers. You can read every haggle, then the version it produced.</p>
<p>These are examples for his post on <a href="https://idvork.in/hyper-personal">hyper-personalization</a>, writing that reshapes itself for each reader.</p></div></header>
<main><ul class="posts">{tiles}</ul>
<section><h2>What happened</h2><ul class="learned">
<li><b>Accurate, but flatter.</b> {bad} of {total} lines in the first drafts said more than the post did. Checkers caught nearly all of them, and they’re fixed. No checker looks for the jokes that went missing.</li>
<li><b>The author’s agent can say no.</b> It turned down routines, verdicts and numbers the post never gave, even when offered a line marked as not Igor’s.</li>
<li><b>The readers’ agents bargained away the useful part.</b> On the first page they cut the very lines meant for their readers. On the other three they were told not to, and each version ends with the line you’d rather skip.</li>
<li><b>“This one’s for you” is where it goes wrong.</b> Those nine versions had to say why that line was for this reader. In {OVER[over]} of the nine first drafts, that sentence claimed too much.</li>
<li><b>An agent that keeps quiet can’t help you.</b> One lifter’s agent never mentioned that she sleeps five hours a night. The post has a whole section on sleep.</li></ul></section>
<section class="how" id="how"><h2>How it works</h2>
<p>The readers are made up. The talks are real: each agent was its own Claude session, with no tools and no sight of the other’s instructions. The reader’s agent knew its reader and the post’s title. Igor’s agent had the post, and could state only what the post says.</p>
<p>Then two more Claude sessions, working apart, compared every line with the post, and Igor’s agent fixed what they found until both passed it. The two sides ran on {m["sides"]}, the checkers on {m["checker"]}.</p>
<p>Igor’s agent was told to discuss, not to write the version out in the chat. It often did it anyway. That’s what “Cut here” marks.</p>
<p>What this doesn’t show: whether a real person prefers their version, or what a second run would say. Each talk was recorded once, except one practice talk for the first page, which was thrown out.</p></section></main>"""
    return shell("start", "Posts that explain themselves", "Four blog posts, twelve made-up readers. Two AI agents haggle over a version that suits each one, and stays true to the post.", "", body)


def main() -> None:
    for p in PAGES:
        (ROOT / f"public/{p}").mkdir(exist_ok=True)
        (ROOT / f"public/{p}/index.html").write_text(page(p))
        x = problems(p)
        print(p, x["bad"], "of", x["total"], "listed", len(x["items"]))
    (ROOT / "public/index.html").write_text(start())
    (ROOT / "public/.nojekyll").touch()


main()
