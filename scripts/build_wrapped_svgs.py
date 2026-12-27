"""Generate five self-contained, GitHub-safe SVG posters from full 2026 GitHub data (public + private)."""

import json
import math
import statistics
import xml.etree.ElementTree as ET
from datetime import datetime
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


def fmt_date_short(iso: str) -> str:
    return datetime.strptime(iso, "%Y-%m-%d").strftime("%b %-d") if False else datetime.strptime(iso, "%Y-%m-%d").strftime("%b %d").replace(" 0", " ")


def fmt_date_long(iso: str) -> str:
    return datetime.strptime(iso, "%Y-%m-%d").strftime("%B %d, %Y").replace(" 0", " ")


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
    pub_repos = data.get("public_repos", total_repos)
    priv_repos = data.get("private_repos", 0)
    live_demos = data["live_demos"]
    stars = data["stars"]

    total_font_size = 96 if len(fmt_num(total)) >= 6 else 108
    repo_sub = (
        f"{pub_repos} public · {priv_repos} private repos"
        if priv_repos > 0
        else "original public repositories"
    )
    streak_range = f"{fmt_date_short(streak['start'])} – {fmt_date_short(streak['end'])}"

    parts = [
        f'  <rect width="{w}" height="{h}" rx="28" fill="{CREAM}"/>',
        f'  <text x="40" y="64" font-family="{FONT_STACK}" font-size="38" font-weight="900" letter-spacing="-1.4" fill="{INK}">felich</text>',
        f'  <text x="{w - 40}" y="62" text-anchor="end" font-family="{FONT_STACK}" font-size="28" font-weight="600" letter-spacing="-0.6" fill="{MUTED}">Wrapped 2026</text>',
        # Left tall dark card
        f'  <rect x="36" y="88" width="556" height="552" rx="24" fill="{INK}"/>',
        f'  <text x="72" y="138" font-family="{FONT_STACK}" font-size="22" font-weight="500" fill="#C8C2B8">contributions in 2026 (incl. private)</text>',
        f'  <text x="68" y="226" font-family="{FONT_STACK}" font-size="{total_font_size}" font-weight="900" letter-spacing="-3.8" fill="{CREAM}">{fmt_num(total)}</text>',
        # Legend
        f'  <rect x="72" y="272" width="14" height="14" rx="4" fill="{COBALT_BAR}"/>',
        f'  <text x="95" y="286" font-family="{FONT_STACK}" font-size="18" font-weight="600" fill="{CREAM}">Peak: {peak_month["month"]} ({fmt_num(peak_month["count"])})</text>',
        f'  <rect x="308" y="272" width="14" height="14" rx="4" fill="{AMBER_CAP}"/>',
        f'  <text x="331" y="286" font-family="{FONT_STACK}" font-size="18" font-weight="600" fill="{CREAM}">{avg_day} / active day</text>',
    ]

    # Left bottom 3 chunky columns: Sep, Oct, Nov
    focus_months = [m for m in monthly if m["month"] in ("Sep", "Oct", "Nov")]
    max_focus = max(m["count"] for m in focus_months)
    col_x0 = 72
    col_gap = 14
    col_w = (556 - 72 - col_gap * 2) / 3
    track_top = 312
    track_h = 268
    for idx, m in enumerate(focus_months):
        cx = col_x0 + idx * (col_w + col_gap)
        ratio = m["count"] / max_focus
        bar_h = max(36, round(ratio * (track_h - 16)))
        bar_y = track_top + track_h - bar_h
        is_peak = m["month"] == peak_month["month"]
        parts.append(
            f'  <rect x="{cx:.1f}" y="{track_top}" width="{col_w:.1f}" height="{track_h}" rx="14" fill="#171C28"/>'
        )
        parts.append(
            f'  <rect x="{cx:.1f}" y="{bar_y:.1f}" width="{col_w:.1f}" height="{bar_h:.1f}" rx="14" fill="{COBALT_BAR}"/>'
        )
        if is_peak:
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
        parts.append(
            f'  <text x="{cx + col_w / 2:.1f}" y="614" text-anchor="middle" font-family="{FONT_STACK}" font-size="18" font-weight="600" fill="#B5BDCB">{m["month"]} 2026</text>'
        )

    # Right 4 stacked bento tiles
    rx, rw, rh, rgap, ry0 = 608, 556, 126, 16, 88

    # Tile 1: Cobalt — 30 repos
    y1 = ry0
    parts.extend([
        f'  <rect x="{rx}" y="{y1}" width="{rw}" height="{rh}" rx="20" fill="{COBALT}"/>',
        f'  <text x="{rx + 32}" y="{y1 + 74}" font-family="{FONT_STACK}" font-size="68" font-weight="900" letter-spacing="-2.5" fill="#FFFFFF">{total_repos}</text>',
        f'  <text x="{rx + 34}" y="{y1 + 106}" font-family="{FONT_STACK}" font-size="20" font-weight="500" fill="#E6ECFF">{escape_xml(repo_sub)}</text>',
        f'  <rect x="{rx + 378}" y="{y1 + 30}" width="146" height="30" rx="15" fill="#0C31A1"/>',
        f'  <text x="{rx + 451}" y="{y1 + 50}" text-anchor="middle" font-family="{FONT_STACK}" font-size="15" font-weight="700" fill="#FFFFFF">{live_demos} live demos</text>',
        f'  <rect x="{rx + 378}" y="{y1 + 68}" width="146" height="30" rx="15" fill="#0C31A1"/>',
        f'  <text x="{rx + 451}" y="{y1 + 88}" text-anchor="middle" font-family="{FONT_STACK}" font-size="15" font-weight="700" fill="#FFFFFF">{stars} starred repos</text>',
    ])

    # Tile 2: Acid Lime — Oct busiest month + 12 mini bars
    y2 = y1 + rh + rgap
    parts.extend([
        f'  <rect x="{rx}" y="{y2}" width="{rw}" height="{rh}" rx="20" fill="{LIME}"/>',
        f'  <text x="{rx + 32}" y="{y2 + 72}" font-family="{FONT_STACK}" font-size="60" font-weight="900" letter-spacing="-2" fill="{INK}">{peak_month["month"]}</text>',
        f'  <text x="{rx + 34}" y="{y2 + 105}" font-family="{FONT_STACK}" font-size="20" font-weight="500" fill="#232B05">busiest month · peak {peak_day["count"]}/day</text>',
    ])
    mb_x0, mb_base, mb_max_h, mb_w, mb_gap = rx + 308, y2 + 98, 72, 13, 6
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

    # Tile 3: Soft Mint — Longest streak
    y3 = y2 + rh + rgap
    parts.extend([
        f'  <rect x="{rx}" y="{y3}" width="{rw}" height="{rh}" rx="20" fill="{MINT}"/>',
        f'  <text x="{rx + 32}" y="{y3 + 74}" font-family="{FONT_STACK}" font-size="68" font-weight="900" letter-spacing="-2.5" fill="{MINT_INK}">{streak["length"]}</text>',
        f'  <text x="{rx + 34}" y="{y3 + 106}" font-family="{FONT_STACK}" font-size="20" font-weight="500" fill="{MINT_MUTED}">day longest streak</text>',
        f'  <text x="{rx + 522}" y="{y3 + 60}" text-anchor="end" font-family="{FONT_STACK}" font-size="20" font-weight="800" fill="{MINT_INK}">{escape_xml(streak_range)}</text>',
        f'  <text x="{rx + 522}" y="{y3 + 88}" text-anchor="end" font-family="{FONT_STACK}" font-size="16" font-weight="600" fill="{MINT_MUTED}">{fmt_num(streak["total_contributions"])} contributions</text>',
    ])

    # Tile 4: Warm Sand — Active days + real 18-week mini heatmap
    y4 = y3 + rh + rgap
    parts.extend([
        f'  <rect x="{rx}" y="{y4}" width="{rw}" height="{rh}" rx="20" fill="{WARM_SAND}"/>',
        f'  <text x="{rx + 32}" y="{y4 + 74}" font-family="{FONT_STACK}" font-size="68" font-weight="900" letter-spacing="-2.5" fill="#1C1917">{active_days}</text>',
        f'  <text x="{rx + 34}" y="{y4 + 106}" font-family="{FONT_STACK}" font-size="20" font-weight="500" fill="{MUTED}">active days in 2026</text>',
    ])
    heat_palette = ["#EAE2D6", "#FDBA74", "#FB923C", "#EA580C", "#9A3412"]
    weeks = data["weeks_grid"][-18:]
    cell, cgap = 11, 3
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
        f"{fmt_num(total)} contributions including private repositories, {total_repos} original repositories, {active_days} active days, {streak['length']}-day longest streak, busiest month {peak_month['month']} ({fmt_num(peak_month['count'])}).",
        "\n".join(parts),
    )


# ---------------------------------------------------------------------------
# 2. Orange Winding Streak Snake (1200 x 650) — dynamically sized for N days
# ---------------------------------------------------------------------------
def build_streak_snake(data: dict) -> str:
    w, h = 1200, 650
    streak = data["longest_streak"]
    days = streak["days"]
    n_total = len(days)
    # 2 curved U-turns of 3 wedges each => n_straight = n_total - 6
    turn_n = 3
    rem = n_total - turn_n * 2
    row_top_n = rem // 3 + (1 if rem % 3 >= 1 else 0)
    row_bot_n = rem // 3 + (1 if rem % 3 >= 2 else 0)
    row_mid_n = rem - row_top_n - row_bot_n
    if n_total == 49:
        row_top_n, row_mid_n, row_bot_n = 15, 13, 15
    assert row_top_n + turn_n + row_mid_n + turn_n + row_bot_n == n_total

    median_cnt = int(round(statistics.median(d["count"] for d in days)))
    streak_label = f"{fmt_date_long(streak['start']).replace(', 2026', '')} – {fmt_date_long(streak['end'])}"

    parts = [
        f'  <rect width="{w}" height="{h}" rx="28" fill="{ORANGE}"/>',
        f'  <text x="64" y="128" font-family="{FONT_STACK}" font-size="78" font-weight="900" letter-spacing="-3.2" fill="{ORANGE_INK}">One streak. <tspan fill="{ORANGE_CREAM}">{n_total} days.</tspan></text>',
    ]

    tile_h = 98
    gap = 6
    inner_r = 18
    outer_r = inner_r + tile_h
    mid_gap = inner_r * 2

    y_row1 = 176
    y_turn1 = y_row1 + outer_r
    y_row2 = y_row1 + tile_h + mid_gap
    y_turn2 = y_row2 + outer_r
    y_row3 = y_row2 + tile_h + mid_gap

    xL = 64 + outer_r
    xR = 1136 - outer_r

    def tile_color(day_obj: dict) -> str:
        return ORANGE_INK if day_obj["count"] >= median_cnt else ORANGE_CREAM

    def maybe_peak_dot(cx: float, cy: float, day_obj: dict):
        if day_obj["date"] == data["peak_day"]["date"]:
            parts.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="8" fill="{ORANGE}"/>')

    def draw_straight_row(slice_days, x_start: float, x_end: float, y: float, reverse: bool = False):
        n = len(slice_days)
        total_w = x_end - x_start
        tw = (total_w - gap * (n - 1)) / n
        for i, d in enumerate(slice_days):
            col_i = (n - 1 - i) if reverse else i
            tx = x_start + col_i * (tw + gap)
            fill = tile_color(d)
            parts.append(
                f'  <rect x="{tx:.1f}" y="{y:.1f}" width="{tw:.1f}" height="{tile_h}" rx="7" fill="{fill}"/>'
            )
            maybe_peak_dot(tx + tw / 2, y + tile_h / 2, d)

    def wedge_path(cx: float, cy: float, r_in: float, r_out: float, a0_deg: float, a1_deg: float) -> str:
        a0, a1 = math.radians(a0_deg), math.radians(a1_deg)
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
        gap_deg = math.degrees(6.0 / rmid)
        sign = 1.0 if span > 0 else -1.0
        for i, d in enumerate(slice_days):
            lead = 0.0 if i == 0 else gap_deg * 0.5
            trail = 0.0 if i == n - 1 else gap_deg * 0.5
            a0 = start_deg + i * step + sign * lead
            a1 = start_deg + (i + 1) * step - sign * trail
            fill = tile_color(d)
            parts.append(f'  <path d="{wedge_path(cx, cy, inner_r, outer_r, a0, a1)}" fill="{fill}"/>')
            amid = math.radians((a0 + a1) / 2)
            maybe_peak_dot(cx + rmid * math.cos(amid), cy + rmid * math.sin(amid), d)

    i1 = row_top_n
    i2 = i1 + turn_n
    i3 = i2 + row_mid_n
    i4 = i3 + turn_n

    draw_straight_row(days[0:i1], 64, xR - 6, y_row1, reverse=False)
    draw_turn(days[i1:i2], xR, y_turn1, -90, 90)
    draw_straight_row(days[i2:i3], xL + 6, xR - 6, y_row2, reverse=True)
    draw_turn(days[i3:i4], xL, y_turn2, -90, -270)
    draw_straight_row(days[i4:n_total], xL + 6, 1136, y_row3, reverse=False)

    parts.append(
        f'  <text x="64" y="592" font-family="{FONT_STACK}" font-size="18" font-weight="700" fill="{ORANGE_INK}">{escape_xml(streak_label)}  ·  {fmt_num(streak["total_contributions"])} contributions</text>'
    )
    parts.append(
        f'  <text x="1136" y="592" text-anchor="end" font-family="{FONT_STACK}" font-size="16" font-weight="700" fill="{ORANGE_INK}">Dark = {median_cnt}+/day (median)  ·  Light = &lt;{median_cnt}/day</text>'
    )

    return svg_wrap(
        w,
        h,
        f"One streak. {n_total} days.",
        f"Longest GitHub streak in 2026 (including private repos): {n_total} consecutive days from {streak_label}, totaling {fmt_num(streak['total_contributions'])} contributions.",
        "\n".join(parts),
    )


# ---------------------------------------------------------------------------
# 3. Warm Cream Monthly Rhythm Curve (1200 x 560)
# ---------------------------------------------------------------------------
def monotone_cubic_path(points):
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
        tangents[i] = 0.0 if m[i - 1] * m[i] <= 0 else (m[i - 1] + m[i]) / 2.0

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
        cmds.append(
            f"C {xs[i] + h:.2f} {ys[i] + tangents[i] * h:.2f}, "
            f"{xs[i + 1] - h:.2f} {ys[i + 1] - tangents[i + 1] * h:.2f}, "
            f"{xs[i + 1]:.2f} {ys[i + 1]:.2f}"
        )
    return " ".join(cmds)


def build_monthly_rhythm(data: dict) -> str:
    w, h = 1200, 560
    monthly = data["monthly"]
    total = data["total_contributions"]
    peak_idx = max(range(len(monthly)), key=lambda i: monthly[i]["count"])
    peak_m = monthly[peak_idx]
    peak_pct = round(peak_m["count"] * 100 / total)

    # Quiet stretch = first 6 months (Jan–Jun) when combined < 5% of total
    quiet_months = 6
    quiet_sum = sum(m["count"] for m in monthly[:quiet_months])

    plot_l, plot_r, plot_t, plot_b = 64, 1136, 224, 492
    plot_h = plot_b - plot_t
    step = (plot_r - plot_l) / (len(monthly) - 1)

    pts = [
        (plot_l + i * step, plot_b - (m["count"] / peak_m["count"]) * (plot_h - 14))
        for i, m in enumerate(monthly)
    ]

    line_d = monotone_cubic_path(pts)
    area_d = f"{line_d} L {pts[-1][0]:.2f} {plot_b:.2f} L {pts[0][0]:.2f} {plot_b:.2f} Z"

    qz_x0 = pts[0][0]
    qz_x1 = pts[quiet_months - 1][0] + step * 0.45
    pk_x = pts[peak_idx][0]

    parts = [
        '  <defs>',
        '    <linearGradient id="sunsetGrad" x1="0%" y1="0%" x2="100%" y2="0%">',
        '      <stop offset="0%" stop-color="#4C1D95"/>',
        '      <stop offset="40%" stop-color="#BE123C"/>',
        '      <stop offset="66%" stop-color="#F25016"/>',
        '      <stop offset="81%" stop-color="#FFBF14"/>',
        '      <stop offset="92%" stop-color="#C2410C"/>',
        '      <stop offset="100%" stop-color="#5B21B6"/>',
        '    </linearGradient>',
        '  </defs>',
        f'  <rect width="{w}" height="{h}" rx="28" fill="{CURVE_BG}"/>',
        f'  <text x="64" y="102" font-family="{FONT_STACK}" font-size="60" font-weight="900" letter-spacing="-2.4" fill="{INK}">Quiet from <tspan fill="#C43E08">Jan to Jun.</tspan></text>',
        f'  <text x="64" y="148" font-family="{FONT_STACK}" font-size="28" font-weight="500" fill="{MUTED}">October alone brought <tspan font-weight="800" fill="{INK}">{fmt_num(peak_m["count"])} contributions</tspan> ({peak_pct}% of the year).</text>',
        f'  <rect x="{qz_x0:.1f}" y="206" width="{qz_x1 - qz_x0:.1f}" height="{plot_b - 206}" fill="#FDE9DA"/>',
        f'  <text x="{qz_x0 + 18:.1f}" y="236" font-family="{FONT_STACK}" font-size="16" font-weight="700" fill="#9A3412">Quiet stretch · {quiet_sum} total</text>',
        f'  <path d="{area_d}" fill="url(#sunsetGrad)"/>',
        f'  <line x1="{plot_l}" y1="{plot_b}" x2="{plot_r}" y2="{plot_b}" stroke="{INK}" stroke-width="2.5"/>',
        f'  <line x1="{pk_x:.1f}" y1="204" x2="{pk_x:.1f}" y2="{plot_b}" stroke="{INK}" stroke-width="2.2"/>',
        f'  <text x="{pk_x:.1f}" y="192" text-anchor="middle" font-family="{FONT_STACK}" font-size="22" font-weight="900" fill="{INK}">{peak_m["month"]} · {fmt_num(peak_m["count"])}</text>',
    ]

    for i, m in enumerate(monthly):
        mx = pts[i][0]
        is_peak = i == peak_idx
        parts.append(
            f'  <text x="{mx:.1f}" y="522" text-anchor="middle" font-family="{FONT_STACK}" font-size="16" font-weight="{800 if is_peak else 600}" fill="{INK if is_peak else MUTED}">{m["month"]}</text>'
        )

    return svg_wrap(
        w,
        h,
        "Quiet from Jan to Jun. Peak in October.",
        f"Monthly 2026 GitHub contributions curve (including private repos) showing a quiet stretch from January to June ({quiet_sum} total) and a peak in {peak_m['month']} ({fmt_num(peak_m['count'])} contributions).",
        "\n".join(parts),
    )


# ---------------------------------------------------------------------------
# 4. Butter Yellow Stack Matrix (1200 x 620) — 5x6 = 30 exact repo tiles
# ---------------------------------------------------------------------------
def build_stack_matrix(data: dict) -> str:
    w, h = 1200, 620
    langs = data["languages"]
    total_repos = data["total_repos"]
    pub_repos = data.get("public_repos", total_repos)
    priv_repos = data.get("private_repos", 0)
    ts_count = next(l["repos"] for l in langs if l["name"] == "TypeScript")
    ts_pct = round(ts_count * 100 / total_repos)

    sub_line = (
        f"{pub_repos} public  ·  {priv_repos} private  ·  {data['live_demos']} live demos  ·  {data['stars']} starred"
        if priv_repos > 0
        else f"{data['live_demos']} live demos deployed  ·  {data['stars']} starred  ·  0 forks"
    )

    parts = [
        f'  <rect width="{w}" height="{h}" rx="28" fill="{YELLOW}"/>',
        f'  <text x="64" y="106" font-family="{FONT_STACK}" font-size="60" font-weight="900" letter-spacing="-2.4" fill="{INK}">{total_repos} repositories shipped.</text>',
        f'  <text x="64" y="174" font-family="{FONT_STACK}" font-size="60" font-weight="900" letter-spacing="-2.4" fill="{INK}"><tspan fill="{COBALT_ON_YELLOW}">{ts_pct}%</tspan> written in TypeScript.</text>',
        f'  <text x="64" y="218" font-family="{FONT_STACK}" font-size="23" font-weight="600" fill="{YELLOW_MUTED}">{escape_xml(sub_line)}</text>',
    ]

    # Rounded dark hardware box holding 5x6 = 30 exact repo tiles
    bx, by, bw, bh = 64, 256, 232, 294
    parts.extend([
        f'  <rect x="{bx + 26}" y="{by + bh - 4}" width="32" height="14" rx="4" fill="#11100C"/>',
        f'  <rect x="{bx + bw - 58}" y="{by + bh - 4}" width="32" height="14" rx="4" fill="#11100C"/>',
        f'  <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="26" fill="#11100C"/>',
        f'  <rect x="{bx + 18}" y="{by + 18}" width="{bw - 36}" height="218" rx="10" fill="#1E1C16"/>',
        f'  <circle cx="{bx + bw - 34}" cy="{by + bh - 28}" r="11" fill="{YELLOW}"/>',
    ])

    tiles = []
    for l in langs:
        tiles.extend([l["color"]] * l["repos"])
    assert len(tiles) == total_repos

    cols, rows = 5, 6
    pad_in, tgap = 8, 6
    screen_x, screen_y = bx + 18 + pad_in, by + 18 + pad_in
    screen_w = bw - 36 - pad_in * 2
    screen_h = 218 - pad_in * 2
    tw = (screen_w - tgap * (cols - 1)) / cols
    th = (screen_h - tgap * (rows - 1)) / rows

    for idx, color in enumerate(tiles):
        r, c = idx // cols, idx % cols
        tx = screen_x + c * (tw + tgap)
        ty = screen_y + r * (th + tgap)
        parts.append(
            f'  <rect x="{tx:.1f}" y="{ty:.1f}" width="{tw:.1f}" height="{th:.1f}" rx="4" fill="{color}"/>'
        )

    rx = 348
    parts.extend([
        f'  <text x="{rx}" y="316" font-family="{FONT_STACK}" font-size="18" font-weight="700" fill="{YELLOW_MUTED}">{data["username"]}</text>',
        f'  <text x="{rx}" y="388" font-family="{FONT_STACK}" font-size="68" font-weight="900" letter-spacing="-2.6" fill="{INK}">{total_repos} repos</text>',
        f'  <text x="{rx}" y="424" font-family="{FONT_STACK}" font-size="21" font-weight="800" fill="{COBALT_ON_YELLOW}">{ts_count} TypeScript ({ts_pct}%)</text>',
    ])

    # Balanced 2-column swatch legend (4 left, 3 right)
    lx0, ly0, col_step, row_step = rx, 462, 240, 32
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
        f'  <text x="64" y="596" font-family="{FONT_STACK}" font-size="15" font-weight="700" fill="{YELLOW_MUTED}">Primary languages across all owned non-fork repos (incl. private) · Snapshot December 27, 2026.</text>'
    )

    return svg_wrap(
        w,
        h,
        f"{total_repos} repositories shipped. {ts_pct}% written in TypeScript.",
        f"Language breakdown across {total_repos} owned non-fork repositories ({pub_repos} public, {priv_repos} private): "
        + ", ".join(f"{l['repos']} {l['name']}" for l in langs)
        + ".",
        "\n".join(parts),
    )


# ---------------------------------------------------------------------------
# 5. Off-White Minimal Monthly Bars (1200 x 520)
# ---------------------------------------------------------------------------
def build_monthly_bars(data: dict) -> str:
    w, h = 1200, 520
    monthly = data["monthly"]
    total = data["total_contributions"]
    peak_m = data["peak_month"]
    max_val = peak_m["count"]

    plot_l, plot_r, plot_t, plot_b = 64, 1136, 178, 446
    plot_h = plot_b - plot_t
    n = len(monthly)
    gap = 6
    bw = (plot_r - plot_l - gap * (n - 1)) / n

    parts = [
        f'  <rect width="{w}" height="{h}" rx="28" fill="{OFF_WHITE}"/>',
        f'  <text x="64" y="106" font-family="{FONT_STACK}" font-size="56" font-weight="900" letter-spacing="-2.4" fill="{INK}"><tspan fill="{COBALT}">{fmt_num(total)} contributions</tspan> in 2026.</text>',
    ]

    for i, m in enumerate(monthly):
        bx = plot_l + i * (bw + gap)
        is_peak = m["month"] == peak_m["month"]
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
            if m["count"] >= 250:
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
        f"{fmt_num(total)} contributions in 2026.",
        f"Monthly bar chart of 2026 GitHub contributions (including private repos) from January to December, peaking in {peak_m['month']} with {fmt_num(peak_m['count'])} contributions.",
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
        ET.fromstring(content)
        print(f"OK  {path.relative_to(ROOT)} ({len(content):,} bytes)")


if __name__ == "__main__":
    main()
