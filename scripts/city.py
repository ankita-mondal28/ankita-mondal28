# Draws the header and the contribution city. Run from the repo root.
import base64, os, re, urllib.request

USER = "ankita-mondal28"
FONT = "https://cdn.jsdelivr.net/npm/@fontsource/nunito@5.1.0/files/nunito-latin-{}-normal.woff2"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER})
    return urllib.request.urlopen(req, timeout=30).read()


def font_css():
    css = ""
    for weight in (600, 800):
        data = base64.b64encode(get(FONT.format(weight))).decode()
        css += ("@font-face{font-family:N;font-weight:%d;"
                "src:url(data:font/woff2;base64,%s)}" % (weight, data))
    return css + "text{font-family:N,'Nunito',sans-serif}"


def contributions():
    html = get(f"https://github.com/users/{USER}/contributions").decode()
    counts = {}
    for cell, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)', html):
        first = text.split()[0].replace(",", "")
        counts[cell] = int(first) if first.isdigit() else 0
    days = []
    for tag in re.findall(r"<td[^>]*data-date[^>]*>", html):
        date = re.search(r'data-date="([^"]+)"', tag).group(1)
        cell = re.search(r'id="([^"]+)"', tag).group(1)
        days.append((date, counts.get(cell, 0)))
    if not days:
        raise SystemExit("No contribution data found, keeping the old city")
    return sorted(days)


BASE = "#a83f49"  # the one colour used everywhere
CREAM = "#fff1e8"
SOFT = "#ffd3c2"

PROJECTS = {
    "askance": ("Askance", "Gives suspicious messages", "a second look"),
    "interviewiq": ("InterviewIQ", "Mock interviews", "with AI"),
    "planr": ("Planr", "An AI planner for", "your study week"),
    "aether": ("Aether", "Weather with a map", "and charts"),
    "finops": ("Green FinOps", "A dashboard for", "greener cloud spend"),
    "heart": ("Heart Classifier", "Predicts heart disease", "from health data"),
}


def page(width, height, body, css):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">
<style>{css}</style>
<rect width="{width}" height="{height}" rx="32" fill="{BASE}"/>
{body}
</svg>'''


def text(x, y, size, words, colour=CREAM, weight=600):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{colour}">{words}</text>'


def header(css):
    body = ('<path d="M660 240a90 90 0 0 1 180 0z" fill="#ffc2a1"/>'
            + text(52, 112, 66, "hi, I’m Ankita", weight=800)
            + text(54, 164, 28, "I build web things, often with a little AI inside.", SOFT))
    return page(900, 240, body, css)


def card(name, line1, line2, css):
    body = (text(32, 66, 40, name, weight=800)
            + text(32, 112, 28, line1, SOFT)
            + text(32, 148, 28, line2, SOFT))
    return page(440, 180, body, css)


def tree(x, y):
    return (f'<path d="M{x-1.5:.1f} {y-9:.1f}h3v9h-3z" fill="#5e1f2a"/>'
            f'<path d="M{x:.1f} {y-26:.1f}l7 19h-14z" fill="#e8928a"/>')


def lamp(x, y):
    return (f'<path d="M{x-1:.1f} {y-18:.1f}h2v18h-2z" fill="#5e1f2a"/>'
            f'<circle cx="{x:.1f}" cy="{y-20:.1f}" r="7" fill="#ffd9a8" opacity=".3"/>'
            f'<circle cx="{x:.1f}" cy="{y-20:.1f}" r="3" fill="#fff1c9"/>')


def shade(colour, factor):
    return "#" + "".join(f"{int(int(colour[i:i+2], 16) * factor):02x}" for i in (1, 3, 5))


def city(css):
    days = contributions()
    # GitHub weeks start on Sunday
    from datetime import date
    start = date.fromisoformat(days[0][0])
    offset = (start.weekday() + 1) % 7
    peak = max(c for _, c in days) or 1
    blocks = []
    for i, (_, count) in enumerate(days):
        week, day = divmod(i + offset, 7)
        blocks.append((week + day, week, day, count))

    body = ""
    for _, week, day, count in sorted(blocks):
        x = 118 + (week - day) * 13.4
        y = 92 + (week + day) * 6
        h = 4 if count == 0 else 14 + 96 * (count / peak) ** .5
        if count == 0:
            top = "#8c323d"
        else:
            # busier days are lighter
            level = min(3, int((count / peak) ** .5 * 4))
            top = ["#f08a80", "#ffa68f", "#ffc4a6", "#ffe3cc"][level]
        t = y - h
        body += (f'<path d="M{x-12.4:.1f} {t:.1f}l12.4 5.6v{h:.1f}l-12.4-5.6z" fill="{shade(top, .82)}"/>'
                 f'<path d="M{x:.1f} {t+5.6:.1f}l12.4-5.6v{h:.1f}l-12.4 5.6z" fill="{shade(top, .68)}"/>'
                 f'<path d="M{x:.1f} {t-5.6:.1f}l12.4 5.6-12.4 5.6-12.4-5.6z" fill="{top}"/>')
        if count == 0:
            pick = (week * 5 + day * 3) % 17
            if pick == 0 and week % 2:
                body += tree(x, y)
            elif pick == 0:
                body += lamp(x, y)
        if h > 30:
            body += f'<path d="M{x-8:.1f} {t+12:.1f}l4 1.8v5l-4-1.8z" fill="#fff1c9"/>'

    total = sum(c for _, c in days)
    active = sum(1 for _, c in days if c)
    body += (text(44, 390, 56, f"{total:,}", weight=800)
             + text(46, 428, 26, f"contributions, {active} days with lights on", SOFT))
    return page(900, 460, body, css)


if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    css = font_css()
    drawings = {"header": header(css), "city": city(css)}
    for key, lines in PROJECTS.items():
        drawings[key] = card(*lines, css)
    for name, svg in drawings.items():
        with open(f"assets/{name}.svg", "w", encoding="utf-8") as f:
            f.write(svg)
