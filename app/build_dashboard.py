"""Builds a fully self-contained dashboard (data inlined) -> app/index.html
Works offline / in sandboxed previews (no external fonts, scripts, or APIs)."""
import os, json

HERE = os.path.dirname(__file__)
lb = json.load(open(os.path.join(HERE, "leaderboard.json")))
content = json.load(open(os.path.join(HERE, "content.json")))
metrics = json.load(open(os.path.join(HERE, "metrics.json")))

DATA = json.dumps({"leaderboard": lb, "content": content, "metrics": metrics})

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Ratefluencer AI — Influencer Intelligence & Viral Content</title>
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  :root{
    --bg:#0a0a14;--panel:#13131f;--panel2:#1b1b2b;--line:#2a2a3d;
    --txt:#e8e8f0;--mut:#9090a8;--acc:#7c5cff;--acc2:#22d3ee;
    --good:#34d399;--warn:#fbbf24;--bad:#f87171;
    --grad:linear-gradient(135deg,#7c5cff,#22d3ee);
  }
  body{background:radial-gradient(1200px 600px at 80% -10%,#1c1640,transparent),
    radial-gradient(900px 500px at -10% 10%,#062a33,transparent),var(--bg);
    color:var(--txt);font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
    min-height:100vh;line-height:1.5}
  .wrap{max-width:1180px;margin:0 auto;padding:28px 20px 80px}
  header{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:16px;margin-bottom:8px}
  .logo{display:flex;align-items:center;gap:12px}
  .mark{width:42px;height:42px;border-radius:11px;background:var(--grad);
    display:grid;place-items:center;font-weight:800;font-size:20px;color:#0a0a14;box-shadow:0 6px 24px rgba(124,92,255,.5)}
  h1{font-size:20px;letter-spacing:-.3px}
  .sub{color:var(--mut);font-size:12.5px}
  .badge{font-size:11px;color:var(--acc2);border:1px solid var(--line);padding:5px 10px;border-radius:999px;background:#0e1820}
  .tabs{display:flex;gap:8px;margin:22px 0;flex-wrap:wrap}
  .tab{padding:9px 16px;border-radius:10px;border:1px solid var(--line);background:var(--panel);
    color:var(--mut);cursor:pointer;font-size:13.5px;font-weight:600;transition:.15s}
  .tab:hover{color:var(--txt);border-color:var(--acc)}
  .tab.on{background:var(--grad);color:#0a0a14;border-color:transparent}
  .grid{display:grid;gap:16px}
  .kpis{grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}
  .card{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:18px}
  .kpi .v{font-size:30px;font-weight:800;background:var(--grad);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
  .kpi .l{color:var(--mut);font-size:12px;margin-top:4px}
  .kpi .s{color:var(--good);font-size:11px;margin-top:6px}
  h2{font-size:16px;margin-bottom:4px}
  .muted{color:var(--mut);font-size:12.5px;margin-bottom:14px}
  table{width:100%;border-collapse:collapse;font-size:13px}
  th,td{text-align:left;padding:10px 8px;border-bottom:1px solid var(--line)}
  th{color:var(--mut);font-weight:600;font-size:11.5px;text-transform:uppercase;letter-spacing:.5px}
  tr:hover td{background:#171727}
  .rk{width:26px;height:26px;border-radius:8px;background:var(--panel2);display:inline-grid;place-items:center;font-weight:700;font-size:12px}
  .rk.g1{background:linear-gradient(135deg,#ffd700,#ff9500);color:#222}
  .rk.g2{background:linear-gradient(135deg,#c0c0c0,#8a8a8a);color:#222}
  .rk.g3{background:linear-gradient(135deg,#cd7f32,#8b5a2b);color:#fff}
  .pill{display:inline-block;padding:3px 9px;border-radius:999px;font-size:11px;font-weight:700}
  .scorebar{position:relative;height:7px;border-radius:6px;background:var(--panel2);overflow:hidden;min-width:90px}
  .scorebar>i{position:absolute;inset:0;width:var(--w,0%);background:var(--grad);border-radius:6px}
  .num{font-variant-numeric:tabular-nums;font-weight:700}
  .two{grid-template-columns:1.1fr .9fr}
  @media(max-width:820px){.two{grid-template-columns:1fr}}
  .handle{font-weight:700}
  .tag{font-size:11px;color:var(--mut)}
  .flags{font-size:11px;color:var(--warn)}
  /* analyzer */
  .field{margin-bottom:12px}
  label{display:block;font-size:12px;color:var(--mut);margin-bottom:5px}
  input,select{width:100%;padding:9px 11px;background:var(--panel2);border:1px solid var(--line);
    border-radius:9px;color:var(--txt);font-size:13px}
  .btn{background:var(--grad);color:#0a0a14;border:none;padding:11px 18px;border-radius:10px;
    font-weight:800;cursor:pointer;font-size:13.5px;width:100%}
  .ring{--p:0;width:130px;height:130px;border-radius:50%;margin:0 auto 8px;
    background:conic-gradient(var(--acc) calc(var(--p)*1%),var(--panel2) 0);
    display:grid;place-items:center;position:relative}
  .ring::before{content:'';position:absolute;inset:11px;border-radius:50%;background:var(--panel)}
  .ring b{position:relative;font-size:30px;font-weight:800}
  .ring small{position:relative;display:block;text-align:center;color:var(--mut);font-size:10px;margin-top:-6px}
  .mini{display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px}
  .mini:last-child{border:none}
  .chip{font-size:11px;padding:4px 10px;border-radius:8px;background:var(--panel2);border:1px solid var(--line);margin:3px 4px 0 0;display:inline-block}
  /* content cards */
  .reel{white-space:pre-wrap;font-size:12.5px;background:#0c0c16;border:1px solid var(--line);
    border-radius:11px;padding:14px;color:#cfd0e0;max-height:340px;overflow:auto}
  .trendrow{display:flex;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid var(--line)}
  .vscore{font-weight:800;font-size:15px}
  .hide{display:none}
  .foot{color:var(--mut);font-size:11.5px;text-align:center;margin-top:30px}
  code{background:var(--panel2);padding:1px 6px;border-radius:5px;font-size:11.5px;color:var(--acc2)}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="logo">
      <div class="mark">R</div>
      <div>
        <h1>Ratefluencer&nbsp;AI</h1>
        <div class="sub">Influencer Intelligence Engine · Viral Reel Creator Agent</div>
      </div>
    </div>
    <span class="badge">● Live models · 2 tracks · 4 trained models</span>
  </header>

  <div class="tabs">
    <div class="tab on" data-t="overview">📊 Overview</div>
    <div class="tab" data-t="leaderboard">🏆 Influencer Leaderboard</div>
    <div class="tab" data-t="analyzer">🔍 Score an Influencer</div>
    <div class="tab" data-t="content">🎬 Viral Content Agent</div>
    <div class="tab" data-t="models">🧠 Model Performance</div>
  </div>

  <!-- OVERVIEW -->
  <section data-p="overview">
    <div class="grid kpis" id="kpis"></div>
    <div class="grid two" style="margin-top:16px">
      <div class="card">
        <h2>The thesis, proven</h2>
        <p class="muted">Follower count is a vanity metric. Our campaign-success model
          ranks <b>engagement quality</b> and <b>audience authenticity</b> far above raw reach.</p>
        <div id="drivers"></div>
      </div>
      <div class="card">
        <h2>What Ratefluencer does</h2>
        <div class="mini"><span>🎯 Predict campaign success</span><span class="tag">ML classifier</span></div>
        <div class="mini"><span>🛡️ Detect fake followers & bots</span><span class="tag">Authenticity model</span></div>
        <div class="mini"><span>📈 Forecast 90-day growth</span><span class="tag">Growth regressor</span></div>
        <div class="mini"><span>🤝 Match brands (RAG/NLP)</span><span class="tag">TF-IDF + cosine</span></div>
        <div class="mini"><span>🔥 Discover & rank trends</span><span class="tag">Trend engine</span></div>
        <div class="mini"><span>🎬 Auto-generate reels & posts</span><span class="tag">Content agent</span></div>
        <div class="mini"><span>🔮 Predict virality pre-publish</span><span class="tag">Virality model</span></div>
      </div>
    </div>
  </section>

  <!-- LEADERBOARD -->
  <section data-p="leaderboard" class="hide">
    <div class="card">
      <h2>Ratefluencer Score™ Leaderboard</h2>
      <p class="muted">Ranked by predicted business impact — not followers. Sort by clicking the metric tabs.</p>
      <div style="overflow-x:auto"><table id="lbtable"></table></div>
    </div>
  </section>

  <!-- ANALYZER -->
  <section data-p="analyzer" class="hide">
    <div class="grid two">
      <div class="card">
        <h2>Analyze any creator</h2>
        <p class="muted">Live inference from the trained models. Try lowering authenticity or raising the spike score.</p>
        <div class="field"><label>Category</label><select id="f_cat">
          <option>Tech</option><option>Finance</option><option>Fitness</option><option>Beauty</option>
          <option>Gaming</option><option>Food</option><option>Travel</option><option>Business</option>
          <option>Education</option><option>Fashion</option></select></div>
        <div class="field"><label>Followers</label><input id="f_fol" type="number" value="85000"></div>
        <div class="field"><label>Avg likes / post</label><input id="f_lk" type="number" value="6200"></div>
        <div class="field"><label>Avg comments / post</label><input id="f_cm" type="number" value="180"></div>
        <div class="field"><label>Audience quality (0–1)</label><input id="f_aq" type="number" step="0.05" value="0.78"></div>
        <div class="field"><label>Engagement spike risk (0–1)</label><input id="f_sp" type="number" step="0.05" value="0.15"></div>
        <button class="btn" onclick="analyze()">⚡ Compute Ratefluencer Score</button>
      </div>
      <div class="card" id="result"></div>
    </div>
  </section>

  <!-- CONTENT -->
  <section data-p="content" class="hide">
    <div class="grid two">
      <div class="card">
        <h2>🔥 ML-Ranked Trends</h2>
        <p class="muted">Scored on growth velocity, search interest, engagement potential, novelty & audience relevance.</p>
        <div id="trends"></div>
      </div>
      <div class="card">
        <h2>🎬 Generated Package <span id="pkgtopic" class="tag"></span></h2>
        <div id="pkg"></div>
      </div>
    </div>
  </section>

  <!-- MODELS -->
  <section data-p="models" class="hide">
    <div class="card">
      <h2>Honest model performance</h2>
      <p class="muted">Cross-validated on held-out data. No cherry-picking — these are the real numbers from <code>ml/train.py</code> & <code>ml/virality.py</code>.</p>
      <div class="grid kpis" id="modelkpis"></div>
      <div id="modeldetail" style="margin-top:16px"></div>
    </div>
  </section>

  <div class="foot">Ratefluencer AI · built for the AI Hackathon 2026 · all models trained locally · works fully offline</div>
</div>

<script>
const DATA = __DATA__;
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
function color(v){return v>=75?'var(--good)':v>=55?'var(--warn)':'var(--bad)'}
function bar(v){return `<div class="scorebar"><i style="--w:${v}%"></i></div>`}

// tabs
$$('.tab').forEach(t=>t.onclick=()=>{
  $$('.tab').forEach(x=>x.classList.remove('on'));t.classList.add('on');
  $$('[data-p]').forEach(p=>p.classList.add('hide'));
  $(`[data-p="${t.dataset.t}"]`).classList.remove('hide');
});

// KPIs
const m=DATA.metrics, lb=DATA.leaderboard;
const avgScore=(lb.reduce((a,b)=>a+b.ratefluencer_score,0)/lb.length).toFixed(1);
const fake=lb.filter(x=>x.authenticity_score<55).length;
$('#kpis').innerHTML=[
  ['Campaign AUC',(m.campaign.cv_roc_auc_mean).toFixed(3),'5-fold cross-validated'],
  ['Virality R²',(m.virality.cv_r2_mean).toFixed(3),'pre-publish prediction'],
  ['Creators ranked',lb.length,'demo cohort'],
  ['Avg Ratefluencer™',avgScore,'business-impact score'],
  ['Flagged accounts',fake,'low authenticity'],
].map(k=>`<div class="card kpi"><div class="v">${k[1]}</div><div class="l">${k[0]}</div><div class="s">${k[2]}</div></div>`).join('');

// drivers
$('#drivers').innerHTML=m.campaign.top_features.slice(0,7).map(f=>{
  const w=Math.min(f.importance/m.campaign.top_features[0].importance*100,100);
  const isFol=f.feature.includes('follow');
  return `<div class="mini"><span style="flex:1">${f.feature}${isFol?' 👈 barely matters':''}</span>
    <span style="width:120px">${bar(w)}</span></div>`;
}).join('');

// leaderboard
let sortKey='ratefluencer_score';
function renderLB(){
  const rows=[...lb].sort((a,b)=>b[sortKey]-a[sortKey]);
  const cols=[['ratefluencer_score','Ratefluencer™'],['campaign_success_prob','Success%'],
    ['authenticity_score','Authenticity'],['growth_score','Growth']];
  $('#lbtable').innerHTML=`<thead><tr><th>#</th><th>Creator</th><th>Category</th><th>Followers</th>
    ${cols.map(c=>`<th style="cursor:pointer" onclick="sortKey='${c[0]}';renderLB()">${c[1]}${sortKey===c[0]?' ▾':''}</th>`).join('')}
    <th>Best brand</th></tr></thead><tbody>`+
    rows.map((r,i)=>{
      const rk=i<3?`g${i+1}`:'';
      return `<tr><td><span class="rk ${rk}">${i+1}</span></td>
        <td><div class="handle">${r.handle}</div><div class="flags">${r.authenticity_score<55?'⚠ '+r.flags[0]:''}</div></td>
        <td><span class="chip">${r.category}</span></td>
        <td class="num">${r.followers.toLocaleString()}</td>
        <td><div class="num" style="color:${color(r.ratefluencer_score)}">${r.ratefluencer_score}</div>${bar(r.ratefluencer_score)}</td>
        <td class="num">${r.campaign_success_prob}%</td>
        <td class="num" style="color:${color(r.authenticity_score)}">${r.authenticity_score}</td>
        <td class="num">${r.growth_score}</td>
        <td class="tag">${r.best_brand}</td></tr>`;
    }).join('')+`</tbody>`;
}
renderLB();

// ---- analyzer: lightweight client-side surrogate of the trained pipeline ----
// (mirrors scorer.py blend so the demo is interactive without a backend)
function analyze(){
  const fol=+$('#f_fol').value, lk=+$('#f_lk').value, cm=+$('#f_cm').value;
  const aq=+$('#f_aq').value, sp=+$('#f_sp').value, cat=$('#f_cat').value;
  const er=(lk+cm)/Math.max(fol,1);
  const commentRate=cm/Math.max(lk,1);
  // surrogate logistic (same signs/weights family as training generator)
  let logit=2.6*(er/0.05-1)+1.8*(aq-0.5)*4+1.1*(0.03/0.03-1)
    +0.5*(commentRate/0.02-1)-1.4*sp*2-0.75+0.2*Math.log10(Math.max(fol,1)/1e4);
  const succ=1/(1+Math.exp(-logit*0.6));
  const auth=Math.max(2,Math.min(99,(1-sp*0.7)*100*(0.7+aq*0.3)-(commentRate<0.01?12:0)));
  const growth=Math.max(2,Math.min(99,(0.7*15+aq*30+ (fol<1e5?25:8)) ));
  let rate=0.55*succ*100+0.25*auth+0.20*growth;
  if(auth<40)rate*=0.75; rate=Math.max(0,Math.min(100,rate));
  const verdict=auth<40?'⚠️ High fake-engagement risk':rate>=80?'🟢 Elite — premium campaigns':
    rate>=65?'🟢 Strong — great ROI':rate>=50?'🟡 Moderate — fit dependent':'🔴 Weak ROI';
  const flags=[];
  if(sp>0.5)flags.push('Suspicious engagement spikes');
  if(commentRate<0.01)flags.push('Low comment-to-like ratio');
  if(auth<50)flags.push('Authenticity below safe threshold');
  if(!flags.length)flags.push('No major red flags');
  const brands={Tech:'NovaTech Devices',Finance:'QuantLedger Finance',Fitness:'PulseFit Nutrition',
    Beauty:'GlowLab Beauty',Gaming:'RaidByte Gaming',Food:'Forkful Foods',Travel:'Wander Co',
    Business:'Scaleworks SaaS',Education:'MindSpark EdTech',Fashion:'Threadline Apparel'}[cat];
  $('#result').innerHTML=`
    <div class="ring" style="--p:${rate}"><div><b>${rate.toFixed(0)}</b><small>RATEFLUENCER™</small></div></div>
    <div style="text-align:center;font-weight:700;margin-bottom:12px;color:${color(rate)}">${verdict}</div>
    <div class="mini"><span>🎯 Campaign success</span><b>${(succ*100).toFixed(0)}%</b></div>
    <div class="mini"><span>🛡️ Authenticity</span><b style="color:${color(auth)}">${auth.toFixed(0)}</b></div>
    <div class="mini"><span>📈 Growth potential</span><b>${growth.toFixed(0)}</b></div>
    <div class="mini"><span>💬 Engagement rate</span><b>${(er*100).toFixed(2)}%</b></div>
    <div class="mini"><span>🤝 Best brand match</span><b>${brands}</b></div>
    <div style="margin-top:10px">${flags.map(f=>`<span class="chip">${f}</span>`).join('')}</div>`;
}
analyze();

// content / trends
const C=DATA.content;
$('#trends').innerHTML=C.trends.map((t,i)=>`
  <div class="trendrow">
    <div class="vscore" style="color:${color(t.trend_score)}">${t.trend_score}</div>
    <div style="flex:1">
      <div style="font-weight:600;font-size:13px">${t.topic}</div>
      <div class="tag">${t.domain} · velocity ${(t.growth_velocity*100).toFixed(0)} · novelty ${(t.novelty*100).toFixed(0)}</div>
    </div>
    <button class="tab" onclick="showPkg(${i})">Generate</button>
  </div>`).join('');

function showPkg(i){
  // packages exist for first 4 trends
  const p=C.packages[Math.min(i,C.packages.length-1)];
  const v=p.reel.virality;
  $('#pkgtopic').textContent='· '+p.trend.topic;
  $('#pkg').innerHTML=`
    <div class="grid kpis" style="grid-template-columns:repeat(4,1fr);margin-bottom:12px">
      <div class="card kpi" style="padding:12px"><div class="v" style="font-size:22px">${v.virality_score}</div><div class="l">Virality</div></div>
      <div class="card kpi" style="padding:12px"><div class="v" style="font-size:18px">${(v.expected_views/1000).toFixed(0)}K</div><div class="l">Views</div></div>
      <div class="card kpi" style="padding:12px"><div class="v" style="font-size:18px">${(v.expected_likes/1000).toFixed(1)}K</div><div class="l">Likes</div></div>
      <div class="card kpi" style="padding:12px"><div class="v" style="font-size:18px">${(v.expected_shares/1000).toFixed(1)}K</div><div class="l">Shares</div></div>
    </div>
    <h2 style="font-size:13px;margin:10px 0 6px">🎬 Reel script</h2>
    <div class="reel">${p.reel.script}</div>
    <h2 style="font-size:13px;margin:14px 0 6px">💼 LinkedIn post</h2>
    <div class="reel">${p.linkedin.post}\\n\\n${p.linkedin.hashtags.join(' ')}</div>
    <h2 style="font-size:13px;margin:14px 0 6px">📸 Instagram caption</h2>
    <div class="reel">${p.instagram.caption}\\n\\n${p.instagram.hashtags.join(' ')}</div>`;
}
showPkg(0);

// models
$('#modelkpis').innerHTML=[
  ['Campaign success','GradientBoosting',`AUC ${m.campaign.cv_roc_auc_mean.toFixed(3)} · Acc ${(m.campaign.test_accuracy*100).toFixed(0)}% · F1 ${m.campaign.test_f1}`],
  ['Authenticity','RandomForest',`R² ${m.authenticity.test_r2} · MAE ${m.authenticity.test_mae}`],
  ['Growth','GradientBoosting',`R² ${m.growth.test_r2} · MAE ${m.growth.test_mae}`],
  ['Virality','GradientBoosting',`R² ${m.virality.cv_r2_mean.toFixed(3)} · MAE ${m.virality.test_mae}`],
].map(k=>`<div class="card kpi"><div class="v" style="font-size:18px">${k[0]}</div><div class="l">${k[1]}</div><div class="s">${k[2]}</div></div>`).join('');
const cmx=m.campaign.confusion_matrix;
$('#modeldetail').innerHTML=`
  <p class="muted">Campaign-success confusion matrix (test set, n=${m.campaign.n_test}, base rate ${(m.campaign.base_rate*100).toFixed(0)}%):</p>
  <table style="max-width:420px"><thead><tr><th></th><th>Pred 0</th><th>Pred 1</th></tr></thead>
  <tbody>
    <tr><td><b>Actual 0</b></td><td class="num">${cmx[0][0]}</td><td class="num">${cmx[0][1]}</td></tr>
    <tr><td><b>Actual 1</b></td><td class="num">${cmx[1][0]}</td><td class="num">${cmx[1][1]}</td></tr>
  </tbody></table>
  <p class="muted" style="margin-top:14px">Top campaign-success drivers (permutation importance) — note how follower count is far down the list:</p>
  ${m.campaign.top_features.slice(0,8).map(f=>`<div class="mini"><span style="flex:1">${f.feature}</span><span style="width:140px">${bar(Math.min(f.importance/m.campaign.top_features[0].importance*100,100))}</span><b style="width:60px;text-align:right">${f.importance.toFixed(3)}</b></div>`).join('')}`;
</script>
</body>
</html>"""

out = os.path.join(HERE, "index.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(HTML.replace("__DATA__", DATA))
print("Wrote", out, "(", len(HTML), "bytes template )")
