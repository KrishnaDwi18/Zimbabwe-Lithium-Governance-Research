"""Render the portfolio page from the validated public summary."""
import argparse
import html
import json
from pathlib import Path


def bars(values):
    scale = max(values.values(), default=1)
    return ''.join(
        f'<li><span>{html.escape(label)}</span><div class="track" aria-hidden="true">'
        f'<i style="width:{value / scale:.2%}"></i></div><strong>{value}</strong></li>'
        for label, value in values.items()
    )


def render(data):
    rows = data["production"]
    ceiling = max(r["tonnes"] or 0 for r in rows) or 1
    chart = ''.join(
        f'<div class="year"><span class="value">{r["tonnes"]:,}</span>'
        f'<i class="{"estimate" if r["status"] == "Estimated" else "published"}" '
        f'style="height:{r["tonnes"] / ceiling * 78:.3f}%"></i>'
        f'<span>{r["year"]}</span></div>'
        for r in rows if r["tonnes"] is not None
    )
    table = ''.join(
        f'<tr><th scope="row">{r["year"]}</th><td>'
        f'{format(r["tonnes"], ",") if r["tonnes"] is not None else "—"}</td>'
        f'<td>{html.escape(r["status"])}</td></tr>' for r in rows
    )
    n = data["discourse"]
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Zimbabwe Lithium Governance | Research Portfolio</title>
<style>
:root{{--ink:#1c332d;--muted:#4b6058;--paper:#f6f4ea;--accent:#0e6759;--gold:#a56320;--rule:#cdd5c9}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--paper);color:var(--ink);font:1rem/1.6 system-ui,sans-serif}}
a{{color:var(--accent);text-underline-offset:.2em}} header,main,footer{{max-width:72rem;margin:auto;padding:2rem clamp(1.2rem,5vw,4rem)}}
header{{padding-top:4rem;padding-bottom:2.2rem;border-bottom:1px solid var(--rule)}}
h1,h2,h3,p{{margin:0 0 .75rem}} h1,h2{{font-family:Georgia,serif;line-height:1.08}} h1{{font-size:clamp(2.7rem,8vw,6rem);max-width:12ch}} h2{{font-size:clamp(1.8rem,4vw,2.7rem)}} h3{{font-size:1.1rem}}
header p{{max-width:52ch;color:var(--muted);font-size:1.15rem}} nav{{display:flex;flex-wrap:wrap;gap:.45rem 1.4rem;margin-top:1.5rem}}
section{{padding:2rem 0;border-bottom:1px solid var(--rule)}} .muted,figcaption{{color:var(--muted)}} figure{{margin:1.5rem 0}}
.plot{{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(4rem,1fr);overflow-x:auto;height:16rem;padding-top:1rem;padding-bottom:.4rem;border-bottom:1px solid var(--rule)}}
.year{{display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:.28rem;font-size:.78rem;white-space:nowrap}} .year i{{width:62%;min-height:2px}}
.published,.track i{{background:var(--accent)}} .estimate{{background:repeating-linear-gradient(135deg,#a56320 0 5px,#f2ce93 5px 9px)}} .value,strong,td{{font-variant-numeric:tabular-nums}}
.key{{display:flex;gap:1rem;flex-wrap:wrap;margin-top:.7rem}} .key i{{display:inline-block;width:.9rem;height:.9rem;margin-right:.4rem;vertical-align:middle}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(20rem,100%),1fr));gap:1.5rem}}
.panel{{background:#fffdf7;border:1px solid var(--rule);padding:1.15rem}} ul.bars{{padding:0;list-style:none}} .bars li{{display:grid;grid-template-columns:minmax(8.5rem,1.25fr) minmax(2rem,1fr) 2rem;align-items:center;gap:.55rem;margin:.48rem 0;font-size:.93rem}}
.track{{height:.62rem;background:#e2e8e1}} .track i{{display:block;height:100%}} details{{margin:.9rem 0}} summary{{cursor:pointer;color:var(--accent)}}
table{{width:100%;max-width:56rem;border-collapse:collapse;text-align:left}} th,td{{padding:.45rem .5rem;border-bottom:1px solid var(--rule)}} footer{{font-size:.9rem;color:var(--muted)}}
</style></head>
<body>
<header>
<h1>Zimbabwe Lithium Governance</h1>
<p>Evidence from four mining cases, national production records, and a coded corpus of institutional and independent accounts.</p>
<nav aria-label="Sections"><a href="#production">Production</a><a href="#coverage">Evidence coverage</a><a href="#discourse">Discourse</a><a href="methodology.md">Methods and data dictionary</a></nav>
</header><main>
<section id="production"><h2>National lithium production</h2>
<p class="muted">Contained lithium tonnes in the reconciled USGS series. Values for 2021–2025 are estimates. A 2026 value was unavailable in the research database.</p>
<figure><div class="plot" aria-hidden="true">{chart}</div>
<figcaption class="key"><span><i class="published"></i>Earlier values as published</span><span><i class="estimate"></i>Estimates</span></figcaption>
<details><summary>Read the production values as a table</summary><table><thead><tr><th>Year</th><th>Contained lithium tonnes</th><th>Status</th></tr></thead><tbody>{table}</tbody></table></details></figure></section>
<section id="coverage"><h2>Evidence across the cases</h2><p class="muted">These counts describe the records available for analysis. Mine observations and climate justice records use different units of analysis.</p>
<div class="grid"><article class="panel"><h3>Mine observations</h3><ul class="bars">{bars(data["mine_records"])}</ul></article>
<article class="panel"><h3>Climate justice records</h3><ul class="bars">{bars(data["justice_records"])}</ul></article></div></section>
<section id="discourse"><h2>Discourse and counter-evidence</h2><p>{n["excerpts"]} coded excerpts from {n["actor_labels"]} actor labels. The {n["counter_evidence"]} counter-evidence excerpts are included in that total.</p>
<div class="panel"><h3>Coded excerpts by theme</h3><ul class="bars">{bars(data["discourse_themes"])}</ul></div></section>
</main><footer><a href="https://github.com/KrishnaDwi18/Zimbabwe-Lithium-Governance-Research">Project repository</a> · <a href="summary.json">Download aggregate data</a> · <a href="methodology.md">Methods and definitions</a></footer>
</body></html>
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(render(json.loads(args.summary.read_text(encoding="utf-8-sig"))), encoding="utf-8")


