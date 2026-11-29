"""Render the make.fun news-image-20261129 entry: one-page newspaper,
"THE WORLD IN ONE DAY - Sunday 29 November 2026", 38 dated stories,
navy + gold identity. Drawn from scratch with PIL; no network, no files
read at render time. Written for the MUSE BOUNTY MASTER v2.0 rebuild
(Engine 15 brief, Engine 14 leaderboard research).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---- palette: navy + gold on newspaper cream ----
NAVY = (14, 42, 71)
NAVY2 = (18, 57, 91)
NAVY3 = (24, 74, 110)
GOLD = (201, 162, 39)
GOLD_D = (150, 118, 20)
GOLD_L = (233, 201, 96)
CREAM = (246, 241, 227)
PAPER = (250, 247, 238)
CARD = (255, 255, 255)
INK = (22, 22, 22)
GRAY = (96, 96, 96)
RED = (163, 30, 34)
RED_L = (196, 64, 64)
GREEN = (30, 122, 52)
AMBER = (176, 124, 12)
PURPLE = (106, 76, 147)
WHITE = (255, 255, 255)
SKY = (178, 208, 226)
SKY_D = (140, 175, 205)
SEA = (38, 84, 124)
TEAL = (46, 125, 128)

FD = "/usr/share/fonts/truetype/dejavu/"


def F(name, size):
    return ImageFont.truetype(FD + name, size)


def SERIF_B(s):
    return F("DejaVuSerif-Bold.ttf", s)


def SERIF(s):
    return F("DejaVuSerif.ttf", s)


def SANS(s):
    return F("DejaVuSans.ttf", s)


def SANS_B(s):
    return F("DejaVuSans-Bold.ttf", s)


# ---- text helpers ----
def wrap(d, text, fnt, max_w):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, x, y, text, fnt, max_w, fill, leading=None, max_lines=None):
    lines = wrap(d, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    lh = leading or int(fnt.size * 1.22)
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=fnt, fill=fill)
    return y + len(lines) * lh


BADGE_COLORS = {
    "CONFIRMED": GREEN,
    "OFFICIAL": NAVY,
    "REPORTED": AMBER,
    "CLAIM": RED,
    "VOTING": PURPLE,
    "SCHEDULED": (90, 90, 90),
}


def badge(d, x, y, label, h=13):
    f = SANS_B(9)
    w = int(d.textlength(label, font=f)) + 10
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=BADGE_COLORS[label])
    d.text((x + 5, y + 1), label, font=f, fill=WHITE)
    return w


def card_frame(d, x, y, w, h, outline=(200, 192, 170)):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=outline, width=1)


def scene_clip(d, x, y, w, h):
    """Paint a sky band + ground band base for a drawn scene."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=(226, 216, 188))


# ---- story data (facts verified 29 Nov 2026; see README) ----
STATS = [
    ("38.7M", "Spaniards vote today"),
    ("7,434,677", "yes votes, Taiwan referendum"),
    ("350 · 176", "seats in Spain; majority"),
    ("162", "drones over Ukraine"),
    ("34", "dead in El Niño floods"),
    ("5.0", "magnitude, LA quake"),
]

CHIPS = [
    ("EUROPE 14", NAVY), ("MIDDLE EAST 4", RED), ("EAST ASIA 3", TEAL),
    ("S. ASIA 4", (122, 90, 20)), ("SE ASIA 1", (46, 125, 90)),
    ("OCEANIA 3", (90, 90, 140)), ("N. AMERICA 1", (90, 60, 110)),
    ("LATIN AM. 6", (170, 90, 30)), ("AFRICA 1", (110, 90, 60)),
    ("N. ASIA 1", (60, 110, 130)),
]

UTC_LINE = ("SUNDAY IN UTC  ·  00:30 Taiwan final count in  ·  08:00 Spain polls open"
            "  ·  14:00 Davis Cup final  ·  15:47 Cygnus lifts off"
            "  ·  16:00 Qatar GP  ·  19:00 Spain polls close")

LEADS = [
    dict(num=1, kicker="MADRID · ELECTION", badge="VOTING", scene="spain",
         stat="350 SEATS · POLLS TO 20:00",
         headline="Spain votes in a snap election the far right may decide",
         body=("38.7M voters choose 350 seats; 176 make a majority. "
               "Sánchez called the vote after parliament blocked his housing "
               "plan. Polls: PP 31.5%, PSOE 29%, Vox 18%."),
         why="Vox as kingmaker pulls Spain right.",
         source="EL PAÍS · REUTERS"),
    dict(num=2, kicker="STRAIT OF HORMUZ · WAR", badge="CLAIM", scene="hormuz",
         stat="TWO TANKERS · CLAIM",
         headline="Iran says two more tankers struck mines off Hormuz",
         body=("The Revolutionary Guard says two tankers hit mines near Khasab; "
               "one burns east of the strait. The ships are unnamed; "
               "Washington calls it a fabrication."),
         why="War would shut the Gulf's oil route.",
         source="IRGC · REUTERS"),
    dict(num=3, kicker="TAIPEI · ELECTION", badge="CONFIRMED", scene="taiwan",
         stat="KMT 11 · DPP 10",
         headline="Final count: KMT keeps Taipei, DPP doubles its map",
         body=("Final tally: KMT 11 of 22 posts, DPP 10, one independent. "
               "Chiang holds Taipei with 53.7%; the DPP flips Taichung. The nuclear "
               "referendum passes 7,434,677 to 4,557,768."),
         why="Taipei stays blue; the DPP's map doubles.",
         source="CEC FINAL TALLY · TAIPEI TIMES"),
]

SMALLS = [
    dict(num=4, kicker="KYIV · WAR", badge="OFFICIAL", scene="kyiv",
         headline="Ukraine counts 162 drones in the night barrage",
         body=("Kyiv says 141 of 162 downed; 10 killed, seven in Nizhyn. "
               "Moscow claims 1,246 downed."),
         source="AP · UKRAINE AF"),
    dict(num=5, kicker="MELBOURNE · ELECTION", badge="REPORTED", scene="victoria",
         headline="Coalition wins Victoria; Wilson, 36, to be premier",
         body=("Coalition ahead in 58 seats, ending 12 years of Labor rule. "
               "Jess Wilson set to be premier."),
         source="ABC · AAP"),
    dict(num=6, kicker="JERUSALEM · POLITICS", badge="REPORTED", scene="netanyahu",
         headline="Netanyahu offers Eisenkot the first turn as PM",
         body=("PM proposes a rotation; his rival would serve first. They met "
               "Sunday; no progress announced."),
         source="REUTERS · BBC"),
    dict(num=7, kicker="LOS ANGELES · QUAKE", badge="CONFIRMED", scene="la",
         headline="M5.0 quake rattles Los Angeles, 40 aftershocks",
         body=("Off Manhattan Beach; 40+ aftershocks followed into Sunday. "
               "No injuries or major damage."),
         source="USGS · CNN"),
    dict(num=8, kicker="BERN · REFERENDUM", badge="VOTING", scene="swiss",
         headline="Swiss vote on pensions, fireworks and taxes",
         body=("Four questions: a VAT rise for pensions, fireworks curbs, "
               "a couples' tax change, arms-export rules."),
         source="SWI · REUTERS"),
    dict(num=9, kicker="PIURA · CLIMATE", badge="CONFIRMED", scene="piura",
         headline="Record rain floods Piura; El Niño toll hits 34",
         body=("Record 143 mm in 24 hours; 400 rescued. Ecuador's toll: "
               "34 dead since August."),
         source="AL JAZEERA · SNGR"),
    dict(num=10, kicker="MOE BYE · WAR", badge="REPORTED", scene="moebye",
         headline="Strikes kill 21 at a wedding; 60 dead in three days",
         body=("Aircraft bombed a house readied for a wedding; a market and "
               "school were also hit in three days."),
         source="AFP · BBC"),
    dict(num=11, kicker="KAMCHATKA · QUAKE", badge="CONFIRMED", scene="kamchatka",
         headline="M6.7 quake strikes off Kamchatka at 01:15",
         body=("191 km deep, green alert; about 260,000 felt shaking. "
               "No tsunami."),
         source="USGS"),
    dict(num=12, kicker="ISLAMABAD · DEFENCE", badge="REPORTED", scene="pakistan",
         headline="Pakistan to send troops to Saudi Arabia",
         body=("Troops will bolster defences against Houthi attacks from "
               "Yemen, Islamabad says. Announced Sunday."),
         source="AP"),
    dict(num=13, kicker="BOLOGNA · TENNIS", badge="SCHEDULED", scene="davis",
         headline="Spain face Italy in today's Davis Cup final",
         body=("Alcaraz led Spain past Britain 2-0; hosts Italy chase a "
               "fourth title in Bologna."),
         source="ATP · DAVIS CUP"),
]

ALSO_ON = [
    ("Geneva", "Gukesh–Sindarov game 5 today; match level 2–2", "Chess.com"),
    ("Tirana", "Tear gas at protest demanding Rama quit; 30+ hurt", "AP"),
    ("Gaza", "MSF suspends clinic services", "MSF"),
    ("Krasnodar", "Kyiv's drones hit a Russian refinery", "Reuters"),
    ("Moscow", "Russia claims 1,246 drones downed", "Reuters"),
    ("Lima", "Eight killed in Peru helicopter crash", "AP"),
    ("London", "UK net migration falls to lowest since 1997", "UK govt"),
    ("Paris", "Officials say far-right vigilantes inflated unrest", "NYT"),
    ("São Paulo", "Men lured by pay were duped into fighting for Russia", "NYT"),
    ("New Delhi", "307 new Lok Sabha seats; freeze to 2051", "NDTV"),
    ("Beijing", "China tests Taiwan landing tactics in coastal drills", "Wire"),
    ("Wellington", "NZ coalition one seat short, courts centrists", "Wire"),
    ("San José", "Costa Rica bars UN rapporteur Albanese", "Wire"),
    ("Honduras", "Bus plunges into ravine, nine killed", "AP"),
    ("Queensland", "Four teenagers die in Lockyer Valley crash", "ABC"),
    ("Montevideo", "Palmeiras win fourth Libertadores title", "CONMEBOL"),
    ("Manchester", "Brentford thrash United 4–0", "BBC Sport"),
    ("Nizhyn", "Rescue ends — seven dead, one survivor pulled alive", "AP"),
    ("The Hague", "Duterte's ICC trial opens Monday; families arrive", "AP"),
    ("Tbilisi", "Tens of thousands rally for EU path", "Euronews"),
    ("Dhaka", "Deadly clash at Padma Bridge; one shot dead", "Daily Star"),
    ("Ranchi", "13 pilgrims die in Jharkhand bus crash", "PMO"),
    ("Beijing", "China repeats 'reunification' line on Taiwan", "Al Jazeera"),
    ("Lusail", "Russell on pole for tonight's Qatar GP", "FIA"),
    ("Kinshasa", "Ebola outbreak now second-largest on record", "Reuters"),
]

DATE_CHECK = (
    "Left out as other days' news: COP31 ends (Sun 22 Nov) · Kunar school blast "
    "(Sat 28 Nov) · Macy's 100th parade (Sat 28 Nov) · Uganda Ebola vaccine trial "
    "(Fri 27 Nov) · Gaza MSF funerals (Fri 27 Nov). Spain and Switzerland are marked "
    "VOTING: polls were still open when this page was drawn, so no result is claimed. "
    "Still to come: Spain's result, the Davis Cup final result, the Qatar GP result. "
    "Every story here happened or was first reported on Sunday 29 November 2026 "
    "(any time zone). Scenes are drawings, not photographs.")

HOW_SURE = ("HOW SURE:  CONFIRMED several outlets  ·  OFFICIAL an authority"
            "  ·  REPORTED one outlet  ·  CLAIM one side, unverified"
            "  ·  VOTING polls open  ·  SCHEDULED set for today")


# ---- drawn scenes (flat, recognisable; one per pictured story) ----
def scene_spain(d, x, y, w, h):
    scene_clip(d, x, y, w, h)
    ground = y + int(h * 0.72)
    # muted skyline along the back
    for bx, bw, bh in [(0, 40, 22), (44, 30, 30), (78, 44, 18), (126, 36, 26),
                       (166, 40, 20), (210, 34, 28), (248, 42, 18),
                       (294, 32, 24)]:
        d.rectangle([x + bx, ground - bh, x + bx + bw, ground],
                    fill=(120, 140, 165))
    # Spanish flag on a pole, top left
    d.line([x + 14, y + 6, x + 14, y + 52], fill=(60, 60, 60), width=3)
    d.rectangle([x + 17, y + 6, x + 51, y + 13], fill=(170, 30, 30))
    d.rectangle([x + 17, y + 13, x + 51, y + 20], fill=(250, 200, 40))
    d.rectangle([x + 17, y + 20, x + 51, y + 27], fill=(170, 30, 30))
    # voter dropping a ballot into the box
    d.ellipse([x + 143, y + 17, x + 157, y + 31], fill=NAVY)
    d.rounded_rectangle([x + 138, y + 32, x + 162, y + 62], radius=8, fill=NAVY)
    d.line([x + 160, y + 38, x + 216, y + 22], fill=NAVY, width=4)
    d.polygon([(x + 224, y + 4), (x + 240, y + 2), (x + 242, y + 18),
               (x + 226, y + 20)], fill=WHITE, outline=(150, 150, 150))
    # ballot box
    bx, by, bw, bh = x + 196, y + 20, 84, 42
    d.rectangle([bx, by, bx + bw, by + bh], fill=NAVY)
    d.rectangle([bx + 6, by - 6, bx + bw - 6, by + 2], fill=NAVY)
    d.rectangle([bx + 30, by - 3, bx + 54, by + 1], fill=WHITE)
    d.text((bx + 8, by + 14), "VOTE", font=SANS_B(12), fill=WHITE)
    d.line([bx + 56, by + 26, bx + 62, by + 34, bx + 76, by + 14],
           fill=GOLD_L, width=4)
    # second voter waiting, right edge
    d.ellipse([x + 296, y + 26, x + 308, y + 38], fill=(60, 80, 110))
    d.rounded_rectangle([x + 292, y + 39, x + 312, y + 62], radius=7,
                        fill=(60, 80, 110))


def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + int(h * 0.42)], fill=(232, 150, 80))
    d.rectangle([x, y + int(h * 0.42), x + w, y + h], fill=SEA)
    # Khasab headland on the horizon, left
    d.polygon([(x, y + int(h * 0.42)), (x + 44, y + int(h * 0.28)),
               (x + 96, y + int(h * 0.42))], fill=(170, 120, 95))
    # sun
    d.ellipse([x + w - 52, y + 6, x + w - 22, y + 36], fill=(250, 220, 130))
    # birds
    for bx, by in [(x + 120, y + 10), (x + 140, y + 16), (x + 160, y + 8)]:
        d.line([bx - 5, by, bx, by - 3, bx + 5, by], fill=(60, 50, 45), width=2)
    # tanker
    hx, hy, hw = x + 34, y + int(h * 0.52), w - 100
    d.rectangle([hx, hy, hx + hw, hy + 22], fill=(120, 40, 36))
    d.rectangle([hx + hw - 34, hy - 16, hx + hw - 8, hy], fill=(90, 30, 28))
    d.rectangle([hx + 8, hy - 10, hx + 34, hy], fill=(200, 200, 200))
    # containers on deck
    d.rectangle([hx + 44, hy - 9, hx + 66, hy], fill=(200, 120, 60))
    d.rectangle([hx + 70, hy - 9, hx + 92, hy], fill=(60, 110, 140))
    d.rectangle([hx + 96, hy - 9, hx + 118, hy], fill=(180, 180, 180))
    # flame + smoke
    d.polygon([(hx + 20, hy - 8), (hx + 30, hy - 28), (hx + 40, hy - 8)],
              fill=(255, 170, 40))
    d.polygon([(hx + 26, hy - 6), (hx + 32, hy - 18), (hx + 38, hy - 6)],
              fill=(255, 220, 90))
    for cx, cy, r in [(hx + 52, hy - 16, 6), (hx + 60, hy - 24, 8),
                      (hx + 68, hy - 30, 6)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(90, 90, 90))
    # mine in the water
    mx, my = x + w - 46, y + h - 22
    d.ellipse([mx - 8, my - 8, mx + 8, my + 8], fill=(20, 20, 20))
    for ang in range(0, 360, 45):
        import math
        a = math.radians(ang)
        d.line([mx + 8 * math.cos(a), my + 8 * math.sin(a),
                mx + 14 * math.cos(a), my + 14 * math.sin(a)],
               fill=(20, 20, 20), width=2)
    # waves
    for wy in (y + h - 8, y + h - 2):
        d.line([x + 6, wy, x + w - 6, wy], fill=(180, 210, 230), width=1)


def scene_taiwan(d, x, y, w, h):
    scene_clip(d, x, y, w, h)
    ground = y + int(h * 0.72)
    # Taipei 101 silhouette, small, left (identity cue, not the subject)
    cx = x + 30
    widths = [30, 26, 22, 18, 14]
    top = y + 10
    for i, wd in enumerate(widths):
        d.rectangle([cx - wd // 2, top + i * 8, cx + wd // 2, top + i * 8 + 8],
                    fill=TEAL if i % 2 == 0 else (36, 100, 104))
    d.rectangle([cx - 3, top - 6, cx + 3, top], fill=TEAL)
    # ballot box with a ballot dropping in
    bx, by, bw, bh = x + 58, y + 26, 48, 36
    d.rectangle([bx, by, bx + bw, by + bh], fill=NAVY)
    d.rectangle([bx + 6, by - 6, bx + bw - 6, by + 2], fill=NAVY)
    d.rectangle([bx + 14, by - 3, bx + 34, by + 1], fill=WHITE)
    d.text((bx + 6, by + 14), "VOTE", font=SANS_B(8), fill=WHITE)
    d.line([bx + 32, by + 26, bx + 36, by + 32, bx + 44, by + 18],
           fill=GOLD_L, width=3)
    d.polygon([(bx + 16, y + 8), (bx + 34, y + 6), (bx + 36, y + 20),
               (bx + 18, y + 22)], fill=WHITE, outline=(150, 150, 150))
    # final-count tally board (text rows, not a bar chart)
    px, py, pw, ph = x + 118, y + 8, w - 126, 54
    d.rectangle([px, py, px + pw, py + ph], fill=WHITE, outline=NAVY, width=2)
    d.rectangle([px, py, px + pw, py + 16], fill=NAVY)
    d.text((px + 8, py + 3), "FINAL COUNT", font=SANS_B(10), fill=WHITE)
    d.rectangle([px + 4, py + 20, px + pw - 4, py + 34], fill=(30, 122, 52))
    d.text((px + 10, py + 22), "KMT   11", font=SANS_B(12), fill=WHITE)
    d.rectangle([px + 4, py + 36, px + pw - 4, py + 50], fill=(30, 90, 160))
    d.text((px + 10, py + 38), "DPP   10", font=SANS_B(12), fill=WHITE)


def tracer_arc(d, x0, y0, x1, y1, lift):
    """Bright interception trace: a shallow parabola with dots."""
    pts = []
    for t in range(11):
        f = t / 10.0
        px = x0 + (x1 - x0) * f
        py = y0 + (y1 - y0) * f - lift * 4 * f * (1 - f)
        pts.append((px, py))
    d.line(pts, fill=(255, 220, 120), width=2)
    for f in (0.3, 0.55, 0.8):
        px = x0 + (x1 - x0) * f
        py = y0 + (y1 - y0) * f - lift * 4 * f * (1 - f)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 240, 180))


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 26, 48))
    # stars
    for sx, sy in [(x + 12, y + 6), (x + 60, y + 10), (x + 100, y + 5),
                   (x + 150, y + 12), (x + 180, y + 7)]:
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(220, 220, 200))
    # skyline with lit windows
    ground = y + h - 12
    for bx, bw, bh in [(0, 30, 30), (32, 24, 44), (58, 34, 26), (94, 26, 40),
                       (122, 30, 24), (154, 26, 38)]:
        d.rectangle([x + bx, ground - bh, x + bx + bw, ground],
                    fill=(38, 52, 78))
        for wy in range(ground - bh + 6, ground - 4, 10):
            for wx in (x + bx + 5, x + bx + bw - 9):
                d.rectangle([wx, wy, wx + 4, wy + 4], fill=(255, 210, 90))
    # searchlight beams from two rooftops
    d.polygon([(x + 44, ground - 44), (x + 8, y + 2), (x + 48, y + 2)],
              fill=(200, 210, 190))
    d.polygon([(x + 167, ground - 38), (x + 132, y + 2), (x + 172, y + 2)],
              fill=(200, 210, 190))
    # drones with red lights
    for dx, dy in [(x + 30, y + 14), (x + 95, y + 22), (x + 150, y + 10),
                   (x + 178, y + 26)]:
        d.polygon([(dx, dy - 5), (dx + 10, dy), (dx, dy + 5), (dx - 10, dy)],
                  fill=(10, 14, 26))
        d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=RED_L)
    # interception traces rising from the city to the drones
    tracer_arc(d, x + 40, ground - 30, x + 95, y + 22, 10)
    tracer_arc(d, x + 120, ground - 24, x + 178, y + 26, 12)
    # small burst on a rooftop (replaces the soft orange oval)
    ex, ey = x + 167, ground - 38
    for ox, oy in [(0, -15), (11, -11), (15, 0), (11, 11), (0, 15),
                   (-11, 11), (-15, 0), (-11, -11)]:
        d.line([ex, ey, ex + ox, ey + oy], fill=(255, 150, 40), width=3)
    d.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=(255, 210, 90))
    d.ellipse([ex - 2, ey - 2, ex + 2, ey + 2], fill=WHITE)
    # ground band
    d.rectangle([x, ground, x + w, y + h], fill=(10, 16, 30))


def scene_victoria(d, x, y, w, h):
    scene_clip(d, x, y, w, h)
    # parliament: cream block, columns, dome
    px, py, pw, ph = x + 24, y + 14, w - 48, h - 40
    d.rectangle([px, py + 18, px + pw, py + ph], fill=(238, 228, 200))
    d.polygon([(px + pw // 2 - 26, py + 18), (px + pw // 2 + 26, py + 18),
               (px + pw // 2, py - 2)], fill=(190, 160, 110))
    for i in range(5):
        cx = px + 12 + i * (pw - 24) // 4
        d.rectangle([cx - 4, py + 22, cx + 4, py + ph - 6], fill=(210, 196, 160))
    d.rectangle([px, py + ph - 6, px + pw, py + ph], fill=(120, 150, 90))
    # ballot box front
    d.rectangle([x + w - 56, y + h - 30, x + w - 22, y + h - 6], fill=NAVY)
    d.text((x + w - 52, y + h - 26), "VOTE", font=SANS_B(8), fill=WHITE)


def scene_netanyahu(d, x, y, w, h):
    scene_clip(d, x, y, w, h)
    # government building with blue dome
    bx, by, bw, bh = x + 30, y + 26, w - 60, h - 52
    d.rectangle([bx, by + 16, bx + bw, by + bh], fill=(235, 230, 215))
    d.pieslice([bx + bw // 2 - 26, by - 12, bx + bw // 2 + 26, by + 30],
               180, 360, fill=(60, 110, 170))
    for i in range(4):
        cx = bx + 16 + i * (bw - 32) // 3
        d.rectangle([cx - 4, by + 22, cx + 4, by + bh - 4], fill=(200, 190, 165))
    # two flags
    for fx, col in [(x + 12, (255, 255, 255)), (x + w - 30, (255, 255, 255))]:
        d.line([fx, y + 8, fx, y + 34], fill=(80, 80, 80), width=2)
        d.rectangle([fx, y + 8, fx + 18, y + 22], fill=col, outline=(60, 110, 170))
        d.line([fx, y + 12, fx + 18, y + 12], fill=(60, 110, 170), width=2)
        d.line([fx, y + 18, fx + 18, y + 18], fill=(60, 110, 170), width=2)
    # podium + microphones
    d.rectangle([x + w // 2 - 22, y + h - 26, x + w // 2 + 22, y + h - 8],
                fill=NAVY)
    d.line([x + w // 2 - 8, y + h - 26, x + w // 2 - 14, y + h - 38],
           fill=(40, 40, 40), width=2)
    d.line([x + w // 2 + 8, y + h - 26, x + w // 2 + 14, y + h - 38],
           fill=(40, 40, 40), width=2)


def scene_la(d, x, y, w, h):
    scene_clip(d, x, y, w, h)
    for bx, bw, bh in [(0, 40, 30), (44, 30, 46), (78, 46, 26), (128, 36, 52),
                       (168, 42, 34), (214, 36, 44), (254, 40, 28)]:
        d.rectangle([x + bx, y + h - 14 - bh, x + bx + bw, y + h - 14],
                    fill=(120, 140, 165))
    # seismograph zigzag, red
    pts = []
    yy = y + 18
    for i, dx in enumerate(range(0, w - 8, 14)):
        yy = y + 18 + (14 if i % 2 == 0 else -8) if i % 3 else y + 18
        pts.append((x + 8 + dx, yy))
    d.line(pts, fill=RED, width=3)
    d.ellipse([x + w - 40, y + 4, x + w - 8, y + 26], fill=(255, 255, 255),
              outline=RED, width=2)
    d.text((x + w - 37, y + 8), "M5.0", font=SANS_B(8), fill=RED)


def scene_swiss(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=RED)
    # white cross
    d.rectangle([x + w // 2 - 8, y + 8, x + w // 2 + 8, y + 44], fill=WHITE)
    d.rectangle([x + w // 2 - 22, y + 18, x + w // 2 + 22, y + 34], fill=WHITE)
    # four ballot chips
    labels = ["ARMS", "VAT", "TAX", "FIRE"]
    for i, lab in enumerate(labels):
        bx = x + 12 + i * (w - 24) // 4
        d.rectangle([bx, y + h - 26, bx + (w - 24) // 4 - 4, y + h - 8],
                    fill=WHITE)
        d.text((bx + 3, y + h - 23), lab, font=SANS_B(7), fill=NAVY)


def scene_piura(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + int(h * 0.5)], fill=(110, 120, 130))
    d.rectangle([x, y + int(h * 0.5), x + w, y + h], fill=(120, 95, 60))
    # rain
    for i in range(12):
        rx = x + 8 + i * (w - 16) // 11
        d.line([rx, y + 6, rx - 6, y + 26], fill=(170, 200, 230), width=2)
    # houses half-submerged
    for hx, hw in [(8, 52), (70, 60), (140, 56), (206, 52), (266, 40)]:
        d.rectangle([x + hx, y + h - 44, x + hx + hw, y + h - 18],
                    fill=(200, 170, 130))
        d.polygon([(x + hx - 4, y + h - 44), (x + hx + hw // 2, y + h - 58),
                   (x + hx + hw + 4, y + h - 44)], fill=(150, 60, 50))
    # flood water line + boat
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(70, 110, 150))
    d.polygon([(x + w // 2 - 26, y + h - 20), (x + w // 2 + 26, y + h - 20),
               (x + w // 2 + 18, y + h - 8), (x + w // 2 - 18, y + h - 8)],
              fill=(220, 110, 40))
    d.line([x + w // 2 - 6, y + h - 20, x + w // 2 - 6, y + h - 32],
           fill=(60, 40, 20), width=2)


def scene_moebye(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + int(h * 0.55)], fill=(190, 200, 210))
    d.polygon([(x, y + h), (x + w // 3, y + 10), (x + 2 * w // 3, y + h)],
              fill=(110, 140, 90))
    d.polygon([(x + w // 2, y + h), (x + w, y + 18), (x + w, y + h)],
              fill=(90, 120, 80))
    # house
    hx, hy = x + w // 2 - 34, y + h - 44
    d.rectangle([hx, hy, hx + 68, hy + 30], fill=(210, 180, 140))
    d.polygon([(hx - 6, hy), (hx + 34, hy - 18), (hx + 74, hy)],
              fill=(150, 50, 45))
    # explosion
    ex, ey = x + w - 52, y + 22
    for k in range(8):
        import math
        a = math.radians(k * 45)
        d.line([ex, ey, ex + 22 * math.cos(a), ey + 22 * math.sin(a)],
               fill=(255, 140, 30), width=4)
    d.ellipse([ex - 10, ey - 10, ex + 10, ey + 10], fill=(255, 200, 60))
    # plane silhouette
    px, py = x + 24, y + 12
    d.polygon([(px, py), (px + 26, py + 4), (px, py + 8)], fill=(40, 40, 40))
    d.polygon([(px + 8, py + 4), (px + 14, py + 12), (px + 18, py + 4)],
              fill=(40, 40, 40))


def scene_kamchatka(d, x, y, w, h):
    scene_clip(d, x, y, w, h)
    # volcano cone
    d.polygon([(x + 10, y + h - 12), (x + w // 2, y + 12), (x + w - 10, y + h - 12)],
              fill=(120, 90, 70))
    d.polygon([(x + w // 2 - 18, y + 26), (x + w // 2, y + 12),
               (x + w // 2 + 18, y + 26)], fill=(230, 230, 230))
    # smoke plume
    for cx, cy, r in [(x + w // 2 - 8, y + 10, 7), (x + w // 2 + 6, y + 6, 6),
                      (x + w // 2 + 18, y + 10, 6)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(140, 140, 140))
    # seismic waves
    for wy in (y + h - 26, y + h - 18):
        pts = [(x + 10 + i * 12, wy + (6 if i % 2 else -6))
               for i in range((w - 20) // 12)]
        d.line(pts, fill=RED, width=2)
    # green alert bar
    d.rectangle([x + 8, y + h - 8, x + 76, y + h - 2], fill=GREEN)
    d.text((x + 10, y + h - 8), "GREEN ALERT", font=SANS_B(6), fill=WHITE)


def scene_pakistan(d, x, y, w, h):
    scene_clip(d, x, y, w, h)
    # Pakistan flag (dark green, white stripe, crescent)
    fx, fy, fw, fh = x + 16, y + 12, 84, 44
    d.rectangle([fx, fy, fx + fw, fy + fh], fill=(20, 90, 50))
    d.rectangle([fx, fy, fx + 16, fy + fh], fill=WHITE)
    d.ellipse([fx + 34, fy + 10, fx + 58, fy + 34], fill=WHITE)
    d.ellipse([fx + 40, fy + 12, fx + 60, fy + 32], fill=(20, 90, 50))
    # Saudi flag (green, white line)
    gx, gy = x + w - 104, y + 12
    d.rectangle([gx, gy, gx + 84, gy + 44], fill=(0, 110, 60))
    d.line([gx + 12, gy + 22, gx + 72, gy + 22], fill=WHITE, width=3)
    d.line([gx + 30, gy + 30, gx + 60, gy + 30], fill=WHITE, width=2)
    # handshake: two clasped hands, simplified as two overlapping arcs
    cx, cy = x + w // 2, y + h - 22
    d.ellipse([cx - 26, cy - 10, cx + 2, cy + 10], fill=(210, 170, 130))
    d.ellipse([cx - 2, cy - 10, cx + 26, cy + 10], fill=(190, 150, 110))
    d.line([cx - 26, cy, cx + 26, cy], fill=(120, 90, 60), width=2)


def scene_davis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(46, 125, 70))
    # court lines
    d.rectangle([x + 14, y + 10, x + w - 14, y + h - 10], outline=WHITE, width=2)
    d.line([x + w // 2, y + 10, x + w // 2, y + h - 10], fill=WHITE, width=2)
    d.line([x + 14, y + h // 2, x + w - 14, y + h // 2], fill=WHITE, width=2)
    # net
    d.rectangle([x + 14, y + h // 2 - 3, x + w - 14, y + h // 2 + 3],
                fill=(20, 20, 20))
    # trophy, gold
    tx, ty = x + w // 2 - 16, y + 6
    d.ellipse([tx, ty, tx + 32, ty + 18], fill=GOLD_L)
    d.rectangle([tx + 6, ty + 12, tx + 26, ty + 34], fill=GOLD)
    d.rectangle([tx + 10, ty + 34, tx + 22, ty + 42], fill=GOLD_D)
    d.ellipse([tx - 6, ty + 4, tx + 6, ty + 14], outline=GOLD_L, width=3)
    d.ellipse([tx + 26, ty + 4, tx + 38, ty + 14], outline=GOLD_L, width=3)
    # ball
    d.ellipse([x + w - 34, y + h - 26, x + w - 16, y + h - 8], fill=(220, 230, 80))
    d.arc([x + w - 34, y + h - 26, x + w - 16, y + h - 8], 300, 60,
          fill=WHITE, width=2)


SCENES = {
    "spain": scene_spain, "hormuz": scene_hormuz, "taiwan": scene_taiwan,
    "kyiv": scene_kyiv, "victoria": scene_victoria, "netanyahu": scene_netanyahu,
    "la": scene_la, "swiss": scene_swiss, "piura": scene_piura,
    "moebye": scene_moebye, "kamchatka": scene_kamchatka,
    "pakistan": scene_pakistan, "davis": scene_davis,
}


# ---- world dot-map (hand-drawn land mask, equirectangular) ----
# rows 0..17, lat ~86..-50; each entry: list of (col_start, col_end), cols 0..45
LAND = {
    0: [(9, 10), (21, 22), (26, 26)],
    1: [(8, 12), (20, 23), (26, 27), (33, 34)],
    2: [(1, 4), (5, 13), (20, 23), (25, 27), (30, 44)],
    3: [(1, 3), (4, 14), (21, 21), (23, 23), (25, 27), (29, 45)],
    4: [(4, 14), (22, 23), (24, 28), (29, 45)],
    5: [(3, 13), (23, 28), (30, 38), (38, 42), (43, 44)],
    6: [(3, 13), (22, 28), (30, 36), (37, 41), (43, 43)],
    7: [(3, 12), (21, 28), (29, 32), (33, 35), (38, 40), (41, 41)],
    8: [(4, 7), (21, 28), (29, 31), (33, 35), (37, 39)],
    9: [(5, 7), (20, 23), (25, 28), (34, 34), (37, 40)],
    10: [(8, 11), (21, 27), (37, 41)],
    11: [(8, 11), (21, 27), (37, 41)],
    12: [(8, 11), (21, 26), (38, 42)],
    13: [(8, 11), (21, 25), (39, 42)],
    14: [(8, 11), (21, 24), (39, 42)],
    15: [(8, 10), (22, 24), (39, 41), (44, 45)],
    16: [(8, 9), (44, 44)],
    17: [(8, 8)],
}

PINS = [  # (number, name, lat, lon) for the 13 pictured stories
    (1, "Madrid", 40.4, -3.7), (2, "Hormuz", 26.5, 56.5),
    (3, "Taipei", 25.0, 121.5), (4, "Kyiv", 50.4, 30.5),
    (5, "Melbourne", -37.8, 145.0), (6, "Jerusalem", 31.8, 35.2),
    (7, "Los Angeles", 34.0, -118.2), (8, "Bern", 46.9, 7.4),
    (9, "Piura", -5.2, -80.6), (10, "Moe Bye", 19.8, 97.1),
    (11, "Kamchatka", 53.0, 158.5), (12, "Islamabad", 33.7, 73.0),
    (13, "Bologna", 44.5, 11.3),
]


def latlon_to_grid(lat, lon):
    col = int(round((lon + 180) / 360 * 46))
    row = int(round((90 - lat) / 180 * 22))
    return min(max(col, 0), 45), min(max(row, 0), 21)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY2)
    sx, sy = w / 46.0, (h - 8) / 22.0
    for row, spans in LAND.items():
        for c0, c1 in spans:
            for c in range(c0, c1 + 1):
                cx = x + c * sx + sx / 2
                cy = y + row * sy + sy / 2
                d.ellipse([cx - 2.5, cy - 2.5, cx + 2.5, cy + 2.5], fill=GOLD)
    for num, _name, lat, lon in PINS:
        c, r = latlon_to_grid(lat, lon)
        px = x + c * sx + sx / 2
        py = y + r * sy + sy / 2
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED, outline=WHITE,
                  width=1)
        d.text((px - 3, py - 6), str(num), font=SANS_B(8), fill=WHITE)


# ---- layout ----
def scene_thumb(img, scene_fn, x, y, w, h, base_h=78):
    """Render a scene at its design height, then downscale it into a
    short strip, so one scene function serves both lead and small cards."""
    tmp = Image.new("RGB", (w, base_h), CREAM)
    td = ImageDraw.Draw(tmp)
    scene_fn(td, 0, 0, w, base_h)
    tmp = tmp.resize((w, h), Image.LANCZOS)
    img.paste(tmp, (x, y))


def draw_lead(img, d, x, y, w, h, s):
    card_frame(d, x, y, w, h)
    # number tab
    d.rectangle([x, y, x + 24, y + 20], fill=NAVY)
    d.text((x + 7, y + 3), str(s["num"]), font=SANS_B(12), fill=WHITE)
    # scene
    sx, sy, sw, sh = x + 1, y + 21, w - 2, 72
    SCENES[s["scene"]](d, sx, sy, sw, sh)
    # stat bar under scene
    d.rectangle([sx, sy + sh, sx + sw, sy + sh + 16], fill=NAVY)
    d.text((sx + 6, sy + sh + 3), s["stat"], font=SANS_B(9), fill=GOLD_L)
    d.text((x + 8, y + 113), s["kicker"], font=SANS_B(9), fill=RED)
    badge(d, x + w - 78, y + 112, s["badge"])
    draw_wrapped(d, x + 8, y + 128, s["headline"], SERIF_B(15), w - 16, NAVY,
                 leading=15.5, max_lines=2)
    draw_wrapped(d, x + 8, y + 162, s["body"], SANS(10), w - 16, INK,
                 leading=11, max_lines=3)
    # WHY IT MATTERS, one short line (Engine 18)
    wy = y + 197
    why_label = "WHY IT MATTERS: "
    d.text((x + 8, wy), why_label, font=SANS_B(9), fill=GOLD_D)
    d.text((x + 8 + d.textlength(why_label, font=SANS_B(9)), wy),
           s["why"], font=SANS(9), fill=INK)
    d.text((x + 8, y + h - 13), s["source"], font=SANS_B(8), fill=GRAY)


def draw_small(img, d, x, y, w, h, s):
    card_frame(d, x, y, w, h)
    d.rectangle([x, y, x + 20, y + 16], fill=NAVY)
    d.text((x + 6, y + 2), str(s["num"]), font=SANS_B(10), fill=WHITE)
    sx, sy, sw, sh = x + 1, y + 17, w - 2, 36
    scene_thumb(img, SCENES[s["scene"]], sx, sy, sw, sh)
    d.text((x + 6, y + 57), s["kicker"], font=SANS_B(8), fill=RED)
    badge(d, x + w - 66, y + 56, s["badge"], h=11)
    draw_wrapped(d, x + 6, y + 70, s["headline"], SERIF_B(12), w - 12, NAVY,
                 leading=13, max_lines=2)
    draw_wrapped(d, x + 6, y + 98, s["body"], SANS(9), w - 12, INK,
                 leading=10.5, max_lines=3)
    d.text((x + 6, y + h - 9), s["source"], font=SANS_B(7), fill=GRAY)


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    M = 14
    CW = W - 2 * M

    # top bar
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((M, 5), "THE WORLD IN ONE DAY", font=SANS_B(11), fill=WHITE)
    right = "38 DATED STORIES · 10 REGIONS · 13 FIELDS"
    d.text((W - M - d.textlength(right, font=SANS_B(11)), 5), right,
           font=SANS_B(11), fill=GOLD_L)
    d.line([0, 24, W, 24], fill=GOLD, width=2)

    y = 32
    # masthead
    d.text((M, y), "Sunday 29 November 2026", font=SERIF_B(52), fill=NAVY)
    y += 62
    d.text((M, y), ("Spain votes in a snap election · Iran claims two tankers mined "
                    "off Hormuz · Taiwan's final count keeps Taipei blue"),
           font=SERIF(16), fill=RED)
    y += 26
    d.line([M, y, W - M, y], fill=NAVY, width=2)
    y += 6

    # stat strip
    cell = CW // 6
    for i, (num, cap) in enumerate(STATS):
        cx = M + i * cell
        d.rectangle([cx, y, cx + cell - 4, y + 46], fill=CARD,
                    outline=(200, 192, 170))
        tw = d.textlength(num, font=SERIF_B(20))
        d.text((cx + (cell - 4 - tw) / 2, y + 4), num, font=SERIF_B(20),
               fill=NAVY)
        d.text((cx + 6, y + 28), cap, font=SANS(9), fill=GRAY)
    y += 52

    # region chips
    cx = M
    for label, col in CHIPS:
        f = SANS_B(9)
        w = int(d.textlength(label, font=f)) + 12
        d.rounded_rectangle([cx, y, cx + w, y + 18], radius=3, fill=col)
        d.text((cx + 6, y + 3), label, font=f, fill=WHITE)
        cx += w + 5
    y += 24

    # UTC strip
    d.rectangle([M, y, W - M, y + 20], fill=NAVY)
    d.text((M + 8, y + 4), UTC_LINE, font=SANS_B(10), fill=WHITE)
    y += 26

    # leads
    lw = (CW - 2 * 8) // 3
    lh = 220
    for i, s in enumerate(LEADS):
        draw_lead(img, d, M + i * (lw + 8), y, lw, lh, s)
    y += lh + 8

    # small grid: 2 rows x 5
    sw = (CW - 4 * 6) // 5
    sh = 140
    for r in range(2):
        for c in range(5):
            idx = r * 5 + c
            if idx >= len(SMALLS):
                break
            draw_small(img, d, M + c * (sw + 6), y + r * (sh + 6), sw, sh,
                       SMALLS[idx])
    y += 2 * sh + 6 + 8

    # ALSO ON + map
    d.text((M, y), "ALSO ON SUNDAY 29 NOVEMBER — 25 MORE DATED STORIES",
           font=SANS_B(13), fill=NAVY)
    sub = "numbers 14–38 · every item names its source"
    d.text((W - M - d.textlength(sub, font=SANS(9)), y + 2), sub,
           font=SANS(9), fill=GRAY)
    y += 20
    list_top = y
    col_w = 340
    for col in range(2):
        items = ALSO_ON[col * 13:(col + 1) * 13] if col == 0 else ALSO_ON[13:]
        for i, (place, text, src) in enumerate(items):
            iy = list_top + i * 12
            num = 14 + col * 13 + i
            d.text((M + col * (col_w + 8), iy), str(num),
                   font=SANS_B(9), fill=GOLD_D)
            line = "%s: %s (%s)" % (place, text, src)
            d.text((M + col * (col_w + 8) + 20, iy), line, font=SANS(9),
                   fill=INK)
    # map panel
    mx = M + 2 * (col_w + 8) + 4
    mw = W - M - mx
    d.rectangle([mx, list_top - 2, mx + mw, list_top + 150], fill=NAVY2)
    d.text((mx + 8, list_top + 2), "WHERE IT HAPPENED", font=SANS_B(11),
           fill=WHITE)
    pins_note = "pins = pictured 1–13"
    d.text((mx + mw - 8 - d.textlength(pins_note, font=SANS(8)), list_top + 4),
           pins_note, font=SANS(8), fill=GOLD_L)
    draw_map(d, mx + 6, list_top + 20, mw - 12, 124)
    y = list_top + 158

    # HOW SURE legend
    d.text((M, y), HOW_SURE, font=SANS(9), fill=GRAY)
    y += 16
    d.line([M, y, W - M, y], fill=(200, 192, 170), width=1)
    y += 5

    # DATE CHECK
    d.rectangle([M, y, M + 78, y + 52], fill=RED)
    d.text((M + 10, y + 10), "DATE", font=SANS_B(13), fill=WHITE)
    d.text((M + 8, y + 28), "CHECK", font=SANS_B(13), fill=WHITE)
    draw_wrapped(d, M + 86, y + 2, DATE_CHECK, SANS(10), CW - 86, INK,
                 leading=12, max_lines=4)
    y += 58

    # footer
    d.text((M, y), ("Sources: AP, Reuters, AFP, BBC, El País, CEC, USGS, ABC, AAP, "
                    "SWI, Al Jazeera, ATP, FIA, NASA · Drawn 29 Nov 2026"),
           font=SANS(8), fill=GRAY)
    return img


def main():
    img = render()
    img.save("entry.png", optimize=True)
    print("wrote entry.png %dx%d" % img.size)


if __name__ == "__main__":
    main()
