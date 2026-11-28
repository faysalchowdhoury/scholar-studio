"""Static GitHub Pages dashboard: docs/index.html (zero-dependency HTML/JS) + docs/data.json."""

from __future__ import annotations

import json
from pathlib import Path

from . import REPO_SLUG


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out


def build_data(state_dir: Path) -> dict:
    state_dir = Path(state_dir)
    ideas = read_jsonl(state_dir / "idea_archive.jsonl")
    metrics = read_jsonl(state_dir / "live_metrics.jsonl")
    brief_path = state_dir / "LATEST_BRIEF.md"
    stats_path = state_dir / "latest_stats.json"
    plan_path = state_dir / "latest_plan.json"
    stats = json.loads(stats_path.read_text(encoding="utf-8")) if stats_path.exists() else {}
    plan = json.loads(plan_path.read_text(encoding="utf-8")) if plan_path.exists() else {}
    papers = []
    for idea in ideas:
        for p in idea.get("top_papers", []):
            papers.append({**p, "date": idea.get("date")})
    return {
        "repo": REPO_SLUG,
        "stats": stats,
        "latest_brief_md": brief_path.read_text(encoding="utf-8") if brief_path.exists() else "",
        "latest_plan": {k: plan.get(k) for k in ("date", "title", "venues", "abstract", "keywords", "novelty")} if plan else {},
        "ideas": list(reversed(ideas))[:365],
        "papers": list(reversed(papers))[:2000],
        "metrics": metrics[-90:],
    }


INDEX_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Scholar Radar: Daily Research Intelligence</title>
<style>
:root{--bg:#fbfbfa;--fg:#1d1d1f;--mut:#5f6368;--card:#fff;--line:#e3e3e0;--acc:#0b5cad;--chip:#eef3fa}
@media (prefers-color-scheme:dark){:root{--bg:#121314;--fg:#e9e9e7;--mut:#a0a3a7;--card:#1b1c1e;--line:#2c2d30;--acc:#7cb3ff;--chip:#1f2a38}}
*{box-sizing:border-box}body{margin:0;font:15px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--fg)}
header{padding:28px 20px 12px;max-width:1180px;margin:auto}h1{margin:0;font-size:26px;letter-spacing:-.01em}
.sub{color:var(--mut);margin-top:4px}main{max-width:1180px;margin:auto;padding:0 20px 60px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:18px 0}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px}.kpi b{display:block;font-size:24px}.kpi span{color:var(--mut);font-size:13px}
nav{display:flex;gap:6px;border-bottom:1px solid var(--line);margin:12px 0 16px}nav button{background:none;border:0;padding:10px 14px;color:var(--mut);font:inherit;cursor:pointer;border-bottom:2px solid transparent}
nav button.on{color:var(--fg);border-color:var(--acc)}input[type=search]{width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg);font:inherit;margin-bottom:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-bottom:10px}.card h3{margin:0 0 4px;font-size:16px}
.meta{color:var(--mut);font-size:13px}.chip{display:inline-block;background:var(--chip);border-radius:999px;padding:1px 9px;font-size:12px;margin:2px 4px 0 0}
a{color:var(--acc)}pre{background:var(--chip);padding:12px;border-radius:8px;overflow:auto;white-space:pre;font-size:12.5px}
table{border-collapse:collapse;width:100%;font-size:13.5px;display:block;overflow:auto}th,td{border:1px solid var(--line);padding:6px 8px;vertical-align:top;text-align:left}
.brief h1{font-size:22px}.brief h2{font-size:18px;margin-top:28px;border-bottom:1px solid var(--line);padding-bottom:4px}.hidden{display:none}
.spark{display:flex;align-items:flex-end;gap:2px;height:42px;margin-top:6px}.spark i{flex:1;background:var(--acc);opacity:.75;border-radius:2px 2px 0 0;min-height:2px}
</style>
</head>
<body>
<header>
<h1>Scholar Radar</h1>
<div class="sub">Daily research intelligence: new papers & lab releases, gap analysis, novelty-checked research plans. <a href="https://github.com/__REPO__">GitHub</a></div>
</header>
<main>
<section class="kpis" id="kpis"></section>
<nav><button data-t="brief" class="on">Latest brief</button><button data-t="ideas">Idea archive</button><button data-t="papers">Papers</button></nav>
<section id="t-brief" class="brief"></section>
<section id="t-ideas" class="hidden"><input type="search" id="q-ideas" placeholder="Search ideas by title, architecture, domain, keyword…"><div id="ideas"></div></section>
<section id="t-papers" class="hidden"><input type="search" id="q-papers" placeholder="Search papers by title, lab, keyword…"><div id="papers"></div></section>
</main>
<script>
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function inline(s){s=esc(s);return s.replace(/`([^`]+)`/g,"<code>$1</code>").replace(/\*\*([^*]+)\*\*/g,"<b>$1</b>").replace(/\*([^*]+)\*/g,"<i>$1</i>").replace(/\[([^\]]+)\]\((https?:[^)\s]+)\)/g,'<a href="$2" rel="noopener">$1</a>')}
function md(src){const L=src.split("\n");let h="",i=0;while(i<L.length){let l=L[i];
 if(l.startsWith("```")){let b=[];i++;while(i<L.length&&!L[i].startsWith("```"))b.push(L[i++]);i++;h+="<pre>"+esc(b.join("\n"))+"</pre>";continue}
 let m=l.match(/^(#{1,4})\s+(.*)/);if(m){h+=`<h${m[1].length}>${inline(m[2])}</h${m[1].length}>`;i++;continue}
 if(l.startsWith("|")){let rows=[];while(i<L.length&&L[i].startsWith("|"))rows.push(L[i++]);const cells=r=>r.replace(/^\||\|$/g,"").split(/(?<!\\)\|/).map(c=>c.trim().replace(/\\\|/g,"|"));
  h+="<table><tr>"+cells(rows[0]).map(c=>"<th>"+inline(c)+"</th>").join("")+"</tr>"+rows.slice(2).map(r=>"<tr>"+cells(r).map(c=>"<td>"+inline(c)+"</td>").join("")+"</tr>").join("")+"</table>";continue}
 if(/^\s*([-*]|\d+\.)\s/.test(l)){let items=[];const ol=/^\s*\d+\./.test(l);while(i<L.length&&/^\s*([-*]|\d+\.)\s/.test(L[i]))items.push(L[i++].replace(/^\s*([-*]|\d+\.)\s/,""));h+=(ol?"<ol>":"<ul>")+items.map(x=>"<li>"+inline(x)+"</li>").join("")+(ol?"</ol>":"</ul>");continue}
 if(l.startsWith(">")){h+="<blockquote>"+inline(l.slice(1))+"</blockquote>";i++;continue}
 if(l.trim()==="---"){h+="<hr>";i++;continue}
 if(l.trim()){h+="<p>"+inline(l)+"</p>"}i++}return h}
function kpis(d){const s=d.stats||{},m=d.metrics||[];const bars=m.slice(-30).map(x=>x.new_papers||0),mx=Math.max(1,...bars);
 document.getElementById("kpis").innerHTML=[["Papers tracked",s.papers_tracked??0],["Ideas generated",s.ideas_generated??0],["New today",s.new_papers_today??0],["Last run",s.last_run_date??"–"]]
 .map(([k,v])=>`<div class="kpi"><b>${esc(v)}</b><span>${k}</span></div>`).join("")+`<div class="kpi"><span>New works / run (last 30)</span><div class="spark">${bars.map(b=>`<i style="height:${Math.round(100*b/mx)}%" title="${b}"></i>`).join("")}</div></div>`}
function ideas(d,q){q=q.toLowerCase();document.getElementById("ideas").innerHTML=(d.ideas||[]).filter(x=>!q||JSON.stringify(x).toLowerCase().includes(q)).map(x=>`<div class="card"><h3>${esc(x.title)}</h3><div class="meta">${esc(x.date)} · ${esc((x.venues||[]).join(", "))} · novelty distance ${esc(x.min_novelty_distance)}</div><p>${esc(x.abstract)}</p>${(x.keywords||[]).map(k=>`<span class="chip">${esc(k)}</span>`).join("")} <a href="https://github.com/${d.repo}/blob/main/state/daily_briefs/${esc(x.date)}.md">full brief</a></div>`).join("")||"<p class='meta'>No ideas yet. The first daily run will populate this archive.</p>"}
function papers(d,q){q=q.toLowerCase();document.getElementById("papers").innerHTML=(d.papers||[]).filter(x=>!q||JSON.stringify(x).toLowerCase().includes(q)).slice(0,300).map(p=>`<div class="card"><h3><a href="${esc(p.url)}" rel="noopener">${esc(p.title)}</a></h3><div class="meta">${esc(p.date)} · ${esc((p.labs||[]).join(", "))} · score ${esc((p.scores||{}).composite)}</div>${(p.code_links||[]).map(c=>`<a class="chip" href="${esc(c)}">code</a>`).join("")}</div>`).join("")||"<p class='meta'>No papers yet.</p>"}
fetch("data.json",{cache:"no-store"}).then(r=>r.json()).then(d=>{kpis(d);document.getElementById("t-brief").innerHTML=md(d.latest_brief_md||"No brief yet.");ideas(d,"");papers(d,"");
 document.getElementById("q-ideas").oninput=e=>ideas(d,e.target.value);document.getElementById("q-papers").oninput=e=>papers(d,e.target.value)});
document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>{document.querySelectorAll("nav button").forEach(x=>x.classList.toggle("on",x===b));["brief","ideas","papers"].forEach(t=>document.getElementById("t-"+t).classList.toggle("hidden",t!==b.dataset.t))});
</script>
</body>
</html>
"""


def build_site(state_dir: Path, docs_dir: Path) -> dict:
    docs_dir = Path(docs_dir)
    docs_dir.mkdir(parents=True, exist_ok=True)
    data = build_data(state_dir)
    (docs_dir / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (docs_dir / "index.html").write_text(INDEX_HTML.replace("__REPO__", REPO_SLUG), encoding="utf-8")
    (docs_dir / ".nojekyll").write_text("", encoding="utf-8")
    return data
