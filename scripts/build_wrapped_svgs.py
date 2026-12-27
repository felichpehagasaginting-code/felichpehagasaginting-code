"""Generate five self-contained, GitHub-safe SVG posters from real 2026 GitHub data."""

import json
import math
import os
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "scripts" / "data_2026.json"
OUT_DIR = ROOT / "assets" / "wrapped-2026"

FONT_STACK = "Inter, -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"

# Design tokens
CREAM = "#FAF7F0"
OFF_WHITE = "#F7F3EA"
WARM_SAND = "#FFF4E6"
CURVE_BG = "#FFF8EE"
INK = "#0E1117"
MUTED = "#575049"
COBALT = "#1144D8"
COBALT_ON_YELLOW = "#0F3CC9"
COBALT_BAR = "#639BFF"
AMBER_CAP = "#F5B041"
LIME = "#DBFE3B"
VIOLET_PEAK = "#4B1FB8"
MINT = "#D9F5E3"
MINT_INK = "#0D2B1D"
MINT_MUTED = "#1E4D36"
ORANGE = "#F25016"
ORANGE_INK = "#1A0A04"
ORANGE_CREAM = "#FFF7EE"
YELLOW = "#FFD21F"
YELLOW_MUTED = "#3B3000"


def fmt_num(n: int) -> str:
    return f"{n:,}"


def escape_xml(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def svg_wrap(w: int, h: int, title: str, desc: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">\n'
        f'  <title id="t">{escape_xml(title)}</title>\n'
        f'  <desc id="d">{escape_xml(desc)}</desc>\n'
        f'{body}\n'
        f'</svg>\n'
    )


# ---------------------------------------------------------------------------
# 1. Hero Bento Summary (1200 x 675)
# ---------------------------------------------------------------------------
def build_hero_bento(data: dict) -> str:
    w, h = 1200, 675
    total = data["total_contributions"]
    active_days = data["active_days"]
    avg_day = data["avg_per_active_day"]
    peak_month = data["peak_month"]
    peak_day = data["peak_day"]
    streak = data["longest_streak"]
    monthly = data["monthly"]
    total_repos = data["total_repos"]
    live_demos = data["live_demos"]
    stars = data["stars"]

    parts = [
        f'  <rect width="{w}" height="{h}" rx="28" fill="{CREAM}"/>',
        # Header
        f'  <text x="40" y="64" font-family="{FONT_STACK}" font-size="38" font-weight="900" letter-spacing="-1.4" fill="{INK}">felich</text>',
        f'  <text x="{w - 40}" y="62" text-anchor="end" font-family="{FONT_STACK}" font-size="28" font-weight="600" letter-spacing="-0.6" fill="{MUTED}">Wrapped 2026</text>',
        # Left tall dark card
        f'  <rect x="36" y="88" width="556" height="552" rx="24" fill="{INK}"/>',
        f'  <text x="72" y="138" font-family="{FONT_STACK}" font-size="22" font-weight="500" fill="#C8C2B8">contributions in 2026</text>',
        f'  <text x="68" y="226" font-family="{FONT_STACK}" font-size="108" font-weight="900" letter-spacing="-4.2" fill="{CREAM}">{fmt_num(total)}</text>',
        # Legend
        f'  <rect x="72" y="272" width="14" height="14" rx="4" fill="{COBALT_BAR}"/>',
        f'  <text x="95" y="286" font-family="{FONT_STACK}" font-size="18" font-weight="600" fill="{CREAM}">Peak: {peak_month["month"]} ({fmt_num(peak_month["count"])})</text>',
        f'  <rect x="300" y="272" width="14" height="14" rx="4" fill="{AMBER_CAP}"/>',
        f'  <text x="323" y="286" font-family="{FONT_STACK}" font-size="18" font-weight="600" fill="{CREAM}">{avg_day} / active day</text>',
    ]

    # Left bottom 3 chunky columns: Sep, Oct, Nov (honest proportional bars on subtle dark tracks)
    focus_months = [m for m in monthly if m["month"] in ("Sep", "Oct", "Nov")]
    max_focus = max(m["count"] for m in focus_months)
    col_x0 = 72
    col_gap = 14
    col_w = (556 - 72 - col_gap * 2) / 3  # 152px each
    track_top = 312
    track_h = 268
    for idx, m in enumerate(focus_months):
        cx = col_x0 + idx * (col_w + col_gap)
        ratio = m["count"] / max_focus
        bar_h = max(36, round(ratio * (track_h - 16)))
        bar_y = track_top + track_h - bar_h
        is_peak = m["month"] == peak_month["month"]
        # Subtle recessed track
        parts.append(
            f'  <rect x="{cx:.1f}" y="{track_top}" width="{col_w:.1f}" height="{track_h}" rx="14" fill="#171C28"/>'
        )
        # Main cobalt block
        parts.append(
            f'  <rect x="{cx:.1f}" y="{bar_y:.1f}" width="{col_w:.1f}" height="{bar_h:.1f}" rx="14" fill="{COBALT_BAR}"/>'
        )
        if is_peak:
            # Signature thin amber cap above peak bar (honoring peak day callout)
            parts.append(
                f'  <rect x="{cx:.1f}" y="{bar_y - 12:.1f}" width="{col_w:.1f}" height="7" rx="3.5" fill="{AMBER_CAP}"/>'
            )
            parts.append(
                f'  <text x="{cx + col_w / 2:.1f}" y="{bar_y + 38:.1f}" text-anchor="middle" font-family="{FONT_STACK}" font-size="21" font-weight="800" fill="{INK}">{fmt_num(m["count"])}</text>'
            )
        else:
            parts.append(
                f'  <text x="{cx + col_w / 2:.1f}" y="{bar_y - 12:.1f}" text-anchor="middle" font-family="{FONT_STACK}" font-size="19" font-weight="700" fill="#D5DFEF">{fmt_num(m["count"])}</text>'
            )
        # Month label below
        parts.append(
            f'  <text x="{cx + col_w / 2:.1f}" y="614" text-anchor="middle" font-family="{FONT_STACK}" font-size="18" font-weight="600" fill="#B5BDCB">{m["month"]} 2026</text>'
        )

    # Right 4 stacked bento tiles
    rx = 608
    rw = 556
    rh = 126
    rgap = 16
    ry0 = 88

    # Tile 1: Cobalt — 28 public repos
    y1 = ry0
    parts.extend([
        f'  <rect x="{rx}" y="{y1}" width="{rw}" height="{rh}" rx="20" fill="{COBALT}"/>',
        f'  <text x="{rx + 32}" y="{y1 + 74}" font-family="{FONT_STACK}" font-size="68" font-weight="900" letter-spacing="-2.5" fill="#FFFFFF">{total_repos}</text>',
        f'  <text x="{rx + 34}" y="{y1 + 106}" font-family="{FONT_STACK}" font-size="20" font-weight="500" fill="#E6ECFF">original public repositories</text>',
        f'  <rect x="{rx + 378}" y="{y1 + 30}" width="146" height="30" rx="15" fill="#0C31A1"/>',
        f'  <text x="{rx + 451}" y="{y1 + 50}" text-anchor="middle" font-family="{FONT_STACK}" font-size="15" font-weight="700" fill="#FFFFFF">{live_demos} live demos</text>',
        f'  <rect x="{rx + 378}" y="{y1 + 68}" width="146" height="30" rx="15" fill="#0C31A1"/>',
        f'  <text x="{rx + 451}" y="{y1 + 88}" text-anchor="middle" font-family="{FONT_STACK}" font-size="15" font-weight="700" fill="#FFFFFF">{stars} starred repos</text>',
    ])

    # Tile 2: Acid Lime — Oct busiest month + 12 mini vertical bars w/ violet peak
    y2 = y1 + rh + rgap
    parts.extend([
        f'  <rect x="{rx}" y="{y2}" width="{rw}" height="{rh}" rx="20" fill="{LIME}"/>',
        f'  <text x="{rx + 32}" y="{y2 + 72}" font-family="{FONT_STACK}" font-size="60" font-weight="900" letter-spacing="-2" fill="{INK}">{peak_month["month"]}</text>',
        f'  <text x="{rx + 34}" y="{y2 + 105}" font-family="{FONT_STACK}" font-size="20" font-weight="500" fill="#232B05">busiest month · peak {peak_day["count"]}/day</text>',
    ])
    # Mini 12-month bars on right side of Lime tile
    mb_x0 = rx + 308
    mb_base = y2 + 98
    mb_max_h = 72
    mb_w = 13
    mb_gap = 6
    max_m = max(m["count"] for m in monthly)
    for idx, m in enumerate(monthly):
        bx = mb_x0 + idx * (mb_w + mb_gap)
        if m["count"] == 0:
            parts.append(
                f'  <rect x="{bx}" y="{mb_base - 4}" width="{mb_w}" height="4" rx="2" fill="#232B05" opacity="0.35"/>'
            )
        else:
            bh = max(7, round((m["count"] / max_m) * mb_max_h))
            fill = VIOLET_PEAK if m["month"] == peak_month["month"] else "#1A2203"
            parts.append(
                f'  <rect x="{bx}" y="{mb_base - bh}" width="{mb_w}" height="{bh}" rx="3" fill="{fill}"/>'
            )

    # Tile 3: Soft Mint — 35 days longest streak
    y3 = y2 + rh + rgap
    parts.extend([
        f'  <rect x="{rx}" y="{y3}" width="{rw}" height="{rh}" rx="20" fill="{MINT}"/>',
        f'  <text x="{rx + 32}" y="{y3 + 74}" font-family="{FONT_STACK}" font-size="68" font-weight="900" letter-spacing="-2.5" fill="{MINT_INK}">{streak["length"]}</text>',
        f'  <text x="{rx + 34}" y="{y3 + 106}" font-family="{FONT_STACK}" font-size="20" font-weight="500" fill="{MINT_MUTED}">day longest streak</text>',
        f'  <text x="{rx + 522}" y="{y3 + 60}" text-anchor="end" font-family="{FONT_STACK}" font-size="20" font-weight="800" fill="{MINT_INK}">Oct 3 – Nov 6</text>',
        f'  <text x="{rx + 522}" y="{y3 + 88}" text-anchor="end" font-family="{FONT_STACK}" font-size="16" font-weight="600" fill="{MINT_MUTED}">{fmt_num(streak["total_contributions"])} contributions</text>',
    ])

    # Tile 4: Warm Sand — 124 active days + real mini heatmap (last 18 weeks of 2026)
    y4 = y3 + rh + rgap
    parts.extend([
        f'  <rect x="{rx}" y="{y4}" width="{rw}" height="{rh}" rx="20" fill="{WARM_SAND}"/>',
        f'  <text x="{rx + 32}" y="{y4 + 74}" font-family="{FONT_STACK}" font-size="68" font-weight="900" letter-spacing="-2.5" fill="#1C1917">{active_days}</text>',
        f'  <text x="{rx + 34}" y="{y4 + 106}" font-family="{FONT_STACK}" font-size="20" font-weight="500" fill="{MUTED}">active days in 2026</text>',
    ])
    heat_palette = ["#EAE2D6", "#FDBA74", "#FB923C", "#EA580C", "#9A3412"]
    weeks = data["weeks_grid"][-18:]  # 18 recent weeks covering peak Sep–Dec
    cell = 11
    cgap = 3
    gx0 = rx + 524 - (len(weeks) * (cell + cgap) - cgap)
    gy0 = y4 + 16
    for ci, col in enumerate(weeks):
        for ri, lvl in enumerate(col):
            cx = gx0 + ci * (cell + cgap)
            cy = gy0 + ri * (cell + cgap)
            fill = heat_palette[min(max(lvl, 0), 4)]
            parts.append(
                f'  <rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}"/>'
            )

    return svg_wrap(
        w,
        h,
        "felich — 2026 GitHub Wrapped Summary",
        f"{fmt_num(total)} contributions, {total_repos} original public repositories, {active_days} active days, {streak['length']}-day longest streak, busiest month {peak_month['month']} ({fmt_num(peak_month['count'])}).",
        "\n".join(parts),
    )


# ---------------------------------------------------------------------------
# 2. Orange Winding Streak Snake (1200 x 650)
# ---------------------------------------------------------------------------
def build_streak_snake(data: dict) -> str:
    w, h = 1200, 650
    streak = data["longest_streak"]
    days = streak["days"]
    assert len(days) == 35, f"Expected 35 streak days, got {len(days)}"

    parts = [
        f'  <rect width="{w}" height="{h}" rx="28" fill="{ORANGE}"/>',
        f'  <text x="64" y="128" font-family="{FONT_STACK}" font-size="78" font-weight="900" letter-spacing="-3.2" fill="{ORANGE_INK}">One streak. <tspan fill="{ORANGE_CREAM}">35 days.</tspan></text>',
    ]

    # Geometry matching reference S-curve:
    # Top row (idx 0..9, 10 tiles): x from 64 to xR (going right)
    # Right U-turn (idx 10..12, 3 wedge tiles): center (xR, y_turn1), angle -90..+90
    # Middle row (idx 13..21, 9 tiles): x from xR to xL (going left)
    # Left U-turn (idx 22..24, 3 wedge tiles): center (xL, y_turn2), angle -90..-270
    # Bottom row (idx 25..34, 10 tiles): x from xL to 1136 (going right)
    tile_h = 98
    gap = 6
    inner_r = 18
    outer_r = inner_r + tile_h  # 116
    mid_gap = inner_r * 2  # vertical gap between row tracks = 36

    y_row1 = 176
    y_turn1 = y_row1 + outer_r  # 292
    y_row2 = y_row1 + tile_h + mid_gap  # 310
    y_turn2 = y_row2 + outer_r  # 426
    y_row3 = y_row2 + tile_h + mid_gap  # 444

    xL = 64 + outer_r  # 180
    xR = 1136 - outer_r  # 1020
    straight_span = xR - xL  # 840

    def tile_colors(day_obj: dict):
        # Dark espresso for 105+ contribution days, warm cream for under 105
        is_dark = day_obj["count"] >= 105
        return (ORANGE_INK if is_dark else ORANGE_CREAM), is_dark

    def maybe_peak_dot(cx: float, cy: float, day_obj: dict):
        if day_obj["date"] == data["peak_day"]["date"]:
            parts.append(
                f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="{ORANGE}"/>'
            )

    def draw_straight_row(slice_days, x_start: float, x_end: float, y: float, reverse: bool = False):
        n = len(slice_days)
        total_w = x_end - x_start
        tw = (total_w - gap * (n - 1)) / n
        for i, d in enumerate(slice_days):
            col_i = (n - 1 - i) if reverse else i
            tx = x_start + col_i * (tw + gap)
            fill, _ = tile_colors(d)
            parts.append(
                f'  <rect x="{tx:.1f}" y="{y:.1f}" width="{tw:.1f}" height="{tile_h}" rx="8" fill="{fill}"/>'
            )
            maybe_peak_dot(tx + tw / 2, y + tile_h / 2, d)

    def wedge_path(cx: float, cy: float, r_in: float, r_out: float, a0_deg: float, a1_deg: float) -> str:
        # Angle 0 = +X (right), 90 = +Y (down), -90 = -Y (up)
        a0 = math.radians(a0_deg)
        a1 = math.radians(a1_deg)
        ox0, oy0 = cx + r_out * math.cos(a0), cy + r_out * math.sin(a0)
        ox1, oy1 = cx + r_out * math.cos(a1), cy + r_out * math.sin(a1)
        ix1, iy1 = cx + r_in * math.cos(a1), cy + r_in * math.sin(a1)
        ix0, iy0 = cx + r_in * math.cos(a0), cy + r_in * math.sin(a0)
        sweep = 1 if a1_deg > a0_deg else 0
        inv_sweep = 1 - sweep
        return (
            f"M {ox0:.2f} {oy0:.2f} "
            f"A {r_out:.2f} {r_out:.2f} 0 0 {sweep} {ox1:.2f} {oy1:.2f} "
            f"L {ix1:.2f} {iy1:.2f} "
            f"A {r_in:.2f} {r_in:.2f} 0 0 {inv_sweep} {ix0:.2f} {iy0:.2f} Z"
        )

    def draw_turn(slice_days, cx: float, cy: float, start_deg: float, end_deg: float):
        n = len(slice_days)
        span = end_deg - start_deg
        step = span / n
        rmid = (inner_r + outer_r) / 2
        # Match crisp straight-tile orange gap visually (~6px along mid arc)
        gap_deg = math.degrees(6.0 / rmid)
        sign = 1.0 if span > 0 else -1.0
        for i, d in enumerate(slice_days):
            lead = 0.0 if i == 0 else gap_deg * 0.5
            trail = 0.0 if i == n - 1 else gap_deg * 0.5
            a0 = start_deg + i * step + sign * lead
            a1 = start_deg + (i + 1) * step - sign * trail
            fill, _ = tile_colors(d)
            path_d = wedge_path(cx, cy, inner_r, outer_r, a0, a1)
            parts.append(
                f'  <path d="{path_d}" fill="{fill}"/>'
            )
            amid = math.radians((a0 + a1) / 2)
            maybe_peak_dot(cx + rmid * math.cos(amid), cy + rmid * math.sin(amid), d)

    # Row 1: idx 0..9 (left -> right)
    draw_straight_row(days[0:10], 64, xR - 6, y_row1, reverse=False)
    # Right U-turn: idx 10..12 (-90 -> +90)
    draw_turn(days[10:13], xR, y_turn1, -90, 90)
    # Row 2: idx 13..21 (right -> left)
    draw_straight_row(days[13:22], xL + 6, xR - 6, y_row2, reverse=True)
    # Left U-turn: idx 22..24 (-90 -> -270)
    draw_turn(days[22:25], xL, y_turn2, -90, -270)
    # Row 3: idx 25..34 (left -> right)
    draw_straight_row(days[25:35], xL + 6, 1136, y_row3, reverse=False)

    # Subtle bottom caption (dark ink for 4.7:1+ AA contrast on #F25016)
    parts.append(
        f'  <text x="64" y="592" font-family="{FONT_STACK}" font-size="18" font-weight="700" fill="{ORANGE_INK}">October 3 – November 6, 2026  ·  {fmt_num(streak["total_contributions"])} contributions</text>'
    )
    parts.append(
        f'  <text x="1136" y="592" text-anchor="end" font-family="{FONT_STACK}" font-size="16" font-weight="700" fill="{ORANGE_INK}">Dark = 105+/day  ·  Light = &lt;105/day  ·  Dot = peak day (Oct 10, 234)</text>'
    )

    return svg_wrap(
        w,
        h,
        "One streak. 35 days.",
        f"Longest GitHub streak in 2026: 35 consecutive days from October 3 to November 6, totaling {fmt_num(streak['total_contributions'])} contributions. Peak day was October 10 with 234 contributions.",
        "\n".join(parts),
    )


# ---------------------------------------------------------------------------
# 3. Warm Cream Monthly Rhythm Curve (1200 x 560)
# ---------------------------------------------------------------------------
def monotone_cubic_path(points):
    """Build a smooth SVG path using Fritsch-Carlson monotone cubic interpolation."""
    n = len(points)
    if n < 2:
        return ""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    dx = [xs[i + 1] - xs[i] for i in range(n - 1)]
    dy = [ys[i + 1] - ys[i] for i in range(n - 1)]
    m = [dy[i] / dx[i] for i in range(n - 1)]

    tangents = [0.0] * n
    tangents[0] = m[0]
    tangents[-1] = m[-1]
    for i in range(1, n - 1):
        if m[i - 1] * m[i] <= 0:
            tangents[i] = 0.0
        else:
            tangents[i] = (m[i - 1] + m[i]) / 2.0

    for i in range(n - 1):
        if m[i] == 0:
            tangents[i] = 0.0
            tangents[i + 1] = 0.0
        else:
            a = tangents[i] / m[i]
            b = tangents[i + 1] / m[i]
            s = a * a + b * b
            if s > 9:
                t = 3.0 / math.sqrt(s)
                tangents[i] = t * a * m[i]
                tangents[i + 1] = t * b * m[i]

    cmds = [f"M {xs[0]:.2f} {ys[0]:.2f}"]
    for i in range(n - 1):
        h = dx[i] / 3.0
        c1x, c1y = xs[i] + h, ys[i] + tangents[i] * h
        c2x, c2y = xs[i + 1] - h, ys[i + 1] - tangents[i + 1] * h
        cmds.append(
            f"C {c1x:.2f} {c1y:.2f}, {c2x:.2f} {c2y:.2f}, {xs[i + 1]:.2f} {ys[i + 1]:.2f}"
        )
    return " ".join(cmds)


def build_monthly_rhythm(data: dict) -> str:
    w, h = 1200, 560
    monthly = data["monthly"]
    max_val = max(m["count"] for m in monthly)
    quiet_sum = sum(m["count"] for m in monthly[:5])

    plot_l = 64
    plot_r = 1136
    plot_t = 224
    plot_b = 492
    plot_h = plot_b - plot_t
    step = (plot_r - plot_l) / (len(monthly) - 1)

    pts = []
    for i, m in enumerate(monthly):
        x = plot_l + i * step
        y = plot_b - (m["count"] / max_val) * (plot_h - 14)
        pts.append((x, y))

    line_d = monotone_cubic_path(pts)
    area_d = f"{line_d} L {pts[-1][0]:.2f} {plot_b:.2f} L {pts[0][0]:.2f} {plot_b:.2f} Z"

    # Quiet zone spans Jan (0) through May (4)
    qz_x0 = pts[0][0]
    qz_x1 = pts[4][0] + step * 0.45
    oct_x, oct_y = pts[9]

    parts = [
        f'  <defs>',
        f'    <linearGradient id="sunsetGrad" x1="0%" y1="0%" x2="100%" y2="0%">',
        f'      <stop offset="0%" stop-color="#4C1D95"/>',
        f'      <stop offset="40%" stop-color="#BE123C"/>',
        f'      <stop offset="66%" stop-color="#F25016"/>',
        f'      <stop offset="81%" stop-color="#FFBF14"/>',
        f'      <stop offset="92%" stop-color="#C2410C"/>',
        f'      <stop offset="100%" stop-color="#5B21B6"/>',
        f'    </linearGradient>',
        f'  </defs>',
        f'  <rect width="{w}" height="{h}" rx="28" fill="{CURVE_BG}"/>',
        # Headline
        f'  <text x="64" y="102" font-family="{FONT_STACK}" font-size="60" font-weight="900" letter-spacing="-2.4" fill="{INK}">Quiet from <tspan fill="#C43E08">Jan to May.</tspan></text>',
        f'  <text x="64" y="148" font-family="{FONT_STACK}" font-size="28" font-weight="500" fill="{MUTED}">October alone brought <tspan font-weight="800" fill="{INK}">3,196 contributions</tspan> (62% of the year).</text>',
        # Shaded quiet zone
        f'  <rect x="{qz_x0:.1f}" y="206" width="{qz_x1 - qz_x0:.1f}" height="{plot_b - 206}" fill="#FDE9DA"/>',
        f'  <text x="{qz_x0 + 18:.1f}" y="236" font-family="{FONT_STACK}" font-size="16" font-weight="700" fill="#9A3412">Quiet stretch · {quiet_sum} total</text>',
        # Area curve
        f'  <path d="{area_d}" fill="url(#sunsetGrad)"/>',
        # Baseline
        f'  <line x1="{plot_l}" y1="{plot_b}" x2="{plot_r}" y2="{plot_b}" stroke="{INK}" stroke-width="2.5"/>',
        # Peak vertical marker
        f'  <line x1="{oct_x:.1f}" y1="204" x2="{oct_x:.1f}" y2="{plot_b}" stroke="{INK}" stroke-width="2.2"/>',
        f'  <text x="{oct_x:.1f}" y="192" text-anchor="middle" font-family="{FONT_STACK}" font-size="22" font-weight="900" fill="{INK}">Oct · {fmt_num(monthly[9]["count"])}</text>',
    ]

    for i, m in enumerate(monthly):
        mx = pts[i][0]
        is_peak = i == 9
        parts.append(
            f'  <text x="{mx:.1f}" y="522" text-anchor="middle" font-family="{FONT_STACK}" font-size="16" font-weight="{800 if is_peak else 600}" fill="{INK if is_peak else MUTED}">{m["month"]}</text>'
        )

    return svg_wrap(
        w,
        h,
        "Quiet from Jan to May. Peak in October.",
        "Monthly 2026 GitHub contributions curve showing a quiet stretch from January to May (56 total) and a sharp peak in October (3,196 contributions).",
        "\n".join(parts),
    )


# ---------------------------------------------------------------------------
# 4. Butter Yellow Stack Matrix (1200 x 620)
# ---------------------------------------------------------------------------
def build_stack_matrix(data: dict) -> str:
    w, h = 1200, 620
    langs = data["languages"]
    total_repos = data["total_repos"]
    ts_count = next(l["repos"] for l in langs if l["name"] == "TypeScript")
    ts_pct = round(ts_count * 100 / total_repos)

    parts = [
        f'  <rect width="{w}" height="{h}" rx="28" fill="{YELLOW}"/>',
        f'  <text x="64" y="106" font-family="{FONT_STACK}" font-size="60" font-weight="900" letter-spacing="-2.4" fill="{INK}">{total_repos} public repos shipped.</text>',
        f'  <text x="64" y="174" font-family="{FONT_STACK}" font-size="60" font-weight="900" letter-spacing="-2.4" fill="{INK}"><tspan fill="{COBALT_ON_YELLOW}">{ts_pct}%</tspan> written in TypeScript.</text>',
        f'  <text x="64" y="218" font-family="{FONT_STACK}" font-size="23" font-weight="600" fill="{YELLOW_MUTED}">{data["live_demos"]} live demos deployed  ·  {data["stars"]} starred  ·  0 forks</text>',
    ]

    # Rounded dark hardware box silhouette holding 4x7 = 28 exact repo tiles
    bx, by, bw, bh = 64, 256, 226, 294
    parts.extend([
        # Little feet
        f'  <rect x="{bx + 26}" y="{by + bh - 4}" width="32" height="14" rx="4" fill="#11100C"/>',
        f'  <rect x="{bx + bw - 58}" y="{by + bh - 4}" width="32" height="14" rx="4" fill="#11100C"/>',
        # Main chassis
        f'  <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="26" fill="#11100C"/>',
        # Recessed screen frame
        f'  <rect x="{bx + 18}" y="{by + 18}" width="{bw - 36}" height="218" rx="10" fill="#1E1C16"/>',
        # Hardware indicator dot
        f'  <circle cx="{bx + bw - 34}" cy="{by + bh - 28}" r="11" fill="{YELLOW}"/>',
    ])

    # Expand 28 exact repo tiles colored by language
    tiles = []
    for l in langs:
        tiles.extend([l["color"]] * l["repos"])
    assert len(tiles) == 28, f"Expected 28 repo tiles, got {len(tiles)}"

    cols, rows = 4, 7
    pad_in = 8
    tgap = 6
    screen_x, screen_y = bx + 18 + pad_in, by + 18 + pad_in
    screen_w = bw - 36 - pad_in * 2
    screen_h = 218 - pad_in * 2
    tw = (screen_w - tgap * (cols - 1)) / cols
    th = (screen_h - tgap * (rows - 1)) / rows

    for idx, color in enumerate(tiles):
        r = idx // cols
        c = idx % cols
        tx = screen_x + c * (tw + tgap)
        ty = screen_y + r * (th + tgap)
        parts.append(
            f'  <rect x="{tx:.1f}" y="{ty:.1f}" width="{tw:.1f}" height="{th:.1f}" rx="4" fill="{color}"/>'
        )

    # Right-hand readout
    rx = 342
    parts.extend([
        f'  <text x="{rx}" y="316" font-family="{FONT_STACK}" font-size="18" font-weight="700" fill="{YELLOW_MUTED}">{data["username"]}</text>',
        f'  <text x="{rx}" y="388" font-family="{FONT_STACK}" font-size="68" font-weight="900" letter-spacing="-2.6" fill="{INK}">{total_repos} repos</text>',
        f'  <text x="{rx}" y="424" font-family="{FONT_STACK}" font-size="21" font-weight="800" fill="{COBALT_ON_YELLOW}">{ts_count} TypeScript ({ts_pct}%)</text>',
    ])

    # Balanced 2-column swatch legend (4 left, 3 right)
    lx0, ly0 = rx, 462
    col_step = 240
    row_step = 32
    for i, l in enumerate(langs):
        col = 0 if i < 4 else 1
        row = i if i < 4 else i - 4
        lx = lx0 + col * col_step
        ly = ly0 + row * row_step
        parts.extend([
            f'  <rect x="{lx}" y="{ly - 14}" width="18" height="18" rx="4" fill="{l["color"]}"/>',
            f'  <text x="{lx + 28}" y="{ly}" font-family="{FONT_STACK}" font-size="18" font-weight="700" fill="{INK}">{escape_xml(l["name"])} · {l["repos"]}</text>',
        ])

    parts.append(
        f'  <text x="64" y="596" font-family="{FONT_STACK}" font-size="15" font-weight="700" fill="{YELLOW_MUTED}">Primary languages detected via GitHub API · Snapshot December 27, 2026.</text>'
    )

    return svg_wrap(
        w,
        h,
        "28 public repos shipped. 43% written in TypeScript.",
        "Language breakdown across 28 original public repositories: 12 TypeScript, 4 Python, 4 JavaScript, 2 HTML, 1 Dart, 1 Java, and 4 Docs/Other.",
        "\n".join(parts),
    )


# ---------------------------------------------------------------------------
# 5. Off-White Minimal Monthly Bars (1200 x 520)
# ---------------------------------------------------------------------------
def build_monthly_bars(data: dict) -> str:
    w, h = 1200, 520
    monthly = data["monthly"]
    total = data["total_contributions"]
    max_val = max(m["count"] for m in monthly)

    plot_l = 64
    plot_r = 1136
    plot_t = 178
    plot_b = 446
    plot_h = plot_b - plot_t
    n = len(monthly)
    gap = 6
    bw = (plot_r - plot_l - gap * (n - 1)) / n

    parts = [
        f'  <rect width="{w}" height="{h}" rx="28" fill="{OFF_WHITE}"/>',
        f'  <text x="64" y="106" font-family="{FONT_STACK}" font-size="58" font-weight="900" letter-spacing="-2.4" fill="{INK}"><tspan fill="{COBALT}">{fmt_num(total)} contributions</tspan> in 2026.</text>',
    ]

    for i, m in enumerate(monthly):
        bx = plot_l + i * (bw + gap)
        is_peak = m["month"] == data["peak_month"]["month"]
        if m["count"] == 0:
            parts.append(
                f'  <rect x="{bx:.1f}" y="{plot_b - 3}" width="{bw:.1f}" height="3" fill="{INK}" opacity="0.2"/>'
            )
        else:
            bh = max(6, round((m["count"] / max_val) * plot_h))
            by = plot_b - bh
            fill = COBALT if is_peak else INK
            parts.append(
                f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{fill}"/>'
            )
            if m["count"] >= 150:
                lbl_color = COBALT if is_peak else INK
                parts.append(
                    f'  <text x="{bx + bw / 2:.1f}" y="{by - 12:.1f}" text-anchor="middle" font-family="{FONT_STACK}" font-size="16" font-weight="800" fill="{lbl_color}">{fmt_num(m["count"])}</text>'
                )

        parts.append(
            f'  <text x="{bx + bw / 2:.1f}" y="478" text-anchor="middle" font-family="{FONT_STACK}" font-size="16" font-weight="{800 if is_peak else 600}" fill="{COBALT if is_peak else MUTED}">{m["month"]}</text>'
        )

    parts.append(
        f'  <line x1="{plot_l}" y1="{plot_b}" x2="{plot_r}" y2="{plot_b}" stroke="{INK}" stroke-width="2.5"/>'
    )

    return svg_wrap(
        w,
        h,
        "5,143 contributions in 2026.",
        "Monthly bar chart of 2026 GitHub contributions from January to December, highlighting October as the peak month with 3,196 contributions.",
        "\n".join(parts),
    )


def main():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    outputs = {
        "01-hero-bento.svg": build_hero_bento(data),
        "02-streak-snake.svg": build_streak_snake(data),
        "03-monthly-rhythm.svg": build_monthly_rhythm(data),
        "04-stack-matrix.svg": build_stack_matrix(data),
        "05-monthly-bars.svg": build_monthly_bars(data),
    }

    for fname, content in outputs.items():
        path = OUT_DIR / fname
        path.write_text(content, encoding="utf-8")
        # Validate XML immediately
        ET.fromstring(content)
        print(f"OK  {path.relative_to(ROOT)} ({len(content):,} bytes)")


if __name__ == "__main__":
    main()
