#!/usr/bin/env python3
"""
Daily Maintenance Script for EyewearGuide
===========================================
Runs daily to:
  1. Check content queue for new articles → generate HTML
  2. Rebuild sitemap & homepage
  3. Validate internal links
  4. Git commit & push to deploy

Usage: python daily.py
       python daily.py --dry-run   (preview without making changes)
"""

import json, os, re, sys
from datetime import datetime
from pathlib import Path
import subprocess

BASE_DIR = Path(__file__).parent
ARTICLES_DIR = BASE_DIR / "articles"
QUEUE_FILE = BASE_DIR / "content-queue.json"
LOG_FILE = BASE_DIR / "daily-log.txt"
CONFIG_FILE = BASE_DIR / "config.json"
SITEMAP_FILE = BASE_DIR / "sitemap.xml"
HOMEPAGE_FILE = BASE_DIR / "index.html"

DRY_RUN = "--dry-run" in sys.argv
TAG = "eyewearguide-20"
SITE_URL = "https://teenyoun.com"

# How many queued articles to publish per daily run.
# The auto-refill job keeps the pending queue at least ARTICLES_PER_DAY * 3 deep.
ARTICLES_PER_DAY = 3

# HTML article template with SEO best practices
ARTICLE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} | EyewearGuide</title>
<meta name="description" content="{meta_desc}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{meta_desc}">
<meta property="og:type" content="article">
<meta property="og:url" content="{canonical}">
<link rel="stylesheet" href="../css/style.css">
{json_ld}
</head>
<body>
<header class="site-header">
  <div class="header-inner">
    <a href="../index.html" class="site-title">Eyewear<span>Guide</span></a>
    <nav class="site-nav">
      <a href="../index.html">Home</a>
      <a href="best-blue-light-glasses.html">Blue Light</a>
      <a href="best-reading-glasses-men.html">Reading</a>
      <a href="best-online-glasses-stores.html">Prescription</a>
      <a href="best-prescription-sports-glasses-on-amazon-tested-picks.html">Sports</a>
    </nav>
  </div>
</header>
<main>
<nav class="breadcrumb"><a href="../index.html">Home</a> &rsaquo; <strong>{category}</strong></nav>
<article>
<h1>{title}</h1>
<p class="byline">{date_str} &middot; {read_time}</p>
{body_html}
</article>
</main>
<footer class="site-footer">
  <p>&copy; {year} EyewearGuide. All rights reserved.</p>
  <p class="disclaimer">As an Amazon Associate, we earn from qualifying purchases. We only recommend products we have tested and believe in.</p>
  <p class="brand-line">Our own brand &mdash; direct link, not an affiliate link: <a href="https://teenyoun.github.io/boyarn-eyewear-showcase/">BOYARN, professional eyewear manufacturer</a>.</p>
</footer>
</body>
</html>
"""


def log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {msg}"
    print(line)
    if DRY_RUN:
        return  # dry runs must not consume today's publish budget
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def slugify(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower().strip(" -"))


def load_queue():
    if not QUEUE_FILE.exists():
        return []
    with open(QUEUE_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else data.get("articles", [])


def save_queue(queue):
    if not DRY_RUN:
        with open(QUEUE_FILE, "w", encoding="utf-8") as f:
            json.dump(queue, f, indent=2, ensure_ascii=False)


def load_picks():
    """Load Editor's Picks from picks.json."""
    picks_file = BASE_DIR / "picks.json"
    if not picks_file.exists():
        return []
    try:
        data = json.loads(picks_file.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


CATEGORY_BLURBS = {
    "Blue Light": "Filter-tested glasses for screen days and better sleep.",
    "Reading": "Multi-packs and comfort-first readers at every strength.",
    "Sunglasses": "UV400 and polarized shades tested for glare and fit.",
    "Prescription": "Online stores and lenses worth your prescription.",
    "Kids Eyewear": "Durable frames and real UV protection for young eyes.",
}


def normalize_pick_category(cat):
    """Map article category variants to canonical pick categories."""
    c = (cat or "").lower()
    if "blue" in c and "light" in c:
        return "Blue Light"
    if "reading" in c:
        return "Reading"
    if "sunglas" in c or "sport" in c or "safety" in c or "kids" in c:
        return "Sunglasses"
    return ""


def picks_categories_nav_html():
    """Homepage category entry cards linking to category pick pages."""
    picks = load_picks()
    cats = []
    for p in picks:
        c = p.get("category", "")
        if c and c not in cats:
            cats.append(c)
    if not cats:
        return ""
    cards = []
    for c in cats:
        slug = re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")
        blurb = CATEGORY_BLURBS.get(c, f"Hand-picked {c.lower()} tested for quality and value.")
        count = sum(1 for p in picks if p.get("category") == c)
        cards.append(
            f'<a class="pick-card cat-entry" href="picks-{slug}.html">\n'
            f'  <h3>{c} Picks</h3>\n'
            f'  <p>{blurb} {count} editor-tested product{"" if count == 1 else "s"} &rarr;</p>\n'
            f'</a>'
        )
    html = (
        f'<section class="editor-picks">\n<h2>Editor&rsquo;s Picks - Shop by Category</h2>\n'
        f'<div class="picks-grid">\n{chr(10).join(cards)}\n</div>\n'
        f'<p class="picks-note">Every product is editor-selected. As an Amazon Associate we earn from qualifying purchases.</p>\n</section>\n'
    )
    return html


def picks_section_html(category=None, limit=4, heading="Editor's Picks"):
    picks = [p for p in load_picks() if p.get("img_url") and p.get("link_url")]
    if category:
        canon = normalize_pick_category(category)
        picks = [p for p in picks if canon and p.get("category", "") == canon][:2]
    else:
        picks = picks[:limit]
    if not picks:
        return ""
    cards = []
    for p in picks:
        # 价格统一保留两位小数（整数价格如 49.0 需显示为 $49.00）
        pv = p.get("price")
        if isinstance(pv, (int, float)) and not isinstance(pv, bool):
            pv_txt = f'{pv:.2f}'
        elif pv:
            pv_txt = str(pv)
        else:
            pv_txt = ''
        price = f'<span class="pick-price">${pv_txt} &middot; Check Price on Amazon</span>' if pv_txt else '<span class="pick-price">Check Price on Amazon</span>'
        cards.append(
            f'<a class="pick-card" href="{p["link_url"]}" rel="nofollow sponsored" target="_blank">\n'
            f'  <img src="{p["img_url"]}" alt="{p.get("name", "Eyewear pick").replace(chr(34), "")}" loading="lazy">\n'
            f'  <h3>{p.get("name", "")}</h3>\n'
            f'  <p>{p.get("blurb", "")}</p>\n'
            f'  {price}\n'
            f'</a>'
        )
    html = (
        f'<section class="editor-picks">\n<h2>{heading}</h2>\n'
        f'<div class="picks-grid">\n{chr(10).join(cards)}\n</div>\n'
        f'<p class="picks-note">As an Amazon Associate we earn from qualifying purchases.</p>\n</section>\n'
    )
    return html


def generate_article(article):
    """Generate a single article HTML file."""
    now = datetime.now()
    filename = slugify(article["title"]) + ".html"
    filepath = ARTICLES_DIR / filename

    # Insert Amazon affiliate links into body
    body = article.get("body_html", "")
    body = body.replace("{TAG}", TAG)

    # Auto-link product mentions to Amazon search
    product_pattern = re.compile(r'\[\[AMAZON:(.+?)(?::(.+?))?\]\]')
    body = product_pattern.sub(
        lambda m: f'<a href="https://www.amazon.com/s?k={m.group(1).replace(" ", "+")}&tag={TAG}" rel="nofollow sponsored">{m.group(2) or m.group(1)}</a>',
        body
    )

    # Add internal links section based on category
    internal_links = get_internal_links(article.get("category", ""), article.get("title", ""))
    # Add category editor picks (if any products exist for this category)
    category_picks = picks_section_html(article.get("category", ""))

    json_ld = (
        '<script type="application/ld+json">\n'
        + json.dumps({
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": article["title"],
            "description": article.get("meta_description", article["title"]),
            "mainEntityOfPage": f"{SITE_URL}/articles/{filename}",
            "datePublished": now.strftime("%Y-%m-%d"),
            "dateModified": now.strftime("%Y-%m-%d"),
            "author": {"@type": "Organization", "name": "EyewearGuide"},
            "publisher": {"@type": "Organization", "name": "EyewearGuide",
                          "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/logo.png"}},
        }, ensure_ascii=False, indent=2)
        + '\n</script>'
    )

    html = ARTICLE_HTML.format(
        json_ld=json_ld,
        title=article["title"],
        meta_desc=article.get("meta_description", article["title"]),
        canonical=f"{SITE_URL}/articles/{filename}",
        category=article.get("category", "Eyewear"),
        date_str=now.strftime("%B %d, %Y"),
        read_time=article.get("read_time", "6 min read"),
        body_html=body + category_picks + internal_links,
        year=now.year,
    )

    if not DRY_RUN:
        with open(filepath, "w", encoding="utf-8", newline="") as f:
            f.write(html.replace("\r\n", "\n").replace("\r", "").replace("\n", "\r\n"))

    return filename


def get_internal_links(category, current_title):
    """Return contextual internal links based on article category."""
    links = {
        "Blue Light Glasses": [
            ("best-blue-light-glasses.html", "Best Blue Light Glasses of 2026"),
            ("do-blue-light-glasses-work.html", "Do Blue Light Glasses Really Work?"),
            ("anti-reflective-coating-vs-blue-light-filter-worth-paying-for-both-.html", "Blue Light vs Anti-Glare"),
        ],
        "Reading Glasses": [
            ("best-reading-glasses-men.html", "Best Reading Glasses for Men"),
            ("best-reading-glasses-women.html", "Best Reading Glasses for Women"),
            ("reading-glasses-strength-guide.html", "Reading Glasses Strength Guide"),
        ],
        "Prescription Glasses": [
            ("best-online-glasses-stores.html", "Best Online Glasses Stores"),
            ("cheap-prescription-glasses-online.html", "Cheap Prescription Glasses Online"),
        ],
        "Sunglasses": [
            ("best-sunglasses-for-driving.html", "Best Sunglasses for Driving"),
        ],
        "Kids Eyewear": [
            ("kids-glasses-buying-guide.html", "Kids Glasses Buying Guide"),
        ],
        "Glasses Care": [
            ("how-to-clean-glasses-properly-avoid-scratches-and-damage.html", "How to Clean Glasses Properly"),
            ("best-anti-fog-glasses-for-mask-wearers-2026.html", "Best Anti-Fog Glasses"),
        ],
    }

    cat_links = links.get(category, [])
    # Filter out self-link
    cat_links = [(url, label) for url, label in cat_links if label not in current_title]

    if not cat_links:
        # Default related links
        cat_links = [
            ("best-blue-light-glasses.html", "Best Blue Light Glasses"),
            ("best-online-glasses-stores.html", "Best Online Glasses Stores"),
        ]

    html = '\n<div class="info-box">\n<strong>Related Guides:</strong>\n<ul>\n'
    for url, label in cat_links[:3]:
        html += f'  <li><a href="{url}">{label}</a></li>\n'
    # always surface the free tool as the last related item
    html += '  <li><a href="../lens-thickness-calculator.html">Lens Thickness Calculator</a></li>\n'
    html += '</ul>\n</div>\n'
    return html


def rebuild_sitemap(articles):
    """Regenerate sitemap.xml with all articles."""

    # lastmod: Google treats a missing value as 'unknown' and defers recrawl.
    # Queue published_date is the stable content date; file mtime is the fallback.
    try:
        _pd = {a.get("filename"): (a.get("published_date") or "")
               for a in json.loads(QUEUE_FILE.read_text(encoding="utf-8"))}
    except Exception:
        _pd = {}
    today = datetime.now().strftime("%Y-%m-%d")

    def _mdate(path):
        try:
            return datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")
        except Exception:
            return today

    def _art_lastmod(filename):
        return _pd.get(filename) or _mdate(ARTICLES_DIR / filename)
    urls = [f'<url><loc>{SITE_URL}/</loc><lastmod>{today}</lastmod>'
            f'<changefreq>weekly</changefreq><priority>1.0</priority></url>']
    for art in articles:
        priority = "0.9" if "best" in art["filename"].lower() else "0.7"
        urls.append(
            f'<url><loc>{SITE_URL}/articles/{art["filename"]}</loc>'
            f'<lastmod>{_art_lastmod(art["filename"])}</lastmod>'
            f'<changefreq>monthly</changefreq><priority>{priority}</priority></url>'
        )
    # include category pick pages (if generated)
    # extra root pages: picks pages plus standalone tools. Excludes index.html and the
    # Google verification file, and skips noindexed pages.
    for pf in sorted(BASE_DIR.glob("*.html")):
        if pf.name == "index.html" or pf.name.startswith("google"):
            continue
        if 'name="robots" content="noindex' in pf.read_text(encoding="utf-8", errors="ignore"):
            continue
        urls.append(
            f'<url><loc>{SITE_URL}/{pf.name}</loc>'
            f'<lastmod>{_mdate(pf)}</lastmod>'
            f'<changefreq>weekly</changefreq><priority>0.8</priority></url>'
        )
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "\n".join(urls) + "\n</urlset>\n"
    if not DRY_RUN:
        with open(SITEMAP_FILE, "w", encoding="utf-8") as f:
            f.write(xml)
    # urls already contains the homepage plus every article and picks page; the
    # old "- 1" made the daily log under-report by one URL and invited false alarms
    return len(urls)


def rebuild_homepage(articles):
    """Regenerate index.html with latest articles."""
    cards = []
    for art in articles[:15]:
        cards.append(
            f'    <a href="articles/{art["filename"]}" class="article-card">\n'
            f'      <div>\n        <h3>{art["title"]}</h3>\n'
            f'        <p class="excerpt">{art.get("description", "")[:120]}...</p>\n'
            f'      </div>\n    </a>'
        )

    now = datetime.now()
    picks_html = picks_categories_nav_html()
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Eyewear Guide - Expert Reviews & Buying Advice for Glasses</title>
<meta name="description" content="Honest reviews, comparisons, and buying guides for blue light glasses, reading glasses, prescription glasses, and sunglasses.">
<link rel="stylesheet" href="css/style.css">
</head>
<body>
<header class="site-header">
  <div class="header-inner">
    <a href="index.html" class="site-title">Eyewear<span>Guide</span></a>
    <nav class="site-nav">
      <a href="index.html">Home</a>
      <a href="articles/best-blue-light-glasses.html">Blue Light</a>
      <a href="articles/best-reading-glasses-men.html">Reading</a>
      <a href="articles/best-online-glasses-stores.html">Prescription</a>
      <a href="articles/best-prescription-sports-glasses-on-amazon-tested-picks.html">Sports</a>
    </nav>
  </div>
</header>
<main>
  <section class="hero">
    <h1>Find the Perfect Pair of Glasses</h1>
    <p>Expert reviews and honest buying guides to help you choose the best eyewear &mdash; updated {now.strftime('%B %Y')}.</p>
  </section>
{picks_html}
  <h2 style="margin-bottom:16px; text-align:center;">Latest Guides &amp; Reviews</h2>
  <div class="article-list">
{chr(10).join(cards)}
  </div>
  <section class="brand-band tool-band">
    <div>
      <p class="brand-kicker">Free Tool</p>
      <h2>Lens Thickness Calculator</h2>
      <p class="brand-copy">See how thick your lenses will really be &mdash; and how much a higher index actually saves.</p>
    </div>
    <a class="brand-cta" href="lens-thickness-calculator.html">Open the calculator &rarr;</a>
  </section>
  <section class="brand-band">
    <div>
      <p class="brand-kicker">Our Own Brand</p>
      <h2>BOYARN</h2>
      <p class="brand-copy">Frames and lenses direct from our own factory in Yiwu, China.</p>
    </div>
    <a class="brand-cta" href="https://teenyoun.github.io/boyarn-eyewear-showcase/">Visit the showcase &rarr;</a>
  </section>
  <p class="picks-note">BOYARN is our own brand &mdash; a direct link, not an Amazon affiliate link.</p>
</main>
<footer class="site-footer">
  <p>&copy; {now.year} EyewearGuide. All rights reserved.</p>
  <p class="disclaimer">As an Amazon Associate, we earn from qualifying purchases. This site is reader-supported.</p>
  <p><a href="sitemap.xml">Sitemap</a></p>
  <p class="brand-line">Our own brand &mdash; direct link, not an affiliate link: <a href="https://teenyoun.github.io/boyarn-eyewear-showcase/">BOYARN, professional eyewear manufacturer</a>.</p>
</footer>
</body>
</html>"""
    if not DRY_RUN:
        with open(HOMEPAGE_FILE, "w", encoding="utf-8", newline="") as f:
            f.write(html.replace("\r\n", "\n").replace("\r", "").replace("\n", "\r\n"))


def scan_articles():
    """Scan for all existing article HTML files, newest first.

    Ordering is driven by the queue's published_date (stable, content-derived) with
    file mtime only as a tiebreaker: editing any article resets its mtime, which used
    to scramble the homepage "Latest Guides & Reviews" list. Articles with no queue
    date (hand-written hubs, the original batch) sort last.
    """
    articles = []
    if ARTICLES_DIR.exists():
        try:
            _pd = {a.get("filename"): (a.get("published_date") or "")
                   for a in json.loads(QUEUE_FILE.read_text(encoding="utf-8"))}
        except Exception:
            _pd = {}
        for f in sorted(ARTICLES_DIR.glob("*.html"),
                        key=lambda x: (_pd.get(x.name, ""), x.stat().st_mtime),
                        reverse=True):
            content = f.read_text(encoding="utf-8")
            if 'name="robots" content="noindex' in content:
                continue  # alias/redirect pages stay out of listings and sitemap
            title_m = re.search(r'<title>(.*?)(?:\s*\|\s*EyewearGuide)?</title>', content)
            desc_m = re.search(r'<meta name="description" content="(.*?)"', content)
            articles.append({
                "filename": f.name,
                "title": title_m.group(1) if title_m else f.stem.replace("-", " ").title(),
                "description": desc_m.group(1) if desc_m else "",
            })
    return articles


def validate_links(articles):
    """Check for broken internal links. Any .html file on disk counts as valid,
    including noindex alias/redirect pages (they are excluded from listings only)."""
    valid_files = {a["filename"] for a in articles}
    if ARTICLES_DIR.exists():
        valid_files |= {f.name for f in ARTICLES_DIR.glob("*.html")}
    broken = []
    for art in articles:
        filepath = ARTICLES_DIR / art["filename"]
        content = filepath.read_text(encoding="utf-8")
        hrefs = re.findall(r'href="([^"]+)"', content)
        for href in hrefs:
            if href.endswith(".html") and not href.startswith("http") and not href.startswith(".."):
                if href not in valid_files:
                    broken.append(f"  BROKEN: {art['filename']} → {href}")
    return broken


def _adaptive_cap(pending_count):
    """Throttle publishing when the queue is thin, so a stalled refill job cannot
    drain the queue overnight. Full speed only with a healthy buffer."""
    if pending_count >= 8:
        return ARTICLES_PER_DAY
    if pending_count >= 4:
        return 2
    if pending_count >= 1:
        return 1
    return 0


def _published_today():
    """Count articles already published today, so re-running the script cannot
    exceed the daily cap (idempotent across multiple invocations per day)."""
    today = datetime.now().strftime("%Y-%m-%d")
    n = 0
    try:
        for line in LOG_FILE.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("[" + today) and "  Published: " in line:
                n += 1
    except Exception:
        pass
    return n


def _load_token():
    """Read GitHub token from agent-core secrets (outside repo)."""
    _cands = [os.environ.get("GH_TOKEN_FILE", ""),
              os.path.join(os.path.expanduser("~"), ".github-token"),
              r"C:\Users\Administrator\.accio\accounts\1758995702\agents\DID-F456DA-14F456DAU1777026-5875-B06335\agent-core\secrets\github-token.txt"]
    p = next((Path(c) for c in _cands if c and Path(c).exists()), Path(_cands[-1]))
    try:
        return p.read_text(encoding="ascii").strip()
    except Exception:
        return None


def git_commit_push(message):
    """Commit and push changes (auto-injects token from secrets file if normal auth fails)."""
    if DRY_RUN:
        print(f"[DRY RUN] Would commit: {message}")
        return True
    try:
        subprocess.run(["git", "add", "-A"], cwd=BASE_DIR, check=True, capture_output=True)
        result = subprocess.run(["git", "commit", "-m", message], cwd=BASE_DIR, capture_output=True, text=True)
        if "nothing to commit" in result.stdout + result.stderr:
            # print only: writing to daily-log.txt here would leave the file dirty
            # with no later commit to pick it up
            print("No changes to commit.")
            return True
        orig_url = subprocess.run(["git", "remote", "get-url", "origin"], cwd=BASE_DIR,
                                   capture_output=True, text=True).stdout.strip()
        token = _load_token()
        injected = False
        if token and "ghp_" not in orig_url and orig_url.startswith("https://github.com/"):
            subprocess.run(["git", "remote", "set-url", "origin",
                            orig_url.replace("https://github.com/", f"https://{token}@github.com/")],
                           cwd=BASE_DIR, capture_output=True)
            injected = True
        try:
            subprocess.run(["git", "push"], cwd=BASE_DIR, check=True, capture_output=True)
            print("Pushed to GitHub.")
        finally:
            if injected:
                subprocess.run(["git", "remote", "set-url", "origin", orig_url], cwd=BASE_DIR, capture_output=True)
        return True
    except subprocess.CalledProcessError as e:
        log(f"Git error: {e.stderr}")
        return False


def main():
    log("=" * 50)
    log("Daily maintenance starting...")

    # 1. Process content queue — publish up to ARTICLES_PER_DAY articles (FIFO)
    queue = load_queue()
    pending = [a for a in queue if a.get("status") == "pending"]
    new_articles = []

    if pending:
        log(f"Found {len(pending)} pending article(s) in queue. Publishing up to "
            f"{ARTICLES_PER_DAY} today.")
        already_today = _published_today()
        remaining_today = max(0, ARTICLES_PER_DAY - already_today)
        queue_pending = len(pending)
        budget = min(remaining_today, _adaptive_cap(queue_pending))
        if budget < remaining_today:
            log(f"Queue is thin ({queue_pending} pending). Throttling to {budget} article(s) "
                f"today instead of {remaining_today} to avoid running dry.")
        if budget == 0 and remaining_today > 0:
            log(f"Queue empty or exhausted ({queue_pending} pending). Nothing to publish; "
                f"content refill is needed from the main machine.")
        if budget == 0:
            if already_today >= ARTICLES_PER_DAY:
                log(f"Daily cap already reached ({already_today}/{ARTICLES_PER_DAY} published today). "
                    f"Skipping publishing.")
            pending = []
        else:
            if already_today:
                log(f"Already published {already_today} today; remaining budget {budget}.")
        published = 0
        for article in pending:
            if published >= budget:
                break
            # Empty-body guard: never publish a shell page without real content;
            # keep the article pending so it publishes automatically once written.
            raw_body = article.get("body_html", "") or ""
            text_only = re.sub(r"<[^>]+>", " ", raw_body)
            word_count = len(text_only.split())
            if word_count < 150:
                log(f"  SKIPPED (content not written yet, {word_count} words < 150): "
                    f"{article.get('title', 'Unknown')} - stays pending")
                continue
            try:
                filename = generate_article(article)
                log(f"  Published: {filename}")
                new_articles.append(filename)
                article["status"] = "published"
                article["filename"] = filename
                article["published_date"] = datetime.now().strftime("%Y-%m-%d")
                published += 1
            except Exception as e:
                log(f"  FAILED: {article.get('title', 'Unknown')} - {e}")
                article["status"] = "failed"
        save_queue(queue)
    else:
        log("No pending articles in queue.")

    # 2. Rebuild sitemap & homepage
    all_articles = scan_articles()
    sitemap_count = rebuild_sitemap(all_articles)
    rebuild_homepage(all_articles)
    # 2b. Refresh category pick pages from picks.json (keeps product cards current)
    try:
        import gen_picks_pages
        gen_picks_pages.main()
    except Exception as e:
        log(f"  picks pages: {e}")
    log(f"Sitemap rebuilt ({sitemap_count} URLs). Homepage refreshed ({len(all_articles)} articles).")

    # 3. SEO health check
    broken = validate_links(all_articles)
    if broken:
        log(f"WARNING: {len(broken)} broken internal link(s) found:")
        for b in broken:
            log(b)
    else:
        log("SEO check: All internal links OK.")

    # 4. Git push if changes
    commit_msg = f"Daily update: {datetime.now().strftime('%Y-%m-%d')}"
    if new_articles:
        commit_msg = f"New article(s): " + ", ".join(new_articles[:3])

    # log the closing lines BEFORE committing, so daily-log.txt is included in the
    # same commit and the repo is never left with an uncommitted log file
    log(f"Maintenance complete. {len(new_articles)} new articles published.")
    log("=" * 50)

    git_commit_push(commit_msg)


if __name__ == "__main__":
    main()
