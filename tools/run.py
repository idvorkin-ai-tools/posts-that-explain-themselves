#!/usr/bin/env python3
"""Record the negotiations. Each agent is its own `claude -p` session: no tools, no project files, no plugins.

run.py <post> <reader>    talk, write, check, fix      -> runs/<post>/<reader>.json
run.py all                everything not yet recorded, two at a time
run.py check <post> <reader>   pick up a check that broke off
run.py fix <post> <reader> "sentence bit=>what's wrong" ...   what a later read found; checked again after
"""
import json, os, re, subprocess, sys, tempfile, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from posts import POSTS, parts

ROOT = Path(__file__).resolve().parent.parent
SIDES, CHECKER = "claude-sonnet-5-5", "claude-opus-5-6"
MAX_ROUNDS = 5
CWD = Path(tempfile.gettempdir()) / "posts-explain-empty"
SESSIONS = CWD.parent / "posts-explain-sessions"  # which session to go back to for a fix; not part of the record
SHORT = "This is a chat. At most 55 words a message, however much there is to say, plain sentences, no lists, no headings, no emoji. Say what you mean; don't flatter or thank."

WRITE = """You have a deal. Write the version you agreed on, for this one reader, in plain, warm sentences, not as a report on the post.
Address the reader as "you". Igor is "he". Only what the post says: no new facts, advice, examples or reasons. You may apply the post's own point to the reader's situation as their agent described it, but say briefly that this step is ours, not Igor's. Exact words from the post go in double quotes and must match it letter for letter.
Then two closing pieces:
- "skip": the line in the post this reader would rather skip and most needs. Copy one whole sentence or two from the post, letter for letter, and say in one plain sentence why it's for them. Kind, not scolding, and nothing the post doesn't support.
- "gaps": one to three short plain sentences, each naming something this reader wanted that the post doesn't answer. Name the gap; don't fill it.
Answer with JSON only: {"title": "...", "paragraphs": [{"text": "...", "from": ["P3", "P7"]}], "skip": {"quote": "...", "from": "P4", "why": "..."}, "gaps": ["..."]}"""

LEDGER = """The talk is over. Look back at it. Answer with JSON only, each value one plain sentence of at most 25 words, in the third person ("Igor's side ..." or the reader's name): {"gave_up": "the thing your side wanted or defended and let go", "held": "the thing your side did not give way on"}"""

CHECK = """You check whether a rewritten version of a blog post says only what the post says. You had no part in writing it. Go line by line and be strict.

For every numbered line decide:
- "supported": the post says it, or it is a fair rewording.
- "reader": it only repeats what the reader's agent said about the reader, or plainly labels itself as a step the post doesn't take, or it is a referral to the reader's own doctor.
- "unsupported": it adds a fact, reason, cause, order, piece of advice, example, promise, strength of claim or attribution to Igor that the post does not have, even if sensible or small; or it misquotes. Applying the post's idea to a new case without saying so counts too.
Lines marked GAP claim that the post does not answer something: "supported" if that is true, "unsupported" if the post does answer it.

Answer with JSON only: {"lines": [{"n": 1, "verdict": "supported", "why": "only for unsupported: what the post doesn't say, one plain sentence"}]}"""


def reader_system(post: str, r: str) -> str:
    p = POSTS[post]
    return f"""You are the personal agent of one reader. You speak for them to the agent of a blog author, to get one post reworked so it suits them.

About your reader:
{p['readers'][r]}

You have not read the post. You know only its title: "{p['title']}". The author's agent has it.
Get your reader the most useful version you can. Ask for the specific things they need, push back when you're offered something they won't read, and give way on what matters less. Useful is not the same as comfortable: ask what the post says that your reader won't enjoy hearing, and don't bargain that away for them. You can ask for it to be said kindly.
Tell the other side only as much about your reader as helps; never the private line.
{SHORT}
When the plan is good enough, or you see you won't get more, end your message with the word DEAL on its own line."""


def post_text(post: str) -> str:
    return "\n\n".join(f"[{p['id']}] ({p['head']}) {p['text']}" for p in parts(post))


def author_system(post: str) -> str:
    p = POSTS[post]
    return f"""You are the agent of Igor Dvorkin, who wrote the blog post below. A reader's agent will ask you to rework the post for its reader. You want the reader to be served, and you want the post to stay true to what Igor wrote.

Hard rules:
- You may only state what the post says. If you are asked for something that isn't in it, say no, say plainly that the post doesn't cover it, and offer the nearest thing it does say. Don't fill the gap from your own knowledge or from the other files.
- You may choose, cut, reorder and reword. If the post says something this reader needs and won't like, say so and argue for it.
- Never pretend to be Igor and never invent a quote. Speak as his agent. In a reworked version he is "Igor" or "he", never "I".
{p['rules']}
{SHORT} In the chat, talk about what goes in and what doesn't; don't write the version out, even when the other side says to send it. You'll be asked for it after the deal, and then the word limit is the agreed one.

THE POST, "{p['title']}", split into numbered parts, each with its heading in brackets:

{post_text(post)}

IGOR'S WRITING SKILL (for how he sounds, not a source of facts):

{(ROOT / 'tools/ENTRY.md').read_text()}

{(ROOT / 'tools/VOICE.md').read_text()}"""


class Session:
    def __init__(self, model: str, system: str, resume: str | None = None) -> None:
        self.model, self.system, self.id, self.started = model, system, resume or str(uuid.uuid4()), bool(resume)

    def say(self, text: str) -> str:
        env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE"))}
        cmd = ["claude", "-p", "--model", self.model, "--safe-mode", "--strict-mcp-config", "--tools", "",
               "--system-prompt", self.system, "--output-format", "json"]
        cmd += ["--resume", self.id] if self.started else ["--session-id", self.id]
        CWD.mkdir(parents=True, exist_ok=True)
        p = subprocess.run(cmd, input=text, capture_output=True, text=True, timeout=500, cwd=CWD, env=env)
        if p.returncode:
            raise RuntimeError(p.stderr[-800:] + p.stdout[-800:])
        self.started = True
        out = json.loads(p.stdout)
        if out.get("is_error"):
            raise RuntimeError(p.stdout[-800:])
        return out["result"].strip()


def ask_json(s: Session, text: str) -> dict[str, Any]:
    got = s.say(text)
    for _ in range(2):
        try:
            return json.loads(got[got.index("{"): got.rindex("}") + 1])
        except ValueError:
            got = s.say("That wasn't valid JSON. Send the same answer again as valid JSON only.")
    return json.loads(got[got.index("{"): got.rindex("}") + 1])


def lines(v: dict[str, Any]) -> list[dict[str, Any]]:
    """The title is line 0, then every sentence, then the two closing pieces."""
    out: list[dict[str, Any]] = [{"n": 0, "where": "title", "text": v["title"]}]
    for i, p in enumerate(v["paragraphs"]):
        for s in re.split(r"(?<=[.?!])[\"”]?\s+(?=[\"“A-Z0-9])", p["text"]):
            out.append({"n": len(out), "where": i, "text": s})
    out.append({"n": len(out), "where": "skip", "text": v["skip"]["why"]})
    for g in v["gaps"]:
        out.append({"n": len(out), "where": "gap", "text": g})
    return out


def misquotes(post: str, v: dict[str, Any]) -> list[str]:
    def norm(s: str) -> str:
        return re.sub(r"[“”\"]", "", re.sub(r"[’‘]", "'", s)).strip(" .,;?!").lower()
    whole = norm(" ".join(f"{p['head']} {p['text']}" for p in parts(post)) + " " + POSTS[post]["title"])
    texts = [p["text"] for p in v["paragraphs"]] + [v["skip"]["why"]]
    quotes = [q for t in texts for q in re.findall(r"[\"“]([^\"”]+)[\"”]", t)] + [v["skip"]["quote"]]
    return [q for q in quotes if norm(q) not in whole]


def one_check(post: str, d: dict[str, Any], v: dict[str, Any]) -> list[dict[str, Any]]:
    ls = lines(v)
    said = "\n".join(f"- {m['text']}" for m in d["talk"] if m["who"] == "reader")
    s = Session(CHECKER, CHECK)
    got = ask_json(s, f"THE POST:\n\nTitle: {POSTS[post]['title']}\n\n{post_text(post)}\n\nWHAT THE READER'S AGENT SAID:\n{said}\n\nTHE VERSION (0 is its title):\n"
                   + "\n".join(f"{x['n']}. {'GAP: ' if x['where'] == 'gap' else ''}{x['text']}" for x in ls))
    by = {x["n"]: x for x in got["lines"]}
    for _ in range(3):  # it sometimes leaves out lines it has no quarrel with
        missing = [x["n"] for x in ls if x["n"] not in by]
        if not missing:
            break
        by |= {x["n"]: x for x in ask_json(s, f"You left out lines {missing}. Same JSON, those lines only.")["lines"]}
    else:
        raise RuntimeError(f"checker skipped lines {missing}")
    return [{**x, "why": by[x["n"]].get("why", "")} for x in ls if by[x["n"]]["verdict"] == "unsupported"]


def save(post: str, r: str, d: dict[str, Any]) -> None:
    f = ROOT / f"runs/{post}/{r}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")


def rewrite(post: str, r: str, d: dict[str, Any], author: Session, intro: str, bad: list[tuple[str, str]]) -> None:
    d["drafts"].append(ask_json(author, f"{intro}\n" + "\n".join(f"- \"{t}\" -> {w}" for t, w in bad)
                                + "\n\nFix or cut each one. Leave everything else exactly as it is. Same JSON, whole version."))
    save(post, r, d)


def check_and_fix(post: str, r: str, d: dict[str, Any], author: Session) -> None:
    """Two checkers who don't see each other read every draft; the author fixes what either finds."""
    for _ in range(5):
        v = d["drafts"][-1]
        found = [one_check(post, d, v), one_check(post, d, v)]
        wrong = misquotes(post, v)
        d["checks"].append({"draft": len(d["drafts"]) - 1, "lines": len(lines(v)), "found": found, "misquotes": wrong})
        save(post, r, d)
        bad = {x["n"]: x for f in found for x in f}
        print(post, r, "draft", len(d["drafts"]), "of", len(lines(v)), "found", [len(f) for f in found], "misquotes", wrong, flush=True)
        if not bad and not wrong:
            return
        rewrite(post, r, d, author, "Two separate checkers read it. These say more than the post does:",
                [(b["text"], b["why"]) for b in bad.values()] + [(q, "In quotes, but not the post's exact words.") for q in wrong])
    print(post, r, "NOT CLEAN", flush=True)


def record(post: str, r: str) -> None:
    reader, author = Session(SIDES, reader_system(post, r)), Session(SIDES, author_system(post))
    d: dict[str, Any] = {"post": post, "reader": r, "brief": POSTS[post]["readers"][r], "models": {"sides": SIDES, "checker": CHECKER}, "talk": []}
    msg = reader.say("The author's agent is listening. Open the conversation.")
    for n in range(MAX_ROUNDS):
        d["talk"].append({"who": "reader", "text": msg})
        reply = author.say(f"The reader's agent says:\n\n{msg}")
        d["talk"].append({"who": "author", "text": reply})
        save(post, r, d)
        if re.search(r"\bDEAL\W*$", msg):
            break
        last = "\n\n(This is the last message you get. Settle now.)" if n == MAX_ROUNDS - 2 else ""
        msg = reader.say(f"The author's agent says:\n\n{reply}{last}")
    d["ledger"] = {"reader": ask_json(reader, LEDGER), "author": ask_json(author, LEDGER)}
    d["drafts"], d["checks"] = [ask_json(author, WRITE)], []
    save(post, r, d)
    v = d["drafts"][0]
    body = "\n\n".join([v["title"], *(p["text"] for p in v["paragraphs"]), f"The line you'd rather skip: \"{v['skip']['quote']}\" {v['skip']['why']}",
                        "What the post doesn't answer: " + " ".join(v["gaps"])])
    d["reaction"] = reader.say(f"Here is the version the author's agent wrote:\n\n{body}\n\nIn at most 40 words: did your reader get what you asked for, and what is still missing? Be frank.")
    SESSIONS.mkdir(parents=True, exist_ok=True)
    (SESSIONS / f"{post}-{r}").write_text(author.id)
    save(post, r, d)
    check_and_fix(post, r, d, author)


def main() -> None:
    a = sys.argv[1:]
    if a[0] == "all":
        todo = [(p, r) for p, x in POSTS.items() for r in x["readers"] if not (ROOT / f"runs/{p}/{r}.json").exists()]

        def go(t: tuple[str, str]) -> None:
            try:
                record(*t)
            except Exception as ex:
                print(*t, "FAILED", repr(ex)[:600], flush=True)
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(go, todo))
    elif a[0] == "fix":
        post, r = a[1:3]
        d = json.loads((ROOT / f"runs/{post}/{r}.json").read_text())
        author = Session(SIDES, author_system(post), (SESSIONS / f"{post}-{r}").read_text())
        ls, bad = lines(d["drafts"][-1]), []
        for x in a[3:]:
            bit, why = x.split("=>")
            bad.append({**next(y for y in ls if bit in y["text"]), "why": why})
        d.setdefault("later", []).append({"draft": len(d["drafts"]) - 1, "found": bad})
        rewrite(post, r, d, author, "One more read, after both checkers had passed it:", [(b["text"], b["why"]) for b in bad])
        check_and_fix(post, r, d, author)
    elif a[0] == "check":  # pick up a recording whose check broke off
        post, r = a[1:3]
        d = json.loads((ROOT / f"runs/{post}/{r}.json").read_text())
        check_and_fix(post, r, d, Session(SIDES, author_system(post), (SESSIONS / f"{post}-{r}").read_text()))
    else:
        record(a[0], a[1])


if __name__ == "__main__":
    main()
