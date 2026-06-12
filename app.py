from flask import Flask, request, jsonify, render_template_string
from ner import extract_entities, SAMPLE_TEXTS, ENTITY_COLORS, ENTITY_DESCRIPTIONS

app = Flask(__name__)

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>NER — Named Entity Recognizer</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#0c0e16;
  --surface:#13151f;
  --surface2:#1a1d2b;
  --surface3:#21253a;
  --border:#ffffff12;
  --border2:#ffffff20;
  --text:#e2e4ef;
  --muted:#666e87;
  --accent:#7b68ee;
  --accent2:#38bdf8;
  --font:'Inter',system-ui,sans-serif;
  --mono:'JetBrains Mono',monospace;
}
body{font-family:var(--font);background:var(--bg);color:var(--text);min-height:100vh;display:flex;flex-direction:column}

/* ── NAV ── */
nav{display:flex;align-items:center;justify-content:space-between;padding:16px 32px;border-bottom:1px solid var(--border);background:var(--surface)}
.logo{display:flex;align-items:center;gap:10px;font-weight:600;font-size:15px;letter-spacing:-.2px}
.logo-icon{width:30px;height:30px;border-radius:8px;background:linear-gradient(135deg,#7b68ee,#38bdf8);display:flex;align-items:center;justify-content:center;font-size:14px}
.nav-pills{display:flex;gap:6px}
.nav-pill{padding:5px 12px;border-radius:20px;font-size:12px;font-weight:500;border:1px solid var(--border2);color:var(--muted);cursor:pointer;transition:.15s;background:none}
.nav-pill:hover,.nav-pill.active{background:var(--accent);border-color:var(--accent);color:#fff}

/* ── LAYOUT ── */
main{display:grid;grid-template-columns:420px 1fr;flex:1;overflow:hidden}
.left-panel{padding:28px 24px;border-right:1px solid var(--border);display:flex;flex-direction:column;gap:16px;overflow-y:auto}
.right-panel{padding:28px 24px;overflow-y:auto;display:flex;flex-direction:column;gap:20px}

/* ── SECTION LABELS ── */
.section-label{font-size:10px;font-weight:600;letter-spacing:1.2px;text-transform:uppercase;color:var(--muted);margin-bottom:8px}

/* ── SAMPLE PILLS ── */
.sample-row{display:flex;flex-wrap:wrap;gap:6px}
.sample-pill{padding:5px 12px;border-radius:20px;font-size:12px;border:1px solid var(--border2);color:var(--muted);cursor:pointer;transition:.15s;background:none}
.sample-pill:hover{border-color:var(--accent);color:var(--accent)}
.sample-pill.active{background:#7b68ee18;border-color:var(--accent);color:var(--accent)}

/* ── TEXTAREA ── */
.textarea-wrap{position:relative}
textarea{width:100%;height:200px;background:var(--surface2);border:1px solid var(--border2);border-radius:10px;color:var(--text);font-family:var(--mono);font-size:13px;line-height:1.7;padding:14px;resize:none;outline:none;transition:.2s}
textarea:focus{border-color:var(--accent);background:var(--surface3)}
.char-count{position:absolute;bottom:10px;right:12px;font-size:11px;color:var(--muted)}

/* ── ANALYZE BTN ── */
.analyze-btn{width:100%;padding:13px;border-radius:10px;background:linear-gradient(135deg,#7b68ee,#38bdf8);border:none;color:#fff;font-size:14px;font-weight:600;cursor:pointer;transition:.2s;position:relative;overflow:hidden;letter-spacing:.3px}
.analyze-btn:hover{opacity:.9;transform:translateY(-1px)}
.analyze-btn:active{transform:translateY(0)}
.analyze-btn:disabled{opacity:.5;cursor:not-allowed;transform:none}
.btn-shine{position:absolute;top:0;left:-100%;width:60%;height:100%;background:linear-gradient(90deg,transparent,#ffffff22,transparent);transition:.4s}
.analyze-btn:hover .btn-shine{left:140%}

/* ── LEGEND ── */
.legend-grid{display:flex;flex-direction:column;gap:6px}
.legend-item{display:flex;align-items:center;gap:10px;padding:8px 10px;border-radius:8px;border:1px solid var(--border);transition:.15s;cursor:default}
.legend-item:hover{border-color:var(--border2);background:var(--surface2)}
.legend-dot{width:10px;height:10px;border-radius:50%;flex-shrink:0}
.legend-name{font-size:12px;font-weight:500;flex:1}
.legend-desc{font-size:11px;color:var(--muted)}
.legend-count{font-size:12px;font-weight:600;color:var(--accent);min-width:20px;text-align:right}

/* ── RIGHT: PLACEHOLDER ── */
.placeholder{display:flex;flex-direction:column;align-items:center;justify-content:center;flex:1;gap:12px;opacity:.4}
.placeholder-icon{font-size:48px}
.placeholder p{font-size:14px;color:var(--muted);text-align:center}

/* ── STAT CARDS ── */
.stats-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.stat-card{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:16px;text-align:center;transition:.2s}
.stat-card:hover{border-color:var(--border2)}
.stat-num{font-size:28px;font-weight:600;background:linear-gradient(135deg,#7b68ee,#38bdf8);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.stat-lbl{font-size:11px;color:var(--muted);margin-top:3px;text-transform:uppercase;letter-spacing:.8px}

/* ── HIGHLIGHTED TEXT BOX ── */
.highlight-box{background:var(--surface);border:1px solid var(--border);border-radius:12px;padding:20px;font-size:14px;line-height:2.1;font-family:var(--font)}
.highlight-box mark{border-radius:4px;padding:1px 5px;font-weight:500;cursor:default;transition:.15s}
.highlight-box mark:hover{filter:brightness(1.15)}
.ent-label{font-size:9px;font-weight:700;letter-spacing:.5px;vertical-align:super;margin-left:2px;opacity:.8}

/* ── ENTITY TABLE ── */
.entity-table{width:100%;border-collapse:collapse;font-size:13px}
.entity-table thead th{padding:10px 14px;text-align:left;font-size:11px;font-weight:600;letter-spacing:.6px;text-transform:uppercase;color:var(--muted);border-bottom:1px solid var(--border)}
.entity-table tbody tr{transition:.15s}
.entity-table tbody tr:hover{background:var(--surface2)}
.entity-table tbody td{padding:10px 14px;border-bottom:1px solid var(--border)}
.entity-table tbody tr:last-child td{border-bottom:none}
.ent-text{font-family:var(--mono);font-size:12px;font-weight:500}
.badge{display:inline-flex;align-items:center;gap:4px;padding:3px 9px;border-radius:20px;font-size:11px;font-weight:600}
.badge-dot{width:6px;height:6px;border-radius:50%}
.ent-desc{color:var(--muted);font-size:12px}

/* ── CHART BAR ── */
.bar-chart{display:flex;flex-direction:column;gap:8px}
.bar-row{display:flex;align-items:center;gap:10px}
.bar-label{font-size:12px;font-weight:500;min-width:72px;text-align:right;color:var(--muted)}
.bar-track{flex:1;height:8px;background:var(--surface3);border-radius:4px;overflow:hidden}
.bar-fill{height:100%;border-radius:4px;transition:width .6s cubic-bezier(.16,1,.3,1)}
.bar-count{font-size:12px;font-weight:600;min-width:24px;color:var(--text)}

/* ── CARD WRAPPER ── */
.card{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:20px}
.card-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:16px}
.card-title{font-size:13px;font-weight:600;color:var(--text)}

/* ── SCANNING LOADER ── */
.loader{display:none;align-items:center;gap:12px;padding:20px;background:var(--surface);border-radius:12px;border:1px solid var(--border)}
.loader.show{display:flex}
.scan-bar{width:200px;height:4px;background:var(--surface3);border-radius:2px;overflow:hidden}
.scan-fill{height:100%;background:linear-gradient(90deg,#7b68ee,#38bdf8);border-radius:2px;animation:scan 1.2s ease-in-out infinite alternate}
@keyframes scan{from{width:0%}to{width:100%}}
.loader-text{font-size:13px;color:var(--muted)}

/* ── FILTER TABS ── */
.filter-tabs{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px}
.filter-tab{padding:4px 12px;border-radius:20px;font-size:11px;font-weight:500;border:1px solid var(--border2);color:var(--muted);cursor:pointer;transition:.15s;background:none}
.filter-tab:hover{border-color:var(--border2);color:var(--text)}
.filter-tab.active{color:#fff;border-color:transparent}

.hidden{display:none!important}

@media(max-width:860px){
  main{grid-template-columns:1fr}
  .right-panel{border-top:1px solid var(--border)}
  .stats-grid{grid-template-columns:repeat(3,1fr)}
}
</style>
</head>
<body>

<nav>
  <div class="logo">
    <div class="logo-icon">🔍</div>
    NER Studio
  </div>
  <div class="nav-pills">
    <div class="nav-pill active">Analyzer</div>
    <div class="nav-pill">Docs</div>
    <div class="nav-pill">API</div>
  </div>
</nav>

<main>

<!-- ───── LEFT PANEL ───── -->
<div class="left-panel">

  <div>
    <div class="section-label">Try a sample</div>
    <div class="sample-row">
      <button class="sample-pill" onclick="loadSample('tech_news',this)">Tech News</button>
      <button class="sample-pill" onclick="loadSample('world_news',this)">World News</button>
      <button class="sample-pill" onclick="loadSample('sports_news',this)">Sports</button>
    </div>
  </div>

  <div>
    <div class="section-label">Input text</div>
    <div class="textarea-wrap">
      <textarea id="inputText" placeholder="Paste a news article, paragraph, or any text…" oninput="updateCount()"></textarea>
      <span class="char-count" id="charCount">0 chars</span>
    </div>
  </div>

  <button class="analyze-btn" onclick="analyze()" id="analyzeBtn">
    <div class="btn-shine"></div>
    Extract Entities
  </button>

  <!-- Legend (populated after analysis) -->
  <div id="legendSection" class="hidden">
    <div class="section-label">Entity types detected</div>
    <div class="legend-grid" id="legendGrid"></div>
  </div>

</div>

<!-- ───── RIGHT PANEL ───── -->
<div class="right-panel">

  <!-- Placeholder -->
  <div class="placeholder" id="placeholder">
    <div class="placeholder-icon">🧬</div>
    <p>Paste text on the left and click<br><strong>Extract Entities</strong> to begin</p>
  </div>

  <!-- Loader -->
  <div class="loader" id="loader">
    <div class="scan-bar"><div class="scan-fill"></div></div>
    <div class="loader-text">Scanning for entities…</div>
  </div>

  <!-- Results (hidden until ready) -->
  <div id="results" class="hidden">

    <!-- Stats -->
    <div class="stats-grid" id="statsGrid"></div>

    <!-- Highlighted text -->
    <div class="card">
      <div class="card-head">
        <span class="card-title">Annotated text</span>
      </div>
      <div class="highlight-box" id="highlightBox"></div>
    </div>

    <!-- Chart + Table row -->
    <div style="display:grid;grid-template-columns:1fr 1.8fr;gap:16px">

      <div class="card">
        <div class="card-head"><span class="card-title">Distribution</span></div>
        <div class="bar-chart" id="barChart"></div>
      </div>

      <div class="card">
        <div class="card-head">
          <span class="card-title">All entities</span>
        </div>
        <div class="filter-tabs" id="filterTabs"></div>
        <table class="entity-table">
          <thead><tr><th>Entity</th><th>Type</th><th>Description</th></tr></thead>
          <tbody id="entityBody"></tbody>
        </table>
      </div>

    </div>

  </div>

</div>
</main>

<script>
const SAMPLES = {{ samples|tojson }};
const COLORS  = {{ colors|tojson }};
let ALL_ENTITIES = [];
let ACTIVE_FILTER = 'ALL';

function updateCount(){
  const v = document.getElementById('inputText').value;
  document.getElementById('charCount').textContent = v.length + ' chars';
}

function loadSample(key, el){
  document.querySelectorAll('.sample-pill').forEach(b=>b.classList.remove('active'));
  el.classList.add('active');
  document.getElementById('inputText').value = SAMPLES[key];
  updateCount();
}

async function analyze(){
  const text = document.getElementById('inputText').value.trim();
  if(!text){document.getElementById('inputText').focus();return;}

  document.getElementById('placeholder').classList.add('hidden');
  document.getElementById('results').classList.add('hidden');
  document.getElementById('loader').classList.add('show');
  document.getElementById('analyzeBtn').disabled = true;

  const res  = await fetch('/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})});
  const data = await res.json();

  document.getElementById('loader').classList.remove('show');
  document.getElementById('analyzeBtn').disabled = false;
  render(data);
}

function render(data){
  ALL_ENTITIES = data.entities;

  // Stats
  const uniqueEnts = [...new Set(data.entities.map(e=>e.text))].length;
  document.getElementById('statsGrid').innerHTML = `
    <div class="stat-card"><div class="stat-num">${data.total_entities}</div><div class="stat-lbl">Mentions</div></div>
    <div class="stat-card"><div class="stat-num">${uniqueEnts}</div><div class="stat-lbl">Unique</div></div>
    <div class="stat-card"><div class="stat-num">${data.entity_types.length}</div><div class="stat-lbl">Types</div></div>
  `;

  // Highlighted text
  document.getElementById('highlightBox').innerHTML = buildHighlight(data);

  // Bar chart
  const groups = data.entity_groups;
  const maxCount = Math.max(...Object.values(groups).map(a=>a.length));
  document.getElementById('barChart').innerHTML = Object.entries(groups)
    .sort((a,b)=>b[1].length-a[1].length)
    .map(([label,items])=>{
      const c = COLORS[label]||'#888';
      const w = Math.round((items.length/maxCount)*100);
      return `<div class="bar-row">
        <div class="bar-label">${label}</div>
        <div class="bar-track"><div class="bar-fill" style="width:${w}%;background:${c}"></div></div>
        <div class="bar-count">${items.length}</div>
      </div>`;
    }).join('');

  // Legend
  document.getElementById('legendSection').classList.remove('hidden');
  document.getElementById('legendGrid').innerHTML = Object.entries(groups)
    .map(([label,items])=>{
      const c = COLORS[label]||'#888';
      const unique = [...new Set(items)].length;
      return `<div class="legend-item">
        <div class="legend-dot" style="background:${c}"></div>
        <div class="legend-name">${label}</div>
        <div class="legend-desc">${unique} unique</div>
        <div class="legend-count">${items.length}</div>
      </div>`;
    }).join('');

  // Filter tabs
  const types = ['ALL', ...data.entity_types];
  document.getElementById('filterTabs').innerHTML = types.map(t=>{
    const c = t==='ALL'?'#7b68ee':(COLORS[t]||'#888');
    const active = t==='ALL'?' active':'';
    return `<button class="filter-tab${active}" onclick="filterTable('${t}',this)" style="${t!=='ALL'?'':'border-color:'+c+';color:'+c}">${t}</button>`;
  }).join('');
  ACTIVE_FILTER = 'ALL';

  renderTable('ALL');
  document.getElementById('results').classList.remove('hidden');
}

function buildHighlight(data){
  const text = document.getElementById('inputText').value;
  const ents = data.entities.slice().sort((a,b)=>a.start-b.start);
  let out='', last=0;
  for(const e of ents){
    out += escHtml(text.slice(last,e.start));
    const c = COLORS[e.label]||'#888';
    out += `<mark style="background:${c}22;border:1px solid ${c}55;color:${c}" title="${e.label}">${escHtml(e.text)}<span class="ent-label">${e.label}</span></mark>`;
    last = e.end;
  }
  out += escHtml(text.slice(last));
  return out;
}

function escHtml(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}

function filterTable(type, el){
  ACTIVE_FILTER = type;
  document.querySelectorAll('.filter-tab').forEach(b=>{
    b.classList.remove('active');
    b.style.background='';
  });
  el.classList.add('active');
  const c = type==='ALL'?'#7b68ee':(COLORS[type]||'#888');
  el.style.background=c;
  el.style.borderColor=c;
  renderTable(type);
}

function renderTable(filter){
  const rows = filter==='ALL' ? ALL_ENTITIES : ALL_ENTITIES.filter(e=>e.label===filter);
  document.getElementById('entityBody').innerHTML = rows.map(e=>{
    const c = COLORS[e.label]||'#888';
    return `<tr>
      <td><span class="ent-text">${escHtml(e.text)}</span></td>
      <td><span class="badge" style="background:${c}22;border:1px solid ${c}44;color:${c}">
        <span class="badge-dot" style="background:${c}"></span>${e.label}
      </span></td>
      <td class="ent-desc">${e.description}</td>
    </tr>`;
  }).join('') || `<tr><td colspan="3" style="color:var(--muted);text-align:center;padding:20px">No entities found</td></tr>`;
}
</script>
</body>
</html>"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE, samples=SAMPLE_TEXTS, colors=ENTITY_COLORS)

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    text = data.get("text","").strip()
    if not text:
        return jsonify({"error":"No text"}), 400
    result = extract_entities(text)
    return jsonify(result)

if __name__ == "__main__":
    print("🚀  http://localhost:5000")
    app.run(debug=True, port=5000)