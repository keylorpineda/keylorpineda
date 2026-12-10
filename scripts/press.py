"""The profile as a press proof: paper and ink, crop marks and hairlines, and three printing plates
(cyan, magenta, yellow) that only appear in motion. The name arrives with its plates out of register
and locks into black; then a glass lens passes over it. Writes every asset and README.md.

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
RAW = f"https://raw.githubusercontent.com/{USER}/{USER}/output"
STAMP = __import__("datetime").datetime.now(__import__("datetime").UTC).strftime("%Y%m%d%H%M")
W = 1000
EASE = "cubic-bezier(.22,1,.36,1)"
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.ink{opacity:1!important}.plate{opacity:0!important}}"

# Paper and ink, and the three plates. Light prints by multiplying; dark adds light.
THEMES = {
    "light": dict(paper="#FAF9F6", ink="#111111", ink2="#5C5A55", ink3="#8C8A84", rule="#E2DFD7",
                  c="#00A8E8", m="#E6007E", y="#F5C400", blend="multiply"),
    "dark": dict(paper="#0E0F12", ink="#F2F0EA", ink2="#A3A39C", ink3="#6E6D68", rule="#26282E",
                 c="#00A8E8", m="#E6007E", y="#F5C400", blend="screen"),
}


def write(name, theme, svg):
    (ASSETS / f"{name}-{theme}.svg").write_text(svg, encoding="utf-8", newline="\n")


def pic(name, alt, width=None, height=None):
    size = f' width="{width}"' if width else ""
    size += f' height="{height}"' if height else ""
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
            f'<img src="assets/{name}-light.svg" alt="{alt}"{size}></picture>')


def crops(th, x0, y0, x1, y1, s=16):
    """Crop marks at the four corners of a box."""
    p = []
    for (x, y, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        p.append(f"M{x} {y + dy * s}V{y}H{x + dx * s}")
    return f'<path d="{"".join(p)}" fill="none" stroke="{th["ink"]}" stroke-width="1" opacity=".55"/>'


def plated(t, size, x, y, th, weight, delay, cls_base="", spread=14):
    """The same text four times: three plates that start apart and converge, then the ink."""
    out = []
    for i, (col, dx, dy) in enumerate(((th["c"], -spread, 0), (th["m"], spread, -spread * 0.5), (th["y"], 0, spread))):
        out.append(
            f'<g class="plate p{i} {cls_base}" style="--dx:{dx}px;--dy:{dy}px;animation-delay:{delay:.2f}s;mix-blend-mode:{th["blend"]}">'
            + text(t, size, x, y, col, weight) + "</g>"
        )
    out.append(f'<g class="ink {cls_base}" style="animation-delay:{delay + 0.95:.2f}s">' + text(t, size, x, y, th["ink"], weight) + "</g>")
    return "".join(out)


PLATE_CSS = (
    f".plate{{opacity:0;animation:plate 1.5s {EASE} forwards}}"
    "@keyframes plate{0%{opacity:0;transform:translate(var(--dx),var(--dy))}15%{opacity:.95}"
    "70%{opacity:.95;transform:translate(0,0)}100%{opacity:0;transform:translate(0,0)}}"
    f".ink{{opacity:0;animation:ink .6s {EASE} forwards}}@keyframes ink{{to{{opacity:1}}}}"
)


# --------------------------------------------------------------------------- hero
def hero(theme):
    th = THEMES[theme]
    H = 560
    b = [f'<rect width="{W}" height="{H}" fill="{th["paper"]}"/>']
    b.append(crops(th, 18, 18, W - 18, H - 18))
    # The rail: who, what and where, set small across the top of the sheet.
    b.append(text("Software developer", 15, 48, 66, th["ink"], "mid"))
    b.append(text("San José, Costa Rica  ·  UTC−6", 15, W - 48, 66, th["ink2"], "plain", "end"))
    b.append(f'<path d="M48 86H{W - 48}" stroke="{th["rule"]}"/>')
    # The name, as large as the sheet allows: Syne is very wide.
    indent = 110
    size = min(150, (W - 96 - indent) * 150 / tw("Pineda", 150, "syne"), (W - 96) * 150 / tw("Keylor", 150, "syne"))
    x1, y1 = 44, 252
    x2, y2 = 44 + indent, 404
    b.append(plated("Keylor", size, x1, y1, th, "syne", 0.15))
    b.append(plated("Pineda", size, x2, y2, th, "syne", 0.45))
    # The lens: a clipped, magnified copy of the second line that glides across it, with a
    # colour fringe at its rim. It passes every ten seconds, after the name has settled.
    r, s = 74, 1.28
    lx0, lx1, ly = x2 + 40, x2 + tw("Pineda", size, "syne") - 40, y2 - 52
    mag = (f'<g transform="scale({s})">'
           f'<g class="lens-in">'
           f'<g style="mix-blend-mode:{th["blend"]}" transform="translate(-3 0)">{text("Pineda", size, x2 - lx0, y2 - ly, th["c"], "syne")}</g>'
           f'<g style="mix-blend-mode:{th["blend"]}" transform="translate(3 0)">{text("Pineda", size, x2 - lx0, y2 - ly, th["m"], "syne")}</g>'
           f'{text("Pineda", size, x2 - lx0, y2 - ly, th["ink"], "syne")}</g></g>')
    b.append(
        f'<clipPath id="lensclip"><circle cx="0" cy="0" r="{r}"/></clipPath>'
        f'<g class="lens" style="--from:{lx0}px;--to:{lx1}px" transform="translate(0 {ly})">'
        f'<g class="lens-x"><circle r="{r}" fill="{th["paper"]}"/>'
        f'<g clip-path="url(#lensclip)">{mag}</g>'
        f'<circle r="{r}" fill="none" stroke="{th["ink"]}" stroke-opacity=".18" stroke-width="1.5"/>'
        f'<circle r="{r - 3}" fill="none" stroke="#FFFFFF" stroke-opacity=".7" stroke-width="2"/>'
        f'</g></g>'
    )
    # The lede and the link line at the foot of the sheet.
    lede = "I build complete products: the database, the API, the interface, and the model that makes them useful."
    for i, ln in enumerate(wrap(lede, 21, 620, "plain")):
        b.append(f'<g class="rise" style="animation-delay:{1.7 + i * 0.08:.2f}s">' + text(ln, 21, 48, 470 + i * 31, th["ink"], "plain") + "</g>")
    b.append(f'<g class="rise" style="animation-delay:1.9s">' + text("keylorpineda.dev  ↗", 17, W - 48, 501, th["ink"], "heavy", "end") + "</g>")
    dist = lx1 - lx0
    style = (
        PLATE_CSS
        + f".rise{{opacity:0;animation:rise .8s {EASE} forwards}}@keyframes rise{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}"
        # The lens: hidden while the name prints, then a slow pass every ten seconds.
        + ".lens{opacity:0;animation:lensfade 10s 2.6s infinite}"
        + "@keyframes lensfade{0%{opacity:0}6%,54%{opacity:1}62%,100%{opacity:0}}"
        + f".lens-x{{animation:lensx 10s 2.6s {EASE} infinite;transform:translateX({lx0}px)}}"
        + f"@keyframes lensx{{0%{{transform:translateX({lx0}px)}}58%,100%{{transform:translateX({lx1}px)}}}}"
        + f".lens-in{{animation:lensin 10s 2.6s {EASE} infinite}}"
        + f"@keyframes lensin{{0%{{transform:translateX(0)}}58%,100%{{transform:translateX(-{dist:.0f}px)}}}}"
        + REDUCED
    )
    write("hero", theme, svg_doc(W, H, "".join(b), "Keylor Pineda, software developer in San José, Costa Rica. I build complete products: the database, the API, the interface, and the model that makes them useful.", style))


# --------------------------------------------------------------------------- links
LINKS = [
    ("portfolio", "Portfolio", "keylorpineda.dev", SITE),
    ("email", "Email", EMAIL, f"mailto:{EMAIL}"),
    ("linkedin", "LinkedIn", "in/keylor-pineda", LINKEDIN),
]


def link_strip(name, label, value, theme):
    th = THEMES[theme]
    w, h = 320, 58
    b = [f'<path d="M0 .5H{w}M0 {h - .5}H{w}" stroke="{th["ink"]}" stroke-opacity=".9"/>']
    b.append(text(label, 12.5, 0, 24, th["ink3"], "mid", tracking=0.4))
    b.append(text(value, 16, 0, 45, th["ink"], "heavy"))
    b.append(text("↗", 18, w - 2, 45, th["ink"], "heavy", "end"))
    write(f"link-{name}", theme, svg_doc(w, h, "".join(b), f"{label}: {value}"))


# --------------------------------------------------------------------------- section label
def label(name, title, number, theme):
    th = THEMES[theme]
    h = 76
    b = []
    b.append(text(number, 15, 0, 50, th["ink3"], "mid"))
    b.append(text(title, 34, 44, 52, th["ink"], "syne"))
    x = 44 + tw(title, 34, "syne") + 22
    b.append(f'<path d="M{fmt(x)} 40H{W}" stroke="{th["rule"]}"/>')
    # Three plate ticks at the end of the rule: the sheet's register marks.
    for i, col in enumerate((th["c"], th["m"], th["y"])):
        b.append(f'<circle cx="{W - 26 + i * 9}" cy="40" r="4.5" fill="{col}" style="mix-blend-mode:{th["blend"]}"/>')
    write(f"label-{name}", theme, svg_doc(W, h, "".join(b), title))


# --------------------------------------------------------------------------- projects
PROJECTS = [
    dict(slug="sgrh", title="SGRH", status="Team · real client",
         line="HR system for a real client. My part: attendance and its face-recognition kiosk.",
         stack="Next.js · React · Supabase · PostgreSQL",
         url="https://github.com/2834kendall/Celulares_Alex_Frontend", code=None),
    dict(slug="colonquest", title="ColonQuest", status="Meta AI Hackathon 2026",
         line="Three months on Costa Rica's minimum wage, while people try to sell you things.",
         stack="Unity · C# · FastAPI · Meta AI",
         url=f"https://github.com/{USER}/ColonQuest", code=None),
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
    dict(slug="superbrunca", title="Super Brunca", status="University",
         line="An Oracle database that keeps selling when a server goes down.",
         stack="Oracle 21c · PL/SQL · Data Guard · RMAN",
         url=f"https://github.com/{USER}/SuperBruncaBD", code=None),
]


def strip(i, p, theme):
    """One project per strip: number, name, one line, stack and status, on a hairline."""
    th = THEMES[theme]
    h = 132
    b = [f'<path d="M0 {h - .5}H{W}" stroke="{th["rule"]}"/>']
    num = f"{i + 1:02d}"
    b.append(text(num, 15, 0, 54, th["ink3"], "mid"))
    # The title prints in register: plates in, then ink.
    b.append(plated(p["title"], 50, 44, 66, th, "syne", 0.1 + i * 0.12, spread=8))
    b.append(text(p["line"], 18, 46, 104, th["ink2"], "plain"))
    # Right column: status pill and stack.
    sw = tw(p["status"], 13, "heavy") + 26
    b.append(f'<rect x="{fmt(W - 2 - sw)}" y="26" width="{fmt(sw)}" height="28" rx="14" fill="none" stroke="{th["ink"]}" stroke-opacity=".8"/>')
    b.append(text(p["status"], 13, W - 2 - sw / 2, 44.5, th["ink"], "heavy", "middle"))
    b.append(text(p["stack"], 14, W - 4, 104, th["ink3"], "mid", "end"))
    b.append(text("↗", 26, W - sw - 24, 50, th["ink"], "heavy", "end"))
    write(f"work-{p['slug']}", theme, svg_doc(W, h, "".join(b), f"{p['title']}: {p['line']}", PLATE_CSS + REDUCED))


# --------------------------------------------------------------------------- colophon
CERTS = [
    ("Oracle", "OCI Certified Architect Associate"),
    ("Oracle", "OCI Certified AI Foundations Associate"),
    ("Google", "Cloud Computing Foundations"),
    ("AWS", "Advanced Generative AI on AWS"),
]
LEARNING = [("AWS", "Cloud architecture"), ("Databricks", "Data engineering at scale"), ("Security", "How systems get attacked")]
CORE = ["TypeScript", "Python", "Java", "C#", "React", "Next.js", "Angular", "React Native", "NestJS", "FastAPI",
        "Spring Boot", "PostgreSQL", "Oracle", "Supabase", "TensorFlow", "Docker", "GitHub Actions"]


def colophon(theme):
    th = THEMES[theme]
    H = 268
    b = [f'<path d="M0 .5H{W}" stroke="{th["ink"]}"/>']
    cols = [(0, "Certified"), (360, "Learning now"), (640, "Core stack")]
    for x, t in cols:
        b.append(text(t, 13, x, 36, th["ink3"], "mid", tracking=0.4))
    for i, (org, name) in enumerate(CERTS):
        y = 72 + i * 52
        b.append(text(name, 16, 0, y, th["ink"], "heavy"))
        b.append(text(org, 13.5, 0, y + 21, th["ink2"], "plain"))
    for i, (t, d) in enumerate(LEARNING):
        y = 72 + i * 52
        b.append(text(t, 16, 360, y, th["ink"], "heavy"))
        b.append(text(d, 13.5, 360, y + 21, th["ink2"], "plain"))
    # The core stack as running text, wrapped in its column.
    line, y = "", 72
    for word in CORE:
        trial = f"{line}  ·  {word}" if line else word
        if tw(trial, 15, "mid") > W - 640 and line:
            b.append(text(line, 15, 640, y, th["ink"], "mid"))
            line, y = word, y + 27
        else:
            line = trial
    if line:
        b.append(text(line, 15, 640, y, th["ink"], "mid"))
    for x in (336, 616):
        b.append(f'<path d="M{x} 20V{H - 20}" stroke="{th["rule"]}"/>')
    write("colophon", theme, svg_doc(W, H, "".join(b), "Certified: " + "; ".join(n for _, n in CERTS) + ". Learning: AWS, Databricks, security."))


# --------------------------------------------------------------------------- sign-off
def signoff(theme):
    th = THEMES[theme]
    H = 220
    b = [f'<rect width="{W}" height="{H}" fill="{th["paper"]}"/>']
    b.append(crops(th, 18, 18, W - 18, H - 18))
    b.append(plated("Let's build something", 46, 48, 106, th, "syne", 0.1, spread=10))
    b.append(text("that really works.", 46, 48, 158, th["ink"], "syne"))
    b.append(text("Write to me  ↗", 17, W - 48, 158, th["ink"], "heavy", "end"))
    write("signoff", theme, svg_doc(W, H, "".join(b), "Let's build something that really works. Write to me.", PLATE_CSS + REDUCED))


# --------------------------------------------------------------------------- README
TOOLBOX = [
    ("Languages", "TypeScript, JavaScript, Python, Java, C#, SQL, Bash"),
    ("Frontend & mobile", "React, Next.js, Angular, React Native, Expo, Vite, Tailwind CSS, TanStack Query, Zod, Unity"),
    ("Backend", "NestJS, Node.js, FastAPI, Spring Boot, GraphQL, Prisma, TypeORM, SQLAlchemy, Pydantic"),
    ("Data & AI", "TensorFlow, Keras, TensorFlow Lite, NumPy, pandas, scikit-learn, Gemini, Meta AI, Cohere, Groq"),
    ("Databases", "PostgreSQL, Oracle, Supabase, MariaDB, SQLite, Neon, Firebase"),
    ("Cloud & DevOps", "Oracle Cloud, Google Cloud, AWS, Docker, GitHub Actions, Vercel, Render, Cloudinary, Linux"),
    ("Quality", "Jest, Vitest, Playwright, pytest, Ruff, uv, pnpm, Git, Postman"),
]


def readme():
    md = [f'<a href="{SITE}">{pic("hero", "Keylor Pineda, software developer in San José, Costa Rica. The portfolio is at keylorpineda.dev", width="100%")}</a>', ""]
    md.append('<p align="center">')
    for name, label_, value, url in LINKS:
        md.append(f'<a href="{url}">{pic("link-" + name, f"{label_}: {value}", width="32%")}</a>')
    md.append("</p>")
    md.append("")
    md.append(pic("label-work", "Selected work", width="100%"))
    md.append("")
    for p in PROJECTS:
        md.append(f'<a href="{p["url"]}">{pic("work-" + p["slug"], p["title"] + ": " + p["line"], width="100%")}</a>')
    md.append("")
    code = [f'[{p["title"]}]({p["code"]})' for p in PROJECTS if p["code"]]
    md.append(f'<sub>Booth and Research Engine open their live demos. Their code: {", ".join(code)}.</sub>')
    md.append("")
    md.append(pic("label-activity", "Activity", width="100%"))
    md.append("")
    md.append(f'<picture><source media="(prefers-color-scheme: dark)" srcset="{RAW}/activity-calendar-dark.svg?v={STAMP}">'
              f'<img src="{RAW}/activity-calendar-light.svg?v={STAMP}" alt="Contribution calendar for the last year, updated every day" width="100%"></picture>')
    md.append("")
    md.append(pic("label-colophon", "Colophon", width="100%"))
    md.append("")
    md.append(f'<a href="{LINKEDIN}/details/certifications/">{pic("colophon", "Certifications, what I am learning, and my core stack", width="100%")}</a>')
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
    md.append(f'<a href="mailto:{EMAIL}">{pic("signoff", "Let us build something that really works. Write to me", width="100%")}</a>')
    md.append("")
    (ROOT / "README.md").write_text("\n".join(md), encoding="utf-8", newline="\n")


def main():
    if ASSETS.exists():
        shutil.rmtree(ASSETS)
    ASSETS.mkdir(parents=True)
    for theme in THEMES:
        hero(theme)
        for name, label_, value, _ in LINKS:
            link_strip(name, label_, value, theme)
        label("work", "Selected work", "01", theme)
        label("activity", "Activity", "02", theme)
        label("colophon", "Colophon", "03", theme)
        for i, p in enumerate(PROJECTS):
            strip(i, p, theme)
        colophon(theme)
        signoff(theme)
    readme()
    sizes = sorted(((f.stat().st_size, f.name) for f in ASSETS.glob("*.svg")), reverse=True)
    print("assets:", len(sizes), "largest:", [(n, f"{s // 1024} KB") for s, n in sizes[:3]])


if __name__ == "__main__":
    main()
