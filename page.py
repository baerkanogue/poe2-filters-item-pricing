PAGE_CODE: str = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Pricing Chart</title>
<style>
    h2 { text-align: center; }
    body { font-family: sans-serif; background: #1e1e1e; color: #ddd; margin: 0 auto; max-width: 900px; padding: 16px; }
    .row { display: flex; align-items: center; gap: 12px; height: 40px; }
    .icon { width: 32px; height: 32px; object-fit: contain; flex-shrink: 0; }
    .name { width: 280px; flex-shrink: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .track { flex-grow: 1; }
    .bar { height: 18px; background: #4c78a8; border-radius: 3px; }
    .value { width: 110px; text-align: right; flex-shrink: 0; font-variant-numeric: tabular-nums; }
    .header { font-weight: bold; color: #aaa; border-bottom: 1px solid #444; position: sticky; top: 0; background: #1e1e1e; z-index: 1; }
    .icon-spacer { width: 32px; flex-shrink: 0; }
    .header .track { white-space: nowrap; }
</style>
</head>
<body>
<h2>Pricing Chart</h2>
<div class="row header">
  <div class="icon-spacer"></div>
  <span class="name">Item</span>
  <div class="track">Logarithmic scale</div>
  <span class="value">Exact score</span>
</div>
__ROWS__
</body>
</html>
"""
