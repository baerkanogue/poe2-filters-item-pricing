import html
import math
import webbrowser
from pathlib import Path
from urllib.parse import quote

import data
import page

PAGE_TEMPLATE: str = page.PAGE_CODE
TRANSITION_LENGTH: float = 0.05


Color = tuple[int, int, int]

GRADIENT_COLORS: list[Color] = [
    (151, 151, 151),
    (104, 146, 253),
    (120, 223, 118),
    (255, 83, 65),
    (255, 209, 74),
    (251, 166, 254),
    (255, 255, 255),
]


def main() -> None:
    report: data.Report | None = data.get_report()
    if not report:
        return
    items: list[data.Item] = report.items
    league_name: str = report.league_name

    output_path: Path = Path("chart.html")
    output_path.write_text(build_page(items, league_name), encoding="utf-8")
    webbrowser.open(output_path.resolve().as_uri())


def mix_colors(first: Color, second: Color, blend: float) -> str:
    red, green, blue = (
        round(start + (end - start) * blend) for start, end in zip(first, second)
    )
    return f"rgb({red}, {green}, {blue})"


def get_bar_color(fraction: float) -> str:
    tiers_count: int = len(GRADIENT_COLORS)
    position: float = fraction * tiers_count
    tier_index: int = min(int(position), tiers_count - 1)
    progress: float = position - tier_index

    color: Color = GRADIENT_COLORS[tier_index]
    half_transition: float = TRANSITION_LENGTH / 2
    if half_transition == 0:
        return mix_colors(color, color, 0)

    if tier_index < tiers_count - 1 and progress > 1 - half_transition:
        blend: float = 0.5 * (progress - (1 - half_transition)) / half_transition
        return mix_colors(color, GRADIENT_COLORS[tier_index + 1], blend)

    if tier_index > 0 and progress < half_transition:
        blend = 0.5 * (half_transition - progress) / half_transition
        return mix_colors(color, GRADIENT_COLORS[tier_index - 1], blend)

    return mix_colors(color, color, 0)


def build_page(items: list[data.Item], league_name: str) -> str:
    log_values: list[float] = [math.log10(item.value) for item in items]
    lowest_log: float = min(log_values)
    highest_log: float = max(log_values)

    rows: list[str] = [
        build_row(item, log_value, lowest_log, highest_log)
        for item, log_value in zip(items, log_values)
    ]
    title: str = f"{html.escape(league_name)} Pricing Chart"
    return PAGE_TEMPLATE.replace("__TITLE__", title).replace(
        "__ROWS__", "\n".join(rows)
    )


def build_row(
    item: data.Item,
    log_value: float,
    lowest_log: float,
    highest_log: float,
) -> str:
    bar_percent: float = 2 + 98 * (log_value - lowest_log) / (highest_log - lowest_log)
    bar_color: str = get_bar_color(
        (log_value - lowest_log) / (highest_log - lowest_log)
    )

    icon_html: str = '<div class="icon"></div>'
    if item.icon:
        icon_url: str = quote(Path(item.icon).as_posix())
        icon_html = f'<img class="icon" src="{icon_url}" loading="lazy">'

    return (
        f'<div class="row">'
        f"{icon_html}"
        f'<span class="name">{html.escape(item.pretty_name)}</span>'
        f'<div class="track"><div class="bar" style="width: {bar_percent:.1f}%; background: {bar_color}"></div></div>'
        f'<span class="value">{item.value:,.2f}</span>'
        f"</div>"
    )


if __name__ == "__main__":
    main()
