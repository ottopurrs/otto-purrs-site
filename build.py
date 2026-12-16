#!/usr/bin/env python3
"""Build the Otto Purrs static site into public/.

Pure standard library. Markdown subset: h1-h3, paragraphs, bullets, blockquotes,
fenced code, bold, italic, links, inline code, horizontal rule; plus simple
YAML-free front matter (key: value). Run from anywhere:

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
        if line.startswith("### "):
            flush()
            out.append("<h3>" + inline(line[4:]) + "</h3>")
            i += 1
            continue
        if line.startswith("## "):
            flush()
            out.append("<h2>" + inline(line[3:]) + "</h2>")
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


# ---------- pages ----------

def date_human(iso: str) -> str:
    return datetime.strptime(iso, "%Y-%m-%d").strftime("%-d %B %Y")


def shell(
    title: str,
    description: str,
    body: str,
    *,
    prefix: str,
    canonical: str,
    og_image: str | None = None,
    og_type: str = "website",
) -> str:
    image = ""
    if og_image:
        esc = html.escape(og_image)
        image = (
            f'\n<meta property="og:image" content="{esc}">'
            f'\n<meta name="twitter:image" content="{esc}">'
        )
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
</head>
<body>
<main>
<header class="site">
  <a class="brand" href="{prefix}index.html"><img class="mark" src="{prefix}img/mark.svg" alt="" width="30" height="30">{html.escape(TITLE)}</a>
  <nav><a href="{prefix}about.html">About</a><a href="{prefix}feed.xml">RSS</a></nav>
</header>
{body}
<footer>
<p>{html.escape(TITLE)} — {html.escape(TAGLINE)}</p>
</footer>
</main>
</body>
</html>
"""


def load_posts() -> list[dict[str, str]]:
    posts = []
    for path in sorted(POSTS_DIR.glob("*.md")):
        meta, body = split_front_matter(path.read_text(encoding="utf-8"))
        stem = path.stem
        slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", stem)
        posts.append(
            {
                "slug": slug,
                "title": meta["title"],
                "date": meta["date"],
                "summary": meta.get("summary", ""),
                "body": body.strip(),
                "path": path.name,
            }
        )
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return posts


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

    # home
    items = "\n".join(
        f'<article class="post-item"><time datetime="{p["date"]}">{date_human(p["date"])}</time>'
        f'<h2><a href="posts/{p["slug"]}.html">{html.escape(p["title"])}</a></h2>'
        f'<p>{html.escape(p["summary"])}</p></article>'
        for p in posts
    )
    home_body = (
        f"<h1>{html.escape(TITLE)}</h1>\n"
        f'<p class="lede">{html.escape(TAGLINE)}</p>\n'
        + (
            f'<figure class="hero"><img src="{CONFIG["hero_image"]}" alt="{html.escape(CONFIG.get("hero_alt", ""))}">'
            f'<figcaption>{html.escape(CONFIG.get("hero_credit", ""))}</figcaption></figure>\n'
            if CONFIG.get("hero_image")
            else ""
        )
        + f'<p class="intro">{html.escape(CONFIG.get("intro", ""))}</p>\n'
        f"{items}"
    )
    og = f"{BASE}/{CONFIG['og_image']}" if CONFIG.get("og_image") else None
    (PUBLIC / "index.html").write_text(
        shell(TITLE, DESC, home_body, prefix="", canonical=f"{BASE}/", og_image=og),
        encoding="utf-8",
    )

    # posts
    for p in posts:
        body = markdown(p["body"])
        article = (
            f'<article><header class="post-header"><time datetime="{p["date"]}">{date_human(p["date"])}</time>'
            f'<h1>{html.escape(p["title"])}</h1><p class="summary">{html.escape(p["summary"])}</p></header>'
            f"{body}</article>"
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
            ),
            encoding="utf-8",
        )

    # about
    meta, body = split_front_matter((CONTENT / "about.md").read_text(encoding="utf-8"))
    about_body = f"<h1>{html.escape(meta.get('title', 'About'))}</h1>\n" + markdown(body.strip())
    (PUBLIC / "about.html").write_text(
        shell(
            f'About — {TITLE}',
            meta.get("summary", DESC),
            about_body,
            prefix="",
            canonical=f"{BASE}/about.html",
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

    print(f"built {len(posts)} post(s) into {PUBLIC}")


if __name__ == "__main__":
    try:
        build()
    except Exception as exc:  # noqa: BLE001 - CLI boundary
        print(f"build failed: {exc}", file=sys.stderr)
        sys.exit(1)
