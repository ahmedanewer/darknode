import json, os, re
import joblib
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from features import engineer, to_matrix

HERE = os.path.dirname(os.path.abspath(__file__))
B = joblib.load(os.path.join(HERE, "darknode_model.joblib"))
MODEL, CATS = B["model"], B["categories"]
LIB = json.load(open(os.path.join(HERE, "library.json"), encoding="utf-8"))
BY_ID = {e["id"]: e for e in LIB}
COUNTS = {s: sum(1 for e in LIB if e["source"] == s) for s in sorted({e["source"] for e in LIB})}
TOTAL = len(LIB)

st.set_page_config(page_title="DARKnode", page_icon="favicon.png", layout="centered")

components.html("""<script>
(function(){
  var top=window;
  for(var i=0;i<4;i++){try{if(top.parent&&top.parent.document&&top.parent.document!==top.document){top=top.parent;}else{break;}}catch(e){break;}}
  function hide(){
    try{
      var d=top.document;
      if(!d.getElementById('dnx')){
        var s=d.createElement('style'); s.id='dnx';
        s.textContent='[class*="viewerBadge"],[class*="profileContainer"]{display:none!important;visibility:hidden!important;opacity:0!important;pointer-events:none!important;height:0!important;width:0!important;overflow:hidden!important}';
        (d.head||d.documentElement).appendChild(s);
      }
      var els=d.querySelectorAll('[class*="viewerBadge"],[class*="profileContainer"]');
      for(var j=0;j<els.length;j++){els[j].style.setProperty('display','none','important');}
    }catch(e){}
  }
  hide(); setTimeout(hide,300); setTimeout(hide,1200); setTimeout(hide,3000);
  setInterval(hide,2500);
})();
</script>""", height=0)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;700;900&display=swap');

html, body, [class*="css"], .stApp { font-family: 'Cairo', -apple-system, 'Segoe UI', Tahoma, sans-serif; }
.stApp { background:#070a0f !important; }
.block-container { max-width: 940px; padding-top: 2.4rem !important; padding-bottom: 3rem !important; }

/* host chrome */
header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], #MainMenu, footer, .stDeployButton,
[data-testid="stAppDeployButton"], [data-testid="manage-app-button"],
[data-testid="baseButton-headerNoPadding"], [data-testid="stMainMenu"],
[class*="_viewerBadge_"], [class*="_profileContainer_"],
a[href^="https://share.streamlit.io/"] {
  display:none !important; visibility:hidden !important; height:0 !important;
}

/* hero */
.hero { text-align:center; padding: 26px 0 26px 0; }
.wordmark { font-size:46px; font-weight:900; letter-spacing:-0.5px; color:#f2f6f9; line-height:1.1; }
.wordmark span { color:#00e0a4; }
.tagline { margin-top:12px; color:#8b9bad; font-size:14.5px; font-weight:300; line-height:1.9; }
.rule { height:1px; background:linear-gradient(90deg, transparent, #1b2733 20%, #1b2733 80%, transparent); margin: 6px 0 22px 0; }

/* search */
.stTextInput > div { border-radius:14px !important; }
.stTextInput input {
  background:#0b1017 !important; border:1px solid #1d2a36 !important; border-radius:14px !important;
  color:#eef4f8 !important; font-size:16px !important; padding:16px 20px !important;
  box-shadow: 0 1px 0 rgba(255,255,255,.02) inset;
}
.stTextInput input::placeholder { color:#6b7c8d !important; }
.stTextInput input:focus { border-color:#00e0a4 !important; box-shadow:0 0 0 3px rgba(0,224,164,.12) !important; }

/* result card */
.card { background:#0b1017; border:1px solid #1d2a36; border-radius:18px; padding:26px 28px 24px 28px; direction:rtl; text-align:right; margin-top:18px; }
.card-top { display:flex; align-items:flex-start; justify-content:space-between; gap:16px; }
.name-ar { font-size:24px; font-weight:700; color:#f2f6f9; line-height:1.5; margin:0; }
.name-en { font-size:13.5px; color:#8b9bad; direction:ltr; text-align:left; margin-top:6px; font-weight:300; }
.badges { display:flex; flex-wrap:wrap; gap:7px; justify-content:flex-start; direction:ltr; margin:0; }
.badge { border:1px solid #22303d; background:#0f1620; color:#9fb2c4; border-radius:7px; padding:4px 9px; font-size:11.5px; letter-spacing:.3px; white-space:nowrap; }
.badge.accent { border-color:#125c48; color:#5ee9c0; background:#0c1a17; }
.sec { margin-top:20px; }
.sec-label { font-size:11.5px; color:#00c48f; letter-spacing:.4px; margin-bottom:6px; font-weight:600; }
.sec-body { font-size:14.5px; color:#cfdae6; line-height:2.0; font-weight:300; margin:0; }
.divider { height:1px; background:#141f2a; margin:20px 0 0 0; }
.related { margin-top:16px; display:flex; flex-wrap:wrap; gap:7px; direction:ltr; justify-content:flex-start; }
.rel { border:1px solid #1d2a36; border-radius:7px; padding:4px 9px; font-size:11.5px; color:#8b9bad; }
.src { margin-top:20px; padding-top:14px; border-top:1px solid #141f2a; font-size:11.5px; color:#6b7c8d; direction:ltr; text-align:left; font-weight:300; }
.src a { color:#00c48f; text-decoration:none; }

/* empty state */
.empty { background:#0a0f15; border:1px dashed #1d2a36; border-radius:18px; padding:26px; margin-top:18px; direction:rtl; text-align:right; color:#7c8b9a; font-size:13.5px; font-weight:300; }

/* section head */
.sect { display:flex; align-items:baseline; gap:12px; margin:38px 0 4px 0; direction:rtl; }
.sect-title { font-size:16px; font-weight:700; color:#e8eef3; }
.sect-note { font-size:12px; color:#6b7c8d; font-weight:300; }

/* detector panel */
.st-key-detector, .st-key-uploader {
  background:#0b1017 !important; border:1px solid #1d2a36 !important; border-radius:18px !important; padding:16px 20px !important;
}
.st-key-detector label, .st-key-uploader label { color:#8b9bad !important; font-size:12px !important; font-weight:400 !important; }
.stSelectbox div[data-baseweb="select"] > div { background:#0f1620 !important; border:1px solid #1d2a36 !important; border-radius:10px !important; color:#e8eef3 !important; }
.stNumberInput input { background:#0f1620 !important; border:1px solid #1d2a36 !important; border-radius:10px !important; color:#e8eef3 !important; }
.stButton button {
  background:#00e0a4 !important; color:#04120d !important; border:none !important; border-radius:10px !important;
  font-weight:700 !important; font-size:14.5px !important; padding:11px 18px !important; width:100%;
}
.stButton button:hover { background:#0cf0b4 !important; }
[data-testid="stFileUploaderDropzone"] { background:#0f1620 !important; border:1px dashed #26333f !important; border-radius:12px !important; }
[data-testid="stFileUploaderDropzone"] button { background:#16222e !important; color:#e8eef3 !important; border:1px solid #26333f !important; border-radius:8px !important; }
[data-testid="stFileUploaderDropzone"] small, [data-testid="stFileUploaderDropzone"] span { color:#7c8b9a !important; }

/* csv hint + uploader text */
.csvhint { margin-top:18px; color:#8b9bad; font-size:12.5px; direction:rtl; text-align:right; line-height:1.7; }
.csvhint .cols { display:block; color:#5d6b7a; font-size:11.5px; direction:ltr; text-align:right; letter-spacing:.2px; margin-top:2px; }
[data-testid="stFileUploaderDropzoneInstructions"] { display:none !important; }
[data-testid="stFileUploaderDropzone"] button { font-size:0 !important; }
[data-testid="stFileUploaderDropzone"] button::after { content:"اختر ملفاً"; font-size:13px; font-weight:600; color:#e8eef3; }

/* verdict */
.verdict { display:inline-block; border-radius:10px; padding:10px 16px; font-size:14px; font-weight:700; }
.verdict.bad { background:#2a1113; border:1px solid #6b2026; color:#ff8b95; }
.verdict.ok { background:#0c1a17; border:1px solid #125c48; color:#5ee9c0; }

/* footer */
.foot { margin-top:46px; padding-top:18px; border-top:1px solid #141f2a; direction:rtl; text-align:right;
        font-size:11.5px; color:#5d6b7a; line-height:2.1; font-weight:300; }
.foot b { color:#8b9bad; font-weight:600; }

/* phone */
@media (max-width: 640px) {
  .block-container { padding-left:14px !important; padding-right:14px !important; padding-top:1.4rem !important; }
  .hero { padding:14px 0 18px 0; }
  .wordmark { font-size:34px; }
  .tagline { font-size:13px; margin-top:8px; line-height:1.7; }
  .rule { margin:4px 0 16px 0; }
  .stTextInput input { font-size:15px !important; padding:13px 15px !important; }
  .card { padding:18px 16px 16px 16px; border-radius:14px; }
  .card-top { flex-wrap:wrap; gap:10px; }
  .name-ar { font-size:20px; }
  .name-en { font-size:12.5px; }
  .sec-body { font-size:13.5px; line-height:1.95; }
  .sect { margin:28px 0 4px 0; gap:8px; flex-wrap:wrap; }
  .sect-note { font-size:11px; }
  .foot { font-size:11px; }
  .verdict { font-size:13px; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

_DIAC = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")

def ar(s):
    s = _DIAC.sub("", s or "")
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")
    return s.lower().strip()

def clean_txt(t):
    if not t:
        return t
    t = re.sub(r"STEP:\s*\d+\s*:\s*PHASE\s*:[^:]*:\s*DESCRIPTION\s*:", "\n", str(t))
    t = re.sub(r"\bTECHNIQUE\s*:", "\n", t)
    t = re.sub(r"\(Citation:[^)]*\)", "", t)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    if t.endswith("…") or t.endswith("..."):
        cut = max(t.rfind(". "), t.rfind("؟ "), t.rfind("! "))
        if cut > 180:
            t = t[:cut + 1]
    return t

def card(e):
    rel = [r for r in e.get("related", []) if r in BY_ID][:5]
    rel_html = "".join(f'<span class="rel">{r} · {BY_ID[r]["name_en"]}</span>' for r in rel)
    src_short = e["source"].replace("MITRE ", "")
    badges = f'<span class="badge accent">{e["id"]}</span><span class="badge">{src_short}</span>'
    for p in (e.get("meta", {}).get("platforms") or [])[:3]:
        badges += f'<span class="badge">{p}</span>'
    for t in (e.get("meta", {}).get("tactics") or [])[:2]:
        badges += f'<span class="badge">{t.replace("-", " ")}</span>'
    return f"""<div class="card">
  <div class="card-top">
    <div style="flex:1">
      <p class="name-ar">{e.get('name_ar') or e['name_en']}</p>
      <div class="name-en">{e['name_en']}</div>
    </div>
    <div class="badges">{badges}</div>
  </div>
  <div class="sec"><div class="sec-label">التعريف</div><p class="sec-body">{clean_txt(e.get('definition_ar') or e.get('definition')) or '—'}</p></div>
  <div class="sec"><div class="sec-label">{'كيف يعمل' if e.get('how_it_works_ar') else 'الوصف التفصيلي (النص الرسمي)'}</div><p class="sec-body">{(clean_txt(e.get('how_it_works_ar') or e.get('how_it_works')) or '—').replace(chr(10), '<br>')}</p></div>
  <div class="sec"><div class="sec-label">علامات الكشف في السجلات</div><p class="sec-body">{clean_txt(e.get('detection_ar') or e.get('detection')) or '—'}</p></div>
  <div class="sec"><div class="sec-label">الحماية والتصدي</div><p class="sec-body">{clean_txt(e.get('defense_ar') or e.get('defense')) or '—'}</p></div>
  {f'<div class="related">{rel_html}</div>' if rel_html else ''}
  <div class="src">{e['source']} · <a href="{e['url']}" target="_blank">{e['url']}</a></div>
</div>"""

def search(q):
    q = (q or "").strip()
    if not q:
        return ""
    ql, qa = q.lower(), ar(q)
    scored = []
    for e in LIB:
        ne = e["name_en"].lower()
        na = ar(e.get("name_ar") or "")
        s = 0
        if ql == ne or ql == e["id"].lower() or (na and qa == na): s = 100
        elif ne.startswith(ql) or (na and na.startswith(qa)): s = 80
        elif ql in ne or (na and qa in na): s = 60
        elif ql in e["id"].lower(): s = 50
        elif ql in (e.get("definition") or "").lower(): s = 20
        if s: scored.append((s, e))
    if not scored:
        return f'<div class="empty">لا يوجد مدخل مطابق لـ «{q}». جرّب كلمة أخرى أو رقماً مثل T1566.</div>'
    scored.sort(key=lambda t: (-t[0], len(t[1]["name_en"])))
    top = scored[0][1]
    html = card(top)
    others = [f'{e["id"]} · {e["name_en"]}' for _, e in scored[1:6]]
    if others:
        html += '<div class="related" style="margin-top:10px">' + "".join(f'<span class="rel">{o}</span>' for o in others) + "</div>"
    return html

def predict_frame(df):
    df = df.copy()
    for c in ("label", "difficulty", "is_attack", "attack_cat", "source"):
        df = df.drop(columns=[c], errors="ignore")
    X = to_matrix(engineer(df), CATS)
    p = MODEL.predict_proba(X)[:, 1]
    out = df.copy()
    out["prediction"] = np.where(p >= 0.5, "attack", "normal")
    out["attack_probability_%"] = np.round(p * 100, 2)
    out["confidence_%"] = np.round(np.maximum(p, 1 - p) * 100, 2)
    return out

st.markdown(f"""<div class="hero">
  <div class="wordmark">DARK<span>node</span></div>
  <div class="tagline">اعرف الهجوم قبل أن يصل</div>
</div>
<div class="rule"></div>""", unsafe_allow_html=True)

_q0 = st.query_params.get("q", "") if hasattr(st, "query_params") else ""
q = st.text_input("", value=_q0,
                  placeholder="ابحث باسم الهجوم أو برقمه، مثل T1566",
                  label_visibility="collapsed")
st.markdown(search(q), unsafe_allow_html=True)

st.markdown("""<div class="sect"><span class="sect-title">فحص تدفق الشبكة</span>
<span class="sect-note">NSL-KDD · UNSW-NB15 · CICIDS2017 · Bot-IoT</span></div>""", unsafe_allow_html=True)
_panel = st.container(key="detector")
with _panel:
    c1, c2, c3 = st.columns(3)
    proto = c1.selectbox("البروتوكول", ["tcp", "udp", "icmp", "other"])
    dur = c2.number_input("المدة (ثانية)", value=1.2, min_value=0.0, format="%.3f")
    srcb = c3.number_input("بايتات المرسل", value=400, min_value=0)
    c4, c5, c6 = st.columns(3)
    dstb = c4.number_input("بايتات المستقبل", value=1200, min_value=0)
    srcp = c5.number_input("حزم المرسل", value=6, min_value=0)
    dstp = c6.number_input("حزم المستقبل", value=8, min_value=0)
    _go = st.button("افحص التدفق")
if _go:
    row = pd.DataFrame([{"protocol": proto, "duration": dur, "src_bytes": srcb, "dst_bytes": dstb,
                         "src_pkts": srcp, "dst_pkts": dstp, "service": "other", "state": "other"}])
    p = float(predict_frame(row)["attack_probability_%"].iloc[0])
    kind, label = ("bad", "هجوم") if p >= 50 else ("ok", "طبيعي")
    st.markdown(f'<div style="margin:14px 0 16px 0"><span class="verdict {kind}">{label} · احتمال الهجوم {p:.1f}%</span></div>',
                unsafe_allow_html=True)

st.markdown('<div class="csvhint">أو ارفع ملف CSV بالأعمدة التالية'
            '<span class="cols">protocol · duration · src_bytes · dst_bytes · src_pkts · dst_pkts</span></div>',
            unsafe_allow_html=True)
with st.container(key="uploader"):
    up = st.file_uploader("", type=["csv"], label_visibility="collapsed")
if up is not None:
    out = predict_frame(pd.read_csv(up))
    n = int((out["prediction"] == "attack").sum())
    st.markdown(f'<div style="color:#cfdae6;font-size:13.5px;direction:rtl;text-align:right;margin:6px 0 10px 0">{len(out):,} صف · متوقع هجوم: {n:,} · طبيعي: {len(out)-n:,}</div>',
                unsafe_allow_html=True)
    st.dataframe(out.head(200), use_container_width=True)
    st.download_button("تحميل النتيجة CSV", out.to_csv(index=False).encode("utf-8-sig"),
                       "darknode_predictions.csv", "text/csv")
st.markdown(f"""<div class="foot">
<b>المكتبة</b> · MITRE ATT&amp;CK {COUNTS.get('MITRE ATT&CK',0):,} · CAPEC {COUNTS.get('MITRE CAPEC',0):,} · CWE {COUNTS.get('MITRE CWE',0):,}<br>
<b>الموديل</b> · Random Forest · دقة 96.8% · Precision 97.8% · Recall 97.1% · ROC-AUC 0.996 · 190,382 سجل هجوم<br>
أداة تعليمية وبحثية، وليست بديلاً عن نظام كشف إنتاجي.
</div>""", unsafe_allow_html=True)
