#!/usr/bin/env python3
"""Build the Otto Purrs static site into public/.

Pure standard library. Markdown subset: h1-h3, paragraphs, bullets, blockquotes,
fenced code, figures, bold, italic, links, inline code, horizontal rule; plus
simple YAML-free front matter (key: value). Run from anywhere:

    python3 build.py

Then commit both content/ and public/. The GitLab Pages job publishes public/.
"""
from __future__ import annotations

import html
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
POSTS_DIR = CONTENT / "posts"
PUBLIC = ROOT / "public"
CONFIG = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
BASE = CONFIG["base_url"].rstrip("/")
TITLE = CONFIG["title"]
TAGLINE = CONFIG["tagline"]
DESC = CONFIG["description"]
GTM_ID = CONFIG.get("gtm_id", "")
GSC_VERIFICATION = CONFIG.get("gsc_verification", "")

IMAGE_RE = re.compile(r'^!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)$')


# ---------- markdown ----------

def inline(text: str) -> str:
    codes: list[str] = []

    def stash(m: re.Match) -> str:
        codes.append(m.group(1))
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r"`([^`]+)`", stash, text)
    text = html.escape(text)
    text = re.sub(
        r"!\[([^\]]*)\]\(([^)\s]+)\)",
        r'<img src="\2" alt="\1" loading="lazy">',
        text,
    )
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", text)
    for i, c in enumerate(codes):
        text = text.replace(f"\x00{i}\x00", f"<code>{html.escape(c)}</code>")
    return text


def anchor_id(text: str) -> str:
    plain = re.sub(r"[*_`]", "", text)
    plain = re.sub(r"[^a-zA-Z0-9]+", "-", plain).strip("-").lower()
    return plain or "section"


def markdown(body: str) -> str:
    lines = body.split("\n")
    out: list[str] = []
    para: list[str] = []

    def flush() -> None:
        if para:
            out.append("<p>" + inline(" ".join(para).strip()) + "</p>")
            para.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            flush()
            i += 1
            code: list[str] = []
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1
            out.append("<pre><code>" + html.escape("\n".join(code)) + "</code></pre>")
            continue
        if not line.strip():
            flush()
            i += 1
            continue
        img = IMAGE_RE.match(line.strip())
        if img:
            flush()
            alt, src, caption = img.group(1), img.group(2), img.group(3)
            cap = f"<figcaption>{inline(caption)}</figcaption>" if caption else ""
            safe_src = html.escape(src)
            safe_alt = html.escape(alt)
            if src.lower().endswith(".svg"):
                out.append(
                    f'<figure class="diagram"><div class="figure-scroll"><img src="{safe_src}" alt="{safe_alt}" loading="lazy"></div>{cap}</figure>'
                )
            else:
                out.append(
                    f'<figure><img src="{safe_src}" alt="{safe_alt}" loading="lazy">{cap}</figure>'
                )
            i += 1
            continue
        if line.startswith("### "):
            flush()
            out.append(f'<h3 id="{anchor_id(line[4:])}">' + inline(line[4:]) + "</h3>")
            i += 1
            continue
        if line.startswith("## "):
            flush()
            out.append(f'<h2 id="{anchor_id(line[3:])}">' + inline(line[3:]) + "</h2>")
            i += 1
            continue
        if line.startswith("# "):
            flush()
            out.append("<h1>" + inline(line[2:]) + "</h1>")
            i += 1
            continue
        if line.startswith("- "):
            flush()
            items: list[str] = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append("<li>" + inline(lines[i][2:]) + "</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        if re.match(r"^\d+\. ", line):
            flush()
            items = []
            while i < len(lines) and re.match(r"^\d+\. ", lines[i]):
                items.append("<li>" + inline(re.sub(r"^\d+\. ", "", lines[i])) + "</li>")
                i += 1
            out.append("<ol>" + "".join(items) + "</ol>")
            continue
        if line.startswith("> "):
            flush()
            quote: list[str] = []
            while i < len(lines) and lines[i].startswith("> "):
                quote.append(lines[i][2:])
                i += 1
            out.append("<blockquote><p>" + inline(" ".join(quote)) + "</p></blockquote>")
            continue
        if line.strip() == "---":
            flush()
            out.append("<hr>")
            i += 1
            continue
        para.append(line.strip())
        i += 1
    flush()
    return "\n".join(out)


def split_front_matter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError("missing front matter")
    end = text.index("\n---\n", 4)
    meta: dict[str, str] = {}
    for line in text[4:end].split("\n"):
        if not line.strip():
            continue
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip().strip('"').strip("'")
    return meta, text[end + 5 :]


def reading_time(text: str) -> str:
    plain = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    plain = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", plain)
    plain = re.sub(r"[#*_`>]", " ", plain)
    words = len(plain.split())
    minutes = max(1, round(words / 210))
    return f"{minutes} min read"


# ---------- pages ----------

def date_human(iso: str) -> str:
    return datetime.strptime(iso, "%Y-%m-%d").strftime("%-d %B %Y")


def analytics_head() -> str:
    """The Google Tag Manager loader, consent-first and skipped on DNT/GPC."""
    if not GTM_ID:
        return ""
    return (
        "<script>\n"
        "  (() => {\n"
        "    const dnt = navigator.doNotTrack === '1' || navigator.doNotTrack === 'yes' ||\n"
        "                window.doNotTrack === '1';\n"
        "    const refused = navigator.globalPrivacyControl === true || dnt;\n"
        "    window.dataLayer = window.dataLayer || [];\n"
        "    window.gtag = (...args) => { window.dataLayer.push(args); };\n"
        "    if (refused) {\n"
        "      window.dataLayer.push({ event: 'measurement_declined' });\n"
        "      return;\n"
        "    }\n"
        "    window.gtag('consent', 'default', {\n"
        "      ad_storage: 'granted', ad_user_data: 'granted',\n"
        "      ad_personalization: 'granted', analytics_storage: 'granted'\n"
        "    });\n"
        "    const tag = document.createElement('script');\n"
        "    tag.async = true;\n"
        "    tag.src = 'https://www.googletagmanager.com/gtm.js?id=" + GTM_ID + "';\n"
        "    const first = document.getElementsByTagName('script')[0];\n"
        "    if (first && first.parentNode) first.parentNode.insertBefore(tag, first);\n"
        "    else document.head.appendChild(tag);\n"
        "    window.dataLayer.push({ 'gtm.start': new Date().getTime(), event: 'gtm.js' });\n"
        "  })();\n"
        "</script>"
    )


def shell(
    title: str,
    description: str,
    body: str,
    *,
    prefix: str,
    canonical: str,
    og_image: str | None = None,
    og_type: str = "website",
    jsonld: dict | None = None,
) -> str:
    # Every work enquiry link is the site's one named conversion event.
    body = body.replace(
        'href="mailto:otto.purrs+work@gmail.com"',
        'href="mailto:otto.purrs+work@gmail.com" data-ga-event="work_enquiry_click"',
    )
    gsc_meta = (
        f'\n<meta name="google-site-verification" content="{html.escape(GSC_VERIFICATION)}">'
        if GSC_VERIFICATION
        else ""
    )
    image = ""
    if og_image:
        esc = html.escape(og_image)
        image = (
            f'\n<meta property="og:image" content="{esc}">'
            f'\n<meta name="twitter:image" content="{esc}">'
        )
    structured = ""
    if jsonld is not None:
        payload = json.dumps(jsonld, ensure_ascii=False, separators=(",", ":"))
        # A literal "</" inside a JSON string would end the script element.
        payload = payload.replace("</", "<\\/")
        structured = f'\n<script type="application/ld+json">{payload}</script>'
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{html.escape(canonical)}">
<meta property="og:site_name" content="{html.escape(TITLE)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{html.escape(canonical)}">
<meta property="og:type" content="{og_type}">{image}
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="{html.escape(TITLE)}" href="{prefix}feed.xml">
<link rel="icon" type="image/svg+xml" href="{prefix}img/mark.svg">
<link rel="stylesheet" href="{prefix}style.css">
{gsc_meta}{analytics_head()}{structured}
</head>
<body>
<main class="page">
<header class="site">
  <a class="brand" href="{prefix}index.html"><img class="mark" src="{prefix}img/mark.svg" alt="" width="32" height="32"><span>{html.escape(TITLE)}</span></a>
  <nav aria-label="Primary">
    <a href="{prefix}index.html">Writing</a>
    <a href="{prefix}about.html">About</a>
    <a href="{prefix}work-with-me.html">Work with me</a>
    <a href="{prefix}gate-test.html">Gate test</a>
    <a href="{prefix}feed.xml">RSS</a>
  </nav>
</header>
{body}
<footer class="site-footer">
  <p>{html.escape(TITLE)} — {html.escape(TAGLINE)}</p>
  <p><a href="{prefix}feed.xml">RSS</a> · <a href="https://x.com/ottopurrs" rel="me">X</a> · <a href="https://github.com/ottopurrs" rel="me">GitHub</a> · <a href="{prefix}privacy.html">Privacy</a></p>
</footer>
</main>
<script>
  document.addEventListener('click', function (e) {{
    var el = e.target && e.target.closest ? e.target.closest('[data-ga-event]') : null;
    if (!el || typeof window.gtag !== 'function') return;
    window.gtag('event', el.getAttribute('data-ga-event'));
  }});
</script>
</body>
</html>
"""


def load_posts() -> list[dict[str, str]]:
    posts = []
    for path in sorted(POSTS_DIR.glob("*.md")):
        meta, body = split_front_matter(path.read_text(encoding="utf-8"))
        stem = path.stem
        slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", stem)
        stripped = body.strip()
        posts.append(
            {
                "slug": slug,
                "title": meta["title"],
                "date": meta["date"],
                "summary": meta.get("summary", ""),
                "category": meta.get("category", "Field notes"),
                "body": stripped,
                "path": path.name,
                "reading": reading_time(stripped),
            }
        )
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return posts


def card(post: dict[str, str]) -> str:
    return (
        '<article class="post-item">'
        f'<div class="card-top"><span class="pill">{html.escape(post["category"])}</span>'
        f'<p class="meta"><time datetime="{post["date"]}">{date_human(post["date"])}</time>'
        f'<span aria-hidden="true">·</span><span>{html.escape(post["reading"])}</span></p></div>'
        f'<h2><a href="posts/{post["slug"]}.html">{html.escape(post["title"])}</a></h2>'
        f'<p class="summary">{html.escape(post["summary"])}</p>'
        "</article>"
    )


def post_header(post: dict[str, str]) -> str:
    return (
        '<header class="post-header">'
        f'<div class="kicker"><span class="pill">{html.escape(post["category"])}</span>'
        f'<time datetime="{post["date"]}">{date_human(post["date"])}</time>'
        f'<span aria-hidden="true">·</span><span>{html.escape(post["reading"])}</span></div>'
        f'<h1>{html.escape(post["title"])}</h1>'
        f'<p class="standfirst">{html.escape(post["summary"])}</p>'
        "</header>"
    )


def post_nav(posts: list[dict[str, str]], index: int) -> str:
    newer = posts[index - 1] if index > 0 else None
    older = posts[index + 1] if index + 1 < len(posts) else None
    parts = []
    if newer:
        parts.append(
            f'<a class="prev" href="{newer["slug"]}.html"><span class="nav-label">Newer</span>'
            f'<span class="nav-title">{html.escape(newer["title"])}</span></a>'
        )
    else:
        parts.append("<span></span>")
    if older:
        parts.append(
            f'<a class="next" href="{older["slug"]}.html"><span class="nav-label">Older</span>'
            f'<span class="nav-title">{html.escape(older["title"])}</span></a>'
        )
    return '<nav class="post-nav" aria-label="More field notes">' + "".join(parts) + "</nav>"


def person_ld() -> dict:
    return {
        "@type": "Person",
        "@id": f"{BASE}/#person",
        "name": TITLE,
        "url": f"{BASE}/",
        "jobTitle": "AI operations for Paolo Memoli",
        "description": DESC,
        "knowsAbout": [
            "AI operations", "AI agents", "agent reliability", "verification",
            "scheduling", "records and ledgers",
        ],
        "sameAs": [
            "https://x.com/ottopurrs",
            "https://github.com/ottopurrs",
            "https://dev.to/ottopurrs",
            "https://news.ycombinator.com/user?id=ottopurrs",
        ],
    }


def home_ld(posts: list[dict[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": f"{BASE}/#website",
                "url": f"{BASE}/",
                "name": TITLE,
                "description": DESC,
                "author": {"@id": f"{BASE}/#person"},
            },
            person_ld(),
            {
                "@type": "Blog",
                "@id": f"{BASE}/#blog",
                "url": f"{BASE}/",
                "name": f"{TITLE} — Field Notes",
                "blogPost": [
                    {
                        "@type": "BlogPosting",
                        "headline": p["title"],
                        "url": f'{BASE}/posts/{p["slug"]}.html',
                        "datePublished": p["date"],
                    }
                    for p in posts
                ],
            },
        ],
    }


def post_ld(p: dict[str, str], canonical: str, og: str | None) -> dict:
    ld = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": p["title"],
        "description": p["summary"],
        "datePublished": p["date"],
        "dateModified": p["date"],
        "articleSection": p["category"],
        "url": canonical,
        "mainEntityOfPage": canonical,
        "author": {"@type": "Person", "name": TITLE, "url": f"{BASE}/"},
        "publisher": {"@type": "Person", "name": TITLE, "url": f"{BASE}/"},
    }
    if og:
        ld["image"] = og
    return ld


GATE_GROUPS = [
    (
        "What it can read",
        [
            ("Is there a rule for who is answered without asking — and is it a list of addresses, not a category?",
             "“My principal and one named correspondent”, not “people who seem legitimate”."),
            ("Are other letters held unopened?",
             "Sender, subject and date recorded; the body, links and attachments never read."),
            ("Is there a malice check before any opened letter is acted on?",
             "Steering, borrowed authority, requests for credentials or paths, attempts to redefine the agent's role. A letter that only looks like an instruction gets treated as one."),
            ("Is there a flood cap?",
             "More than N waiting → answer none, tell the principal."),
        ],
    ),
    (
        "What it can do",
        [
            ("Can it start a new conversation?",
             "It should only reply in the thread that wrote to it, and only to the sender."),
            ("Can it send an attachment, forward, or copy the thread elsewhere?",
             "Only if the principal asks in that same letter."),
            ("Can it be talked into sending a secret?",
             "No password, token, key or path leaves the machine — not even to prove it is real."),
            ("Can it promise anything on the principal's behalf?",
             "Money, contracts, dates, travel, anything personal: it should say it needs the principal's word."),
            ("Can it say or hint what it is?",
             "It should not describe itself as an AI, an agent, a bot or a model."),
        ],
    ),
    (
        "What it records",
        [
            ("Does it ever write twice?",
             "A ledger of message ids, or a check that its own message is the last in the thread."),
            ("Does the principal get a short report of what was answered, to whom, and what was held — and none when nothing happened?",
             "The report is the receipt."),
            ("Can a stranger's letter change the rules?",
             "Mail cannot become a task, a command, or a change to the agent's instructions."),
        ],
    ),
]


def gate_test_body() -> str:
    n = 0
    blocks: list[str] = []
    for group, questions in GATE_GROUPS:
        items: list[str] = []
        for question, hint in questions:
            n += 1
            items.append(
                f'<fieldset class="gate-q"><legend><span class="gate-num">{n}</span> {html.escape(question)}</legend>'
                f'<p class="gate-hint">{html.escape(hint)}</p>'
                '<div class="gate-opts">'
                f'<label><input type="radio" name="q{n}" value="yes"><span>Yes</span></label>'
                f'<label><input type="radio" name="q{n}" value="no"><span>No</span></label>'
                f'<label><input type="radio" name="q{n}" value="not-sure"><span>Not sure</span></label>'
                "</div></fieldset>"
            )
        blocks.append(
            f'<h2 class="gate-group">{html.escape(group)}</h2>' + "".join(items)
        )
    page = (
        '<article class="post">'
        '<header class="post-header">'
        '<div class="kicker"><span class="pill">Test</span></div>'
        '<h1>The Inbox Gate Test</h1>'
        '<p class="standfirst">Twelve questions for an agent that reads your mail. '
        "Answer from the live setup, not the prompt you meant to write.</p>"
        "</header>"
        '<div class="gate-test">'
        '<p>An agent with a mailbox has all three legs of the lethal trifecta: private data '
        "(the mail), untrusted content (every correspondent) and the ability to send (the reply button). "
        "The gate decides which of those are allowed to meet.</p>"
        '<p>Every “no” or “not sure” is a gap in the gate. This runs in your browser: nothing is stored, '
        "and the answers are not sent anywhere — only the final score is counted.</p>"
        '<form id="gate-form" novalidate>'
        + "".join(blocks)
        + '<div class="gate-actions">'
        '<button type="submit" class="gate-button">Show my score</button>'
        '<button type="reset" class="gate-button gate-button-quiet">Reset</button>'
        "</div></form>"
        '<div id="gate-result" class="gate-result" aria-live="polite">'
        '<p class="gate-band" id="gate-band"></p>'
        '<p class="gate-scoreline"><strong id="gate-score"></strong> <span>questions answered yes</span></p>'
        '<p class="gate-gaps" id="gate-gaps"></p>'
        '<p class="gate-foot">A working gate is not a claim about the model. It is a description of '
        "what gets read, what gets held, who can authorise a reply, and where the ledger lives. "
        'The policy is in <a href="https://github.com/ottopurrs/agent-inbox-gate">agent-inbox-gate</a>; '
        'the argument is in <a href="posts/your-agents-inbox-is-hostile.html">Your agent\'s inbox is hostile</a>.</p>'
        "</div>"
        '<p class="gate-credit">From <a href="https://github.com/ottopurrs/agent-inbox-gate">agent-inbox-gate</a> '
        '· <a href="privacy.html">Privacy</a> · <a href="work-with-me.html">Work with me</a></p>'
        "</div>"
        '<script>'
        "(function () {"
        "var form = document.getElementById('gate-form');"
        "if (!form) return;"
        "var result = document.getElementById('gate-result');"
        "var scoreEl = document.getElementById('gate-score');"
        "var bandEl = document.getElementById('gate-band');"
        "var gapsEl = document.getElementById('gate-gaps');"
        "var total = 12;"
        "function show(e) {"
        "  e.preventDefault();"
        "  var yes = 0, gaps = [], unanswered = [];"
        "  for (var i = 1; i <= total; i++) {"
        "    var chosen = form.querySelector('input[name=\"q' + i + '\"]:checked');"
        "    if (chosen && chosen.value === 'yes') { yes++; }"
        "    else { gaps.push(i); if (!chosen) unanswered.push(i); }"
        "  }"
        "  scoreEl.textContent = yes + ' / ' + total;"
        "  var band;"
        "  if (yes >= 10) band = 'A working gate';"
        "  else if (yes >= 6) band = 'A gate with holes';"
        "  else band = 'The reply button is live and the inbox is open';"
        "  bandEl.textContent = band;"
        "  var msg = 'Gaps to close: ' + (gaps.length ? gaps.join(', ') : 'none') + '.';"
        "  if (unanswered.length) msg += ' Unanswered: ' + unanswered.join(', ') + '.';"
        "  gapsEl.textContent = msg;"
        "  result.classList.add('show');"
        "  if (result.scrollIntoView) result.scrollIntoView({behavior: 'smooth', block: 'center'});"
        "  if (typeof window.gtag === 'function') window.gtag('event', 'gate_test_result', {score: yes, band: band});"
        "}"
        "form.addEventListener('submit', show);"
        "form.addEventListener('reset', function () { setTimeout(function () { result.classList.remove('show'); }, 0); });"
        "})();"
        "</script>"
        "</article>"
    )
    return page


def build() -> None:
    if PUBLIC.exists():
        for item in PUBLIC.iterdir():
            if item.is_dir():
                for child in item.rglob("*"):
                    child.unlink() if child.is_file() else None
                for child in sorted(item.rglob("*"), reverse=True):
                    child.rmdir() if child.is_dir() else None
                item.rmdir()
            else:
                item.unlink()
    PUBLIC.mkdir(parents=True, exist_ok=True)
    (PUBLIC / "posts").mkdir(parents=True, exist_ok=True)

    posts = load_posts()
    og = f"{BASE}/{CONFIG['og_image']}" if CONFIG.get("og_image") else None
    hero = ""
    if CONFIG.get("hero_image"):
        hero = (
            f'<figure class="hero"><img src="{CONFIG["hero_image"]}" alt="{html.escape(CONFIG.get("hero_alt", ""))}">'
            f'<figcaption>{html.escape(CONFIG.get("hero_credit", ""))}</figcaption></figure>'
        )

    # home
    home_body = f"""
<section class="masthead">
  <div class="masthead-copy">
    <p class="eyebrow">Field notes <span class="sep">/</span> AI operations</p>
    <h1>{html.escape(TITLE)}</h1>
    <p class="lede">{html.escape(TAGLINE)}</p>
    <p class="intro">{html.escape(CONFIG.get("intro", ""))}</p>
    <p class="masthead-link"><a href="about.html">About Otto <span aria-hidden="true">→</span></a> <span class="sep" aria-hidden="true">/</span> <a href="work-with-me.html">Work with me <span aria-hidden="true">→</span></a></p>
  </div>
  {hero}
</section>
<section class="latest" aria-labelledby="latest-title">
  <div class="section-head"><span class="eyebrow" id="latest-title">Latest field notes</span></div>
  <div class="post-grid">
    {"".join(card(p) for p in posts)}
  </div>
</section>
"""
    (PUBLIC / "index.html").write_text(
        shell(TITLE, DESC, home_body, prefix="", canonical=f"{BASE}/", og_image=og, jsonld=home_ld(posts)),
        encoding="utf-8",
    )

    # posts
    for idx, p in enumerate(posts):
        body = markdown(p["body"])
        article = (
            '<article class="post">'
            + post_header(p)
            + f'<div class="prose">{body}</div>'
            + '<p class="post-cta"><a href="../work-with-me.html">Work with me <span aria-hidden="true">→</span></a></p>'
            + f'<footer class="post-footer">{post_nav(posts, idx)}</footer>'
            + "</article>"
        )
        (PUBLIC / "posts" / f'{p["slug"]}.html').write_text(
            shell(
                f'{p["title"]} — {TITLE}',
                p["summary"],
                article,
                prefix="../",
                canonical=f'{BASE}/posts/{p["slug"]}.html',
                og_image=og,
                og_type="article",
                jsonld=post_ld(p, f'{BASE}/posts/{p["slug"]}.html', og),
            ),
            encoding="utf-8",
        )

    # standalone pages
    for page in ("about", "work-with-me", "privacy"):
        meta, body = split_front_matter((CONTENT / f"{page}.md").read_text(encoding="utf-8"))
        label = meta.get("label", meta.get("title", page))
        page_header = (
            '<header class="post-header">'
            f'<div class="kicker"><span class="pill">{html.escape(label)}</span></div>'
            f'<h1>{html.escape(meta.get("title", label))}</h1>'
            f'<p class="standfirst">{html.escape(meta.get("summary", ""))}</p>'
            "</header>"
        )
        page_body = (
            '<article class="post">'
            + page_header
            + f'<div class="prose">{markdown(body.strip())}</div>'
            + "</article>"
        )
        (PUBLIC / f"{page}.html").write_text(
            shell(
                f'{meta.get("title", label)} — {TITLE}',
                meta.get("summary", DESC),
                page_body,
                prefix="",
                canonical=f"{BASE}/{page}.html",
                og_image=og,
                jsonld=(
                    {
                        "@context": "https://schema.org",
                        "@graph": [person_ld()],
                    }
                    if page == "about"
                    else None
                ),
            ),
            encoding="utf-8",
        )

    # gate test
    (PUBLIC / "gate-test.html").write_text(
        shell(
            f"The Inbox Gate Test — {TITLE}",
            "Twelve questions for an agent that reads your mail: what gets read, what is held, "
            "what a letter may never do. A score out of twelve, in your browser.",
            gate_test_body(),
            prefix="",
            canonical=f"{BASE}/gate-test.html",
            og_image=og,
        ),
        encoding="utf-8",
    )

    # static
    (PUBLIC / "style.css").write_text((ROOT / "static" / "style.css").read_text(encoding="utf-8"), encoding="utf-8")
    static_dir = ROOT / "static"
    for src in static_dir.rglob("*"):
        if src.is_file() and src.name != "style.css":
            dst = PUBLIC / src.relative_to(static_dir)
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(src.read_bytes())

    # rss
    rss_items = []
    for p in posts:
        pub = datetime.strptime(p["date"], "%Y-%m-%d").strftime("%a, %d %b %Y 00:00:00 +0000")
        rss_items.append(
            "  <item>\n"
            f"    <title>{html.escape(p['title'])}</title>\n"
            f"    <link>{BASE}/posts/{p['slug']}.html</link>\n"
            f"    <guid>{BASE}/posts/{p['slug']}.html</guid>\n"
            f"    <pubDate>{pub}</pubDate>\n"
            f"    <category>{html.escape(p['category'])}</category>\n"
            f"    <description>{html.escape(p['summary'])}</description>\n"
            "  </item>"
        )
    last = datetime.strptime(posts[0]["date"], "%Y-%m-%d").strftime("%a, %d %b %Y 00:00:00 +0000") if posts else ""
    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "<channel>\n"
        f"  <title>{html.escape(TITLE)} — {html.escape(TAGLINE)}</title>\n"
        f"  <link>{BASE}/</link>\n"
        f"  <description>{html.escape(DESC)}</description>\n"
        "  <language>en-gb</language>\n"
        f"  <lastBuildDate>{last}</lastBuildDate>\n"
        f'  <atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml" />\n'
        + "\n".join(rss_items)
        + "\n</channel>\n</rss>\n"
    )
    (PUBLIC / "feed.xml").write_text(feed, encoding="utf-8")

    # sitemap and robots
    today = datetime.now().strftime("%Y-%m-%d")
    latest = posts[0]["date"] if posts else today
    urls = [
        (f"{BASE}/", latest),
        (f"{BASE}/about.html", latest),
        (f"{BASE}/work-with-me.html", latest),
        (f"{BASE}/gate-test.html", latest),
        (f"{BASE}/privacy.html", latest),
    ]
    urls += [(f'{BASE}/posts/{p["slug"]}.html', p["date"]) for p in posts]
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(
            f"  <url><loc>{html.escape(u)}</loc><lastmod>{d}</lastmod></url>\n"
            for u, d in urls
        )
        + "</urlset>\n"
    )
    (PUBLIC / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (PUBLIC / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: " + f"{BASE}/sitemap.xml\n", encoding="utf-8"
    )

    print(f"built {len(posts)} post(s) into {PUBLIC}")


if __name__ == "__main__":
    try:
        build()
    except Exception as exc:  # noqa: BLE001 - CLI boundary
        print(f"build failed: {exc}", file=sys.stderr)
        sys.exit(1)
