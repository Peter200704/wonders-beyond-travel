#!/usr/bin/env python3
"""Build the Markdown-backed travel journal as a deployable static website."""

from __future__ import annotations

import html
import json
import os
import shutil
import tomllib
from datetime import date, datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import quote

import markdown


ROOT = Path(__file__).resolve().parent
CONTENT_DIR = ROOT / "content" / "posts"
ASSETS_DIR = ROOT / "assets"
OUTPUT_DIR = ROOT / "dist"
SITE_URL = os.environ.get("SITE_URL", "https://peter200704.github.io").rstrip("/")
SITE_BASE_PATH = os.environ.get("SITE_BASE_PATH", "/wonders-beyond-travel").strip("/")
SITE_NAME = "Wonders Beyond Travel"
DEFAULT_DESCRIPTION = (
    "Thoughtful travel notes, useful city guides, and slower ways to see the world."
)
MARKDOWN = markdown.Markdown(extensions=["extra", "sane_lists", "toc"])


def escape(value: object) -> str:
    return html.escape(str(value), quote=True)


def site_path(path: str) -> str:
    clean = "/" + path.lstrip("/")
    if SITE_BASE_PATH:
        return "/" + SITE_BASE_PATH + clean
    return clean


def absolute_url(path: str) -> str:
    return SITE_URL + site_path(path)


def asset_url(path: str) -> str:
    return site_path("/assets/" + path.lstrip("/"))


def article_path(post: dict) -> str:
    return f"/journal/{quote(post['slug'])}/"


def load_posts() -> list[dict]:
    posts = []
    for path in sorted(CONTENT_DIR.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        if not raw.startswith("+++\n"):
            raise ValueError(f"{path.name}: expected TOML front matter starting with +++")
        try:
            frontmatter, body = raw[4:].split("\n+++\n", maxsplit=1)
        except ValueError as exc:
            raise ValueError(f"{path.name}: expected closing +++ front matter delimiter") from exc

        metadata = tomllib.loads(frontmatter)
        for field in ("title", "description", "date", "category", "read_time", "cover", "cover_alt"):
            if not isinstance(metadata.get(field), str) or not metadata[field].strip():
                raise ValueError(f"{path.name}: missing or invalid required field {field!r}")

        post_date = date.fromisoformat(metadata["date"])
        metadata["date_value"] = post_date
        metadata["date_label"] = post_date.strftime("%B %-d, %Y") if os.name != "nt" else post_date.strftime("%B %#d, %Y")
        metadata["slug"] = path.stem
        metadata["body_html"] = MARKDOWN.convert(body)
        metadata["tags"] = metadata.get("tags", [])
        metadata["demo"] = bool(metadata.get("demo", False))
        metadata["featured"] = bool(metadata.get("featured", False))
        posts.append(metadata)
        MARKDOWN.reset()

    posts.sort(key=lambda post: (post["date_value"], post["slug"]), reverse=True)
    if len({post["slug"] for post in posts}) != len(posts):
        raise ValueError("Article slugs must be unique.")
    return posts


def header(active: str = "") -> str:
    links = [
        ("home", "/", "Home"),
        ("journal", "/journal/", "Journal"),
        ("about", "/about/", "About"),
        ("disclosure", "/disclosure/", "Disclosure"),
        ("privacy", "/privacy/", "Privacy"),
    ]
    nav_links = "".join(
        '<a href="{}"{}>{}</a>'.format(
            site_path(path),
            ' aria-current="page"' if active == key else "",
            label,
        )
        for key, path, label in links
    )
    return f"""
    <a class="skip-link" href="#main-content">Skip to content</a>
    <header class="site-header">
      <div class="wrap header-inner">
        <a class="brand" href="{site_path('/')}" aria-label="{SITE_NAME} home">
          <img class="brand-mark" src="{asset_url('favicon.svg')}" width="40" height="40" alt="">
          <span class="brand-copy"><span class="brand-name">{SITE_NAME}</span><span class="brand-tag">Travel journal &amp; field notes</span></span>
        </a>
        <button class="menu-toggle" type="button" data-menu-toggle aria-controls="primary-navigation" aria-expanded="false">Menu</button>
        <nav class="site-nav" id="primary-navigation" data-menu aria-label="Main navigation">
          {nav_links}
          <a class="nav-cta" href="{site_path('/journal/')}">Read the journal</a>
        </nav>
      </div>
    </header>"""


def footer() -> str:
    year = datetime.now(timezone.utc).year
    return f"""
    <footer class="site-footer">
      <div class="wrap">
        <div class="footer-grid">
          <div>
            <a class="brand" href="{site_path('/')}" aria-label="{SITE_NAME} home">
              <img class="brand-mark" src="{asset_url('favicon.svg')}" width="40" height="40" alt="">
              <span class="brand-copy"><span class="brand-name">{SITE_NAME}</span><span class="brand-tag">Travel journal &amp; field notes</span></span>
            </a>
            <p class="footer-about">A home for thoughtful travel stories, practical notes, and the little details that make a place stay with you.</p>
          </div>
          <div>
            <p class="footer-title">Explore</p>
            <div class="footer-links">
              <a href="{site_path('/journal/')}">All stories</a>
              <a href="{site_path('/about/')}">About the journal</a>
            </div>
          </div>
          <div>
            <p class="footer-title">The fine print</p>
            <div class="footer-links">
              <a href="{site_path('/disclosure/')}">Partner &amp; affiliate disclosure</a>
              <a href="{site_path('/privacy/')}">Privacy</a>
              <a href="{site_path('/feed.xml')}">RSS feed</a>
            </div>
          </div>
        </div>
        <div class="footer-bottom">
          <span>&copy; {year} {SITE_NAME}. Travel kindly.</span>
          <span>Independent stories. Transparent recommendations.</span>
        </div>
      </div>
    </footer>
    <script src="{asset_url('site.js')}" defer></script>"""


def layout(
    title: str,
    description: str,
    canonical_path: str,
    content: str,
    active: str = "",
    image: str = "/assets/kyoto.svg",
    structured_data: dict | None = None,
) -> str:
    canonical = absolute_url(canonical_path)
    social_image = absolute_url(image)
    json_ld = ""
    if structured_data:
        safe_json = json.dumps(structured_data, ensure_ascii=False).replace("<", "\\u003c")
        json_ld = f'<script type="application/ld+json">{safe_json}</script>'
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="theme-color" content="#f7f4ed">
    <meta name="description" content="{escape(description)}">
    <link rel="canonical" href="{escape(canonical)}">
    <link rel="icon" href="{asset_url('favicon.svg')}" type="image/svg+xml">
    <link rel="alternate" type="application/rss+xml" title="{SITE_NAME} RSS" href="{site_path('/feed.xml')}">
    <link rel="stylesheet" href="{asset_url('site.css')}">
    <meta property="og:type" content="{'article' if canonical_path.startswith('/journal/') and canonical_path != '/journal/' else 'website'}">
    <meta property="og:site_name" content="{SITE_NAME}">
    <meta property="og:title" content="{escape(title)}">
    <meta property="og:description" content="{escape(description)}">
    <meta property="og:url" content="{escape(canonical)}">
    <meta property="og:image" content="{escape(social_image)}">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{escape(title)}">
    <meta name="twitter:description" content="{escape(description)}">
    <meta name="twitter:image" content="{escape(social_image)}">
    {json_ld}
    <title>{escape(title)} | {SITE_NAME}</title>
  </head>
  <body>
    {header(active)}
    <main id="main-content">{content}</main>
    {footer()}
  </body>
</html>
"""


def post_card(post: dict) -> str:
    path = site_path(article_path(post))
    sample = '<span class="sample-pill">Sample story</span>' if post["demo"] else ""
    search_text = escape((post["title"] + " " + post["description"] + " " + post["category"]).lower())
    return f"""
    <article class="story-card" data-post-card data-category="{escape(post['category'])}" data-search-text="{search_text}">
      <a class="story-image-link" href="{path}" tabindex="-1" aria-hidden="true">
        <img class="story-image" src="{site_path(post['cover'])}" alt="" loading="lazy" width="900" height="600">
        {sample}
      </a>
      <div class="story-meta"><span>{escape(post['category'])}</span><span>{escape(post['read_time'])}</span></div>
      <h3 class="story-title"><a href="{path}">{escape(post['title'])}</a></h3>
      <p class="story-description">{escape(post['description'])}</p>
      <a class="story-read" href="{path}" aria-label="Read {escape(post['title'])}">Read story <span aria-hidden="true">&rarr;</span></a>
    </article>"""


def ad_slot(label: str = "Future ad placement") -> str:
    return f"""
    <aside class="ad-slot" aria-label="Reserved advertising space">
      <small>Reserved space</small>
      <strong>{escape(label)}</strong>
      <span>No advertiser is connected.</span>
    </aside>"""


def home_page(posts: list[dict]) -> str:
    featured = next((post for post in posts if post["featured"]), posts[0] if posts else None)
    hero_image = site_path(featured["cover"]) if featured else asset_url("kyoto.svg")
    hero_alt = escape(featured["cover_alt"]) if featured else "Illustrated mountains at sunset"
    cards = "".join(post_card(post) for post in posts[:3])
    return layout(
        "A little further. A little more wonder.",
        DEFAULT_DESCRIPTION,
        "/",
        f"""
        <section class="home-hero">
          <div class="wrap hero-grid">
            <div class="hero-copy">
              <p class="eyebrow">Wander well. Write it down.</p>
              <h1 class="serif">A little further.<br>A little more <em>wonder.</em></h1>
              <p>Thoughtful travel stories, useful field notes, and room to find your own way there.</p>
              <div class="hero-actions">
                <a class="button" href="{site_path('/journal/')}">Explore the journal</a>
                <a class="button button--quiet" href="{site_path('/about/')}">Meet the journal</a>
              </div>
              <p class="hero-note">For curious travelers and unhurried days</p>
            </div>
            <div class="hero-art">
              <img src="{hero_image}" alt="{hero_alt}" width="900" height="600">
              <div class="hero-stamp" aria-label="Travel kindly"><strong>Go</strong><span>with wonder</span></div>
            </div>
          </div>
        </section>
        <div class="intro-strip" aria-label="Journal values">
          <div class="wrap intro-strip-inner"><span>Stories with a sense of place</span><span>Useful, honest notes</span><span>Travel a little more kindly</span></div>
        </div>
        <section class="section section--white">
          <div class="wrap">
            <div class="section-heading">
              <div><p class="eyebrow">From the journal</p><h2 class="serif">A few places to begin</h2></div>
              <a class="text-link" href="{site_path('/journal/')}">All stories <span aria-hidden="true">&rarr;</span></a>
            </div>
            <p class="sample-notice"><strong>Site preview:</strong> Stories marked &quot;Sample story&quot; are design demos only. Replace them with your own articles before sharing the site.</p>
            <div class="story-grid">{cards if cards else '<p>Stories are on their way. Add a Markdown article to content/posts to publish your first one.</p>'}</div>
          </div>
        </section>
        <section class="section">
          <div class="wrap home-about">
            <div class="about-ornament" aria-hidden="true"><span>go gently,<br>look closely</span></div>
            <div class="home-about-copy">
              <p class="eyebrow">A journal for the curious</p>
              <h2 class="serif">The best souvenirs are the stories we bring home.</h2>
              <p>Wonders Beyond Travel is a space for practical guides and personal notes - made to help you plan with care and notice a little more along the way.</p>
              <a class="text-link" href="{site_path('/about/')}">A little about us <span aria-hidden="true">&rarr;</span></a>
            </div>
          </div>
        </section>
        <section class="partner-band">
          <div class="wrap partner-inner">
            <div>
              <p class="eyebrow">Good to know</p>
              <h2>Independent first. Transparent always.</h2>
              <p>This journal has no active advertisers or affiliate partners. Any future paid placement or commission-based link will be clearly identified.</p>
            </div>
            {ad_slot()}
          </div>
        </section>
        """,
        active="home",
        image="/assets/coast.svg",
        structured_data={
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": SITE_NAME,
            "url": absolute_url("/"),
            "description": DEFAULT_DESCRIPTION,
        },
    )


def journal_page(posts: list[dict]) -> str:
    categories = sorted({post["category"] for post in posts})
    filters = ['<button class="filter-button" type="button" data-category-filter="all" aria-pressed="true">All stories</button>']
    filters.extend(
        f'<button class="filter-button" type="button" data-category-filter="{escape(category)}" aria-pressed="false">{escape(category)}</button>'
        for category in categories
    )
    cards = "".join(post_card(post) for post in posts)
    body = f"""
    <section class="page-hero">
      <div class="wrap"><p class="eyebrow">The journal</p><h1 class="serif">Places, people &amp;<br>small discoveries.</h1>
      <p>Field notes and thoughtful guides for travelers who like to look a little closer.</p></div>
    </section>
    <section class="section section--white" style="padding-top:1rem">
      <div class="wrap">
        <p class="sample-notice"><strong>Site preview:</strong> Stories marked &quot;Sample story&quot; are design demos, not firsthand reporting. Replace them with your articles before launch.</p>
        <div class="journal-tools">
          <div class="search-field"><label for="story-search">Find a story</label><input id="story-search" type="search" data-post-search placeholder="Try 'coast' or 'city guide'" autocomplete="off"></div>
          <div class="category-filters" aria-label="Filter stories by category">{''.join(filters)}</div>
        </div>
        <p class="results-line" data-result-count aria-live="polite">{len(posts)} {'story' if len(posts) == 1 else 'stories'}</p>
        <div class="story-grid">{cards if cards else '<p class="empty-search">Your first story will feel right at home here. Add a Markdown file in content/posts to get started.</p>'}</div>
        <p class="empty-search" data-no-results hidden>No stories match those filters yet. Try another search.</p>
      </div>
    </section>"""
    return layout("The journal", "Browse thoughtful travel stories, guides, and field notes.", "/journal/", body, active="journal")


def article_page(post: dict, posts: list[dict]) -> str:
    canonical = absolute_url(article_path(post))
    image = absolute_url(post["cover"])
    sample_warning = (
        '<p class="sample-notice"><strong>Design demo:</strong> This is sample content, not a firsthand report. Replace it with your own article before publishing.</p>'
        if post["demo"]
        else ""
    )
    related = [item for item in posts if item["slug"] != post["slug"]][:2]
    related_cards = "".join(post_card(item) for item in related)
    share_url = quote(canonical, safe="")
    share_title = quote(post["title"], safe="")
    content = f"""
    <div class="article-top wrap">
      <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="{site_path('/')}">Home</a><span aria-hidden="true">/</span><a href="{site_path('/journal/')}">Journal</a><span aria-hidden="true">/</span><span aria-current="page">{escape(post['title'])}</span></nav>
    </div>
    <header class="article-heading wrap">
      <p class="eyebrow">{escape(post['category'])}{' &middot; Sample story' if post['demo'] else ''}</p>
      <h1 class="serif">{escape(post['title'])}</h1>
      <p>{escape(post['description'])}</p>
      <div class="article-byline"><span>{escape(post['date_label'])}</span><span>{escape(post['read_time'])}</span><span>By {SITE_NAME}</span></div>
    </header>
    <img class="article-cover" src="{site_path(post['cover'])}" alt="{escape(post['cover_alt'])}" width="900" height="600">
    <div class="wrap article-layout">
      <div>
        {sample_warning}
        <article class="prose">{post['body_html']}</article>
        <div class="affiliate-note"><p><strong>Recommendations &amp; links:</strong> This story has no active affiliate links or paid placements. If that changes, a clear disclosure will appear beside the relevant link. <a href="{site_path('/disclosure/')}">Read the disclosure</a>.</p></div>
      </div>
      <aside class="article-aside" aria-label="Article extras">
        <section class="aside-card">
          <p class="eyebrow">Pass it along</p><h2>Know someone who'd love this?</h2>
          <p>Share the story with a fellow traveler.</p>
          <div class="share-actions">
            <a href="https://www.facebook.com/sharer/sharer.php?u={share_url}" target="_blank" rel="noopener noreferrer">Facebook</a>
            <a href="https://twitter.com/intent/tweet?url={share_url}&amp;text={share_title}" target="_blank" rel="noopener noreferrer">X / Twitter</a>
            <button type="button" data-copy-link>Copy link</button>
          </div>
          <p class="copy-status" data-copy-status aria-live="polite"></p>
        </section>
        {ad_slot("Future partner feature")}
        <section class="aside-card"><p class="eyebrow">Travel kindly</p><p>Check current local guidance and official sources before making plans. Every trip - and every traveler - is different.</p></section>
      </aside>
    </div>
    <section class="section section--white related-section">
      <div class="wrap">
        <div class="section-heading"><div><p class="eyebrow">Keep wandering</p><h2 class="serif">More from the journal</h2></div><a class="text-link" href="{site_path('/journal/')}">Browse all <span aria-hidden="true">&rarr;</span></a></div>
        <div class="story-grid">{related_cards if related_cards else '<p>More stories are on the way.</p>'}</div>
      </div>
    </section>"""

    structured_data = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": post["title"],
        "description": post["description"],
        "image": image,
        "datePublished": post["date_value"].isoformat(),
        "author": {"@type": "Organization", "name": SITE_NAME, "url": absolute_url("/about/")},
        "publisher": {"@type": "Organization", "name": SITE_NAME, "url": absolute_url("/")},
        "mainEntityOfPage": canonical,
    }
    return layout(post["title"], post["description"], article_path(post), content, active="journal", image=post["cover"], structured_data=structured_data)


def simple_page(title: str, eyebrow: str, content: str, path: str, active: str) -> str:
    body = f'<section class="page-hero"><div class="wrap"><p class="eyebrow">{eyebrow}</p><h1 class="serif">{title}</h1></div></section><div class="wrap prose-page">{content}</div>'
    return layout(title, DEFAULT_DESCRIPTION, path, body, active=active)


def write_page(path: str, content: str) -> None:
    target = OUTPUT_DIR / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def build() -> int:
    posts = load_posts()
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir(parents=True)

    write_page("index.html", home_page(posts))
    write_page("journal/index.html", journal_page(posts))
    for post in posts:
        write_page(f"journal/{post['slug']}/index.html", article_page(post, posts))

    about = """
    <p>Welcome to Wonders Beyond Travel: a home for the stories, observations, and practical details that make a trip your own.</p>
    <p>This site is a starting point for your travel writing. Replace this introduction with your real story: who you are, how you travel, what readers can expect, and what guides your recommendations.</p>
    <h2>What you'll find here</h2>
    <p>Personal travel stories, useful planning notes, and recommendations explained with care. Keep experience-based advice distinct from details gathered from other sources, and revisit time-sensitive information before publishing.</p>
    <div class="note-box"><strong>Before launch:</strong> Add your own introduction and remove or replace each article marked &quot;Sample story.&quot; The sample articles are layout demos, not personal travel reports.</div>
    """
    write_page("about/index.html", simple_page("A journal for the curious.", "About the journal", about, "/about/", "about"))

    disclosure = f"""
    <p>Reader trust comes first. This page explains the site's current and future commercial relationships. Update it to reflect your real arrangements before adding advertising, sponsorships, gifted travel, or affiliate links.</p>
    <h2>Current status</h2>
    <p>At launch, this starter site has no connected advertisers, sponsorships, affiliate accounts, or paid partnerships. The reserved ad spaces are design placeholders only; they do not load ads, track visitors, or earn revenue.</p>
    <h2>If recommendations become monetized</h2>
    <p>If a link may earn a commission, label that relationship clearly and close to the link. Explain when a stay, product, or experience was hosted or gifted. Keep your recommendation honest, and disclose any material connection even when the recommendation is still your own.</p>
    <h2>Keep disclosures current</h2>
    <p>Replace this starter text with a disclosure that accurately describes your own arrangements and complies with the rules that apply where you and your readers are located. This page is practical publishing guidance, not legal advice.</p>
    """
    write_page("disclosure/index.html", simple_page("Clear recommendations. No surprises.", "Partner & affiliate disclosure", disclosure, "/disclosure/", "disclosure"))

    privacy = """
    <p>This starter site does not include analytics, advertising scripts, affiliate trackers, comment forms, or newsletter sign-ups. The journal does not intentionally set tracking cookies.</p>
    <h2>Hosting and external links</h2>
    <p>The website is designed to be hosted on GitHub Pages. Like other web hosts, the hosting provider may process standard request information to operate and protect its service; review the provider's current privacy information for details. Sharing buttons and links to other websites only contact those services when you choose to follow them.</p>
    <h2>If the site changes</h2>
    <p>If you add advertising, analytics, embedded media, forms, or other third-party tools, update this page to explain what information those services collect and how readers can learn more. This starter text is informational, not legal advice.</p>
    """
    write_page("privacy/index.html", simple_page("A small note on privacy.", "Privacy", privacy, "/privacy/", "privacy"))

    not_found = f"""
    <section class="wrap not-found"><p class="eyebrow">A little detour</p><h1 class="serif">This page wandered off.</h1><p>The link may have changed, or this page may not exist yet. Head back to the journal and choose a new direction.</p><a class="button" href="{site_path('/journal/')}">Explore the journal</a></section>"""
    write_page("404.html", layout("Page not found", "This page could not be found.", "/404.html", not_found))

    feed_items = []
    for post in posts[:20]:
        post_link = absolute_url(article_path(post))
        pub_date = datetime.combine(post["date_value"], datetime.min.time(), tzinfo=timezone.utc)
        feed_items.append(
            f"<item><title>{escape(post['title'])}</title><link>{escape(post_link)}</link>"
            f"<guid isPermaLink=\"true\">{escape(post_link)}</guid>"
            f"<description>{escape(post['description'])}</description>"
            f"<pubDate>{format_datetime(pub_date, usegmt=True)}</pubDate></item>"
        )
    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0"><channel>'
        f"<title>{escape(SITE_NAME)}</title><link>{escape(absolute_url('/'))}</link>"
        f"<description>{escape(DEFAULT_DESCRIPTION)}</description>"
        f"<language>en</language>{''.join(feed_items)}</channel></rss>"
    )
    write_page("feed.xml", feed)

    urls = ["/", "/journal/", "/about/", "/disclosure/", "/privacy/"] + [article_path(post) for post in posts]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    sitemap += "".join(f"<url><loc>{escape(absolute_url(path))}</loc></url>" for path in urls)
    sitemap += "</urlset>"
    write_page("sitemap.xml", sitemap)
    write_page("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {absolute_url('/sitemap.xml')}\n")
    (OUTPUT_DIR / ".nojekyll").write_text("", encoding="utf-8")

    shutil.copytree(ASSETS_DIR, OUTPUT_DIR / "assets")
    print(f"Built {len(posts)} article(s) into {OUTPUT_DIR}")
    return len(posts)


if __name__ == "__main__":
    build()
