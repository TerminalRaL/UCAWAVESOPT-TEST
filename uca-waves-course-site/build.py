#!/usr/bin/env python3
"""Builds the UCA WAVES course site: content/*.md  ->  public/*.html
Usage:  python3 build.py
Edit text in content/*.md, change settings below, then rebuild."""
import html, re, pathlib

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "public"
SITE_NAME = "UCA WAVES Course"
SITE_URL = ""  # e.g. "https://your-site.netlify.app" (optional, used for social cards)
ENROLL_TEXT = "Add your session dates, location, and sign-up link here."  # edit before launch
DESCRIPTION = ("A culturally responsive course on opioid prevention, youth mental health, and family "
               "resilience for AANHPI youth, parents, and community advocates in Wake County, North Carolina.")

PAGES = [
 dict(slug="welcome", num="", rail="Welcome", emoji="👋", title="Why this course, why now", time="", who="Everyone",
      q="Who is this course for, and how do we use it together?"),
 dict(slug="module-1", num="1", rail="The Hidden Crisis", emoji="📊", title="The Hidden Crisis in Wake County and North Carolina", time="90 min", who="Everyone",
      q="What is happening here, and why is it hard to see?"),
 dict(slug="module-2", num="2", rail="Fentanyl and Overdose", emoji="💊", title="Fentanyl and High-Risk Overdose Substances", time="120 min", who="Everyone",
      q="How do fake pills kill, and how do we save a life?"),
 dict(slug="module-3", num="3", rail="Why Youth Use", emoji="🧠", title="The Psychology of Youth Substance Use and Upstream Prevention", time="90 min", who="Parents, youth, leaders",
      q="What pushes teens toward substances, and what builds resilience?"),
 dict(slug="module-4", num="4", rail="Bridging Two Worlds", emoji="🌏", title="Cross-Cultural Parent Education: Bridging U.S. and Asian Societal Contexts", time="120 min", who="Parents (youth join the close)",
      q="Which survival rules still serve our families?"),
 dict(slug="module-5", num="5", rail="Talking So Teens Talk", emoji="🗣️", title="Transformative Parent-Child Communication", time="120 min", who="Parents and teens",
      q="How do we replace lecture-and-shame with safety and curiosity?"),
 dict(slug="module-6", num="6", rail="Breaking the Silence", emoji="📣", title="Mini-Module: Household Reporting and Activating Community Support", time="45 min", who="Everyone",
      q="Why does being counted bring resources?"),
 dict(slug="module-7", num="7", rail="Resource Directory", emoji="🧭", title="Wake County and North Carolina Resource Directory", time="45 min", who="Everyone",
      q="Who do we call?"),
 dict(slug="module-8", num="8", rail="Family Relief Toolkit", emoji="🌿", title="Family Relief and Support Toolkit for Asian Households", time="90 min", who="Families",
      q="What gives households real relief now?"),
]

# ---------------------------------------------------------------- markdown
PHONE = re.compile(r"(?<![\d-])((?:1-)?)(\d{3})-(\d{3})-(\d{4})(?!\d)")

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\[([^\]\d][^\]]*)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?![\*\w])", r"<em>\1</em>", t)
    t = re.sub(r"\[(\d{1,2})\]", r'<a class="cite" href="references.html#ref-\1" aria-label="Reference \1">\1</a>', t)
    t = PHONE.sub(lambda m: '<a href="tel:+1%s%s%s">%s</a>' % (m.group(2), m.group(3), m.group(4), m.group(0)), t)
    t = re.sub(r"<strong>(988|911)</strong>", r'<a href="tel:\1"><strong>\1</strong></a>', t)
    return t

LIST_RE = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")

def slug(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"[^\w\s-]", "", s.lower(), flags=re.U).strip()
    return re.sub(r"[\s_]+", "-", s)[:60] or "section"

def render_list(items):
    def rl(idx, indent):
        tag = "ol" if items[idx][1] else "ul"
        s = "<%s>" % tag
        while idx < len(items) and items[idx][0] == indent:
            li = inline(items[idx][2]); idx += 1
            if idx < len(items) and items[idx][0] > indent:
                sub, idx = rl(idx, items[idx][0]); li += sub
            s += "<li>%s</li>" % li
            if idx < len(items) and items[idx][0] < indent: break
        return s + "</%s>" % tag, idx
    return rl(0, items[0][0])[0]

def block_start(line):
    return (line.startswith("#") or line.startswith(">") or line.startswith("|") or
            line.strip() == "---" or LIST_RE.match(line) is not None)

def md(text):
    lines = text.split("\n"); i = 0; out = []
    while i < len(lines):
        ln = lines[i]
        if not ln.strip(): i += 1; continue
        m = re.match(r"^(#{2,4})\s+(.*)$", ln)
        if m:
            lvl = len(m.group(1)); txt = m.group(2)
            tag = "h%d" % (lvl - 1 if lvl > 2 else 2) if lvl > 2 else "h2"
            out.append('<%s id="%s">%s</%s>' % (tag, slug(txt), inline(txt), tag)); i += 1; continue
        if ln.strip() == "---": out.append("<hr>"); i += 1; continue
        if ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(re.sub(r"^>\s?", "", lines[i])); i += 1
            inner = md("\n".join(buf))
            cls = ' class="alert"' if "🆘" in inner else ""
            out.append("<blockquote%s>%s</blockquote>" % (cls, inner)); continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            head, body = rows[0], [r for r in rows[2:]]
            t = "<div class='table-wrap'><table><thead><tr>" + "".join("<th scope='col'>%s</th>" % inline(c) for c in head) + "</tr></thead><tbody>"
            for r in body: t += "<tr>" + "".join("<td>%s</td>" % inline(c) for c in r) + "</tr>"
            out.append(t + "</tbody></table></div>"); continue
        if LIST_RE.match(ln):
            items = []
            while i < len(lines) and lines[i].strip() and LIST_RE.match(lines[i]):
                mm = LIST_RE.match(lines[i])
                items.append((len(mm.group(1)), mm.group(2)[0].isdigit(), mm.group(3))); i += 1
            out.append(render_list(items)); continue
        buf = []
        while i < len(lines) and lines[i].strip() and not (buf and block_start(lines[i])):
            buf.append(lines[i]); i += 1
        out.append("<p>%s</p>" % "<br>".join(inline(b) for b in buf))
    return "\n".join(out)

KINDS = {"🎯": "objectives", "📖": "content", "🖥": "slides", "🤝": "activity", "🚦": "help"}
STRIP = re.compile(r"^[^\w]+", re.U)

def sections(src):
    parts = re.split(r"(?m)^### ", src)
    intro = parts[0]; secs = []
    for p in parts[1:]:
        head, _, body = p.partition("\n")
        kind = KINDS.get(head[:1], "block")
        secs.append((kind, head.strip(), body))
    return intro, secs

def chip_label(kind, head):
    known = {"objectives": "Objectives", "content": "Content", "slides": "Slide outline", "activity": "Activity"}
    if kind in known: return known[kind]
    h = STRIP.sub("", head)
    h = h.split(":")[0] if ":" in h else h
    return h[:30]

def render_sections(src):
    intro, secs = sections(src)
    html_out = []
    if intro.strip(): html_out.append("<div class='prose'>%s</div>" % md(intro))
    chips = []
    for kind, head, body in secs:
        sid = kind if kind in ("objectives", "slides", "activity") else slug(STRIP.sub("", head))
        if kind == "content": sid = "content"
        chips.append((sid, chip_label(kind, head)))
        inner = md(body)
        title = inline(head)
        if kind == "slides":
            html_out.append('<details class="slides" id="%s"><summary>%s</summary><div class="body">%s</div></details>' % (sid, title, inner))
        elif kind in ("objectives", "activity", "help"):
            html_out.append('<section class="panel %s" id="%s"><h2>%s</h2>%s</section>' % (kind, sid, title, inner))
        else:
            html_out.append('<section class="prose" id="%s"><h2>%s</h2>%s</section>' % (sid, title, inner))
    return "\n".join(html_out), chips

# ---------------------------------------------------------------- templates
WAVE = ('<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M4 28c8-10 14-10 22 0s14 10 22 0 6-6 12-8v10c-4 2-6 4-12 8-8 10-14 10-22 0s-14-10-22 0z" fill="#F0A93B"/>'
        '<path d="M4 44c8-8 14-8 22 0s14 8 22 0 6-4 12-6v8c-4 2-6 3-12 6-8 8-14 8-22 0s-14-8-22 0z" fill="#6BCBD0"/></svg>')

def head(title, desc, canon=""):
    full = title if title == SITE_NAME else "%s | %s" % (title, SITE_NAME)
    og = ""
    if SITE_URL:
        og = '<link rel="canonical" href="%s/%s"><meta property="og:url" content="%s/%s">' % (SITE_URL, canon, SITE_URL, canon)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(full)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:type" content="website">{og}
<meta name="color-scheme" content="light dark">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,600;12..96,700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap">
<link rel="stylesheet" href="assets/style.css">
</head><body>
<a class="skip" href="#main">Skip to content</a>'''

def header(active):
    def a(href, label, key):
        cur = ' aria-current="page"' if active == key else ""
        return '<a href="%s"%s>%s</a>' % (href, cur, label)
    return f'''<header class="site-header"><div class="wrap">
<a class="brand" href="index.html">{WAVE}<span>{SITE_NAME}</span></a>
<nav aria-label="Main">{a("index.html", "Course home", "index")}{a("welcome.html", "Start here", "welcome")}{a("module-7.html", "Resource directory", "module-7")}{a("references.html", "References", "references")}<a class="help" href="tel:988">Crisis: call or text 988</a></nav>
</div></header>'''

FOOTER = '''<footer class="site-footer"><div class="in">
<div><h2>If you or someone you love needs help now</h2>
<ul><li><strong>Emergency:</strong> <a href="tel:911">911</a></li>
<li><strong>Suicide and crisis lifeline:</strong> call or text <a href="tel:988">988</a></li>
<li><strong>Alliance Health crisis line (Wake County):</strong> <a href="tel:+18772234617">877-223-4617</a></li>
<li><a href="module-7.html">Full resource directory</a></li></ul></div>
<div><h2>About this course</h2>
<ul><li><a href="welcome.html">Start here</a></li><li><a href="references.html">References and bibliography</a></li><li><a href="notes.html">Evidence notes and items to verify</a></li><li><a href="https://ucawaves.org/" rel="noopener">UCA WAVES</a></li></ul></div>
<p class="fine">This course is an educational resource. It is not medical, legal, or mental health advice and does not replace professional care. Data and phone numbers change, so confirm details before relying on them.</p>
</div></footer>
<script src="assets/app.js" defer></script></body></html>'''

def rail(active):
    items = ""
    for p in PAGES:
        cur = ' aria-current="page"' if p["slug"] == active else ""
        num = p["num"] or "·"
        items += '<li data-slug="%s"><a href="%s.html"%s><span class="num">%s</span><span>%s</span></a></li>' % (p["slug"], p["slug"], cur, num, p["rail"])
    return ('<button class="railtoggle" aria-expanded="false" aria-controls="rail" type="button">Course contents</button>'
            '<nav class="rail" id="rail" aria-label="Course contents"><h2>Course contents</h2><div class="meter" aria-hidden="true"><span></span></div>'
            '<small class="meter-text" aria-live="polite"></small><ol style="margin-top:14px">%s</ol></nav>' % items)

def module_page(idx, p):
    src = (ROOT / "content" / ("%s.md" % p["slug"])).read_text(encoding="utf-8")
    body, chips = render_sections(src)
    kicker = ("Module %s" % p["num"]) if p["num"] else "Start here"
    meta = "".join('<li class="chip">%s</li>' % html.escape(x) for x in (p["time"], p["who"]) if x)
    jump = "".join('<li><a href="#%s">%s</a></li>' % (i, html.escape(l)) for i, l in chips)
    prev = PAGES[idx-1] if idx > 0 else None
    nxt = PAGES[idx+1] if idx < len(PAGES)-1 else None
    pager = '<nav class="pager" aria-label="Previous and next">'
    pager += ('<a class="prev" href="%s.html"><small>Previous</small>%s</a>' % (prev["slug"], html.escape(prev["rail"]))) if prev else "<span></span>"
    pager += ('<a class="next" href="%s.html"><small>Next</small>%s</a>' % (nxt["slug"], html.escape(nxt["rail"]))) if nxt else \
             '<a class="next" href="references.html"><small>Finished</small>References and bibliography</a>'
    pager += "</nav>"
    desc = "%s %s" % (p["title"], p["q"])
    return (head(p["title"], desc, p["slug"] + ".html") + header(p["slug"]) +
        '<div class="layout">' + rail(p["slug"]) + '<main id="main">'
        '<div class="pagehead"><p class="kicker">%s</p><h1>%s %s</h1><p class="q">%s</p><ul class="chips">%s</ul><ul class="jump" aria-label="On this page">%s</ul></div>'
        % (kicker, p["emoji"], html.escape(p["title"]), html.escape(p["q"]), meta, jump) +
        body +
        '<div class="donebar"><button id="markdone" type="button" aria-pressed="false" data-slug="%s">Mark this section complete</button>'
        '<button id="printbtn" class="print" type="button">Print this page</button></div>' % p["slug"] + pager +
        '</main></div>' + FOOTER)

def home():
    path = ""
    for p in PAGES[1:]:
        meta = "".join('<li class="chip">%s</li>' % html.escape(x) for x in (p["time"], p["who"]))
        path += ('<li data-slug="%s"><a class="t" href="%s.html"><span class="n">%s</span>%s</a><p>%s</p><ul class="chips">%s</ul></li>'
                 % (p["slug"], p["slug"], p["num"], html.escape(p["rail"]), html.escape(p["q"]), meta))
    wave_a = '<path d="M0 60 C 150 20 300 100 450 60 S 750 20 900 60 S 1200 100 1350 60 S 1650 20 1800 60 S 2100 100 2250 60 S 2550 20 2700 60 S 3000 100 3150 60 S 3450 20 3600 60 V120 H0Z" fill="#6BCBD0" opacity=".35"/>'
    wave_b = '<path d="M0 80 C 150 50 300 110 450 80 S 750 50 900 80 S 1200 110 1350 80 S 1650 50 1800 80 S 2100 110 2250 80 S 2550 50 2700 80 S 3000 110 3150 80 S 3450 50 3600 80 V120 H0Z" fill="var(--bg)"/>'
    return (head(SITE_NAME, DESCRIPTION, "index.html") + header("index") + f'''
<main id="main">
<section class="hero"><div class="in">
<h1>Protecting our kids. Strengthening our families.</h1>
<p class="sub">A self-paced course on opioid prevention, youth mental health, and family resilience for AANHPI youth, parents, and community advocates in Wake County, North Carolina. Built with UCA WAVES.</p>
<div class="btns"><a class="btn primary" href="welcome.html">Start the course</a><a class="btn ghost" href="module-7.html">Find help now</a></div></div>
<div class="waves" aria-hidden="true"><svg class="w a" viewBox="0 0 1800 120" preserveAspectRatio="none">{wave_a}</svg></div>
<div class="waves" aria-hidden="true" style="height:70px"><svg class="w b" viewBox="0 0 1800 120" preserveAspectRatio="none">{wave_b}</svg></div>
</section>

<section class="band"><div class="in facts">
<div><h2>What the data says about our kids</h2><p class="lede">Overdose deaths in North Carolina are falling. Teens are still at risk, and many Asian American, Native Hawaiian, and Pacific Islander families are missing from the numbers.</p></div>
<ul>
<li><mark>35 children and teens</mark> in North Carolina died with fentanyl in their system in 2024, up 400% since 2019. <a class="cite" href="references.html#ref-7">7</a></li>
<li>About <mark>29% of fentanyl counterfeit pills</mark> tested by the DEA held a potentially deadly dose, roughly the weight of a few grains of salt. <a class="cite" href="references.html#ref-11">11</a></li>
<li>The state could not calculate a fentanyl death rate for <mark>Asian youth</mark> because the counts were too small. A low number can hide need. <a class="cite" href="references.html#ref-7">7</a></li>
</ul></div></section>

<section class="band" style="background:var(--surface);border-top:1px solid var(--line);border-bottom:1px solid var(--line)"><div class="in">
<h2>Eight modules, one path</h2>
<p class="lede">About 12 hours in total, designed for six group sessions or self-paced reading. Each module has objectives, content, a slide outline for facilitators, and a hands-on activity.</p>
<ol class="path">{path}</ol></div></section>

<section class="band"><div class="in"><h2>Who this is for</h2>
<div class="audience">
<div><h3>Youth</h3><p>Learn how fake pills work, practice what to say when someone offers one, and tell your parents what pressure feels like without it turning into a fight.</p></div>
<div><h3>Parents</h3><p>Understand what is happening in Wake County, why teens reach for relief, and how to talk so your child keeps talking, while honoring what your family has sacrificed.</p></div>
<div><h3>Community leaders</h3><p>Get the data, scripts, activities, and slide outlines to bring this into your school, faith community, or organization.</p></div>
</div></div></section>

<section class="band enroll"><div class="in"><h2>Join a session</h2><p>{html.escape(ENROLL_TEXT)}</p>
<div class="btns" style="margin-top:20px"><a class="btn primary" href="welcome.html" style="background:var(--deep);color:#fff">Read the welcome</a></div></div></section>
</main>''' + FOOTER)

def references():
    src = (ROOT / "content" / "references.md").read_text(encoding="utf-8")
    entries = [e for e in re.split(r"\n\s*\n", src.strip()) if e.strip()]
    out = ""
    for e in entries:
        first, _, cited = e.partition("\n")
        n = re.match(r"\*\*\[(\d+)\]\*\*\s*(.*)", first)
        num, text = n.group(1), n.group(2)
        t = inline(text)
        t = re.sub(r"(https?://[^\s<]+)", lambda m: '<a href="%s" rel="noopener">%s</a>' % (m.group(1), m.group(1)), t)
        c = inline(cited)
        c = re.sub(r"(Welcome|Module (\d))", lambda m: '<a href="%s.html">%s</a>' % ("welcome" if m.group(1) == "Welcome" else "module-" + m.group(2), m.group(1)), c)
        out += '<div class="ref" id="ref-%s"><b>[%s]</b>%s<span class="cited">%s</span></div>' % (num, num, t, c)
    return (head("References and bibliography", "Numbered sources for every statistic, theory, and policy fact in the course.", "references.html") + header("references") +
        '<div class="layout">' + rail("references") + '<main id="main"><div class="pagehead"><p class="kicker">Sources</p><h1>References and bibliography</h1>'
        '<p class="q">Bracketed numbers throughout the course link here. Each entry lists the modules that cite it.</p></div><div class="refs">%s</div></main></div>' % out + FOOTER)

def notes():
    body = md((ROOT / "content" / "notes.md").read_text(encoding="utf-8"))
    return (head("Evidence notes and items to verify", "Limits of the evidence and items to confirm before each session.", "notes.html") + header("notes") +
        '<div class="layout">' + rail("notes") + '<main id="main"><div class="pagehead"><p class="kicker">For the facilitation team</p><h1>Evidence notes and items to verify</h1>'
        '<p class="q">What the research can and cannot tell us, and what to confirm before each session.</p></div><div class="prose">%s</div></main></div>' % body + FOOTER)

def notfound():
    return (head("Page not found", "Page not found", "404.html").replace('href="assets/', 'href="/assets/') + header("") +
        '<main id="main" style="max-width:700px;margin:0 auto;padding:80px 24px"><h1>That page is not here</h1><p>Try the <a href="/index.html">course home</a> or the <a href="/module-7.html">resource directory</a>. If you need help right now, call or text <a href="tel:988">988</a>.</p></main>' + FOOTER
        ).replace('href="index.html"', 'href="/index.html"').replace('src="assets/', 'src="/assets/')


def typo(page):
    """Curly quotes and apostrophes in visible text only (tags are protected)."""
    tags = []
    def hold(m): tags.append(m.group(0)); return "\x00"
    t = re.sub(r"<[^>]+>", hold, page)
    out = []
    for i, ch in enumerate(t):
        prev = t[i-1] if i else ""
        nxt = t[i+1] if i + 1 < len(t) else ""
        if ch in "\"'":
            opening = (not prev or prev.isspace() or prev in "([{\u2014\u2013-/" or
                       (prev == "\x00" and (nxt.isalnum() or nxt == "\x00")))
            if ch == '"': ch = "\u201c" if opening else "\u201d"
            else: ch = "\u2018" if opening else "\u2019"
        out.append(ch)
    t = "".join(out); it = iter(tags)
    return re.sub("\x00", lambda m: next(it), t)

def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(typo(home()), encoding="utf-8")
    for i, p in enumerate(PAGES):
        (OUT / ("%s.html" % p["slug"])).write_text(typo(module_page(i, p)), encoding="utf-8")
    (OUT / "references.html").write_text(typo(references()), encoding="utf-8")
    (OUT / "notes.html").write_text(typo(notes()), encoding="utf-8")
    (OUT / "404.html").write_text(typo(notfound()), encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    print("Built %d pages into %s" % (len(PAGES) + 4, OUT))

if __name__ == "__main__":
    main()
