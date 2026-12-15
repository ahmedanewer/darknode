import json, os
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

st.set_page_config(page_title="DARKnode", page_icon="favicon.png", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;900&display=swap');
html, body, [class*="css"] { font-family: 'Cairo', 'Segoe UI', Tahoma, sans-serif; }
.stApp { background: #070a0f; color: #e6edf3; }
.block-container { max-width: 980px; }
/* hide host chrome so the page reads as a finished product */
header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], #MainMenu, footer, .stDeployButton,
[data-testid="stAppDeployButton"], [data-testid="manage-app-button"], [data-testid="baseButton-headerNoPadding"] {
  display: none !important; visibility: hidden !important; height: 0 !important;
}
.stApp { padding-top: 0 !important; }
.block-container { padding-top: 1.6rem !important; }
[data-testid="stFileUploaderDropzone"] { background:#0b1017 !important; border:1px dashed #26333f !important; }
[data-testid="stFileUploaderDropzone"] button, [data-testid="stBaseButton-secondary"] {
  background:#00e0a4 !important; color:#04120d !important; border:none !important; font-weight:700 !important;
}
[data-testid="stFileUploaderDropzone"] small, [data-testid="stFileUploaderDropzone"] span { color:#8fa3b8 !important; }

h1, h2, h3, h4, p, li, span, label { color: #e6edf3 !important; }
input, textarea { background:#0a0f15 !important; color:#e6edf3 !important; }
.stTextInput input, .stNumberInput input { border:1px solid #1c2733 !important; border-radius:10px !important; }
.stButton button { background:#00e0a4 !important; color:#04120d !important; font-weight:700 !important; border:none !important; border-radius:10px !important; }
.dn-head { text-align:center; padding: 10px 0 18px 0; }
.dn-title { font-size: 44px; font-weight: 900; letter-spacing: 1px; color:#e6edf3; }
.dn-title span { color:#00e0a4; }
.dn-sub { color:#8fa3b8; font-size:14px; margin-top:6px; }
.card { background:#0b1017; border:1px solid #1c2733; border-radius:16px; padding:20px 22px; direction:rtl; text-align:right; }
.card h2 { color:#00e0a4 !important; margin:0 0 4px 0; font-size:22px; }
.card .en { color:#8fa3b8; font-size:13px; direction:ltr; text-align:left; margin-bottom:14px; }
.card h4 { color:#7fe7c4 !important; margin:16px 0 4px 0; font-size:14px; }
.card p { font-size:15px; line-height:1.9; margin:0; color:#cfdae6 !important; }
.card .src { margin-top:16px; font-size:12px; color:#8fa3b8; direction:ltr; text-align:left; }
.pill { display:inline-block; background:#12202a; color:#7fe7c4; border-radius:999px; padding:3px 10px; font-size:12px; margin:3px; direction:ltr; }
.sect { color:#00e0a4; font-weight:800; font-size:16px; margin: 30px 0 8px 0; direction:rtl; text-align:right; }
.foot { color:#5d7185; font-size:12px; line-height:1.8; direction:rtl; text-align:right; margin-top:26px; }
</style>
""", unsafe_allow_html=True)

import re
_DIAC = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")

def ar(s):
    s = _DIAC.sub("", s or "")
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")
    return s.lower().strip()

def render(e):
    rel = [r for r in e.get("related", []) if r in BY_ID][:5]
    rel_html = "".join(f'<span class="pill">{r} · {BY_ID[r]["name_en"]}</span>' for r in rel)
    return f"""<div class="card">
<h2>{e.get('name_ar') or e['name_en']}</h2>
<div class="en">{e['name_en']} &nbsp;·&nbsp; {e['id']}</div>
<h4>التعريف</h4><p>{e.get('definition_ar') or e.get('definition') or '—'}</p>
<h4>إزاي بيشتغل</h4><p>{e.get('how_it_works_ar') or e.get('how_it_works') or '—'}</p>
<h4>علامات الكشف في اللوجات</h4><p>{e.get('detection_ar') or e.get('detection') or '—'}</p>
<h4>إزاي تحمي نفسك</h4><p>{e.get('defense_ar') or e.get('defense') or '—'}</p>
{f'<h4>مداخل مرتبطة</h4><p>{rel_html}</p>' if rel_html else ''}
<div class="src">المصدر: {e['source']} · {e['id']} · <a href="{e['url']}" target="_blank" style="color:#00e0a4">{e['url']}</a></div>
</div>"""

def search(q):
    q = (q or "").strip()
    if not q:
        return '<div class="card"><p>اكتب اسم هجوم فوق وتطلع كل تفاصيله هنا.</p></div>'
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
        return f'<div class="card"><p>مفيش مدخل مطابق لـ «{q}». جرّب كلمة تانية أو رقم زي T1566 أو CAPEC-98 أو CWE-79.</p></div>'
    scored.sort(key=lambda t: (-t[0], len(t[1]["name_en"])))
    top = scored[0][1]
    others = [f'{e["id"]} · {e["name_en"]}' for _, e in scored[1:6]]
    html = render(top)
    if others:
        html += '<div style="direction:rtl;text-align:right;color:#8fa3b8;font-size:13px;margin-top:10px">نتائج قريبة: ' + " · ".join(others) + "</div>"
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

components.html("""<script>
(function(){var w=window;for(var i=0;i<4;i++){try{if(w.parent&&w.parent.document){w.parent.document.title='DARKnode';w=w.parent;}else{break;}}catch(e){break;}}})();
</script>""", height=0)

st.markdown(f"""<div class="dn-head">
<div class="dn-title">DARK<span>node</span></div>
<div class="dn-sub">مكتبة الهجمات وكاشف الاختراق · {len(LIB)} مدخل من ATT&CK و CAPEC و CWE</div>
</div>""", unsafe_allow_html=True)

q = st.text_input("", placeholder="اكتب اسم الهجوم بالعربي أو الإنجليزي، أو رقم المدخل (T1566 / CAPEC-98 / CWE-79)", label_visibility="collapsed")
st.markdown(search(q), unsafe_allow_html=True)

st.markdown('<div class="sect">فحص تدفق شبكة — NSL-KDD + UNSW-NB15 + CICIDS2017 + Bot-IoT</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
proto = c1.selectbox("البروتوكول", ["tcp", "udp", "icmp", "other"])
dur = c2.number_input("المدة (ثانية)", value=1.2, min_value=0.0, format="%.3f")
srcb = c3.number_input("بايتات المرسل", value=400, min_value=0)
c4, c5, c6 = st.columns(3)
dstb = c4.number_input("بايتات المستقبل", value=1200, min_value=0)
srcp = c5.number_input("حزم المرسل", value=6, min_value=0)
dstp = c6.number_input("حزم المستقبل", value=8, min_value=0)
if st.button("افحص التدفق", use_container_width=True):
    row = pd.DataFrame([{"protocol": proto, "duration": dur, "src_bytes": srcb, "dst_bytes": dstb,
                         "src_pkts": srcp, "dst_pkts": dstp, "service": "other", "state": "other"}])
    p = float(predict_frame(row)["attack_probability_%"].iloc[0])
    st.success(f"{'🔴 هجوم' if p >= 50 else '🟢 طبيعي'} — احتمال الهجوم {p:.2f}%")

st.markdown('<div class="sect">أو ارفع ملف CSV</div>', unsafe_allow_html=True)
up = st.file_uploader("CSV بأعمدة: protocol, duration, src_bytes, dst_bytes, src_pkts, dst_pkts", type=["csv"])
if up is not None:
    out = predict_frame(pd.read_csv(up))
    n = int((out["prediction"] == "attack").sum())
    st.write(f"{len(out)} صف · متوقع هجوم: {n} · طبيعي: {len(out)-n}")
    st.dataframe(out.head(200))
    st.download_button("تحميل النتيجة CSV", out.to_csv(index=False).encode("utf-8-sig"), "darknode_predictions.csv", "text/csv")

st.markdown(f"""<div class="foot">
المكتبة مبنية من كتالوجات MITRE الرسمية: ATT&CK {COUNTS.get('MITRE ATT&CK',0)} تقنية وتقنية فرعية · CAPEC {COUNTS.get('MITRE CAPEC',0)} نمط · CWE {COUNTS.get('MITRE CWE',0)} ضعف.
الموديل مدرَّب على 190,382 سجل هجوم من 4 داتاسِت عامة، دقته 96.8% على بيانات محجوزة. أداة تعليمية، مش بديل عن نظام حماية حقيقي.
</div>""", unsafe_allow_html=True)

# deploy trigger: 20261215T162612
