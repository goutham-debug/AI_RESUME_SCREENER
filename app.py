"""
AI Resume Screener Pro — Streamlit Frontend
Run from project root: streamlit run app.py
"""

from datetime import datetime
import pandas as pd
import requests
import streamlit as st

# ── Page config (MUST be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="AI Resume Screener Pro",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE = "https://ai-resume-screener-1-46oy.onrender.com"

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

*, *::before, *::after { box-sizing: border-box; }
html, body, [data-testid="stAppViewContainer"] { font-family: 'Inter', sans-serif !important; }
#MainMenu, footer, header, [data-testid="stToolbar"] { visibility: hidden; height: 0; }
.stDeployButton { display: none !important; }

/* ── HEADER ── */
.app-header {
    background: linear-gradient(135deg, rgba(0,212,255,0.07), rgba(124,58,237,0.07));
    border: 1px solid rgba(0,212,255,0.2); border-radius: 20px;
    padding: 2rem; text-align: center; margin-bottom: 1.5rem; position: relative; overflow: hidden;
}
.app-header::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 3px;
    background: linear-gradient(90deg, #00D4FF, #7C3AED, #F59E0B, #10B981, #EF4444);
}
.app-title {
    font-size: 2.2rem; font-weight: 800;
    background: linear-gradient(135deg, #00D4FF, #7C3AED);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.app-subtitle { color: #9CA3AF; font-size: 0.9rem; margin-top: 0.4rem; letter-spacing: 0.5px; }
.badge {
    display: inline-block; background: rgba(0,212,255,0.08);
    border: 1px solid rgba(0,212,255,0.25); color: #00D4FF;
    padding: 3px 10px; border-radius: 20px; font-size: 0.7rem; margin: 3px;
    font-family: 'JetBrains Mono', monospace !important;
}

/* ── METRICS ── */
.mrow { display: flex; gap: 0.8rem; margin-bottom: 1.5rem; flex-wrap: wrap; }
.mcard {
    flex: 1; min-width: 110px;
    background: linear-gradient(135deg, rgba(17,24,39,.97), rgba(31,41,55,.97));
    border: 1px solid rgba(0,212,255,0.12); border-radius: 14px;
    padding: 1.2rem 0.8rem; text-align: center; transition: all .25s;
}
.mcard:hover { border-color: rgba(0,212,255,.4); transform: translateY(-3px); box-shadow: 0 8px 24px rgba(0,212,255,.08); }
.mval { font-size: 2rem; font-weight: 800; line-height: 1; }
.cyan{color:#00D4FF;} .green{color:#10B981;} .yellow{color:#F59E0B;} .red{color:#EF4444;} .purple{color:#A78BFA;}
.mlbl { font-size: 0.65rem; color: #6B7280; text-transform: uppercase; letter-spacing: 1.6px; margin-top: 0.35rem; }

/* ── RESULT CARD ── */
.rcard {
    background: linear-gradient(135deg, rgba(17,24,39,.98), rgba(26,35,50,.98));
    border: 1px solid rgba(0,212,255,.1); border-radius: 16px;
    padding: 1.5rem; margin-bottom: 1.1rem; position: relative; overflow: hidden; transition: all .25s;
}
.rcard:hover { border-color: rgba(0,212,255,.3); box-shadow: 0 0 30px rgba(0,212,255,.06); }
.rcard.r1 { border-left: 4px solid #FFD700; }
.rcard.r2 { border-left: 4px solid #C0C0C0; }
.rcard.r3 { border-left: 4px solid #CD7F32; }
.rtop { position: absolute; top: 0; left: 0; right: 0; height: 2px; background: linear-gradient(90deg, #00D4FF, #7C3AED, #F59E0B); }

/* ── SCORE CIRCLE ── */
.scircle {
    width: 72px; height: 72px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    flex-direction: column; font-weight: 800; font-size: 1.3rem; flex-shrink: 0;
}
.sh { background: linear-gradient(135deg,#065F46,#10B981); color:#D1FAE5; border:2px solid #10B981; }
.sm { background: linear-gradient(135deg,#78350F,#F59E0B); color:#FEF3C7; border:2px solid #F59E0B; }
.sl { background: linear-gradient(135deg,#7F1D1D,#EF4444); color:#FEE2E2; border:2px solid #EF4444; }
.ssub { font-size:0.5rem; font-weight:500; opacity:.7; }

/* ── TAGS & BADGES ── */
.rbadge { display:inline-block; padding:3px 12px; border-radius:20px; font-size:0.73rem; font-weight:700; text-transform:uppercase; letter-spacing:.5px; }
.rsl { background:rgba(16,185,129,.12); color:#10B981; border:1px solid rgba(16,185,129,.35); }
.rmb { background:rgba(245,158,11,.12);  color:#F59E0B; border:1px solid rgba(245,158,11,.35); }
.rrj { background:rgba(239,68,68,.12);   color:#EF4444; border:1px solid rgba(239,68,68,.35); }
.gbadge {
    display:inline-block; padding:3px 11px; border-radius:7px; font-weight:700;
    background:linear-gradient(135deg,rgba(0,212,255,.08),rgba(124,58,237,.08));
    border:1px solid rgba(0,212,255,.3); color:#00D4FF;
    font-family:'JetBrains Mono',monospace!important; font-size:.88rem;
}
.tag { display:inline-block; padding:2px 8px; border-radius:4px; font-size:.7rem; margin:2px; font-family:'JetBrains Mono',monospace!important; }
.tg { background:rgba(16,185,129,.1);  color:#10B981; border:1px solid rgba(16,185,129,.28); }
.tr { background:rgba(239,68,68,.1);   color:#EF4444; border:1px solid rgba(239,68,68,.28); }
.tb { background:rgba(0,212,255,.1);   color:#00D4FF; border:1px solid rgba(0,212,255,.28); }
.tp { background:rgba(124,58,237,.1);  color:#A78BFA; border:1px solid rgba(124,58,237,.28); }
.ty { background:rgba(245,158,11,.1);  color:#F59E0B; border:1px solid rgba(245,158,11,.28); }

/* ── PROGRESS BAR ── */
.pw { background:rgba(55,65,81,.45); border-radius:100px; height:7px; overflow:hidden; margin:4px 0; }
.pf { height:100%; border-radius:100px; }
.pg { background:linear-gradient(90deg,#059669,#10B981); }
.py { background:linear-gradient(90deg,#B45309,#F59E0B); }
.pr { background:linear-gradient(90deg,#B91C1C,#EF4444); }
.pc { background:linear-gradient(90deg,#00D4FF,#7C3AED); }

/* ── MISC ── */
.slbl { font-size:.65rem; text-transform:uppercase; letter-spacing:1.8px; color:#6B7280; margin-bottom:5px; font-weight:600; }
.hdiv { border-top:1px solid rgba(55,65,81,.4); margin:12px 0; }
.blt  { padding:3px 0; color:#D1D5DB; font-size:.84rem; }
.blt::before { content:"▹ "; color:#00D4FF; }
.bltb { color:#FCA5A5; }
.bltb::before { color:#EF4444; }
.sbox { background:rgba(0,212,255,.04); border:1px solid rgba(0,212,255,.13); border-radius:9px; padding:.8rem 1rem; color:#D1D5DB; font-size:.84rem; line-height:1.7; font-style:italic; }
.ebox { background:rgba(239,68,68,.07); border:1px solid rgba(239,68,68,.25); border-radius:12px; padding:.9rem; color:#EF4444; font-size:.84rem; }
.nores { text-align:center; padding:3rem 1.5rem; color:#6B7280; }
.nores .ico { font-size:3rem; margin-bottom:.8rem; }
.nores h3 { color:#9CA3AF; }
.hrow { display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:1rem; }
.hlft { display:flex; align-items:center; gap:12px; }
.hrgt { display:flex; align-items:center; gap:10px; }
.irow { display:flex; gap:.5rem; flex-wrap:wrap; margin:.5rem 0; }
.dgrid { display:grid; grid-template-columns:1fr 1fr; gap:1rem; margin-bottom:.9rem; }
.cname { font-size:1.1rem; font-weight:700; color:#F9FAFB; }
.ftag  { font-size:.72rem; color:#6B7280; font-family:'JetBrains Mono',monospace!important; }
.dot   { width:8px; height:8px; border-radius:50%; display:inline-block; margin-right:6px; }
.hicard { background:rgba(17,24,39,.7); border:1px solid rgba(55,65,81,.4); border-radius:11px; padding:.9rem; margin-bottom:.5rem; display:flex; justify-content:space-between; align-items:center; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def sc_cls(s):   return "sh" if s >= 75 else "sm" if s >= 50 else "sl"
def pc_cls(v):   return "pg" if v >= 75 else "py" if v >= 50 else "pr"
def rc_cls(r):
    r = (r or "").lower()
    return "rsl" if "shortlist" in r else "rmb" if "maybe" in r else "rrj"
def pbar(v):
    p = min(100, max(0, int(v))); c = pc_cls(p)
    return f'<div class="pw"><div class="pf {c}" style="width:{p}%;"></div></div>'
def tags(items, cls):
    return " ".join(f'<span class="tag {cls}">{s}</span>' for s in items) if items else "<span style='color:#6B7280;font-size:.78rem;'>None</span>"
def rank_ico(r): return {1:"🥇",2:"🥈",3:"🥉"}.get(r, f"#{r}")

def api_ok():
    try: return requests.get(f"{API_BASE}/health", timeout=3).status_code == 200
    except: return False

def do_screen(files, jd, key):
    try:
        tuples = [("files", (f.name, f.getvalue(), "application/pdf")) for f in files]
        data   = {"job_description": jd}
        if key: data["api_key"] = key
        r = requests.post(f"{API_BASE}/screen", files=tuples, data=data, timeout=180)
        return (r.json(), None) if r.status_code == 200 else (None, f"API {r.status_code}: {r.text[:250]}")
    except requests.exceptions.ConnectionError:
        return None, "❌ Backend offline. Open Terminal 1 and run:  uvicorn main:app --reload"
    except Exception as e:
        return None, str(e)

def get_hist():
    try: return requests.get(f"{API_BASE}/history", timeout=8).json().get("history", [])
    except: return []

def del_hist():
    try: return requests.delete(f"{API_BASE}/history", timeout=8).status_code == 200
    except: return False

def to_df(results):
    rows = [{"Rank":r.get("rank","-"),"Candidate":r.get("candidate_name","?"),"File":r.get("filename",""),
             "Score":r.get("score",0),"Grade":r.get("grade","-"),"Match %":r.get("match_percentage",0),
             "Level":r.get("experience_level","-"),"Yrs Exp":r.get("years_experience","-"),
             "Recommendation":r.get("recommendation","-")}
            for r in results if "error" not in r]
    return pd.DataFrame(rows)


# ── Session state ─────────────────────────────────────────────────────────────
for k, v in [("results", None), ("healthy", False)]:
    if k not in st.session_state: st.session_state[k] = v


# ── APP HEADER ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="app-header">
  <div class="app-title">🤖 AI Resume Screener Pro</div>
  <div class="app-subtitle">Intelligent Candidate Evaluation System · Google Gemini 1.5 Flash · FastAPI · Streamlit · SQLite</div>
  <div style="margin-top:.9rem;">
    <span class="badge">FastAPI</span><span class="badge">Gemini 1.5 Flash</span>
    <span class="badge">Streamlit</span><span class="badge">SQLite</span>
    <span class="badge">pdfplumber</span><span class="badge">Python 3.10+</span>
    <span class="badge">REST API</span><span class="badge">Docker-ready</span>
  </div>
</div>
""", unsafe_allow_html=True)


# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")

    if st.button("🔄 Ping Backend", use_container_width=True):
        st.session_state.healthy = api_ok()

    alive = st.session_state.healthy
    col = "#10B981" if alive else "#EF4444"
    lbl = "Online ✓" if alive else "Offline ✗ — start Terminal 1"
    st.markdown(f'<div style="font-size:.8rem;margin:.4rem 0 1rem;"><span class="dot" style="background:{col};box-shadow:0 0 6px {col};"></span><span style="color:{col};">{lbl}</span></div>', unsafe_allow_html=True)

    st.divider()
    st.markdown("### 🔑 Gemini API Key")
    api_key = st.text_input("k", type="password", placeholder="AIzaSy…", label_visibility="collapsed")
    st.markdown('<div style="font-size:.7rem;color:#6B7280;margin-top:.3rem;">🔗 <a href="https://aistudio.google.com/" target="_blank" style="color:#00D4FF;">Get FREE key → Google AI Studio</a></div>', unsafe_allow_html=True)

    st.divider()
    st.markdown("""
### 📖 How to Run
<div style="font-size:.78rem;color:#9CA3AF;line-height:2.3;">
<b>Terminal 1 — Backend:</b><br>
<code style="color:#00D4FF;">uvicorn main:app --reload</code><br><br>
<b>Terminal 2 — Frontend:</b><br>
<code style="color:#00D4FF;">streamlit run app.py</code>
</div>
""", unsafe_allow_html=True)

    st.divider()
    st.markdown("""
### ⚡ Gemini Free Limits
<div style="font-size:.76rem;color:#9CA3AF;line-height:2;">
• 15 requests / minute<br>
• 1 million tokens / min<br>
• 1,500 requests / day<br>
• Max 10 resumes / batch
</div>
""", unsafe_allow_html=True)


# ── TABS ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["🔍  Screen Resumes", "📊  Results & Analytics", "🕐  History"])


# ════════════════════════════════ TAB 1 — SCREEN ═════════════════════════════
with tab1:
    cA, cB = st.columns(2, gap="large")

    with cA:
        st.markdown("#### 📋 Job Description")
        st.markdown('<div class="slbl">Paste the full job description below</div>', unsafe_allow_html=True)
        jd = st.text_area("jd", height=320,
            placeholder="We are looking for a Python Developer with 2+ years of experience in FastAPI, Docker, AWS, PostgreSQL…",
            label_visibility="collapsed")
        if jd:
            st.markdown(f'<div style="font-size:.7rem;color:#6B7280;">📝 {len(jd.split())} words · {len(jd)} chars</div>', unsafe_allow_html=True)

    with cB:
        st.markdown("#### 📎 Upload Resumes (PDF only, max 10)")
        st.markdown('<div class="slbl">Drag & drop or click to upload</div>', unsafe_allow_html=True)
        uploaded = st.file_uploader("u", type=["pdf"], accept_multiple_files=True, label_visibility="collapsed")

        if uploaded:
            st.markdown(f'<div style="margin:.6rem 0;"><span class="tag tb">📁 {len(uploaded)} file(s) ready</span></div>', unsafe_allow_html=True)
            for f in uploaded:
                kb = len(f.getvalue()) / 1024
                st.markdown(
                    f'<div style="display:flex;justify-content:space-between;align-items:center;'
                    f'padding:5px 10px;background:rgba(0,212,255,.04);border:1px solid rgba(0,212,255,.1);'
                    f'border-radius:7px;margin:3px 0;">'
                    f'<span style="color:#D1D5DB;font-size:.8rem;">📄 {f.name}</span>'
                    f'<span style="color:#6B7280;font-size:.72rem;font-family:monospace;">{kb:.1f} KB</span></div>',
                    unsafe_allow_html=True)
        else:
            st.markdown('<div class="nores" style="padding:1.5rem;"><div class="ico">📂</div><p style="color:#6B7280;font-size:.82rem;margin:0;">No files uploaded yet</p></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    _, cb, _ = st.columns([1, 2, 1])
    with cb:
        go = st.button("🚀  Screen Resumes", use_container_width=True, type="primary", disabled=not (jd and uploaded))

    if not jd or not uploaded:
        st.markdown(f'<div style="text-align:center;color:#6B7280;font-size:.8rem;margin-top:.4rem;">{"⚠️ Enter a job description" if not jd else "⚠️ Upload at least one PDF resume"}</div>', unsafe_allow_html=True)

    if go and jd and uploaded:
        with st.spinner("🤖 Gemini AI is analysing your resumes… please wait"):
            data, err = do_screen(uploaded, jd, api_key)
        if err:
            st.error(f"**Error:** {err}")
        else:
            st.session_state.results = data
            st.success(f"✅ Done! **{data.get('total',0)}** screened · **{data.get('shortlisted',0)}** shortlisted · **{data.get('rejected',0)}** rejected — see **Results & Analytics** tab")
            st.balloons()


# ═══════════════════════════════ TAB 2 — RESULTS ════════════════════════════
with tab2:
    data = st.session_state.results

    if not data or not data.get("results"):
        st.markdown('<div class="nores"><div class="ico">📊</div><h3>No Results Yet</h3><p>Run a screening in the Screen Resumes tab first.</p></div>', unsafe_allow_html=True)
    else:
        results  = data["results"]
        total    = data.get("total", 0)
        short    = data.get("shortlisted", 0)
        maybe    = data.get("maybe", 0)
        rejected = data.get("rejected", 0)
        top      = results[0].get("score", 0) if results else 0
        avg      = int(sum(r.get("score",0) for r in results if "error" not in r) / max(1, total))

        # Metric strip
        st.markdown(
            f'<div class="mrow">'
            f'<div class="mcard"><div class="mval cyan">{total}</div><div class="mlbl">Screened</div></div>'
            f'<div class="mcard"><div class="mval green">{short}</div><div class="mlbl">Shortlisted ✅</div></div>'
            f'<div class="mcard"><div class="mval yellow">{maybe}</div><div class="mlbl">Maybe 🤔</div></div>'
            f'<div class="mcard"><div class="mval red">{rejected}</div><div class="mlbl">Rejected ❌</div></div>'
            f'<div class="mcard"><div class="mval purple">{top}</div><div class="mlbl">Top Score 🏆</div></div>'
            f'<div class="mcard"><div class="mval cyan">{avg}</div><div class="mlbl">Avg Score 📈</div></div>'
            f'</div>', unsafe_allow_html=True)

        # Download + Filter
        c1, c2 = st.columns([3, 1])
        with c1:
            df = to_df(results)
            if not df.empty:
                st.download_button("📥  Download CSV", data=df.to_csv(index=False).encode(),
                    file_name=f"screening_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv")
        with c2:
            flt = st.selectbox("Filter", ["All","Shortlist","Maybe","Reject"], label_visibility="collapsed")

        st.divider()

        filtered = results if flt == "All" else [r for r in results if r.get("recommendation","").lower() == flt.lower()]

        if not filtered:
            st.info(f"No results for filter: **{flt}**")

        for r in filtered:
            rank  = r.get("rank", 0);      score = r.get("score", 0)
            name  = r.get("candidate_name", "Unknown"); fname = r.get("filename", "")
            grade = r.get("grade", "-");   rec   = r.get("recommendation", "Maybe")
            elv   = r.get("experience_level", "-"); mp = r.get("match_percentage", 0)
            yrs   = r.get("years_experience", "-")
            str3  = r.get("strengths", [])[:3]; gap2 = r.get("gaps", [])[:2]
            skm   = r.get("skills_matched", [])[:6]; skx = r.get("skills_missing", [])[:5]
            summ  = r.get("summary", ""); err = r.get("error", "")

            if err:
                st.markdown(f'<div class="ebox"><b>⚠️ {fname}</b><br>{err}</div>', unsafe_allow_html=True)
                continue

            rk_css = f"r{rank}" if rank <= 3 else ""
            s_html = "".join(f'<div class="blt">{s}</div>' for s in str3)
            g_html = "".join(f'<div class="blt bltb">{g}</div>' for g in gap2)

            st.markdown(f"""
<div class="rcard {rk_css}">
  <div class="rtop"></div>

  <div class="hrow">
    <div class="hlft">
      <div style="font-size:1.7rem;line-height:1;">{rank_ico(rank)}</div>
      <div>
        <div class="cname">{name}</div>
        <div class="ftag">📄 {fname}</div>
      </div>
    </div>
    <div class="hrgt">
      <span class="gbadge">{grade}</span>
      <span class="rbadge {rc_cls(rec)}">{rec}</span>
      <div class="scircle {sc_cls(score)}">{score}<span class="ssub">/100</span></div>
    </div>
  </div>

  <div class="irow">
    <span class="tag tb">⚡ {elv}</span>
    <span class="tag tp">📅 {yrs} yrs exp</span>
    <span class="tag ty">🎯 {mp}% match</span>
  </div>

  <div style="margin-bottom:.9rem;">
    <div style="display:flex;justify-content:space-between;margin-bottom:3px;">
      <span style="font-size:.65rem;color:#6B7280;letter-spacing:1.2px;">JD MATCH SCORE</span>
      <span style="font-size:.65rem;color:#9CA3AF;">{mp}%</span>
    </div>
    {pbar(mp)}
  </div>

  <div class="hdiv"></div>

  <div class="dgrid">
    <div>
      <div class="slbl">✅ Strengths</div>
      {s_html or '<div style="color:#6B7280;font-size:.8rem;">N/A</div>'}
    </div>
    <div>
      <div class="slbl">⚠️ Gaps</div>
      {g_html or '<div style="color:#6B7280;font-size:.8rem;">No major gaps</div>'}
    </div>
  </div>

  <div style="margin-bottom:.7rem;">
    <div class="slbl">🟢 Matched Skills</div>
    {tags(skm, "tg")}
  </div>
  <div style="margin-bottom:.8rem;">
    <div class="slbl">🔴 Missing Skills</div>
    {tags(skx, "tr")}
  </div>

  {f'<div class="sbox">💬 {summ}</div>' if summ else ""}
</div>
""", unsafe_allow_html=True)

        # Comparison table
        if not df.empty:
            st.divider()
            st.markdown("#### 📋 Full Comparison Table")
            st.dataframe(df, use_container_width=True, hide_index=True,
                column_config={
                    "Score":   st.column_config.ProgressColumn("Score",   min_value=0, max_value=100),
                    "Match %": st.column_config.ProgressColumn("Match %", min_value=0, max_value=100),
                    "Rank":    st.column_config.NumberColumn("🏆 Rank"),
                })


# ═══════════════════════════════ TAB 3 — HISTORY ════════════════════════════
with tab3:
    hc1, hc2 = st.columns([4, 1])
    with hc1: st.markdown("#### 🕐 Screening History")
    with hc2:
        if st.button("🗑️ Clear All", use_container_width=True):
            if del_hist(): st.success("Cleared!"); st.rerun()
            else: st.error("Failed.")

    history = get_hist()

    if not history:
        st.markdown('<div class="nores"><div class="ico">🕐</div><h3>No History Yet</h3><p>Completed screenings will appear here.</p></div>', unsafe_allow_html=True)
    else:
        for h in history:
            ts    = h.get("timestamp",""); tot = h.get("total_resumes", 0)
            hres  = h.get("results", [])
            hsl   = sum(1 for r in hres if r.get("recommendation") == "Shortlist")
            jdpv  = h.get("job_description","")[:130]
            with st.expander(f"📋  {ts}  ·  {tot} resume(s)  ·  {hsl} shortlisted"):
                st.markdown(f'<div style="font-size:.8rem;color:#9CA3AF;margin-bottom:.6rem;"><b>JD Preview:</b> {jdpv}…</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="irow"><span class="tag tb">Total: {tot}</span><span class="tag tg">Shortlisted: {hsl}</span></div>', unsafe_allow_html=True)
                for r in hres[:6]:
                    if "error" not in r:
                        sc = r.get("score",0); nm = r.get("candidate_name","?")
                        rc = r.get("recommendation","?"); fn = r.get("filename","")
                        col2 = "#10B981" if sc >= 75 else "#F59E0B" if sc >= 50 else "#EF4444"
                        st.markdown(
                            f'<div class="hicard">'
                            f'<div><span style="font-weight:600;color:#F9FAFB;">{nm}</span>'
                            f'<span style="font-size:.72rem;color:#6B7280;margin-left:8px;">{fn}</span></div>'
                            f'<div style="display:flex;gap:8px;align-items:center;">'
                            f'<span class="rbadge {rc_cls(rc)}">{rc}</span>'
                            f'<span style="font-weight:700;color:{col2};">{sc}/100</span></div></div>',
                            unsafe_allow_html=True)
