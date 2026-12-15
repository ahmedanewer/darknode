# DARKnode

A searchable attack library with a network-flow intrusion detector, in one page.

Live: https://darknode.streamlit.app

## What it does

**Search.** One search box covers 2,382 entries taken from the official MITRE catalogues: 867 ATT&CK techniques and sub-techniques, 559 CAPEC attack patterns and 956 CWE weaknesses. Type an Arabic or English name, or an identifier such as `T1566`, `CAPEC-98` or `CWE-79`, and the page shows that entry in place:

- name in Arabic and English, plus the official id
- a short definition
- how the attack works
- the signs to look for in logs
- how to defend against it
- related entries

Every field is traceable: ATT&CK name, description and detection guidance come from the official STIX bundle, and its mitigations from the catalogue's own `mitigates` relationships. CAPEC and CWE fields come from the official CSV exports. Nothing is invented; the entry count is the real catalogue count.

**Detect.** Below the search box, a flow checker takes six values (protocol, duration, sent/received bytes, sent/received packets) or a CSV of flows, and returns attack / normal with a confidence score.

## The model

Random Forest classifier, 80 trees, depth 14, minimum leaf 5, class-balanced.

| | |
|---|---|
| Training rows | 238,407 |
| Held-out rows | 59,602 (20%) |
| Accuracy | 96.8% |
| Precision / Recall / F1 (attack) | 97.8% / 97.1% / 97.5% |
| ROC-AUC | 0.996 |
| False-positive rate on normal traffic | 3.9% |

Per-source accuracy on the held-out set: Bot-IoT 99.1%, NSL-KDD 98.7%, CICIDS2017 97.2%, UNSW-NB15 93.3%.

Known weak spots, stated rather than hidden: U2R 0 of 6 detected, Bot 20% recall, Fuzzers 75%, R2L 77%. The training set is dominated by DoS, and the model has never seen a genuinely new attack family.

## Data

298,009 rows harmonised from four public research datasets into one schema: NSL-KDD (60,000 rows), UNSW-NB15 (90,000), CICIDS2017 (80,000), Bot-IoT (68,009). 190,382 of the rows are attacks; the full originals contain more than 8.2 million attacks in total.

- NSL-KDD - University of New Brunswick, free for research (Tavallaee et al., 2009)
- UNSW-NB15 - UNSW Canberra, free for research (Moustafa & Slay, 2015)
- CICIDS2017 - Canadian Institute for Cybersecurity, UNB, free for research (Sharafaldin et al., 2018)
- Bot-IoT - UNSW Canberra, free for research (Koroniotis et al., 2019)

Fields that a dataset does not provide are set to `other` rather than guessed.

## Layout

```
app.py                    the whole app: search, entry rendering, flow check
features.py               feature engineering shared by training and serving
library.json              2,382 catalogue entries
darknode_model.joblib     trained model, feature list and category lists
favicon.png               app icon
.streamlit/config.toml    dark theme, minimal toolbar
requirements.txt
```

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Scope

An educational and research tool. It is not a replacement for a real detection system: it classifies single flows from features it is given, and it inherits every limitation of the datasets it was trained on.
