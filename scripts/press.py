"""The profile as a press proof: paper and ink, crop marks and hairlines, and three printing plates
(cyan, magenta, yellow) that only appear in motion. The name arrives with its plates out of register
and locks into black, once; then a glass lens passes over it, once. Writes every asset and README.md.

Every card is drawn twice: a wide sheet for desktop and a narrow one for phones, which the README
picks with a media query. The printed state is every frame's state: only the colour plates and the
lens move, on top of it, so a card reads in full whether its animation runs, stops at the first frame,
or never starts.

Run: pip install fonttools uharfbuzz && python scripts/press.py
"""

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svglib import fmt, svg_doc, text, tw, wrap  # noqa: E402

ROOT = Path(__file__).parent.parent
ASSETS = ROOT / "assets"
USER = "keylorpineda"
EMAIL = "keylorpineda729@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/keylor-pineda"
SITE = "https://keylorpineda.dev"
EASE = "cubic-bezier(.22,1,.36,1)"
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

# Two sheets per card. Below this width the README column is narrow, so it gets the phone sheet.
NARROW = "(max-width: 1011px)"
SHEETS = {"": 1000, "-m": 540}

# Paper and ink, and the three plates. Light prints by multiplying; dark adds light.
THEMES = {
    "light": dict(paper="#FAF9F6", ink="#111111", ink2="#5C5A55", ink3="#8C8A84", rule="#E2DFD7",
                  c="#00A8E8", m="#E6007E", y="#F5C400", blend="multiply"),
    "dark": dict(paper="#0E0F12", ink="#F2F0EA", ink2="#A3A39C", ink3="#6E6D68", rule="#26282E",
                 c="#00A8E8", m="#E6007E", y="#F5C400", blend="screen"),
}


def write(name, theme, svg):
    (ASSETS / f"{name}-{theme}.svg").write_text(svg, encoding="utf-8", newline="\n")


def pic(name, alt):
    """Phone sheet below NARROW, desk sheet above it, each in light and dark."""
    return (f'<picture>'
            f'<source media="{NARROW} and (prefers-color-scheme: dark)" srcset="assets/{name}-m-dark.svg">'
            f'<source media="{NARROW}" srcset="assets/{name}-m-light.svg">'
            f'<source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img src="assets/{name}-light.svg" alt="{alt}" width="100%"></picture>')


def crops(th, x0, y0, x1, y1, s=16):
    """Crop marks at the four corners of a box."""
    p = []
    for (x, y, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        p.append(f"M{fmt(x)} {fmt(y + dy * s)}V{fmt(y)}H{fmt(x + dx * s)}")
    return f'<path d="{"".join(p)}" fill="none" stroke="{th["ink"]}" stroke-width="1" opacity=".55"/>'


def plated(t, size, x, y, th, weight, delay, spread=14):
    """The same text four times: three plates that start apart and converge under the ink.
    The ink never animates, so the first frame is already the printed name; the plates are hidden
    by attribute and only show while their animation overrides it."""
    out = []
    for col, dx, dy in ((th["c"], -spread, 0), (th["m"], spread, -spread * 0.5), (th["y"], 0, spread)):
        out.append(
            f'<g class="plate" opacity="0" style="--dx:{dx}px;--dy:{fmt(dy)}px;animation-delay:{delay:.2f}s;mix-blend-mode:{th["blend"]}">'
            + text(t, size, x, y, col, weight) + "</g>"
        )
    out.append(text(t, size, x, y, th["ink"], weight))
    return "".join(out)


# Only decoration moves. Some renderers draw an animated SVG at its first frame and stop there,
# so nothing that carries text may start hidden: every frame, the first included, reads in full.
MOTION_CSS = (
    f".plate{{animation:plate 1.6s {EASE}}}"
    "@keyframes plate{0%{opacity:0;transform:translate(var(--dx),var(--dy))}12%{opacity:.95}"
    "70%{opacity:.95;transform:translate(0,0)}100%{opacity:0;transform:translate(0,0)}}"
)


# --------------------------------------------------------------------------- hero
def lens(th, word, size, x, y, r, x_from, x_to):
    """A clipped, magnified copy of a word that glides across it once, with a colour fringe."""
    s = 1.28
    ly = y - size * 0.35
    mag = (f'<g transform="scale({s})"><g class="lens-in" transform="translate({fmt(x_from - x_to)} 0)">'
           f'<g style="mix-blend-mode:{th["blend"]}" transform="translate(-3 0)">{text(word, size, x - x_from, y - ly, th["c"], "syne")}</g>'
           f'<g style="mix-blend-mode:{th["blend"]}" transform="translate(3 0)">{text(word, size, x - x_from, y - ly, th["m"], "syne")}</g>'
           f'{text(word, size, x - x_from, y - ly, th["ink"], "syne")}</g></g>')
    svg = (f'<clipPath id="lensclip"><circle cx="0" cy="0" r="{r}"/></clipPath>'
           f'<g class="lens" opacity="0" transform="translate(0 {fmt(ly)})">'
           f'<g class="lens-x" transform="translate({fmt(x_to)} 0)"><circle r="{r}" fill="{th["paper"]}"/>'
           f'<g clip-path="url(#lensclip)">{mag}</g>'
           f'<circle r="{r}" fill="none" stroke="{th["ink"]}" stroke-opacity=".18" stroke-width="1.5"/>'
           f'<circle r="{r - 3}" fill="none" stroke="#FFFFFF" stroke-opacity=".7" stroke-width="2"/>'
           f'</g></g>')
    # One pass, after the name has printed. The resting state is in attributes, not CSS: hidden,
    # parked at the end of its path, so a card without its stylesheet has no stray lens.
    start, dur = 2.2, 5
    css = (f".lens{{animation:lensfade {dur}s {start}s}}"
           "@keyframes lensfade{0%{opacity:0}8%,80%{opacity:1}100%{opacity:0}}"
           f".lens-x{{animation:lensx {dur}s {start}s {EASE} backwards}}"
           f"@keyframes lensx{{0%{{transform:translateX({fmt(x_from)}px)}}80%,100%{{transform:translateX({fmt(x_to)}px)}}}}"
           f".lens-in{{animation:lensin {dur}s {start}s {EASE} backwards}}"
           f"@keyframes lensin{{0%{{transform:translateX(0)}}80%,100%{{transform:translateX(-{fmt(x_to - x_from)}px)}}}}")
    return svg, css


LEDE = "I build complete products: the database, the API, the interface, and the model that makes them useful."
HERO_ALT = "Keylor Pineda, software developer in San José, Costa Rica. " + LEDE


def hero(theme, sheet):
    th = THEMES[theme]
    W = SHEETS[sheet]
    wide = sheet == ""
    pad, edge = (48, 18) if wide else (34, 12)
    rail = 15 if wide else 19
    indent = 110 if wide else 44
    size = min(150, (W - 2 * pad - indent) * 150 / tw("Pineda", 150, "syne"), (W - 2 * pad) * 150 / tw("Keylor", 150, "syne"))
    b = []
    b.append(text("Software developer", rail, pad, 66 if wide else 58, th["ink"], "mid"))
    where = "San José, Costa Rica  ·  UTC−6" if wide else "San José, Costa Rica"
    b.append(text(where, rail, W - pad, 66 if wide else 58, th["ink2"], "plain", "end"))
    top = 86 if wide else 76
    b.append(f'<path d="M{pad} {top}H{W - pad}" stroke="{th["rule"]}"/>')
    x1, y1 = pad - 4, top + size * 1.1
    x2, y2 = pad - 4 + indent, y1 + size * 1.01
    b.append(plated("Keylor", size, x1, y1, th, "syne", 0.15))
    b.append(plated("Pineda", size, x2, y2, th, "syne", 0.4))
    r = 74 if wide else 50
    pw = tw("Pineda", size, "syne")
    lens_svg, lens_css = lens(th, "Pineda", size, x2, y2, r, x2 + r * 0.55, x2 + pw - r * 0.55)
    b.append(lens_svg)
    if wide:
        for i, ln in enumerate(wrap(LEDE, 21, 620, "plain")):
            b.append(text(ln, 21, pad, y2 + 66 + i * 31, th["ink"], "plain"))
        b.append(text("keylorpineda.dev  ↗", 17, W - pad, y2 + 97, th["ink"], "heavy", "end"))
        H = 560
    else:
        y = y2 + 62
        for i, ln in enumerate(wrap(LEDE, 23, W - 2 * pad, "plain")):
            b.append(text(ln, 23, pad, y, th["ink"], "plain"))
            y += 34
        y += 18
        b.append(text("keylorpineda.dev  ↗", 21, pad, y, th["ink"], "heavy"))
        H = round(y + 44)
    b.insert(0, f'<rect width="{W}" height="{H}" fill="{th["paper"]}"/>' + crops(th, edge, edge, W - edge, H - edge, 16 if wide else 12))
    write(f"hero{sheet}", theme, svg_doc(W, H, "".join(b), HERO_ALT, MOTION_CSS + lens_css + REDUCED))


# --------------------------------------------------------------------------- links
LINKS = [
    ("portfolio", "Portfolio", "keylorpineda.dev", SITE),
    ("email", "Email", EMAIL, f"mailto:{EMAIL}"),
    ("linkedin", "LinkedIn", "in/keylor-pineda", LINKEDIN),
]


def link_row(name, label, value, first, theme, sheet):
    """One contact per row, full width, ruled like a table: they stack the same way on a phone."""
    th = THEMES[theme]
    W = SHEETS[sheet]
    wide = sheet == ""
    h = 54 if wide else 70
    b = []
    if first:
        b.append(f'<path d="M0 .5H{W}" stroke="{th["ink"]}" stroke-opacity=".9"/>')
    b.append(f'<path d="M0 {h - .5}H{W}" stroke="{th["rule"]}"/>')
    base = h / 2 + (6 if wide else 8)
    b.append(text(label, 13 if wide else 18, 0, base - 1, th["ink3"], "mid", tracking=0.4))
    b.append(text(value, 17 if wide else 22, 170 if wide else 140, base, th["ink"], "heavy"))
    b.append(text("↗", 18 if wide else 24, W - 2, base, th["ink"], "heavy", "end"))
    write(f"link-{name}{sheet}", theme, svg_doc(W, h, "".join(b), f"{label}: {value}"))


# --------------------------------------------------------------------------- section label
def label(name, title, number, theme, sheet):
    th = THEMES[theme]
    W = SHEETS[sheet]
    wide = sheet == ""
    h, fs, ns, tx = (76, 34, 15, 44) if wide else (84, 36, 18, 46)
    b = [text(number, ns, 0, 50 if wide else 56, th["ink3"], "mid"),
         text(title, fs, tx, 52 if wide else 58, th["ink"], "syne")]
    x = tx + tw(title, fs, "syne") + 22
    cy = 40 if wide else 45
    b.append(f'<path d="M{fmt(x)} {cy}H{W}" stroke="{th["rule"]}"/>')
    # Three plate ticks at the end of the rule: the sheet's register marks.
    for i, col in enumerate((th["c"], th["m"], th["y"])):
        b.append(f'<circle cx="{W - 26 + i * 9}" cy="{cy}" r="4.5" fill="{col}" style="mix-blend-mode:{th["blend"]}"/>')
    write(f"label-{name}{sheet}", theme, svg_doc(W, h, "".join(b), title))


# --------------------------------------------------------------------------- projects
PROJECTS = [
    dict(slug="headgate", title="Headgate", status="Open source",
         line="Stops AI agents from acting on instructions injected through MCP.",
         more="Traces every tool argument to its source and holds writes built from untrusted data.",
         stack="Go · Cedar · PostgreSQL · Kubernetes",
         url="https://github.com/headgate-hq/headgate", code=None),
    dict(slug="sgrh", title="SGRH", status="Team · real client",
         line="HR system for a real client. My part: attendance and its face-recognition kiosk.",
         stack="Next.js · React · Supabase · PostgreSQL",
         url="https://github.com/2834kendall/Celulares_Alex_Frontend", code=None),
    dict(slug="healthycropping", title="HealthyCropping", status="In development",
         line="Diagnoses coffee, cacao and banana diseases from a photo, with no signal.",
         stack="React Native · TensorFlow Lite · FastAPI",
         url=f"https://github.com/{USER}/healthycropping", code=None),
    dict(slug="booth", title="Booth", status="Live demo",
         line="One link per shop: catalog, WhatsApp orders and receipts checked by AI.",
         stack="React · NestJS · Prisma · Gemini",
         url="https://booth-tawny.vercel.app/s/panaderia-demo", code=f"https://github.com/{USER}/booth"),
    dict(slug="rag", title="Research Engine", status="Live demo",
         line="Answers from your documents with the exact passage, or an honest refusal.",
         stack="FastAPI · pgvector · Cohere · Angular",
         url="https://research-engine-omega.vercel.app", code=f"https://github.com/{USER}/RAG-Research-Engine"),
    dict(slug="colonquest", title="ColonQuest", status="Meta AI Hackathon 2026",
         line="Three months on Costa Rica's minimum wage, while people try to sell you things.",
         stack="Unity · C# · FastAPI · Meta AI",
         url=f"https://github.com/{USER}/ColonQuest", code=None),
]


def pill(t, x, y, th, fs, h):
    w = tw(t, fs, "heavy") + fs * 2
    return (f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{h}" rx="{h / 2}" fill="none" stroke="{th["ink"]}" stroke-opacity=".8"/>'
            + text(t, fs, x + w / 2, y + h / 2 + fs * 0.36, th["ink"], "heavy", "middle")), w


def strip(i, p, theme, sheet):
    """One project per strip: number, name, what it does, stack and status, on a hairline. Static:
    the hero is the only thing on the page that moves."""
    th = THEMES[theme]
    W = SHEETS[sheet]
    num = f"{i + 1:02d}"
    b = []
    if sheet == "":
        b.append(text(num, 15, 0, 54, th["ink3"], "mid"))
        b.append(text(p["title"], 50, 44, 66, th["ink"], "syne"))
        b.append(text(p["line"], 18, 46, 104, th["ink2"], "plain"))
        h = 132
        if p.get("more"):
            b.append(text(p["more"], 18, 46, 132, th["ink2"], "plain"))
            h += 28
        pw = tw(p["status"], 13, "heavy") + 26
        b.append(pill(p["status"], W - 2 - pw, 26, th, 13, 28)[0])
        b.append(text(p["stack"], 14, W - 4, 104, th["ink3"], "mid", "end"))
        b.append(text("↗", 26, W - pw - 24, 50, th["ink"], "heavy", "end"))
    else:
        b.append(text(num, 18, 0, 50, th["ink3"], "mid"))
        size = min(44, (W - 46 - 44) * 44 / tw(p["title"], 44, "syne"))
        b.append(text(p["title"], size, 44, 56, th["ink"], "syne"))
        b.append(text("↗", 26, W - 2, 50, th["ink"], "heavy", "end"))
        b.append(pill(p["status"], 46, 76, th, 16, 32)[0])
        y = 146
        for ln in wrap(p["line"] + (" " + p["more"] if p.get("more") else ""), 23, W - 50, "plain"):
            b.append(text(ln, 23, 46, y, th["ink2"], "plain"))
            y += 33
        b.append(text(p["stack"], 19, 46, y + 6, th["ink3"], "mid"))
        h = round(y + 38)
    b.insert(0, f'<path d="M0 {h - .5}H{W}" stroke="{th["rule"]}"/>')
    write(f"work-{p['slug']}{sheet}", theme, svg_doc(W, h, "".join(b), f"{p['title']}: {p['line']}"))


# --------------------------------------------------------------------------- credentials
CERTS = [
    ("Oracle", "OCI Certified Architect Associate"),
    ("Oracle", "OCI Certified AI Foundations Associate"),
    ("Google", "Cloud Computing Foundations"),
    ("AWS", "Advanced Generative AI on AWS"),
]
LEARNING = [("AWS", "Cloud architecture"), ("Databricks", "Data engineering at scale"), ("Security", "How systems get attacked")]
CORE = ["TypeScript", "Python", "Java", "C#", "React", "Next.js", "Angular", "React Native", "NestJS", "FastAPI",
        "Spring Boot", "PostgreSQL", "Oracle", "Supabase", "TensorFlow", "Docker", "GitHub Actions"]
CRED_ALT = "Certified: " + "; ".join(n for _, n in CERTS) + ". Learning: AWS, Databricks, security. Core stack: " + ", ".join(CORE) + "."


def running(words, size, x, y, width, fill, leading):
    """Words set as running text with middle dots, wrapped to a column."""
    out, line = [], ""
    for word in words:
        trial = f"{line}  ·  {word}" if line else word
        if tw(trial, size, "mid") > width and line:
            out.append(text(line, size, x, y, fill, "mid"))
            line, y = word, y + leading
        else:
            line = trial
    if line:
        out.append(text(line, size, x, y, fill, "mid"))
    return "".join(out), y


def credentials(theme, sheet):
    th = THEMES[theme]
    W = SHEETS[sheet]
    b = [f'<path d="M0 .5H{W}" stroke="{th["ink"]}"/>']
    if sheet == "":
        H = 268
        for x, t in ((0, "Certified"), (360, "Learning now"), (640, "Core stack")):
            b.append(text(t, 13, x, 36, th["ink3"], "mid", tracking=0.4))
        for i, (org, name) in enumerate(CERTS):
            b.append(text(name, 16, 0, 72 + i * 52, th["ink"], "heavy"))
            b.append(text(org, 13.5, 0, 93 + i * 52, th["ink2"], "plain"))
        for i, (t, d) in enumerate(LEARNING):
            b.append(text(t, 16, 360, 72 + i * 52, th["ink"], "heavy"))
            b.append(text(d, 13.5, 360, 93 + i * 52, th["ink2"], "plain"))
        b.append(running(CORE, 15, 640, 72, W - 640, th["ink"], 27)[0])
        for x in (336, 616):
            b.append(f'<path d="M{x} 20V{H - 20}" stroke="{th["rule"]}"/>')
    else:
        # One column on a phone: certified, then learning, then the stack, each under a hairline.
        y = 44
        for head, rows in (("Certified", [(n, o) for o, n in CERTS]), ("Learning now", LEARNING)):
            b.append(text(head, 17, 0, y, th["ink3"], "mid", tracking=0.4))
            y += 40
            for name, sub in rows:
                b.append(text(name, 21, 0, y, th["ink"], "heavy"))
                b.append(text(sub, 18, 0, y + 26, th["ink2"], "plain"))
                y += 64
            b.append(f'<path d="M0 {y - 16}H{W}" stroke="{th["rule"]}"/>')
            y += 28
        b.append(text("Core stack", 17, 0, y, th["ink3"], "mid", tracking=0.4))
        body, last = running(CORE, 20, 0, y + 40, W, th["ink"], 32)
        b.append(body)
        H = round(last + 30)
    write(f"credentials{sheet}", theme, svg_doc(W, H, "".join(b), CRED_ALT))


# --------------------------------------------------------------------------- sign-off
def signoff(theme, sheet):
    th = THEMES[theme]
    W = SHEETS[sheet]
    b = []
    if sheet == "":
        H = 220
        b.append(text("Let's build something", 46, 48, 106, th["ink"], "syne"))
        b.append(text("that really works.", 46, 48, 158, th["ink"], "syne"))
        b.append(text("Write to me  ↗", 17, W - 48, 158, th["ink"], "heavy", "end"))
        edge = 18
    else:
        y = 92
        for ln in wrap("Let's build something that really works.", 38, W - 68, "syne"):
            b.append(text(ln, 38, 34, y, th["ink"], "syne"))
            y += 48
        b.append(text("Write to me  ↗", 21, 34, y + 14, th["ink"], "heavy"))
        H = round(y + 60)
        edge = 12
    b.insert(0, f'<rect width="{W}" height="{H}" fill="{th["paper"]}"/>' + crops(th, edge, edge, W - edge, H - edge, 16 if sheet == "" else 12))
    write(f"signoff{sheet}", theme, svg_doc(W, H, "".join(b), "Let's build something that really works. Write to me."))


# --------------------------------------------------------------------------- README
TOOLBOX = [
    ("Languages", "TypeScript, JavaScript, Python, Java, C#, Go, SQL, Bash"),
    ("Frontend & mobile", "React, Next.js, Angular, React Native, Expo, Vite, Tailwind CSS, TanStack Query, Zod, Unity"),
    ("Backend", "NestJS, Node.js, FastAPI, Spring Boot, GraphQL, Prisma, TypeORM, SQLAlchemy, Pydantic"),
    ("Data & AI", "TensorFlow, Keras, TensorFlow Lite, NumPy, pandas, scikit-learn, Gemini, Meta AI, Cohere, Groq"),
    ("Databases", "PostgreSQL, Oracle, Supabase, MariaDB, SQLite, Neon, Firebase"),
    ("Cloud & DevOps", "Oracle Cloud, Google Cloud, AWS, Docker, Kubernetes, GitHub Actions, Vercel, Render, Cloudinary, Linux"),
    ("Quality", "Jest, Vitest, Playwright, pytest, Ruff, uv, pnpm, Git, Postman"),
]
OTHER_WORK = [("Super Brunca", f"https://github.com/{USER}/SuperBruncaBD",
               "an Oracle database that keeps selling when a server goes down")]


def readme():
    md = [f'<a href="{SITE}">{pic("hero", "Keylor Pineda, software developer in San José, Costa Rica. The portfolio is at keylorpineda.dev")}</a>', ""]
    md.append("<p>")
    for name, label_, value, url in LINKS:
        md.append(f'<a href="{url}">{pic("link-" + name, f"{label_}: {value}")}</a>')
    md.append("</p>")
    md.append("")
    md.append(pic("label-work", "Selected work"))
    md.append("")
    for p in PROJECTS:
        md.append(f'<a href="{p["url"]}">{pic("work-" + p["slug"], p["title"] + ": " + p["line"])}</a>')
    md.append("")
    code = [f'[{p["title"]}]({p["code"]})' for p in PROJECTS if p["code"]]
    other = "; ".join(f"[{t}]({u}), {d}" for t, u, d in OTHER_WORK)
    md.append(f'<sub>Booth and Research Engine open their live demos. Their code: {", ".join(code)}. Also: {other}.</sub>')
    md.append("")
    md.append(pic("label-credentials", "Credentials"))
    md.append("")
    md.append(f'<a href="{LINKEDIN}/details/certifications/">{pic("credentials", "Certifications, what I am learning, and my core stack")}</a>')
    md.append("")
    md.append("<details>")
    md.append("<summary><b>Everything I work with</b></summary>")
    md.append("<br>")
    md.append("")
    for cat, tools in TOOLBOX:
        md.append(f"**{cat}**: {tools}  ")
    md.append("")
    md.append("</details>")
    md.append("")
    md.append(f'<a href="mailto:{EMAIL}">{pic("signoff", "Let us build something that really works. Write to me")}</a>')
    md.append("")
    (ROOT / "README.md").write_text("\n".join(md), encoding="utf-8", newline="\n")


def main():
    if ASSETS.exists():
        shutil.rmtree(ASSETS)
    ASSETS.mkdir(parents=True)
    for theme in THEMES:
        for sheet in SHEETS:
            hero(theme, sheet)
            for i, (name, label_, value, _) in enumerate(LINKS):
                link_row(name, label_, value, i == 0, theme, sheet)
            label("work", "Selected work", "01", theme, sheet)
            label("credentials", "Credentials", "02", theme, sheet)
            for i, p in enumerate(PROJECTS):
                strip(i, p, theme, sheet)
            credentials(theme, sheet)
            signoff(theme, sheet)
    readme()
    sizes = sorted(((f.stat().st_size, f.name) for f in ASSETS.glob("*.svg")), reverse=True)
    total = sum(s for s, _ in sizes)
    print("assets:", len(sizes), f"total {total // 1024} KB", "largest:", [(n, f"{s // 1024} KB") for s, n in sizes[:3]])


if __name__ == "__main__":
    main()
