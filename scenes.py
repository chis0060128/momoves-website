"""Hand-drawn SVG scenes: movers loading a truck, and a ute delivery."""
import math

SKIN, SKIN2 = "#d9a066", "#8d5a3b"
NAVY, BLUE, OR, SUN = "#0a2a5c", "#0b4fa8", "#ff8a00", "#ffc21a"


def person(x, fy, face=1, hands=((0, 0), (0, 0)), skin=SKIN, step=12):
    """A mover in Mo Moves orange, feet at (x, fy), arms reaching to hands."""
    hip, sh = fy - 44, fy - 84
    hx = x + 2 * face
    legs = f'<path d="M{x - 3} {hip}L{x - step} {fy}M{x + 3} {hip}L{x + step} {fy}" stroke="{NAVY}" stroke-width="13" stroke-linecap="round" fill="none"/>'
    shoes = f'<ellipse cx="{x - step + 3 * face}" cy="{fy + 2}" rx="9" ry="4.5" fill="#1b1f2a"/><ellipse cx="{x + step + 3 * face}" cy="{fy + 2}" rx="9" ry="4.5" fill="#1b1f2a"/>'
    torso = f'<rect x="{x - 16}" y="{fy - 94}" width="32" height="56" rx="13" fill="{OR}"/><rect x="{x - 16}" y="{fy - 50}" width="32" height="8" fill="{NAVY}" opacity=".85"/>'
    arms = ""
    for i, (tx, ty) in enumerate(hands):
        sx = x + (8 if i else -4) * face
        ex, ey = (sx + tx) / 2 + 4 * face, (sh + ty) / 2 + 12
        arms += f'<path d="M{sx} {sh}Q{ex} {ey} {tx} {ty}" stroke="{skin}" stroke-width="9" stroke-linecap="round" fill="none"/><circle cx="{sx}" cy="{sh + 2}" r="8" fill="{OR}"/>'
    head = (f'<circle cx="{hx}" cy="{fy - 108}" r="14" fill="{skin}"/>'
            f'<path d="M{hx - 14} {fy - 110}a14 14 0 0 1 28 0z" fill="{BLUE}"/>'
            f'<path d="M{hx} {fy - 111}h{17 * face}" stroke="{BLUE}" stroke-width="5" stroke-linecap="round"/>')
    return f'<g>{legs}{shoes}{torso}{head}{arms}</g>'


def box(x, y, w, h, label=False):
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#d9a25f"/><rect x="{x}" y="{y}" width="{w}" height="{h * .18:.1f}" fill="#c98f4c"/>'
         f'<rect x="{x + w / 2 - 4}" y="{y}" width="8" height="{h * .45:.1f}" fill="#f0d29e"/>')
    if label:
        s += f'<rect x="{x + w * .15:.1f}" y="{y + h * .58:.1f}" width="{w * .4:.1f}" height="{h * .16:.1f}" fill="#fff" opacity=".85"/>'
    return s


def wheel(cx, cy, r=27):
    spokes = "".join(f'<line x1="0" y1="0" x2="{r * .42 * math.cos(a):.1f}" y2="{r * .42 * math.sin(a):.1f}"/>' for a in (0, 2.094, 4.189))
    return f'<g transform="translate({cx} {cy})"><circle r="{r}" fill="#0d1626"/><g class="wheel"><circle r="{r * .48:.1f}" fill="#d7deea"/><g stroke="#0d1626" stroke-width="3">{spokes}</g></g></g>'


def sky(w=640, h=420, sunx=560):
    return (f'<rect width="{w}" height="{h}" fill="#4a95f2"/><circle cx="{sunx}" cy="78" r="42" fill="{SUN}"/>'
            f'<g class="cloud" fill="#fff" opacity=".9"><ellipse cx="110" cy="64" rx="44" ry="15"/><ellipse cx="138" cy="52" rx="26" ry="17"/></g>'
            f'<g class="cloud c2" fill="#fff" opacity=".7"><ellipse cx="380" cy="44" rx="34" ry="11"/><ellipse cx="398" cy="36" rx="18" ry="12"/></g>'
            f'<path d="M0 250Q140 200 300 236T640 222V420H0Z" fill="#2f78dc"/>')


def tree(x, y, s=1):
    return (f'<rect x="{x - 4 * s}" y="{y - 40 * s}" width="{8 * s}" height="{40 * s}" fill="#7a5233"/>'
            f'<circle cx="{x}" cy="{y - 58 * s}" r="{26 * s}" fill="#3f9b5a"/><circle cx="{x - 16 * s}" cy="{y - 44 * s}" r="{16 * s}" fill="#358a4e"/><circle cx="{x + 16 * s}" cy="{y - 46 * s}" r="{18 * s}" fill="#4aa866"/>')


def truck_loading(title="Two Mo Moves movers carrying a wrapped sofa up the ramp into the truck"):
    # truck, side on, back door open on the left
    truck = (f'<rect x="300" y="128" width="236" height="178" rx="10" fill="#fff"/>'
             f'<rect x="300" y="128" width="78" height="178" fill="#13233f"/>'  # open back
             + box(308, 236, 30, 30) + box(340, 244, 32, 22) + box(312, 206, 26, 30, True) + box(344, 216, 28, 28)
             + f'<rect x="300" y="128" width="78" height="10" fill="#9aa8bd"/>'
             f'<text x="457" y="196" text-anchor="middle" font-family="Barlow Condensed,Arial Narrow,sans-serif" font-style="italic" font-weight="800" font-size="31" textLength="138" lengthAdjust="spacingAndGlyphs" fill="{BLUE}">MO MOVES</text>'
             f'<text x="457" y="220" text-anchor="middle" font-family="Barlow,Arial,sans-serif" font-weight="700" font-size="13" textLength="132" lengthAdjust="spacingAndGlyphs" fill="{BLUE}">Removalists &amp; Movers</text>'
             f'<rect x="378" y="252" width="158" height="14" fill="{OR}"/>'
             f'<path d="M536 176h56l40 52v78h-96z" fill="{OR}"/><path d="M548 188h40l30 38h-70z" fill="#bfe0ff"/>'
             f'<rect x="292" y="300" width="348" height="16" rx="4" fill="{NAVY}"/>' + wheel(350, 322) + wheel(590, 322))
    ramp = f'<path d="M300 306L176 368" stroke="#9aa8bd" stroke-width="10" stroke-linecap="round"/><path d="M300 312L180 372" stroke="#6f7f98" stroke-width="3"/>'
    # wrapped sofa carried between two movers
    ax, ay, bx, by = 168, 286, 250, 244
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    cx, cy = (ax + bx) / 2 + 4, (ay + by) / 2 - 8
    sofa = (f'<g transform="translate({cx} {cy}) rotate({ang:.1f})">'
            f'<rect x="-50" y="-18" width="100" height="36" rx="11" fill="#8fa3c2"/><rect x="-50" y="-36" width="100" height="24" rx="10" fill="#a6b7d1"/>'
            f'<rect x="-58" y="-28" width="18" height="46" rx="8" fill="#7d92b4"/><rect x="40" y="-28" width="18" height="46" rx="8" fill="#7d92b4"/>'
            f'<rect x="-24" y="-37" width="7" height="56" fill="{OR}"/><rect x="17" y="-37" width="7" height="56" fill="{OR}"/></g>')
    m1 = person(250, 330, -1, ((252, 252), (238, 258)), SKIN2, 10)  # on ramp, walking backwards
    m2 = person(140, 370, 1, ((162, 294), (176, 290)), SKIN)
    stack = box(30, 318, 52, 52) + box(84, 330, 44, 40) + box(36, 270, 44, 48, True)
    return f'''<svg class="scene" viewBox="0 0 640 420" role="img" aria-label="{title}">
{sky()}<rect y="368" width="640" height="52" fill="#9db1cc"/><rect y="364" width="640" height="8" fill="#c7d3e4"/>
{tree(250, 250, .8)}{truck}{ramp}{stack}{m2}{sofa}{m1}</svg>'''


def ute_delivery(title="A Mo Moves mover loading a box onto a ute that already carries a strapped-down fridge"):
    ute = (f'<rect x="150" y="246" width="200" height="58" rx="6" fill="#fff"/><rect x="150" y="238" width="200" height="12" rx="4" fill="#dfe6f0"/>'
           f'<path d="M350 304V206q0-12 12-12h86l42 54h70q16 0 16 16v40z" fill="#fff"/>'
           f'<path d="M364 206h80l34 42h-114z" fill="#bfe0ff"/><rect x="400" y="206" width="6" height="42" fill="#fff"/>'
           f'<rect x="150" y="272" width="426" height="12" fill="{OR}"/>'
           f'<text x="250" y="268" text-anchor="middle" font-family="Barlow Condensed,Arial Narrow,sans-serif" font-style="italic" font-weight="800" font-size="20" fill="{BLUE}">MO MOVES</text>'
           f'<rect x="566" y="262" width="12" height="10" rx="2" fill="#fff6b0"/>'
           f'<rect x="140" y="298" width="446" height="14" rx="4" fill="{NAVY}"/>' + wheel(222, 314, 26) + wheel(500, 314, 26))
    fridge = (f'<rect x="270" y="112" width="62" height="128" rx="6" fill="#f4f7fb" stroke="#a9b8cc" stroke-width="3"/>'
              f'<line x1="270" y1="160" x2="332" y2="160" stroke="#a9b8cc" stroke-width="3"/><rect x="320" y="126" width="5" height="24" rx="2" fill="#a9b8cc"/><rect x="320" y="170" width="5" height="34" rx="2" fill="#a9b8cc"/>'
              f'<path d="M262 240L300 118L340 240" stroke="{OR}" stroke-width="6" fill="none"/>')
    chair = (f'<rect x="176" y="196" width="70" height="44" rx="12" fill="#8fa3c2"/><rect x="180" y="170" width="20" height="60" rx="8" fill="#7d92b4"/>'
             f'<rect x="210" y="190" width="8" height="52" fill="{OR}"/>')
    mover = person(98, 364, 1, ((122, 230), (138, 226)), SKIN)
    carried = box(108, 186, 50, 46, True)
    house = (f'<rect x="470" y="150" width="150" height="120" fill="#f6e7c9"/><path d="M455 156L545 96L635 156z" fill="#c4553b"/>'
             f'<rect x="530" y="200" width="34" height="70" fill="{BLUE}"/><rect x="484" y="176" width="34" height="30" fill="#bfe0ff"/><rect x="580" y="176" width="30" height="30" fill="#bfe0ff"/>')
    return f'''<svg class="scene" viewBox="0 0 640 420" role="img" aria-label="{title}">
{sky(sunx=90)}{house}{tree(40, 330, .9)}<rect y="328" width="640" height="92" fill="#5fb36f"/><rect y="340" width="640" height="80" fill="#9db1cc"/>
{ute}{chair}{fridge}{mover}{carried}</svg>'''


def packing(title="A Mo Moves mover packing and labelling boxes"):
    shelf = f'<rect x="420" y="150" width="160" height="200" fill="#e9eef5"/><rect x="420" y="200" width="160" height="6" fill="#c3cfdf"/><rect x="420" y="270" width="160" height="6" fill="#c3cfdf"/>'
    stack = box(440, 214, 50, 56) + box(500, 224, 60, 46, True) + box(450, 290, 110, 60, True) + box(80, 300, 70, 70, True) + box(150, 314, 60, 56) + box(92, 248, 52, 52)
    table = f'<rect x="230" y="290" width="150" height="12" rx="4" fill="#7a5233"/><rect x="240" y="302" width="10" height="68" fill="#7a5233"/><rect x="360" y="302" width="10" height="68" fill="#7a5233"/>'
    open_box = box(266, 236, 80, 54) + f'<path d="M266 236l-18-22h40l18 22M346 236l18-22h-40l-18 22" fill="#e2b578"/>'
    mover = person(220, 370, 1, ((268, 238), (286, 226)), SKIN2)
    plate = f'<ellipse cx="292" cy="222" rx="18" ry="6" fill="#fff" stroke="#9db1cc" stroke-width="2"/>'
    return f'''<svg class="scene" viewBox="0 0 640 420" role="img" aria-label="{title}">
<rect width="640" height="420" fill="#fdf3dc"/><rect x="40" y="60" width="150" height="110" fill="#bfe0ff" stroke="#fff" stroke-width="10"/>
<rect y="370" width="640" height="50" fill="#d8b98c"/>{shelf}{stack}{table}{open_box}{plate}{mover}</svg>'''
