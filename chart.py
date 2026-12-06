import html
import math
import webbrowser
from pathlib import Path
from urllib.parse import quote

import data

PAGE_TEMPLATE: str = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Items Pricing Chart</title>
<style>
    body { font-family: sans-serif; background: #1e1e1e; color: #ddd; margin: 0 auto; max-width: 900px; padding: 16px; }
    .row { display: flex; align-items: center; gap: 12px; height: 40px; }
    .icon { width: 32px; height: 32px; object-fit: contain; flex-shrink: 0; }
    .name { width: 280px; flex-shrink: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .track { flex-grow: 1; }
    .bar { height: 18px; background: #4c78a8; border-radius: 3px; }
    .value { width: 110px; text-align: right; flex-shrink: 0; font-variant-numeric: tabular-nums; }
    .header { font-weight: bold; color: #aaa; border-bottom: 1px solid #444; position: sticky; top: 0; background: #1e1e1e; z-index: 1; }
    .icon-spacer { width: 32px; flex-shrink: 0; }
</style>
</head>
<body>
<h2>Item scores (log scale)</h2>
<div class="row header">
  <div class="icon-spacer"></div>
  <span class="name">Item name</span>
  <div class="track"></div>
  <span class="value">Score</span>
</div>
__ROWS__
</body>
</html>
"""


def main() -> None:
    items: list[data.Item] | None = data.get_items_priced()
    if not items:
        return

    output_path: Path = Path("chart.html")
    output_path.write_text(build_page(items), encoding="utf-8")
    webbrowser.open(output_path.resolve().as_uri())


def build_page(items: list[data.Item]) -> str:
    log_values: list[float] = [math.log10(item.value) for item in items]
    lowest_log: float = min(log_values)
    highest_log: float = max(log_values)

    rows: list[str] = [
        build_row(item, log_value, lowest_log, highest_log)
        for item, log_value in zip(items, log_values)
    ]
    return PAGE_TEMPLATE.replace("__ROWS__", "\n".join(rows))


def build_row(
    item: data.Item, log_value: float, lowest_log: float, highest_log: float
) -> str:
    bar_percent: float = 2 + 98 * (log_value - lowest_log) / (highest_log - lowest_log)

    icon_html: str = '<div class="icon"></div>'
    if item.icon:
        icon_url: str = quote(Path(item.icon).as_posix())
        icon_html = f'<img class="icon" src="{icon_url}" loading="lazy">'

    return (
        f'<div class="row">'
        f"{icon_html}"
        f'<span class="name">{html.escape(item.pretty_name)}</span>'
        f'<div class="track"><div class="bar" style="width: {bar_percent:.1f}%"></div></div>'
        f'<span class="value">{item.value:,.2f}</span>'
        f"</div>"
    )


if __name__ == "__main__":
    main()
