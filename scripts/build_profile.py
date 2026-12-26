#!/usr/bin/env python3
"""Builds the animated README artwork (assets/*.svg) and README.md.

    pip install fonttools brotli && python3 scripts/build_profile.py

Edit PROJECTS, TOOLS, LEARNING or LINKS below, then re-run. Text becomes vector
outlines (fonts are read from collage.svg), so it renders the same everywhere.
Every element's resting state is its final state, so nothing is hidden when
animation is off or prefers-reduced-motion is set.
"""
import base64, html, io, random, re
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
CREAM, INK, ORANGE = "#F3EEE2", "#141414", "#FF4B1F"
M = 70  # page margin, in 1000-unit-wide poster coordinates

GH = "https://github.com/kapilkurchaniya"
PROJECTS = [  # slug, title, description, url
    ("rx-app", "Rx App", "pediatric clinic prescriptions", "https://drabhinavjain-prescription-app.vercel.app/"),
    ("drishti", "DRISHTI-MPLADS", "public fund anomaly audit", "https://drishti-mplads-ai.vercel.app/"),
    ("hospital-opd", "Hospital OPD", "queues and patient records", "https://govt-hospitall-gadarwara.vercel.app/login"),
    ("curora", "Curora AI", "prescription reading AI", "https://curora-ai.vercel.app/"),
    ("friday", "FRIDAY", "modular AI assistant", GH + "/FRIDAY_THE_ASSITANT"),
    ("krishi-mitra", "KRISHI MITRA", "soil health for farmers", "https://krihi-mitra.vercel.app/"),
    ("invest-mp", "Invest MP 2026", "investor summit portal", "https://invest-mp-53qf.vercel.app/"),
    ("ghss-ashta", "GHSS Ashta", "school portal and CMS", "https://ashta-project.vercel.app/"),
    ("tagore", "Tagore Vidya Niketan", "mobile school portal", "https://tagore-vidya-niketan.vercel.app/"),
    ("redlifeline", "Redlifeline Hub", "NGO community platform", "https://redlifeline.vercel.app/"),
    ("karishma", "Karishma’s Kitchen", "restaurant showcase", "https://karishma-healthy-kitchen.vercel.app/"),
    ("kapil-dev", "Kapil.dev", "developer portfolio", GH + "/Kapil.dev"),
    ("spotlight", "Spotlight Effect 2", "pointer-driven UI experiment", "https://spotlight-effect2.vercel.app/"),
]
TOOLS = [
    ("frontend", ["React", "JavaScript", "HTML", "CSS", "SCSS", "Tailwind"]),
    ("backend", ["Node.js", "Express", "MongoDB", "Redis", "REST", "RAG"]),
    ("workflow", ["Git", "GitHub", "VS Code"]),
]
LEARNING = ["advanced JS", "backend", "system design"]
LINKS = [
    ("Portfolio", "https://www.kapiln.in/"),
    ("GitHub", GH),
    ("LinkedIn", "https://www.linkedin.com/in/kapil-kurchaniya-961589353"),
    ("Freelancer", "https://www.freelancer.in/u/kapilk326"),
    ("Resume", "https://github.com/user-attachments/files/28687642/Kapil_Kurchaniya_Resume.1.1.pdf"),
]

# ---------------------------------------------------------------- text -> paths
_src = (ROOT / "collage.svg").read_text()
FONTS = {n: TTFont(io.BytesIO(base64.b64decode(b)))
         for n, b in zip("dm", re.findall(r"woff2;base64,([^)]+)\)", _src))}


def glyphs(s, font, size, x, y):
    """[(path data, advance x)] for each character, plus the end x."""
    f = FONTS[font]
    gs, cmap, k, out = f.getGlyphSet(), f.getBestCmap(), size / f["head"].unitsPerEm, []
    for ch in s:
        g = gs[cmap[ord(ch)]]
        pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        out.append((pen.getCommands(), x))
        x += g.width * k + (size * .16 if font == "d" and ch == " " else 0)  # Dela's space is very tight
    return out, x


def width(s, font, size):
    return glyphs(s, font, size, 0, 0)[1]


def text(s, font, size, x, y, fill=INK, anchor="start", extra=""):
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(s, font, size)
    d = "".join(p for p, _ in glyphs(s, font, size, x, y)[0])
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def rising(s, size, x, y, fill, delay, uid, step=.06):
    """Headline whose letters rise out of a mask one after another."""
    gl, end = glyphs(s, "d", size, x, y)
    letters = "".join(f'<path d="{d}" class="up" style="animation-delay:{delay + i * step:.2f}s"/>'
                      for i, (d, _) in enumerate(gl) if d)
    return (f'<clipPath id="{uid}"><rect x="{x - 10:.0f}" y="{y - size:.0f}" width="{end - x + 20:.0f}" '
            f'height="{size * 1.12:.0f}"/></clipPath><g clip-path="url(#{uid})" fill="{fill}">{letters}</g>')


# --------------------------------------------------------------------- pieces
CSS = """
.c{transform-box:fill-box;transform-origin:center}
.l{transform-box:fill-box;transform-origin:left center}
.bt{transform-box:fill-box;transform-origin:center bottom}
@keyframes up{from{transform:translateY(130%)}}
.up{transform-box:fill-box;animation:up .8s cubic-bezier(.2,.9,.2,1) both}
@keyframes fade{from{opacity:0;transform:translateY(14px)}}
.fade{animation:fade .7s ease-out both}
@keyframes growx{from{transform:scaleX(0)}}
.growx{animation:growx .9s cubic-bezier(.7,0,.2,1) both}
@keyframes drift{to{transform:translateX(-500px)}}
.drift{animation:drift 40s linear infinite}
.drift.back{animation-duration:26s;animation-direction:reverse}
"""


def svg(name, w, h, bg, body, css="", title=""):
    css = re.sub(r"\s*\n\s*", "", CSS + css)
    # preserveAspectRatio=none lets neighbouring images meet without hairline gaps
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'preserveAspectRatio="none" role="img"><title>{html.escape(title)}</title><style>{css}'
        f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
        f'<rect width="{w}" height="{h}" fill="{bg}"/>{body}</svg>\n')


def torn(y, h, fill, seed, back=None):
    """Torn-paper edge that drifts sideways; repeats every 500 units so it loops."""
    def layer(col, sd, dy, cls):
        rnd = random.Random(sd)
        one = [rnd.randint(-17, 17) for _ in range(20)]
        pts = " ".join(f"L{i * 25} {y + dy + one[i % 20]}" for i in range(61))
        return f'<path class="{cls}" d="M0 {h + 2}{pts}L1500 {h + 2}Z" fill="{col}"/>'
    return (layer(back, seed + 50, -14, "drift back") if back else "") + layer(fill, seed, 0, "drift")


# ----------------------------------------------------------------------- hero
def hero():
    cx, cy = 872, 192
    line = "> turning ideas into realtime apps"
    n, tw = len(line), width(line, "m", 32)
    rings = "".join(f'<circle class="c ring" cx="{cx}" cy="{cy}" r="190" style="animation-delay:-{i * 1.25}s"/>'
                    for i in range(4))
    body = (
        f'<g fill="none" stroke="{ORANGE}" stroke-width="3">{rings}</g>'
        f'<rect class="bt bar" width="28" height="620" fill="{ORANGE}"/>'
        f'<g class="fade">{text("full stack developer", "m", 32, M, 92)}</g>'
        + rising("KAPIL", 170, M - 4, 252, INK, .15, "k")
        + rising("KURCHANIYA", 96, M - 2, 366, ORANGE, .5, "n", .05)
        + text(line, "m", 32, M, 446)
        + f'<rect class="type" x="{M}" y="414" width="{tw + 30:.0f}" height="46" fill="{CREAM}" '
          f'style="transform:translateX({tw + 40:.0f}px)" opacity="0"/>'
        + f'<g class="caret"><rect class="blink" x="{M + tw + 8:.0f}" y="418" width="17" height="34" fill="{INK}"/></g>'
        + f'<g class="fade" style="animation-delay:1.2s">'
        + text("B.Tech IT · Oriental Institute of Science and Technology", "m", 24, M, 506) + "</g>"
        + f'<g class="pop c"><circle cx="{cx}" cy="{cy}" r="60" fill="{ORANGE}"/>'
        + text("<", "d", 44, cx - 33, cy + 16, CREAM, "middle", 'class="bl"')
        + text("/", "d", 44, cx, cy + 16, CREAM, "middle")
        + text(">", "d", 44, cx + 33, cy + 16, CREAM, "middle", 'class="br"') + "</g>"
        + "".join(f'<g class="orbit" style="transform-origin:{cx}px {cy}px;animation-duration:{d}s;animation-delay:-{o}s">'
                  f'<circle cx="{cx + r}" cy="{cy}" r="{s}" fill="{c}"/></g>'
                  for r, s, d, o, c in [(84, 7, 7, 0, INK), (84, 5, 7, 3.5, ORANGE), (108, 5, 11, 2, INK)])
        + torn(575, 620, INK, 3, ORANGE))
    css = f"""
@keyframes ring{{from{{transform:scale(.3);opacity:.9}}to{{transform:scale(1);opacity:0}}}}
.ring{{opacity:.25;animation:ring 5s linear infinite}}
@keyframes bar{{from{{transform:scaleY(0)}}}}
.bar{{animation:bar 1s cubic-bezier(.7,0,.2,1) both}}
@keyframes type{{0%{{transform:translateX(0);opacity:1}}28%,100%{{transform:translateX({tw:.1f}px);opacity:1}}}}
.type{{animation:type 12s steps({n}) infinite}}
@keyframes caret{{0%{{transform:translateX(-{tw:.1f}px)}}28%,100%{{transform:none}}}}
.caret{{animation:caret 12s steps({n}) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes pop{{from{{transform:scale(0)}}}}
.pop{{animation:pop .8s cubic-bezier(.3,1.6,.5,1) .5s both}}
@keyframes bl{{50%{{transform:translateX(-5px)}}}}
@keyframes br{{50%{{transform:translateX(5px)}}}}
.bl{{animation:bl 2.4s ease-in-out infinite}}
.br{{animation:br 2.4s ease-in-out infinite}}
@keyframes orbit{{to{{transform:rotate(360deg)}}}}
.orbit{{animation:orbit 7s linear infinite}}
"""
    svg("hero", 1000, 620, CREAM, body, css, "Kapil Kurchaniya, full stack developer")


def projects_heading():
    body = (rising("THINGS I BUILT", 56, M, 82, CREAM, .3, "t", .04)
            + f'<g class="fade" style="animation-delay:.9s">'
            + text(f"{len(PROJECTS)} projects", "m", 26, 1000 - M, 80, CREAM, "end") + "</g>"
            + f'<rect class="growx l" x="{M}" y="112" width="{1000 - 2 * M}" height="4" fill="{ORANGE}" style="animation-delay:.6s"/>'
            + f'<rect class="run" x="{M}" y="112" width="90" height="4" fill="{CREAM}" opacity="0"/>')
    css = f"""@keyframes run{{0%{{transform:none;opacity:1}}40%{{transform:translateX({1000 - 2 * M - 90}px);opacity:1}}
41%,100%{{transform:translateX({1000 - 2 * M - 90}px);opacity:0}}}}
.run{{animation:run 7s ease-in-out 2s infinite}}"""
    svg("projects", 1000, 144, INK, body, css, "Things I built")


# ---------------------------------------------------- project icons (64x64 box)
S = f'fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"'
O = S.replace(INK, ORANGE)
DRAW = """@keyframes draw{0%{stroke-dashoffset:100}45%,85%{stroke-dashoffset:0}100%{stroke-dashoffset:-100}}
.draw{stroke-dasharray:100;animation:draw 5s ease-in-out infinite}"""


def bars(hs, x0=6, gap=13, w=8, hot=None, cls="", base=60):
    return "".join(f'<rect class="{cls}" x="{x0 + i * gap}" y="{base - h}" width="{w}" height="{h}" '
                   f'fill="{ORANGE if i == hot else INK}" style="animation-delay:-{i * .37:.2f}s"/>'
                   for i, h in enumerate(hs))


_dots = "".join(f'<circle cx="{8 + 12 * i}" cy="{8 + 12 * j}" r="3"/>' for i in range(5) for j in range(5))
ICONS = {
    "rx-app": (f'<rect x="10" y="4" width="44" height="56" rx="4" {S}/><path d="M32 12v16M24 20h16" {O} class="c beat"/>'
               f'<path d="M20 38h24" pathLength="100" class="draw" {S}/><path d="M20 49h16" pathLength="100" class="draw" style="animation-delay:.4s" {S}/>',
               DRAW + "@keyframes beat{50%{transform:scale(1.25)}}.beat{animation:beat 1.8s ease-in-out infinite}"),
    "drishti": (bars([22, 34, 54, 28, 38], hot=2) + f'<path class="scan" d="M4 2V62" {O}/>',
                "@keyframes scan{50%{transform:translateX(58px)}}.scan{animation:scan 4s ease-in-out infinite}"),
    "hospital-opd": (f'<path d="M2 54H62" {S}/><g class="q">' + "".join(
        f'<g><circle cx="{x}" cy="26" r="6" fill="{c}"/><path d="M{x - 8} 46v-4a8 8 0 0 1 16 0v4z" fill="{c}"/></g>'
        for x, c in [(12, ORANGE), (32, INK), (52, INK)]) + "</g>",
        "@keyframes q{0%,60%{transform:none;opacity:1}75%{transform:translateX(-14px);opacity:0}76%{transform:translateX(14px);opacity:0}90%{transform:none;opacity:1}}.q{animation:q 4s ease-in-out infinite}"),
    "curora": (f'<path d="M4 16V4h12M48 4h12v12M60 48v12H48M16 60H4V48" {S}/><path d="M18 22h28M18 32h20M18 42h24" {S}/><path class="sc" d="M6 10H58" {O}/>',
               "@keyframes sc{50%{transform:translateY(44px)}}.sc{animation:sc 3.4s ease-in-out infinite}"),
    "friday": ("".join(f'<rect class="c wv" x="{4 + i * 12}" y="{32 - h / 2}" width="7" height="{h}" rx="3.5" fill="{ORANGE if i == 2 else INK}" style="animation-delay:-{d}s"/>'
                       for i, (h, d) in enumerate([(24, 0), (42, .5), (58, .2), (38, .8), (20, .35)])),
               "@keyframes wv{50%{transform:scaleY(.35)}}.wv{animation:wv 1.2s ease-in-out infinite}"),
    "krishi-mitra": (f'<path d="M8 60H56" {S}/><g class="bt sway"><path d="M32 60V26" {S}/>'
                     f'<path d="M32 34C14 34 10 22 10 12C26 12 32 22 32 34Z" fill="{INK}"/>'
                     f'<path d="M32 26C32 12 42 4 56 4C56 20 46 26 32 26Z" fill="{ORANGE}"/></g>',
                     "@keyframes sway{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(6deg)}}.sway{animation:sway 4s ease-in-out infinite}"),
    "invest-mp": (f'<path d="M4 4V60H62" {S}/><path d="M14 48L28 34L38 42L58 14" pathLength="100" class="draw" {O}/><path d="M46 12H59V25" {O}/>', DRAW),
    "ghss-ashta": (f'<path d="M6 60V36L32 22L58 36V60Z" {S}/><path d="M26 60V46H38V60" {S}/><path d="M32 22V2" {S}/>'
                   f'<path class="l flag" d="M33 2H52L46 8L52 14H33Z" fill="{ORANGE}"/>',
                   "@keyframes flag{50%{transform:scaleX(.65) skewY(6deg)}}.flag{animation:flag 1.8s ease-in-out infinite}"),
    "tagore": (f'<clipPath id="p"><rect x="18" y="12" width="28" height="38"/></clipPath><rect x="14" y="2" width="36" height="60" rx="6" {S}/>'
               f'<g clip-path="url(#p)"><g class="feed">' + "".join(
                   f'<rect x="20" y="{14 + i * 13}" width="24" height="8" fill="{ORANGE if i % 3 == 0 else INK}"/>' for i in range(7)) + "</g></g>",
               "@keyframes feed{0%,20%{transform:none}45%,60%{transform:translateY(-13px)}80%{transform:translateY(-26px)}100%{transform:translateY(-39px)}}.feed{animation:feed 5s ease-in-out infinite}"),
    "redlifeline": (f'<path d="M2 34H16L24 12L36 54L44 34H62" stroke-opacity=".2" {S}/><path d="M2 34H16L24 12L36 54L44 34H62" pathLength="100" class="pulse" {O}/>',
                    "@keyframes pulse{0%{stroke-dashoffset:100}60%{stroke-dashoffset:0}100%{stroke-dashoffset:-100}}.pulse{stroke-dasharray:100;animation:pulse 2.6s linear infinite}"),
    "karishma": (f'<path d="M4 36H60C60 50 48 60 32 60S4 50 4 36Z" fill="{INK}"/>' + "".join(
        f'<path class="st" d="M{x} 28q-6-6 0-12t0-12" {O} style="animation-delay:-{i * .8}s"/>' for i, x in enumerate((18, 32, 46))),
        "@keyframes st{0%{transform:translateY(8px);opacity:0}50%{opacity:1}100%{transform:translateY(-6px);opacity:0}}.st{animation:st 2.4s linear infinite}"),
    "kapil-dev": (f'<path class="kl" d="M20 14L4 32L20 50" {S}/><path d="M38 8L26 56" {O}/><path class="kr" d="M44 14L60 32L44 50" {S}/>',
                  "@keyframes kl{50%{transform:translateX(5px)}}@keyframes kr{50%{transform:translateX(-5px)}}.kl{animation:kl 2s ease-in-out infinite}.kr{animation:kr 2s ease-in-out infinite}"),
    "spotlight": (f'<g fill="{INK}">{_dots}</g><g class="sp"><circle cx="32" cy="32" r="17" fill="{ORANGE}" fill-opacity=".85"/><circle cx="32" cy="32" r="17" {S}/></g>',
                  "@keyframes sp{0%,100%{transform:translate(-14px,-12px)}25%{transform:translate(14px,-6px)}50%{transform:translate(10px,14px)}75%{transform:translate(-12px,10px)}}.sp{animation:sp 7s ease-in-out infinite}"),
    "all-repos": ("".join(f'<rect class="c tile" x="{4 + 30 * (i % 2)}" y="{4 + 30 * (i // 2)}" width="25" height="25" fill="{INK if i != 1 else CREAM}" style="animation-delay:{d * .3}s"/>'
                          for i, d in enumerate([0, 1, 3, 2])),
                  "@keyframes tile{0%,60%,100%{transform:none}30%{transform:scale(.6) rotate(90deg)}}.tile{animation:tile 4s ease-in-out infinite}"),
}


def card(i, slug, title, desc, last=False):
    w, h, x = 420, 166, (M if i % 2 == 0 else 10)
    delay = .5 + (i // 2) * .16 + (i % 2) * .08
    icon, css = ICONS[slug]
    face = ORANGE if last else CREAM
    label = "more" if last else f"{i + 1:02d}"
    arrow = f"M{x + w - 34} 144L{x + w - 20} 130M{x + w - 31} 130H{x + w - 20}V141"
    body = (f'<clipPath id="b"><rect x="{x}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#b)"><g class="in">'
            f'<rect x="{x}" width="{w}" height="{h}" fill="{face}"/>'
            + text(label, "m", 22, x + 32, 42)
            + f'<g transform="translate({x + w - 84} 17)">{icon}</g>'
            + text(title, "d", 28, x + 31, 114) + text(desc, "m", 19, x + 32, 143)
            + f'<path class="arrow" d="{arrow}" {S.replace("width=" + chr(34) + "4", "width=" + chr(34) + "3.5")}/></g>'
            f'<rect class="l nudge" x="{x}" width="10" height="{h}" fill="{CREAM if last else ORANGE}" style="animation-delay:{3 + i * .45:.2f}s"/>'
            f'<rect class="wipe" x="{x}" width="{w}" height="{h}" fill="{ORANGE}" opacity="0"/></g>')
    css += f"""
@keyframes in{{0%,49%{{opacity:0}}50%,100%{{opacity:1}}}}
.in{{animation:in 1.1s linear {delay:.2f}s both}}
@keyframes wipe{{0%{{transform:translateX(-101%);opacity:1}}50%{{transform:none;opacity:1}}100%{{transform:translateX(101%);opacity:1}}}}
.wipe{{transform-box:fill-box;animation:wipe 1.1s cubic-bezier(.7,0,.3,1) {delay:.2f}s backwards}}
@keyframes nudge{{0%,12%,100%{{transform:none}}6%{{transform:scaleX(2)}}}}
.nudge{{animation:nudge 7s ease-in-out infinite}}
@keyframes arrow{{0%,70%,100%{{transform:none}}85%{{transform:translate(5px,-5px)}}}}
.arrow{{animation:arrow 3s ease-in-out infinite}}"""
    svg(f"card-{slug}", 500, 186, INK, body, css, title)


# -------------------------------------------------------------------- toolbox
def toolbox():
    body, y, n = [torn(36, 480, ORANGE, 11, CREAM)], 206, 0
    body.append(rising("TOOLBOX", 56, M, 142, INK, .3, "t", .06))
    for label, tools in TOOLS:
        body.append(text(label, "m", 22, M, y + 34))
        x = M + 142
        for t in tools:
            w = width(t, "m", 23) + 27
            body.append(
                f'<g class="fade" style="animation-delay:{.5 + n * .06:.2f}s"><rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="52" fill="none" stroke="{INK}" stroke-width="3"/>'
                f'<g class="hop" style="animation-delay:{2 + n * .3:.1f}s"><rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="52" fill="{CREAM}" class="lit" style="animation-delay:{2 + n * .3:.1f}s" opacity="0"/>'
                + text(t, "m", 23, x + w / 2, y + 34, INK, "middle") + "</g></g>")
            x += w + 10
            n += 1
        assert x - 10 <= 1000 - M + 1, (label, x)
        y += 76
    cyc = n * .3 + 1.5
    css = f"""
@keyframes hop{{0%,16%,100%{{transform:none}}8%{{transform:translateY(-7px)}}}}
.hop{{animation:hop {cyc:.1f}s ease-in-out infinite}}
@keyframes lit{{0%,18%,100%{{opacity:0}}5%,12%{{opacity:1}}}}
.lit{{animation:lit {cyc:.1f}s ease-in-out infinite}}"""
    svg("toolbox", 1000, 460, INK, "".join(body), css, "Toolbox")


def learning():
    body = [torn(36, 170, CREAM, 23, INK), text("now learning:", "m", 26, M, 124)]
    x = M + width("now learning: ", "m", 26)
    for i, t in enumerate(LEARNING):
        w = width(t, "m", 26)
        body.append(text(t, "m", 26, x, 124)
                    + f'<rect x="{x:.0f}" y="138" width="{w:.0f}" height="4" fill="{INK}" opacity=".15"/>'
                    + f'<rect class="l prog" x="{x:.0f}" y="138" width="{w:.0f}" height="4" fill="{ORANGE}" style="animation-delay:{i * 1.2:.1f}s"/>')
        x += w + 40
    svg("learning", 1000, 170, ORANGE, "".join(body),
        "@keyframes prog{0%{transform:scaleX(0)}30%,90%{transform:none;opacity:1}100%{transform:none;opacity:0}}.prog{animation:prog 7s cubic-bezier(.6,0,.2,1) infinite backwards}",
        "Now learning")


def link(i, name):
    first, last = i == 0, i == len(LINKS) - 1
    w, x = 172 + (M if first or last else 0), (M if first else 0) + (0 if first else 6)
    bw = 172 - (6 if first or last else 12)
    d = i * .5
    body = (f'<g class="fade" style="animation-delay:{.4 + i * .1:.1f}s"><rect x="{x}" y="22" width="{bw}" height="60" fill="{INK}"/>'
            f'<rect class="l fill" x="{x}" y="76" width="{bw}" height="6" fill="{ORANGE}" style="animation-delay:{d}s"/>'
            + text(name, "m", 23, x + bw / 2, 58, CREAM, "middle") + "</g>")
    svg(f"link-{name.lower()}", w, 126, CREAM, body,
        "@keyframes fill{0%{transform:scaleX(0)}30%,100%{transform:none}}.fill{animation:fill 5s cubic-bezier(.6,0,.2,1) infinite backwards}", name)
    return w / 10


def readme(link_widths):
    def img(name, w, alt):
        return f'<img src="assets/{name}.svg" align="top" width="{w:g}%" alt="{html.escape(alt)}"/>'

    def a(url, inner):
        return f'<a href="{html.escape(url)}">{inner}</a>'
    cards = [a(u, img(f"card-{s}", 50, f"{t}: {d}")) for s, t, d, u in PROJECTS]
    if len(cards) % 2:
        cards.append(a(GH + "?tab=repositories", img("card-all-repos", 50, "All repositories on GitHub")))
    rows = ["".join(cards[i:i + 2]) for i in range(0, len(cards), 2)]
    tools = "; ".join(f"{k}: {', '.join(v)}" for k, v in TOOLS)
    parts = [a("https://www.kapiln.in/", img("hero", 100, "Kapil Kurchaniya, full stack developer. Turning ideas into realtime apps. B.Tech IT, Oriental Institute of Science and Technology.")),
             img("projects", 100, f"Things I built: {len(PROJECTS)} projects"), *rows,
             img("toolbox", 100, f"Toolbox. {tools}"), img("learning", 100, "Now learning: " + ", ".join(LEARNING)),
             "".join(a(u, img(f"link-{n.lower()}", w, n)) for (n, u), w in zip(LINKS, link_widths))]
    # Images on one row must have no whitespace between them or they wrap.
    (ROOT / "README.md").write_text("<!-- Generated by scripts/build_profile.py -->\n<p align=\"center\">\n" + "\n".join(parts) + "\n</p>\n")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hero()
    projects_heading()
    for i, (slug, title, desc, _) in enumerate(PROJECTS):
        card(i, slug, title, desc)
    if len(PROJECTS) % 2:
        card(len(PROJECTS), "all-repos", "All repositories", "everything else on GitHub", last=True)
    toolbox()
    learning()
    readme([link(i, n) for i, (n, _) in enumerate(LINKS)])
