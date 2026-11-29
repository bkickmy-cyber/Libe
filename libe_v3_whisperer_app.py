import json
import os
import re
import socket
import time
import warnings
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import streamlit as st
import yfinance as yf

warnings.filterwarnings("ignore")

# ==============================================================================
# PAGE CONFIG & MOBILE-FIRST DARK HEDGE FUND TERMINAL STYLING
# ==============================================================================
st.set_page_config(
    page_title="LIBE FUND | v3 Ultimate Whisperer",
    page_icon="🦅",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    .stApp { background-color: #090D16; color: #ECF2FC; }
    .block-container { padding-top: 1.0rem; padding-bottom: 2.5rem; max-width: 1320px; }

    /* Verdict Banners */
    .verdict-buynow {
        background: linear-gradient(135deg, #064E3B 0%, #0E3A22 100%);
        border: 2px solid #22C55E; border-radius: 12px; padding: 15px 18px; color: #ECFDF5; margin-bottom: 12px;
        box-shadow: 0 0 18px rgba(34, 197, 94, 0.25);
    }
    .verdict-buy {
        background-color: #0F2E1E; border: 2px solid #4ADE80;
        border-radius: 12px; padding: 14px 18px; color: #DCFCE7; margin-bottom: 12px;
    }
    .verdict-hold {
        background-color: #2B210B; border: 2px solid #F5C542;
        border-radius: 12px; padding: 14px 18px; color: #FEF3C7; margin-bottom: 12px;
    }
    .verdict-avoid {
        background-color: #441218; border: 2px solid #EF4444;
        border-radius: 12px; padding: 14px 18px; color: #FEE2E2; margin-bottom: 12px;
    }

    /* Hold Context & Trigger Alert Boxes */
    .hold-context-box {
        background-color: #172038; border: 2px solid #38BDF8;
        border-radius: 10px; padding: 14px 16px; margin-bottom: 12px; color: #E0F2FE;
    }
    .alert-trigger-buy {
        background-color: #064E3B; border: 2px solid #34D399;
        border-radius: 10px; padding: 12px 15px; margin-bottom: 10px; color: #D1FAE5;
    }
    .alert-trigger-avoid {
        background-color: #4C0519; border: 2px solid #FB7185;
        border-radius: 10px; padding: 12px 15px; margin-bottom: 10px; color: #FFE4E6;
    }

    /* Executive Animal Cards (Shark / Monkey / Clown) */
    .exec-card-shark {
        background-color: #0B252E; border: 1.5px solid #38BDF8;
        border-radius: 10px; padding: 12px 14px; margin-bottom: 8px;
    }
    .exec-card-monkey {
        background-color: #2A200D; border: 1.5px solid #FBBF24;
        border-radius: 10px; padding: 12px 14px; margin-bottom: 8px;
    }
    .exec-card-clown {
        background-color: #3B1018; border: 1.5px solid #F87171;
        border-radius: 10px; padding: 12px 14px; margin-bottom: 8px;
    }

    /* Boardroom & Deal-Maker Lesson Boxes */
    .boardroom-box {
        background-color: #111827; border-left: 4px solid #A855F7;
        border-top: 1px solid #2A3854; border-right: 1px solid #2A3854; border-bottom: 1px solid #2A3854;
        border-radius: 10px; padding: 16px 18px; margin-top: 10px; margin-bottom: 14px;
    }
    .lesson-box {
        background-color: #0F1D33; border-left: 4px solid #38BDF8;
        border-radius: 8px; padding: 11px 14px; margin: 8px 0; color: #DBEAFE; font-size: 0.93rem;
    }
    .macro-box {
        background-color: #131B2E; border: 1px solid #334155;
        border-radius: 10px; padding: 12px 15px; margin-bottom: 12px;
    }
    .insider-alert-red {
        background-color: #3B1219; border: 1px solid #EF4444;
        border-radius: 10px; padding: 12px 14px; color: #FECACA; margin-bottom: 10px;
    }
    .insider-alert-green {
        background-color: #0F2E1E; border: 1px solid #22C55E;
        border-radius: 10px; padding: 12px 14px; color: #BBF7D0; margin-bottom: 10px;
    }
    .insider-alert-neutral {
        background-color: #161F33; border: 1px solid #3B4C6E;
        border-radius: 10px; padding: 12px 14px; color: #CBD5E1; margin-bottom: 10px;
    }
    .flag-green { color: #4ADE80; font-weight: 600; }
    .flag-red   { color: #F87171; font-weight: 600; }
    @media (max-width: 768px) {
        .block-container { padding-left: 0.55rem; padding-right: 0.55rem; }
        h3 { font-size: 1.05rem !important; }
    }
</style>
""", unsafe_allow_html=True)

SEC_HEADERS = {"User-Agent": "LibeFundUltimateWhisperer/3.1 (contact: research@libefund.local)"}
WATCHLIST_FILE = "whisperer_watchlist.json"
DILUTION_FORMS = {"S-3", "S-3/A", "424B5", "S-1", "S-1/A", "F-3", "424B4", "RW"}

# Curated multi-sector universe ($0.20 to $120) + live movers auto-fetched
PENNY_UNIVERSE = [
    "EGHT", "GCTS", "CGTX", "QSI", "PSEC", "CAN", "INO", "BITF",
    "BBAI", "OPEN", "PLUG", "SNDL", "RIG", "DNA", "BLNK", "GSAT",
    "CLOV", "KULR", "MVST", "SES", "OUST", "WKHS", "NNOX", "ARBE"
]
MID_LARGE_UNIVERSE = [
    "SOFI", "RKLB", "ASTS", "INTC", "PYPL", "UBER", "NU", "HOOD",
    "PATH", "MARA", "CLSK", "RIVN", "SNAP", "F", "BABA", "KBH",
    "TOL", "LEN", "DHI", "AFRM", "UPST", "ON", "MRVL", "MU",
    "ARM", "SMCI", "AMD", "HIMS", "CELH", "DKNG", "RBLX", "U",
    "IONQ", "RGTI", "QBTS", "OKLO", "SMR", "CCJ", "HAL", "SLB"
]
FULL_UNIVERSE = list(dict.fromkeys(PENNY_UNIVERSE + MID_LARGE_UNIVERSE))

POSITIVE_NEWS_KW = [
    "contract", "award", "fda", "approval", "approved", "clearance", "beat",
    "raises guidance", "raised guidance", "upgrade", "partnership", "deal",
    "acquisition", "buyout", "merger", "refinanc", "credit facility",
    "buyback", "repurchase", "record revenue", "breakthrough", "milestone",
    "order", "backlog", "expansion", "positive results", "phase 3", "pdufa"
]
TOXIC_NEWS_KW = [
    "offering", "public offering", "direct offering", "registered direct",
    "at-the-market", "atm ", "dilution", "warrant", "reverse split",
    "delisting", "sec investigation", "subpoena", "lawsuit", "class action",
    "bankruptcy", "chapter 11", "going concern", "misses", "missed",
    "cuts guidance", "lowers guidance", "downgrade", "cfo resigns", "ceo resigns",
    "restatement", "clinical hold", "failed trial", "halts trial", "convertible note"
]


# ==============================================================================
# PERSISTENT WATCHLIST / HOLD RADAR STORAGE
# ==============================================================================
def load_watchlist() -> dict:
    if "watchlist" not in st.session_state:
        data = {}
        if os.path.exists(WATCHLIST_FILE):
            try:
                with open(WATCHLIST_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                data = {}
        st.session_state["watchlist"] = data
    return st.session_state["watchlist"]


def save_watchlist(wl: dict):
    st.session_state["watchlist"] = wl
    try:
        with open(WATCHLIST_FILE, "w", encoding="utf-8") as f:
            json.dump(wl, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def get_local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


# ==============================================================================
# SECTOR-SPECIFIC MACRO OVERLAY MAPPER
# ==============================================================================
def get_sector_macro_profile(sector: str, industry: str, ism_mfg: float, ism_srv: float) -> dict:
    blob = f"{sector} {industry}".lower()
    if any(k in blob for k in ("homebuild", "residential", "construction", "building", "real estate", "reit", "lumber", "engineering")):
        return {
            "sector_tag": "🏗️ Κατασκευές / Real Estate",
            "indicators": [
                "US Building Permits (Άδειες Οικοδομής — πρόδρομος δείκτης ζήτησης 3-6 μήνες μπροστά)",
                "Housing Starts & NAHB Housing Market Index (κλίμα κατασκευαστών)",
                "30-Year Fixed Mortgage Rates (κάθε -0.5% στα επιτόκια εκτοξεύει τις πωλήσεις σπιτιών)",
                "Κόστος Ξυλείας (Lumber) & Χαλκού (Copper) — χτυπάει απευθείας το Gross Margin",
            ],
            "regime_note": f"Με ISM Mfg {ism_mfg:.1f} / Srv {ism_srv:.1f}, έλεγξε αν οι Building Permits ανεβαίνουν 2 συνεχόμενους μήνες και αν τα 30ετή στεγαστικά υποχωρούν κάτω από το 6.5%."
        }
    if any(k in blob for k in ("semiconductor", "software", "technology", "hardware", "ai", "cloud", "communication", "internet")):
        return {
            "sector_tag": "💻 Τεχνολογία / AI / Semiconductors",
            "indicators": [
                "ISM Manufacturing & Services New Orders (εταιρικές δαπάνες IT & κεφαλαιουχικός εξοπλισμός)",
                "Hyperscaler CapEx Guidance (MSFT, GOOGL, META, AMZN — το καύσιμο για AI & chips)",
                "Semiconductor Book-to-Bill Ratio (>1.0 = οι παραγγελίες ξεπερνούν τις παραδόσεις)",
                "10-Year US Treasury Yield (υψηλά επιτόκια πιέζουν τις αποτιμήσεις growth μετοχών)",
            ],
            "regime_note": f"ISM Mfg {ism_mfg:.1f} / Srv {ism_srv:.1f}: " + ("Ισχυρός ούριος άνεμος (>50) για enterprise IT budgets!" if ism_mfg >= 50 and ism_srv >= 50 else "Πίεση στα εταιρικά budgets — απαιτείται αυτόνομη ανάπτυξη >25%.")
        }
    if any(k in blob for k in ("biotech", "pharma", "drug", "health", "medical", "therapeut", "diagnostic")):
        return {
            "sector_tag": "🧬 Biotech / Υγεία",
            "indicators": [
                "Ημερολόγιο FDA / PDUFA Dates & AdComm Meetings (δυαδικοί καταλύτες +100% ή -60%)",
                "Κλινικά Δεδομένα Φάσης 2/3 & Cash Runway (οι biotech τυπώνουν μετοχές αμέσως μετά από καλά νέα!)",
                "Δείκτης XBI (SPDR S&P Biotech ETF) — δείχνει αν οι θεσμικοί βάζουν χρήμα στον κλάδο",
                "Πορεία Επιτοκίων Fed (οι κλινικές biotech εξαρτώνται από φθηνή χρηματοδότηση)",
            ],
            "regime_note": "Στις biotech το ISM PMI παίζει δευτερεύοντα ρόλο — το #1 κριτήριο είναι το Cash Runway (>12 μήνες) και η ημερομηνία FDA/κλινικών αποτελεσμάτων."
        }
    if any(k in blob for k in ("oil", "gas", "energy", "drilling", "mining", "metal", "uranium", "solar", "utilities")):
        return {
            "sector_tag": "⛽ Ενέργεια / Πρώτες Ύλες",
            "indicators": [
                "Baker Hughes Rig Count (πόσες γεωτρήσεις ανοίγουν/κλείνουν κάθε εβδομάδα)",
                "EIA Weekly Petroleum / Natural Gas Inventories (αποθέματα ΗΠΑ)",
                "Τιμή Spot & Forward Curve (WTI, Brent, Uranium, Copper, Gold)",
                "ISM Manufacturing PMI & Κινεζική Βιομηχανική Παραγωγή (παγκόσμια ζήτηση ενέργειας)",
            ],
            "regime_note": f"Με ISM Mfg στο {ism_mfg:.1f}, παρακολούθησε τα εβδομαδιαία αποθέματα EIA και το Rig Count για επιβεβαίωση ζήτησης."
        }
    if any(k in blob for k in ("bank", "financial", "fintech", "credit", "insurance", "capital market")):
        return {
            "sector_tag": "🏦 Χρηματοοικονομικά / Fintech",
            "indicators": [
                "Καμπύλη Αποδόσεων (2s10s Yield Curve) — απότομη καμπύλη = υψηλότερα καθαρά έσοδα τόκων (NIM)",
                "Fed Funds Rate Trajectory (πορεία επιτοκίων κεντρικής τράπεζας)",
                "Consumer Credit Card & Auto Loan Delinquencies (καθυστερήσεις δανείων νοικοκυριών)",
                "ISM Services PMI (υγεία κατανάλωσης & δανεισμού)",
            ],
            "regime_note": f"ISM Services {ism_srv:.1f}: Πρόσεξε τις προβλέψεις επισφαλών δανείων (credit loss provisions) στο 10-Q."
        }
    return {
        "sector_tag": f"🏭 Βιομηχανία / Εμπόριο ({sector or 'General'})",
        "indicators": [
            "ISM Manufacturing PMI & New Orders vs Inventories (πρόδρομος δείκτης παραγγελιών)",
            "ISM Services PMI & US Retail Sales (ένταση τελικής ζήτησης)",
            "Durable Goods Orders & Freight/Shipping Rates (Baltic Dry / Freightos)",
            "Κόστος Ενέργειας & Πρώτων Υλών (πίεση στα περιθώρια κέρδους)",
        ],
        "regime_note": f"ISM Mfg {ism_mfg:.1f} / Srv {ism_srv:.1f}: " + ("Επέκταση (>50) — ευνοεί breakouts και αύξηση παραγγελιών." if ism_mfg >= 50 else "Συρρίκνωση (<50) — προσοχή σε συσσώρευση αποθεμάτων.")
    }


# ==============================================================================
# LIVE MARKET MOVERS FETCHER (FOR 1-CLICK SCAN & AUTO-HUNT)
# ==============================================================================
@st.cache_data(ttl=900)
def fetch_live_movers() -> list:
    movers = []
    endpoints = [
        "https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved?formatted=false&scrIds=most_actives&count=30",
        "https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved?formatted=false&scrIds=day_gainers&count=25",
        "https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved?formatted=false&scrIds=small_cap_gainers&count=25",
    ]
    headers = {"User-Agent": "Mozilla/5.0"}
    for url in endpoints:
        try:
            r = requests.get(url, headers=headers, timeout=8)
            if r.status_code == 200:
                quotes = r.json().get("finance", {}).get("result", [{}])[0].get("quotes", [])
                for q in quotes:
                    sym = q.get("symbol", "")
                    px = q.get("regularMarketPrice") or 0
                    if sym and sym.isalpha() and len(sym) <= 5 and 0.20 <= px <= 125.0:
                        movers.append(sym.upper())
        except Exception:
            continue
    return list(dict.fromkeys(movers))


# ==============================================================================
# SEC EDGAR LIVE ENGINE + REAL FORM 4 XML INSIDER PARSER
# ==============================================================================
@st.cache_data(ttl=86400)
def load_sec_ticker_map() -> dict:
    url = "https://www.sec.gov/files/company_tickers.json"
    r = requests.get(url, headers=SEC_HEADERS, timeout=15)
    r.raise_for_status()
    raw = r.json()
    return {v["ticker"].upper(): str(v["cik_str"]).zfill(10) for v in raw.values()}


def _xml_text(parent, path: str, default: str = "") -> str:
    if parent is None:
        return default
    el = parent.find(path)
    return el.text.strip() if (el is not None and el.text) else default


def _parse_single_form4_xml(xml_url: str) -> list:
    txns = []
    try:
        r = requests.get(xml_url, headers=SEC_HEADERS, timeout=10)
        if r.status_code != 200:
            return txns
        root = ET.fromstring(r.content)

        owner_name = _xml_text(root, ".//reportingOwner/reportingOwnerId/rptOwnerName", "Unknown")
        is_dir = _xml_text(root, ".//reportingOwner/reportingOwnerRelationship/isDirector", "0").lower() in ("1", "true")
        is_10p = _xml_text(root, ".//reportingOwner/reportingOwnerRelationship/isTenPercentOwner", "0").lower() in ("1", "true")
        title = _xml_text(root, ".//reportingOwner/reportingOwnerRelationship/officerTitle", "")
        if not title:
            roles = []
            if is_dir:
                roles.append("Director")
            if is_10p:
                roles.append("10% Owner")
            title = " / ".join(roles) if roles else "Insider"

        aff_10b5 = _xml_text(root, ".//aff10b5One", "0").lower() in ("1", "true")
        footnotes_txt = " ".join([(fn.text or "") for fn in root.findall(".//footnotes/footnote")]).lower()
        is_10b5_1 = aff_10b5 or ("10b5-1" in footnotes_txt)

        t_upper = title.upper()
        is_c_suite = any(k in t_upper for k in ("CEO", "CHIEF EXECUTIVE", "CFO", "CHIEF FINANCIAL", "PRESIDENT", "COO", "CHAIRMAN", "CTO"))

        for nt in root.findall(".//nonDerivativeTable/nonDerivativeTransaction"):
            t_date = _xml_text(nt, ".//transactionDate/value", "")
            code = _xml_text(nt, ".//transactionCoding/transactionCode", "").upper()
            try:
                shares = float(_xml_text(nt, ".//transactionAmounts/transactionShares/value", "0"))
            except Exception:
                shares = 0.0
            try:
                price = float(_xml_text(nt, ".//transactionAmounts/transactionPricePerShare/value", "0"))
            except Exception:
                price = 0.0
            try:
                post_shares = float(_xml_text(nt, ".//postTransactionAmounts/sharesOwnedFollowingTransaction/value", "0"))
            except Exception:
                post_shares = 0.0

            val_usd = shares * price
            if code in ("P", "S", "M", "A", "F", "G") and shares > 0:
                txns.append({
                    "Date": t_date,
                    "Insider": owner_name,
                    "Role": title,
                    "C_Suite": is_c_suite,
                    "Code": code,
                    "Action": {
                        "P": "BUY (Open Mkt)", "S": "SELL (Open Mkt)", "M": "Option Exer.",
                        "A": "Award/Grant", "F": "Tax Withhold", "G": "Gift"
                    }.get(code, code),
                    "Shares": shares,
                    "Price": price,
                    "Value_USD": val_usd,
                    "Plan_10b5_1": is_10b5_1,
                    "Post_Shares": post_shares,
                })
    except Exception:
        pass
    return txns


@st.cache_data(ttl=3600)
def fetch_sec_company_data(ticker: str, parse_form4_xml: bool = True) -> dict:
    ticker = ticker.upper().strip()
    tmap = load_sec_ticker_map()
    cik = tmap.get(ticker)
    if not cik:
        return {"found": False, "error": f"Δεν βρέθηκε CIK στη SEC για το {ticker} (πιθανώς ξένη ADR/OTC μετοχή)."}

    sub_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    facts_url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"

    r_sub = requests.get(sub_url, headers=SEC_HEADERS, timeout=15)
    r_sub.raise_for_status()
    sub = r_sub.json()

    time.sleep(0.11)
    facts = {}
    try:
        r_f = requests.get(facts_url, headers=SEC_HEADERS, timeout=20)
        if r_f.status_code == 200:
            facts = r_f.json()
    except Exception:
        pass

    recent = sub.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    dates = recent.get("filingDate", [])
    acc_nums = recent.get("accessionNumber", [])
    prim_docs = recent.get("primaryDocument", [])
    descs = recent.get("primaryDocDescription", [])

    cutoff_180d = (datetime.utcnow() - timedelta(days=180)).strftime("%Y-%m-%d")
    cutoff_365d = (datetime.utcnow() - timedelta(days=365)).strftime("%Y-%m-%d")

    dilution_hits, form4_recent, recent_8k = [], [], []
    latest_10k, latest_10q = None, None

    for f, d, acc, doc, desc in zip(forms, dates, acc_nums, prim_docs, descs):
        acc_clean = acc.replace("-", "")
        cik_int = str(int(cik))
        doc_url = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_clean}/{doc}"

        if f in ("10-K", "20-F") and latest_10k is None:
            latest_10k = {"form": f, "date": d, "url": doc_url}
        if f in ("10-Q", "6-K") and latest_10q is None:
            latest_10q = {"form": f, "date": d, "url": doc_url}
        if f in DILUTION_FORMS and d >= cutoff_365d:
            dilution_hits.append({"form": f, "date": d, "url": doc_url})
        if f == "4" and d >= cutoff_180d and len(form4_recent) < 12:
            raw_xml_doc = doc.split("/")[-1]
            raw_xml_url = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_clean}/{raw_xml_doc}"
            form4_recent.append({"form": f, "date": d, "url": doc_url, "xml_url": raw_xml_url})
        if f == "8-K" and d >= cutoff_180d and len(recent_8k) < 10:
            recent_8k.append({"form": f, "date": d, "desc": desc, "url": doc_url})

    insider_txns = []
    if parse_form4_xml and form4_recent:
        for f4 in form4_recent[:10]:
            if f4["xml_url"].lower().endswith(".xml"):
                time.sleep(0.10)
                insider_txns.extend(_parse_single_form4_xml(f4["xml_url"]))

    insider_summary = {
        "open_buys_usd": 0.0,
        "open_sells_usd": 0.0,
        "c_suite_buys_usd": 0.0,
        "c_suite_sells_usd": 0.0,
        "c_suite_non10b5_sells_usd": 0.0,
        "buy_insiders": set(),
        "sell_insiders": set(),
        "status": "NEUTRAL",
        "headline": "Καμία αξιοσημείωτη αγορά/πώληση ανοιχτής αγοράς (Form 4) το τελευταίο 6μηνο.",
        "txns": insider_txns,
    }
    for tx in insider_txns:
        if tx["Code"] == "P":
            insider_summary["open_buys_usd"] += tx["Value_USD"]
            insider_summary["buy_insiders"].add(tx["Insider"])
            if tx["C_Suite"]:
                insider_summary["c_suite_buys_usd"] += tx["Value_USD"]
        elif tx["Code"] == "S":
            insider_summary["open_sells_usd"] += tx["Value_USD"]
            insider_summary["sell_insiders"].add(tx["Insider"])
            if tx["C_Suite"]:
                insider_summary["c_suite_sells_usd"] += tx["Value_USD"]
                if not tx["Plan_10b5_1"]:
                    insider_summary["c_suite_non10b5_sells_usd"] += tx["Value_USD"]

    n_buyers = len(insider_summary["buy_insiders"])
    n_sellers = len(insider_summary["sell_insiders"])
    if insider_summary["c_suite_non10b5_sells_usd"] >= 150_000 or (insider_summary["open_sells_usd"] > 500_000 and insider_summary["open_buys_usd"] == 0 and n_sellers >= 2):
        insider_summary["status"] = "SUSPICIOUS_DUMP"
        insider_summary["headline"] = (
            f"ΥΠΟΠΤΕΣ ΠΩΛΗΣΕΙΣ C-SUITE! Ανοιχτές πωλήσεις ${insider_summary['open_sells_usd']:,.0f} "
            f"({n_sellers} στελέχη | εκτός 10b5-1: ${insider_summary['c_suite_non10b5_sells_usd']:,.0f}) vs Αγορές $0."
        )
    elif insider_summary["c_suite_buys_usd"] >= 50_000 or (n_buyers >= 2 and insider_summary["open_buys_usd"] >= 50_000):
        insider_summary["status"] = "BULLISH_CLUSTER"
        insider_summary["headline"] = (
            f"ΙΣΧΥΡΗ ΑΓΟΡΑ INSIDERS (Code P)! {n_buyers} στελέχη αγόρασαν με δικά τους μετρητά "
            f"${insider_summary['open_buys_usd']:,.0f} (C-Suite: ${insider_summary['c_suite_buys_usd']:,.0f})."
        )
    elif insider_summary["open_sells_usd"] > 0:
        insider_summary["status"] = "ROUTINE_SELL"
        insider_summary["headline"] = (
            f"Πωλήσεις ${insider_summary['open_sells_usd']:,.0f} ({n_sellers} στελέχη — κυρίως 10b5-1 ή μικρά ποσά)."
        )
    elif insider_summary["open_buys_usd"] > 0:
        insider_summary["status"] = "MINOR_BUY"
        insider_summary["headline"] = f"Μικρές αγορές ανοιχτής αγοράς ${insider_summary['open_buys_usd']:,.0f} ({n_buyers} στελέχη)."

    insider_summary["buy_insiders"] = list(insider_summary["buy_insiders"])
    insider_summary["sell_insiders"] = list(insider_summary["sell_insiders"])

    us_gaap = facts.get("facts", {}).get("us-gaap", {})
    dei = facts.get("facts", {}).get("dei", {})

    def latest_series(namespace, tags, unit="USD", annual_only=False):
        for tag in tags:
            if tag not in namespace:
                continue
            units = namespace[tag].get("units", {})
            if unit not in units:
                continue
            items = [x for x in units[unit] if x.get("val") is not None]
            if annual_only:
                items = [x for x in items if x.get("form") in ("10-K", "20-F")]
            if not items:
                continue
            df_x = pd.DataFrame(items)
            df_x["end"] = pd.to_datetime(df_x["end"], errors="coerce")
            df_x = df_x.dropna(subset=["end"]).sort_values(["end", "filed"]).drop_duplicates("end", keep="last")
            if len(df_x) > 0:
                return df_x
        return pd.DataFrame()

    cash_df = latest_series(us_gaap, ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", "Cash"])
    debt_df = latest_series(us_gaap, ["LongTermDebt", "LongTermDebtNoncurrent", "DebtCurrent", "LongTermDebtAndCapitalLeaseObligations"])
    rev_df = latest_series(us_gaap, ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet"], annual_only=True)
    gp_df = latest_series(us_gaap, ["GrossProfit"], annual_only=True)
    rd_df = latest_series(us_gaap, ["ResearchAndDevelopmentExpense"], annual_only=True)
    ocf_df = latest_series(us_gaap, ["NetCashProvidedByUsedInOperatingActivities"])
    sh_df = latest_series(dei, ["EntityCommonStockSharesOutstanding"], unit="shares")
    if sh_df.empty:
        sh_df = latest_series(us_gaap, ["CommonStockSharesOutstanding", "WeightedAverageNumberOfDilutedSharesOutstanding"], unit="shares")

    def last_val(df_x):
        return float(df_x["val"].iloc[-1]) if not df_x.empty else None

    def yoy_growth(df_x):
        if len(df_x) < 2:
            return None
        v1, v0 = float(df_x["val"].iloc[-1]), float(df_x["val"].iloc[-2])
        return ((v1 / abs(v0)) - 1.0) * 100.0 if v0 != 0 else None

    share_dilution_yoy = None
    if len(sh_df) >= 2:
        latest_sh = float(sh_df["val"].iloc[-1])
        latest_dt = sh_df["end"].iloc[-1]
        prior_c = sh_df[sh_df["end"] <= latest_dt - pd.Timedelta(days=300)]
        if not prior_c.empty and float(prior_c["val"].iloc[-1]) > 0:
            share_dilution_yoy = (latest_sh / float(prior_c["val"].iloc[-1]) - 1.0) * 100.0

    return {
        "found": True,
        "cik": cik,
        "company_name": sub.get("name", ticker),
        "sic_desc": sub.get("sicDescription", "N/A"),
        "latest_10k": latest_10k,
        "latest_10q": latest_10q,
        "dilution_filings_12m": dilution_hits,
        "form4_6m": form4_recent,
        "recent_8k": recent_8k,
        "insider_summary": insider_summary,
        "xbrl": {
            "cash": last_val(cash_df),
            "debt": last_val(debt_df),
            "rev_latest": last_val(rev_df),
            "rev_yoy_pct": yoy_growth(rev_df),
            "gp_latest": last_val(gp_df),
            "rd_latest": last_val(rd_df),
            "rd_yoy_pct": yoy_growth(rd_df),
            "ocf_latest": last_val(ocf_df),
            "shares_latest": last_val(sh_df),
            "share_dilution_yoy_pct": share_dilution_yoy,
        },
    }


@st.cache_data(ttl=3600)
def fetch_10k_excerpt(doc_url: str, max_chars: int = 12000) -> str:
    if not doc_url:
        return ""
    try:
        r = requests.get(doc_url, headers=SEC_HEADERS, timeout=20, stream=True)
        raw_bytes = b""
        for chunk in r.iter_content(chunk_size=65536):
            raw_bytes += chunk
            if len(raw_bytes) > 550_000:
                break
        text = raw_bytes.decode("utf-8", errors="ignore")
        text = re.sub(r"<script.*?>.*?</script>", " ", text, flags=re.S | re.I)
        text = re.sub(r"<style.*?>.*?</style>", " ", text, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"&nbsp;|&#160;", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text[:max_chars]
    except Exception:
        return ""


# ==============================================================================
# MARKET DATA, VCP SQUEEZE, EXECUTIVES & NEWS ENGINE
# ==============================================================================
@st.cache_data(ttl=900)
def fetch_market_snapshot(ticker: str) -> dict:
    tk = yf.Ticker(ticker)
    hist = tk.history(period="6mo", interval="1d", auto_adjust=False)
    if hist.empty or len(hist) < 25:
        return {"ok": False, "error": f"Ανεπαρκή ιστορικά δεδομένα τιμής για {ticker}."}

    hist = hist.dropna(subset=["Close", "Volume"]).copy()
    hist["EMA20"] = hist["Close"].ewm(span=20, adjust=False).mean()
    hist["EMA50"] = hist["Close"].ewm(span=50, adjust=False).mean()
    hist["Vol20"] = hist["Volume"].rolling(20).mean()
    hist["RVOL"] = hist["Volume"] / hist["Vol20"].replace(0, np.nan)

    sma20 = hist["Close"].rolling(20).mean()
    std20 = hist["Close"].rolling(20).std()
    hist["BB_Upper"] = sma20 + 2 * std20
    hist["BB_Lower"] = sma20 - 2 * std20
    hist["BB_Width_Pct"] = (hist["BB_Upper"] - hist["BB_Lower"]) / sma20 * 100.0

    last = hist.iloc[-1]
    prev = hist.iloc[-2]
    day_chg_pct = (last["Close"] / prev["Close"] - 1.0) * 100.0
    rvol_last = float(last["RVOL"]) if pd.notna(last["RVOL"]) else 1.0
    rvol_5d_max = float(hist["RVOL"].tail(5).max()) if hist["RVOL"].tail(5).notna().any() else 1.0
    bb_now = float(last["BB_Width_Pct"]) if pd.notna(last["BB_Width_Pct"]) else 50.0
    bb_med = float(hist["BB_Width_Pct"].tail(60).median()) if hist["BB_Width_Pct"].tail(60).notna().any() else 50.0
    is_squeezed = bb_now < (bb_med * 0.85)

    recent_5 = hist.tail(5)
    stealth_days = int(((recent_5["RVOL"] >= 2.0) & (recent_5["Close"].pct_change().abs() <= 0.15)).sum())

    info = {}
    try:
        info = tk.info or {}
    except Exception:
        pass

    officers = []
    for off in (info.get("companyOfficers") or [])[:6]:
        if off.get("name"):
            officers.append({
                "name": off.get("name", "Unknown"),
                "title": off.get("title", "Executive"),
                "age": off.get("age"),
                "totalPay": off.get("totalPay"),
            })

    news_items = []
    try:
        raw_news = tk.news or []
        for item in raw_news[:10]:
            content = item.get("content", item)
            title = content.get("title") or item.get("title") or ""
            pub = content.get("pubDate") or item.get("providerPublishTime") or ""
            provider = (content.get("provider") or {}).get("displayName") or item.get("publisher") or ""
            link = (content.get("canonicalUrl") or {}).get("url") or item.get("link") or ""
            if title:
                news_items.append({"title": title, "provider": provider, "date": str(pub)[:16], "link": link})
    except Exception:
        pass

    return {
        "ok": True,
        "ticker": ticker.upper(),
        "price": float(last["Close"]),
        "day_chg_pct": float(day_chg_pct),
        "avg_vol_20d": float(last["Vol20"]) if pd.notna(last["Vol20"]) else 0.0,
        "rvol_last": rvol_last,
        "rvol_5d_max": rvol_5d_max,
        "is_squeezed": is_squeezed,
        "bb_now": bb_now,
        "bb_med": bb_med,
        "stealth_days": stealth_days,
        "above_ema20": bool(last["Close"] > last["EMA20"]),
        "above_ema50": bool(last["Close"] > last["EMA50"]),
        "breakout_lvl": float(hist["High"].tail(20).max()),
        "support_lvl": float(hist["Low"].tail(15).min()),
        "high_6m": float(hist["High"].max()),
        "low_6m": float(hist["Low"].min()),
        "market_cap": info.get("marketCap"),
        "float_shares": info.get("floatShares"),
        "shares_out": info.get("sharesOutstanding"),
        "cash_yf": info.get("totalCash"),
        "debt_yf": info.get("totalDebt"),
        "gross_margin_yf": info.get("grossMargins"),
        "rev_growth_yf": info.get("revenueGrowth"),
        "sector": info.get("sector", "N/A"),
        "industry": info.get("industry", "N/A"),
        "country": info.get("country", "N/A"),
        "employees": info.get("fullTimeEmployees"),
        "summary": info.get("longBusinessSummary", ""),
        "officers": officers,
        "news": news_items,
        "hist": hist,
    }


# ==============================================================================
# EXECUTIVE ANIMAL PROFILER: 🦈 SHARK | 🐒 MONKEY | 🤡 CLOWN
# ==============================================================================
def profile_executives(mkt: dict, sec: dict, ev: dict) -> list:
    """
    Grades CEO, CFO, and top key executives into:
      🦈 ΚΑΡΧΑΡΙΑΣ (Shark: strong, reliable, aligned with shareholders)
      🐒 ΜΑΪΜΟΥ   (Monkey: average, riding hype/routine 10b5-1 sales, mixed discipline)
      🤡 ΚΛΟΟΥΝ   (Clown: serial diluter, toxic dump without 10b5-1, huge pay vs burning cash)
    """
    txns = (sec.get("insider_summary") or {}).get("txns", []) if sec.get("found") else []
    officers = list(mkt.get("officers") or [])

    # Fallback if Yahoo didn't populate officers: build from Form 4 or standard C-suite slots
    if not officers:
        seen = set()
        for t in txns:
            if t["C_Suite"] and t["Insider"] not in seen:
                officers.append({"name": t["Insider"], "title": t["Role"], "age": None, "totalPay": None})
                seen.add(t["Insider"])
        if not officers:
            officers = [
                {"name": "Chief Executive Officer", "title": "CEO", "age": None, "totalPay": None},
                {"name": "Chief Financial Officer", "title": "CFO", "age": None, "totalPay": None},
            ]

    # Prioritize CEO, CFO, President, COO, Chairman, CTO
    def role_prio(title: str) -> int:
        tu = title.upper()
        if "CEO" in tu or "CHIEF EXECUTIVE" in tu:
            return 0
        if "CFO" in tu or "CHIEF FINANCIAL" in tu:
            return 1
        if "PRESIDENT" in tu or "COO" in tu or "CHAIRMAN" in tu:
            return 2
        if "CTO" in tu or "CHIEF OPERATING" in tu or "GENERAL COUNSEL" in tu:
            return 3
        return 4

    officers = sorted(officers, key=lambda o: role_prio(o.get("title", "")))[:4]
    profiles = []

    rev_g = mkt.get("rev_growth_yf")
    gm = mkt.get("gross_margin_yf")
    mcap = mkt.get("market_cap") or 0

    for off in officers:
        name = off.get("name", "Executive")
        title = off.get("title", "Officer")
        pay = off.get("totalPay")
        tu = title.upper()
        name_tokens = [w.lower() for w in re.findall(r"[A-Za-z]{3,}", name)]

        # Match Form 4 transactions to this executive (by surname/tokens)
        my_buys, my_sells, my_non10b5_sells = 0.0, 0.0, 0.0
        for tx in txns:
            ins_low = tx["Insider"].lower()
            if any(tok in ins_low for tok in name_tokens[-2:]):
                if tx["Code"] == "P":
                    my_buys += tx["Value_USD"]
                elif tx["Code"] == "S":
                    my_sells += tx["Value_USD"]
                    if not tx["Plan_10b5_1"]:
                        my_non10b5_sells += tx["Value_USD"]

        # Start from neutral executive score (50)
        ex_score = 50
        reasons = []

        # 1. Personal Form 4 Skin-in-the-Game Check
        if my_buys >= 25_000:
            ex_score += 28
            reasons.append(f"Έβαλε δικά του μετρητά (${my_buys:,.0f} Code P).")
        if my_non10b5_sells >= 100_000:
            ex_score -= 34
            reasons.append(f"Ξεφόρτωσε ${my_non10b5_sells:,.0f} ΕΚΤΟΣ πλάνου 10b5-1!")
        elif my_sells >= 300_000 and my_buys == 0:
            ex_score -= 14
            reasons.append(f"Πούλησε ${my_sells:,.0f} (10b5-1) χωρίς καμία αγορά.")

        # 2. Role-specific fundamental accountability
        is_cfo = ("CFO" in tu or "FINANCIAL" in tu)
        is_ceo = ("CEO" in tu or "CHIEF EXECUTIVE" in tu)

        if ev["dilution_risk"] == "HIGH - OFFERING DANGER":
            ex_score -= (26 if is_cfo else 18)
            reasons.append("Μηχανή εκτύπωσης μετοχών (S-3/ATM dilution).")
        elif ev["runway_months"] == 999.0:
            ex_score += 18
            reasons.append("Κρατάει θετικό Operating Cash Flow (δεν καίει το ταμείο).")
        elif ev["runway_months"] is not None and ev["runway_months"] < 6:
            ex_score -= 24
            reasons.append(f"Άφησε το ταμείο με ~{ev['runway_months']:.1f} μήνες ζωής!")

        if ev["debt"] > ev["cash"] * 3.0 and ev["cash"] > 0 and is_cfo:
            ex_score -= 14
            reasons.append("Βαρύς δανεισμός σε σχέση με τα μετρητά.")

        if rev_g is not None:
            if rev_g >= 0.20:
                ex_score += (16 if is_ceo else 10)
                reasons.append(f"Ισχυρή εκτέλεση ανάπτυξης (+{rev_g*100:.1f}% YoY).")
            elif rev_g < -0.05:
                ex_score -= (14 if is_ceo else 8)
                reasons.append(f"Πτώση εσόδων ({rev_g*100:.1f}% YoY).")

        if gm is not None:
            if gm >= 0.55:
                ex_score += 10
                reasons.append(f"Υψηλό Gross Margin ({gm*100:.1f}%).")
            elif gm < 0.0:
                ex_score -= 22
                reasons.append("Αρνητικό μικτό περιθώριο — πουλάει με ζημιά!")

        # Pay vs Company Survival check (Clown detector for small caps)
        if pay and mcap > 0 and mcap < 300_000_000 and pay > 1_500_000 and ev["runway_months"] != 999.0:
            ex_score -= 18
            reasons.append(f"Παίρνει ${pay/1e6:.2f}M μισθό όσο η εταιρεία καίει μετρητά!")

        # Final Animal Classification
        if ex_score >= 66:
            animal = "🦈 ΚΑΡΧΑΡΙΑΣ"
            tier = "shark"
            summary_tag = "Δυνατός & Αξιόπιστος — εκτελεί με πειθαρχία και σέβεται τους μετόχους."
        elif ex_score <= 36:
            animal = "🤡 ΚΛΟΟΥΝ"
            tier = "clown"
            summary_tag = "Υψηλού Κινδύνου / Καταστροφέας Αξίας — παίζει με το retail ή καίει το ταμείο!"
        else:
            animal = "🐒 ΜΑΪΜΟΥ"
            tier = "monkey"
            summary_tag = "Μέτριος / Αναμενόμενος — πάει με το ρεύμα της αγοράς, θέλει προσοχή."

        profiles.append({
            "name": name,
            "title": title,
            "animal": animal,
            "tier": tier,
            "score": int(max(0, min(100, ex_score))),
            "pay_str": f"${pay/1e6:.2f}M" if pay and pay >= 1_000_000 else (f"${pay/1e3:.0f}K" if pay else "N/A"),
            "buys_usd": my_buys,
            "sells_usd": my_sells,
            "reason": " ".join(reasons[:2]) if reasons else summary_tag,
            "summary_tag": summary_tag,
        })

    return profiles


# ==============================================================================
# SCORING ENGINE: 🔥 BUY NOW | 🟢 BUY | 🕶️ HOLD / WATCH | 🔴 ΜΑΚΡΥΑ
# ==============================================================================
def score_company(mkt: dict, sec: dict, ism_mfg: float, ism_srv: float) -> dict:
    score = 50
    green_flags = []
    red_flags = []
    lessons = []
    wait_reasons = []
    is_large_cap = (mkt.get("market_cap") or 0) >= 2_000_000_000

    # 1. Macro Gate
    if ism_mfg >= 50.0 and ism_srv >= 50.0:
        score += 6
        green_flags.append(f"Macro Tailwind: ISM Mfg ({ism_mfg:.1f}) & Services ({ism_srv:.1f}) σε επέκταση (>50).")
    else:
        score -= 6
        red_flags.append("Macro Headwind: ISM PMI κάτω από 50 — απαιτείται ισχυρή αυτόνομη ανάπτυξη.")

    # 2. Dilution & Balance Sheet Shield
    xbrl = sec.get("xbrl", {}) if sec.get("found") else {}
    cash = mkt.get("cash_yf") or xbrl.get("cash") or 0.0
    debt = mkt.get("debt_yf") or xbrl.get("debt") or 0.0
    ocf = xbrl.get("ocf_latest")
    dil_filings = sec.get("dilution_filings_12m", []) if sec.get("found") else []
    dil_yoy = xbrl.get("share_dilution_yoy_pct")

    runway_months = None
    if ocf is not None and ocf < 0 and cash > 0:
        monthly_burn = abs(ocf) / 12.0
        runway_months = cash / monthly_burn if monthly_burn > 0 else 99.0
    elif ocf is not None and ocf > 0:
        runway_months = 999.0

    dilution_risk = "LOW"
    if not is_large_cap and (len(dil_filings) >= 2 or (runway_months is not None and runway_months < 6)):
        dilution_risk = "HIGH - OFFERING DANGER"
        score -= 24
        red_flags.append(f"Κίνδυνος Offering/Dilution: {len(dil_filings)} καταθέσεις S-3/424B5/S-1 σε 12μ.")
        lessons.append("⚖️ **Μάθημα Δικηγόρου (S-3 / ATM Offering):** Η εταιρεία έχει ανοιχτή «άδεια εκτύπωσης» μετοχών στη SEC. Μόλις δεις απότομο +25% ράλι, ο CFO μπορεί να πουλήσει αθόρυβα νέα χαρτιά απευθείας στο ταμπλό (dilution) και να γκρεμίσει τη μετοχή.")
        wait_reasons.append("Να περάσει το κύμα dilution / να κλείσει χρηματοδότηση με καθαρούς όρους")
    elif len(dil_filings) >= 1 or (dil_yoy is not None and dil_yoy > 12):
        dilution_risk = "MEDIUM"
        score -= 8
        red_flags.append(f"Μέτριος Κίνδυνος Dilution ({len(dil_filings)} shelf filing(s)" + (f", YoY αύξηση μετοχών: +{dil_yoy:.1f}%)." if dil_yoy else ")."))
        lessons.append("⚖️ **Μάθημα Οικονομολόγου (Share Dilution):** Όταν ο αριθμός των μετοχών μεγαλώνει πιο γρήγορα από τον τζίρο, το δικό σου κομμάτι της πίτας μικραίνει κάθε τρίμηνο ακόμα κι αν η εταιρεία «μεγαλώνει» στα πρωτοσέλιδα.")
    else:
        score += 10
        green_flags.append("Καθαρό SEC EDGAR τους τελευταίους 12 μήνες (χωρίς offering hangover).")

    if runway_months == 999.0:
        score += 12
        green_flags.append("Θετικό Operating Cash Flow — αυτοχρηματοδοτείται χωρίς να ζητάει λεφτά.")
    elif runway_months is not None and runway_months < 6:
        score -= 12
        red_flags.append(f"Κόκκινο Cash Runway (~{runway_months:.1f} μήνες) — κίνδυνος άμεσης αύξησης κεφαλαίου!")
        wait_reasons.append("Να εξασφαλίσει φρέσκα μετρητά ή μεγάλο συμβόλαιο με προκαταβολή")
    elif runway_months is not None and runway_months >= 12:
        score += 6
        green_flags.append(f"Ασφαλές Cash Runway (~{runway_months:.1f} μήνες).")

    if debt > 0 and cash > 0 and debt > cash * 2.5:
        score -= 8
        red_flags.append(f"Βαρύς Δανεισμός: Debt ${debt/1e6:.1f}M vs Cash ${cash/1e6:.1f}M (πίεση αναχρηματοδότησης).")
        lessons.append("⚖️ **Μάθημα Deal-Maker (Debt Wall / Refinancing):** Όταν το χρέος είναι >2.5x τα μετρητά, οι τράπεζες κρατάνε το κλειδί της εταιρείας. Αν αναγκαστούν να αναχρηματοδοτήσουν με μετατρέψιμα ομόλογα (convertible debt), οι μέτοχοι πληρώνουν το μάρμαρο.")
        wait_reasons.append("Καθαρό 8-K αναχρηματοδότησης χρέους χωρίς μετατρέψιμα ομόλογα")

    # 3. Suspicious CEO/CFO Form 4 Audit
    ins_sum = sec.get("insider_summary", {}) if sec.get("found") else {}
    ins_st = ins_sum.get("status", "NEUTRAL")
    if ins_st == "SUSPICIOUS_DUMP":
        score -= 18
        red_flags.append(f"ΥΠΟΠΤΕΣ ΠΩΛΗΣΕΙΣ C-SUITE: {ins_sum.get('headline', '')}")
        lessons.append("⚖️ **Μάθημα Δικηγόρου (Code S εκτός 10b5-1):** Το σχέδιο 10b5-1 είναι προγραμματισμένη αυτόματη πώληση μηνών πριν. Όταν CEO/CFO πουλάνε ΕΚΤΟΣ 10b5-1 με μηδέν αγορές, σημαίνει ότι πάτησαν οι ίδιοι το κουμπί «Πούλα» — ξέρουν κάτι που δεν είναι ακόμα στις ειδήσεις.")
        wait_reasons.append("Να σταματήσουν οι πωλήσεις insiders / να φανεί αγορά Code P")
    elif ins_st == "BULLISH_CLUSTER":
        score += 14
        green_flags.append(f"ΙΣΧΥΡΗ ΑΓΟΡΑ C-SUITE: {ins_sum.get('headline', '')}")
        lessons.append("⚖️ **Μάθημα Οικονομολόγου (Cluster Insider Buy - Code P):** Ένα στέλεχος πουλάει μετοχές για 100 λόγους (σπίτι, φόρους, διαζύγιο), αλλά αγοράζει με δικά του μετρητά στην ανοιχτή αγορά για ΕΝΑΝ μόνο λόγο: πιστεύει ότι η μετοχή είναι πάμφθηνη.")

    # 4. Float & Fundamentals
    flt = mkt.get("float_shares")
    if not is_large_cap and flt and flt < 25_000_000:
        score += 10
        green_flags.append(f"Low Float ({flt/1e6:.1f}M μετοχές) — εκρηκτική κίνηση σε αυξημένο όγκο.")

    rev_g = mkt.get("rev_growth_yf")
    if rev_g is not None:
        rgp = rev_g * 100.0
        if rgp >= 20.0:
            score += 12
            green_flags.append(f"Ισχυρή Επιτάχυνση Εσόδων: +{rgp:.1f}% YoY.")
        elif rgp < 0:
            score -= 8
            red_flags.append(f"Συρρίκνωση Εσόδων: {rgp:.1f}% YoY.")
            wait_reasons.append("Επιστροφή σε θετική αύξηση εσόδων στο επόμενο τρίμηνο")

    gm = mkt.get("gross_margin_yf")
    if gm is not None:
        gmp = gm * 100.0
        if gmp >= 50.0:
            score += 8
            green_flags.append(f"Υψηλό Gross Margin ({gmp:.1f}%) — ισχυρό pricing power / IP moat.")
        elif gmp < 0:
            score -= 16
            red_flags.append(f"Αρνητικό Gross Margin ({gmp:.1f}%) — πουλάει κάτω του κόστους!")
            wait_reasons.append("Βελτίωση Gross Margin σε θετικό έδαφος")

    rd_yoy = xbrl.get("rd_yoy_pct")
    if rd_yoy is not None and rd_yoy >= 15.0:
        score += 6
        green_flags.append(f"Αντικυκλική αύξηση R&D (+{rd_yoy:.1f}% YoY στο 10-K — ίχνος NVDA).")

    # 5. Chart Structure & Proximity to Breakout
    dist_to_bo_pct = (mkt["breakout_lvl"] - mkt["price"]) / max(0.01, mkt["price"]) * 100.0
    near_or_breaking = dist_to_bo_pct <= 3.5

    if mkt["is_squeezed"]:
        score += 8
        green_flags.append(f"VCP / Bollinger Squeeze ενεργό (ελατήριο έτοιμο: BB {mkt['bb_now']:.1f}% < median {mkt['bb_med']:.1f}%).")
    if mkt["stealth_days"] >= 1 or mkt["rvol_5d_max"] >= 2.0:
        score += 9
        green_flags.append(f"Ανώμαλος Όγκος Συσσώρευσης (Max 5d RVOL: {mkt['rvol_5d_max']:.2f}x).")
    if mkt["above_ema20"] and mkt["above_ema50"]:
        score += 6
        green_flags.append("Τεχνική Δομή: Τιμή πάνω από EMA20 & EMA50.")
    else:
        wait_reasons.append(f"Καθαρή διάσπαση πάνω από τα ${mkt['breakout_lvl']:.2f} με αυξημένο όγκο (RVOL > 2x)")

    score = int(max(0, min(100, score)))

    # Action Rating: 🔥 BUY NOW | 🟢 BUY | 🕶️ HOLD / WATCH | 🔴 ΜΑΚΡΥΑ
    if dilution_risk == "HIGH - OFFERING DANGER" or ins_st == "SUSPICIOUS_DUMP" or score < 48:
        action_grade = "🔴 ΜΑΚΡΥΑ (TRAP / AVOID)"
        css_cls = "verdict-avoid"
    elif score >= 76 and mkt["above_ema20"] and (near_or_breaking or mkt["rvol_5d_max"] >= 2.0):
        action_grade = "🔥 BUY NOW"
        css_cls = "verdict-buynow"
    elif score >= 66:
        action_grade = "🟢 BUY"
        css_cls = "verdict-buy"
    else:
        action_grade = "🕶️ HOLD / WATCH"
        css_cls = "verdict-hold"

    if not wait_reasons:
        wait_reasons.append(f"Επιβεβαίωση breakout πάνω από ${mkt['breakout_lvl']:.2f} ή νέο καταλυτικό συμβόλαιο/earnings beat")

    out = {
        "score": score,
        "action_grade": action_grade,
        "css_cls": css_cls,
        "dilution_risk": dilution_risk,
        "runway_months": runway_months,
        "cash": cash,
        "debt": debt,
        "dil_yoy": dil_yoy,
        "green_flags": green_flags,
        "red_flags": red_flags,
        "lessons": lessons,
        "default_wait_reason": " • ".join(dict.fromkeys(wait_reasons[:3])),
    }
    out["exec_profiles"] = profile_executives(mkt, sec, out)
    return out


# ==============================================================================
# LIVE WATCHLIST RADAR CHECKER (NEWS + SEC 8-K/S-3 -> 🔥 BUY NOW or 🚨 ΜΑΚΡΥΑ!)
# ==============================================================================
def evaluate_watched_stock_signal(tk: str, watch_item: dict, ism_mfg: float, ism_srv: float) -> dict:
    mkt = fetch_market_snapshot(tk)
    sec = fetch_sec_company_data(tk, parse_form4_xml=False)
    if not mkt.get("ok"):
        return {"ok": False, "ticker": tk, "signal": "⚠️ ERROR", "matched_news": [], "mkt": None, "sec": None, "ev": None}

    ev = score_company(mkt, sec, ism_mfg, ism_srv)
    old_titles = set(watch_item.get("saved_headlines") or [])
    custom_kws = [k.strip().lower() for k in (watch_item.get("keywords") or "").split(",") if k.strip()]

    pos_hits = []
    toxic_hits = []
    custom_hits = []

    for n in mkt.get("news", []):
        title = n["title"]
        t_low = title.lower()
        is_new = title not in old_titles

        has_tox = any(kw in t_low for kw in TOXIC_NEWS_KW)
        has_pos = any(kw in t_low for kw in POSITIVE_NEWS_KW)
        has_cust = any(kw in t_low for kw in custom_kws)

        if has_tox:
            toxic_hits.append({**n, "is_new": is_new})
        elif has_pos or has_cust:
            if has_cust:
                custom_hits.append({**n, "is_new": is_new})
            else:
                pos_hits.append({**n, "is_new": is_new})

    # Check if a brand-new SEC dilution filing dropped after we put it on HOLD
    saved_date = (watch_item.get("added_at") or "")[:10]
    new_dil = [d for d in (sec.get("dilution_filings_12m") or []) if saved_date and d["date"] >= saved_date]

    price_broke_out = mkt["price"] >= float(watch_item.get("target_breakout") or mkt["breakout_lvl"])

    if new_dil or toxic_hits or ev["dilution_risk"] == "HIGH - OFFERING DANGER":
        signal = "🚨 ΜΑΚΡΥΑ! (Κίνδυνος / Κακό Νέο)"
        signal_type = "avoid"
        lead_headline = (f"Νέο SEC {new_dil[0]['form']} ({new_dil[0]['date']})" if new_dil else (toxic_hits[0]["title"] if toxic_hits else "Υψηλός κίνδυνος Dilution"))
    elif (custom_hits or pos_hits) and ev["score"] >= 60:
        signal = "🔥 BUY NOW! (Ήρθε το Νέο που Περιμέναμε)"
        signal_type = "buy"
        lead_headline = (custom_hits[0]["title"] if custom_hits else pos_hits[0]["title"])
    elif price_broke_out and ev["score"] >= 66 and mkt["rvol_5d_max"] >= 1.8:
        signal = "🔥 BUY NOW! (Έσπασε το Breakout με Όγκο)"
        signal_type = "buy"
        lead_headline = f"Η τιμή (${mkt['price']:.2f}) έσπασε το trigger (${watch_item.get('target_breakout', mkt['breakout_lvl']):.2f}) με RVOL {mkt['rvol_5d_max']:.2f}x"
    else:
        signal = "🕶️ ΣΕ ΑΝΑΜΟΝΗ (Καμία αλλαγή ακόμα)"
        signal_type = "hold"
        lead_headline = mkt["news"][0]["title"] if mkt.get("news") else "Χωρίς νέο καταλύτη."

    return {
        "ok": True,
        "ticker": tk,
        "signal": signal,
        "signal_type": signal_type,
        "lead_headline": lead_headline,
        "pos_hits": custom_hits + pos_hits,
        "toxic_hits": toxic_hits,
        "new_dil": new_dil,
        "mkt": mkt,
        "sec": sec,
        "ev": ev,
    }


# ==============================================================================
# BOARDROOM SIMULATOR WITH EXECUTIVE TONE, ANIMAL BADGES & WHISPERER TRANSLATION
# ==============================================================================
def generate_local_boardroom_sim(mkt: dict, sec: dict, ev: dict, ism_mfg: float, ism_srv: float) -> str:
    tk = mkt["ticker"]
    cname = sec.get("company_name", tk)
    ins_st = (sec.get("insider_summary") or {}).get("status", "NEUTRAL")
    execs = ev.get("exec_profiles") or []
    ceo_p = execs[0] if len(execs) >= 1 else {"name": "CEO", "animal": "🐒 ΜΑΪΜΟΥ", "tier": "monkey"}
    cfo_p = execs[1] if len(execs) >= 2 else {"name": "CFO", "animal": "🐒 ΜΑΪΜΟΥ", "tier": "monkey"}

    lines = [
        f"### 🎭 ΜΕΣΑ ΑΠΟ ΚΛΕΙΣΤΕΣ ΠΟΡΤΕΣ — {cname} ({tk})",
        "*(Αναλυτική προσομοίωση βασισμένη αυστηρά στα επίσημα SEC filings, Form 4 και νούμερα αγοράς — όχι ηχογράφηση)*\n"
    ]

    # Scene 1: CFO & Cash/Debt/Dilution Reality
    if ev["dilution_risk"] == "HIGH - OFFERING DANGER" or (ev["runway_months"] is not None and ev["runway_months"] < 8):
        rw_s = f"~{ev['runway_months']:.1f} μήνες" if ev["runway_months"] else "ελάχιστο"
        lines.append(
            f"**{cfo_p['animal']} {cfo_p['name']} (CFO)** *(ιδρώνει κοιτώντας το Excel του ταμείου και χαμηλώνει τη φωνή)*:\n"
            f"> «Ας σταματήσουμε τα παραμύθια μεταξύ μας — το ταμείο έχει αέρα για {rw_s}. Με την πρώτη είδηση που θα σηκώσει το retail πάνω από τα ${mkt['breakout_lvl']:.2f}, πατάμε το κουμπί στο S-3/ATM και πουλάμε χαρτί να γεμίσουμε το ταμείο.»\n"
            f"- ⚖️ **Μετάφραση Δικηγόρου/Οικονομολόγου (Whisperer):** *Αυτός μας δουλεύει ψιλό γαζί και παίζει μαζί μας! Έξω πουλάει «όραμα ανάπτυξης», αλλά μέσα περιμένει το δικό σου χρήμα στο ράλι για να σώσει την εταιρεία με offering.*"
        )
    elif ev["debt"] > ev["cash"] * 2.5 and ev["cash"] > 0:
        lines.append(
            f"**{cfo_p['animal']} {cfo_p['name']} (CFO)** *(χτυπάει νευρικά το στυλό στο τραπέζι)*:\n"
            f"> «Χρωστάμε ${ev['debt']/1e6:.1f}M με ${ev['cash']/1e6:.1f}M στο ταμείο. Στο call είπα ότι είμαστε "
            f"«αισιόδοξοι» για αναχρηματοδότηση, αλλά οι τράπεζες ζητάνε το αίμα μας ή warrants αν δεν κρατήσουμε το cash flow σφιχτό.»\n"
            f"- ⚖️ **Μετάφραση Δικηγόρου/Οικονομολόγου (Whisperer):** *Προσοχή εδώ — όταν ένας CFO λέει «αισιόδοξος» χωρίς να δίνει επιτόκιο και ημερομηνία, το deal δεν έχει κλείσει ακόμα. Μέχρι να βγει καθαρό 8-K, υπάρχει κίνδυνος παγίδας.*"
        )
    elif ev["runway_months"] == 999.0:
        lines.append(
            f"**{cfo_p['animal']} {cfo_p['name']} (CFO)** *(χαλαρός, γέρνει πίσω στην καρέκλα του)*:\n"
            f"> «Το καλύτερό μας χαρτί είναι ότι βγάζουμε θετικό operating cash flow και έχουμε ${ev['cash']/1e6:.1f}M μετρητά. "
            f"Δεν χρωστάμε χάρη σε καμία επενδυτική τράπεζα — δεν θα κάνουμε offering να κάψουμε τη μετοχή μας.»\n"
            f"- ⚖️ **Μετάφραση Δικηγόρου/Οικονομολόγου (Whisperer):** *Αυτό είναι ύφος Καρχαρία (🦈). Όταν μια εταιρεία δεν έχει ανάγκη να τυπώσει μετοχές, οι θεσμικοί μπορούν να χτίσουν θέση χωρίς φόβο.*"
        )
    else:
        lines.append(
            f"**{cfo_p['animal']} {cfo_p['name']} (CFO)** *(σοβαρός, ελέγχει τις προβλέψεις τριμήνου)*:\n"
            f"> «Το ταμείο είναι στα ${ev['cash']/1e6:.1f}M. Δεν καιγόμαστε αύριο, αλλά πρέπει κάθε τρίμηνο να δείχνουμε πειθαρχία κόστους για να κρατήσουμε την εμπιστοσύνη της Wall Street.»"
        )

    # Scene 2: CEO & Insider Form 4 Discrepancy
    if ins_st == "SUSPICIOUS_DUMP":
        lines.append(
            f"\n**{ceo_p['animal']} {ceo_p['name']} (CEO)** *(χαμογελάει πονηρά κοιτώντας το πρόσφατο ράλι)*:\n"
            f"> «Πάμε δυνατά στα media με το αφήγημα ανάπτυξης. Οι μικροεπενδυτές το τρώνε αμάσητο — εν τω μεταξύ, όποιος από τη διοίκηση θέλει να κλειδώσει κέρδη, ας περάσει τις πωλήσεις τώρα.»\n"
            f"- ⚖️ **Μετάφραση Δικηγόρου/Οικονομολόγου (Whisperer):** *Κλασική εικόνα Κλόουν/Απατεώνα! Τα SEC Form 4 τον πρόδωσαν: εκτός 10b5-1 πωλήσεις με $0 αγορές. Μην ακούς τι λέει στο μικρόφωνο — κοίτα πού βάζει τα λεφτά του.*"
        )
    elif ins_st == "BULLISH_CLUSTER":
        lines.append(
            f"\n**{ceo_p['animal']} {ceo_p['name']} (CEO)** *(κοιτάζει στα μάτια το Δ.Σ. με αυτοπεποίθηση)*:\n"
            f"> «Η αγορά μας τιμολογεί τζάμπα στα ${mkt['price']:.2f} και δεν έχει καταλάβει τι έρχεται στο pipeline. Εγώ και τα στελέχη βάλαμε δικά μας μετρητά στο ταμπλό (Form 4 Code P).»\n"
            f"- ⚖️ **Μετάφραση Δικηγόρου/Οικονομολόγου (Whisperer):** *Εδώ μιλάνε τα λεφτά, όχι τα λόγια! Όταν οι μέσα αγοράζουν με δικά τους μετρητά ενώ η μετοχή συμπιέζεται, συνήθως ετοιμάζεται ισχυρή κίνηση.*"
        )
    else:
        rev_g = mkt.get("rev_growth_yf")
        if rev_g is not None and rev_g >= 0.20:
            lines.append(
                f"\n**{ceo_p['animal']} {ceo_p['name']} (CEO)** *(ενθουσιασμένος αλλά συγκρατημένος)*:\n"
                f"> «Τρέχουμε με +{rev_g*100:.1f}% ανάπτυξη και το ISM PMI ({ism_mfg:.1f}/{ism_srv:.1f}) μας δίνει ούριο άνεμο. "
                f"Κρατήστε συντηρητικό το guidance ώστε να σκάσουμε 'Beat & Raise' στο επόμενο τρίμηνο.»\n"
                f"- ⚖️ **Μετάφραση Δικηγόρου/Οικονομολόγου (Whisperer):** *Έξυπνο παιχνίδι Wall Street: βάζουν χαμηλά τον πήχη (sandbagging) για να το ξεπεράσουν εύκολα και να αναγκάσουν τους αναλυτές σε αναβάθμιση.*"
            )
        else:
            lines.append(
                f"\n**{ceo_p['animal']} {ceo_p['name']} (CEO)** *(ανήσυχος, κοιτάζει την τιμή στα ${mkt['price']:.2f})*:\n"
                f"> «Η μετοχή σέρνεται και οι μέτοχοι γκρινιάζουν. Αν δεν βγάλουμε σύντομα ένα χειροπιαστό συμβόλαιο ή βελτίωση περιθωρίων, θα μείνουμε στο περιθώριο.»\n"
                f"- ⚖️ **Μετάφραση Δικηγόρου/Οικονομολόγου (Whisperer):** *Δεν υπάρχει ακόμα σπίθα. Βάλ' το σε 🕶️ HOLD και περίμενε να σκάσει αληθινό νέο — μη βάζεις λεφτά σε νεκρό χρόνο.*"
            )

    # Next 90-Day Moves
    moves = []
    if ev["dilution_risk"] == "HIGH - OFFERING DANGER":
        moves.append("🚨 **ATM / Offering παγίδα** πάνω στο επόμενο spike +20%–35%.")
    if ev["debt"] > ev["cash"] * 2.5 and ev["cash"] > 0:
        moves.append("⚠️ **Ανακοίνωση αναχρηματοδότησης χρέους (8-K)** — κρίσιμο αν θα έχει warrants/convertibles.")
    if ins_st == "BULLISH_CLUSTER" or (mkt["is_squeezed"] and ev["score"] >= 66):
        moves.append(f"🚀 **Πιθανό Breakout πάνω από ${mkt['breakout_lvl']:.2f}** σε επόμενο καταλύτη/earnings.")
    if not moves:
        moves.append(f"🕶️ **Πλάγια συσσώρευση** μέχρι το επόμενο τρίμηνο — κρίσιμο επίπεδο το ${mkt['breakout_lvl']:.2f}.")

    lines.append("\n**🎯 Πιθανότερες Επόμενες Κινήσεις (Επόμενες 90 Ημέρες):**\n" + "\n".join([f"- {m}" for m in moves]))
    return "\n".join(lines)


def run_gemini_whisperer_ai(api_key: str, mkt: dict, sec: dict, ev: dict, macro: dict, ism_mfg: float, ism_srv: float, excerpt: str, hold_ctx: dict = None) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    news_txt = "\n".join([f"- [{n['date']}] {n['title']} ({n['provider']})" for n in mkt["news"][:8]]) or "No recent headlines."
    dil_txt = ", ".join([f"{x['form']} ({x['date']})" for x in sec.get("dilution_filings_12m", [])]) or "None in last 12m"
    exec_txt = "\n".join([f"- {e['animal']} {e['name']} ({e['title']} | Pay: {e['pay_str']} | Score {e['score']}/100): {e['reason']}" for e in ev["exec_profiles"]])
    ins_sum = sec.get("insider_summary", {})
    hold_txt = ""
    if hold_ctx:
        hold_txt = f"\nΠΡΟΣΟΧΗ - Η ΜΕΤΟΧΗ ΗΤΑΝ ΣΕ HOLD/WATCHLIST!\nΓιατί την περιμέναμε: {hold_ctx.get('wait_reason', '')}\nΤι νέο ήρθε τώρα: {hold_ctx.get('latest_alert', '')}\nΕξήγησε ξεκάθαρα αν ήρθε αυτό που περιμέναμε -> BUY NOW ή ΜΑΚΡΥΑ!"

    prompt = f"""Είσαι ο v3 Ultimate Whisperer: ταυτόχρονα Hedge Fund Forensic Analyst, κορυφαίος Deal-Maker Δικηγόρος/Οικονομολόγος μέντορας και εσωτερικός ψιθυριστής της αγοράς. Γράψε στα Ελληνικά, ζωντανά, ωμά και εκπαιδευτικά για το {mkt['ticker']} ({sec.get('company_name', mkt['ticker'])}).

ΔΕΔΟΜΕΝΑ:
- Βαθμολογία: {ev['score']}/100 ({ev['action_grade']}) | Τιμή: ${mkt['price']:.2f} | Market Cap: {mkt['market_cap']} | Float: {mkt['float_shares']}
- Κλάδος: {mkt['sector']} / {mkt['industry']} | Cash: ${ev['cash']:,.0f} | Debt: ${ev['debt']:,.0f} | Dilution 12m: {dil_txt}
- Κλαδικοί Δείκτες Macro ({macro['sector_tag']}): {', '.join(macro['indicators'])} | ISM Mfg {ism_mfg} / Srv {ism_srv}
- Αξιολόγηση Στελεχών (🦈/🐒/🤡):
{exec_txt}
- Form 4 Insiders: {ins_sum.get('headline', '')}
{hold_txt}

ΠΡΟΣΦΑΤΑ ΝΕΑ:
{news_txt}

ΑΠΟΣΠΑΣΜΑ 10-K/10-Q:
{excerpt[:9000]}

Γράψε 4 κοφτερές ενότητες:
1. **🏢 Μέχρι και τους Τοίχους (Τι πουλάει, σε ποιον, δουλεύει το προϊόν της ή είναι φούσκα;)**
2. **⚖️ Μαθήματα Δικηγόρου/Οικονομολόγου Πίσω από το 10-K & το Κλαδικό Macro ({macro['sector_tag']}):** Εξήγησε κάθε οικονομικό/νομικό όρο σαν δάσκαλος σε απλά ελληνικά.
3. **🎭 ΜΕΣΑ ΑΠΟ ΚΛΕΙΣΤΕΣ ΠΟΡΤΕΣ (Διάλογος Δ.Σ. με Ύφος, Γλώσσα Σώματος & Ωμή Μετάφραση):** Χρησιμοποίησε τα αληθινά ονόματα και τα σύμβολα 🦈/🐒/🤡 των στελεχών! Δείξε το ύφος τους σε παρένθεση *(π.χ. «γελάει ειρωνικά», «ιδρώνει», «κάνει τον ανήξερο»)* και αμέσως από κάτω γράψε **⚖️ Μετάφραση Whisperer** λέγοντας ωμά αν «μας δουλεύει ψιλό γαζί / παίζει μαζί μας / είναι απατεώνας» ή αν «είναι καθαρός Καρχαρίας που ετοιμάζει κίνηση» — ΟΛΑ αυστηρά βασισμένα στα παραπάνω αληθινά στοιχεία SEC (βάλε μια γραμμή ότι είναι αναλυτική προσομοίωση).
4. **🎯 Τελική Εντολή (`🔥 BUY NOW` / `🟢 BUY` / `🕶️ HOLD` / `🔴 ΜΑΚΡΥΑ`) & Επόμενες 90 Μέρες.**
"""
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    r = requests.post(url, json=payload, timeout=55)
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]["parts"][0]["text"]


def plot_inspector_chart(mkt: dict):
    hist = mkt["hist"]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.04, row_heights=[0.74, 0.26])
    fig.add_trace(go.Candlestick(
        x=hist.index, open=hist["Open"], high=hist["High"], low=hist["Low"], close=hist["Close"],
        name=mkt["ticker"], increasing_line_color="#22C55E", decreasing_line_color="#EF4444"
    ), row=1, col=1)
    fig.add_trace(go.Scatter(x=hist.index, y=hist["EMA20"], name="EMA 20", line=dict(color="#38BDF8", width=1.4)), row=1, col=1)
    fig.add_trace(go.Scatter(x=hist.index, y=hist["EMA50"], name="EMA 50", line=dict(color="#F5C542", width=1.6)), row=1, col=1)
    fig.add_trace(go.Scatter(x=hist.index, y=hist["BB_Upper"], name="BB Upper", line=dict(color="#64748B", width=1, dash="dot")), row=1, col=1)
    fig.add_trace(go.Scatter(x=hist.index, y=hist["BB_Lower"], name="BB Lower", line=dict(color="#64748B", width=1, dash="dot")), row=1, col=1)
    fig.add_hline(y=mkt["breakout_lvl"], line_dash="dash", line_color="#4ADE80", annotation_text=f"Breakout ${mkt['breakout_lvl']:.2f}", row=1, col=1)

    vol_colors = ["#22C55E" if c >= o else "#EF4444" for c, o in zip(hist["Close"], hist["Open"])]
    fig.add_trace(go.Bar(x=hist.index, y=hist["Volume"], name="Volume", marker_color=vol_colors, opacity=0.8), row=2, col=1)
    fig.add_trace(go.Scatter(x=hist.index, y=hist["Vol20"], name="20d Avg Vol", line=dict(color="#F5C542", width=1.3)), row=2, col=1)

    fig.update_layout(
        template="plotly_dark", paper_bgcolor="#090D16", plot_bgcolor="#131A2A",
        height=440, xaxis_rangeslider_visible=False, margin=dict(l=8, r=8, t=24, b=8),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1)
    )
    return fig


# ==============================================================================
# REUSABLE FULL INSPECTOR RENDERER (USED IN TAB 1, AUTO-HUNT & WATCHLIST)
# ==============================================================================
def render_full_inspection(ticker: str, ism_mfg: float, ism_srv: float, gemini_key: str, key_prefix: str = "main"):
    wl = load_watchlist()
    with st.spinner(f"🦅 v3 Ultimate Whisperer: Σάρωση Chart, 10-K/10-Q, CEO/CFO Form 4 XML & Στελεχών (🦈/🐒/🤡) για {ticker}..."):
        mkt = fetch_market_snapshot(ticker)
        sec = fetch_sec_company_data(ticker, parse_form4_xml=True)

    if not mkt.get("ok"):
        st.error(mkt.get("error", "Σφάλμα φόρτωσης."))
        return

    ev = score_company(mkt, sec, ism_mfg, ism_srv)
    macro = get_sector_macro_profile(mkt.get("sector", ""), mkt.get("industry", ""), ism_mfg, ism_srv)
    ins_sum = sec.get("insider_summary", {}) if sec.get("found") else {}
    is_watched = ticker in wl

    # 0. IF THIS STOCK WAS ON 🕶️ HOLD, SHOW "WHY WE WAITED + LIVE NEWS VERDICT"!
    hold_ctx = None
    if is_watched:
        witem = wl[ticker]
        radar = evaluate_watched_stock_signal(ticker, witem, ism_mfg, ism_srv)
        hold_ctx = {"wait_reason": witem.get("wait_reason", ""), "latest_alert": f"{radar['signal']} — {radar['lead_headline']}"}
        box_cls = "alert-trigger-buy" if radar["signal_type"] == "buy" else ("alert-trigger-avoid" if radar["signal_type"] == "avoid" else "hold-context-box")
        st.markdown(f"""
        <div class="{box_cls}">
            <h4 style="margin:0 0 6px 0;">🕶️ ΑΠΟ ΤΟ RADAR ΠΑΡΑΚΟΛΟΥΘΗΣΗΣ — {radar['signal']}</h4>
            <p style="margin:0 0 4px 0;"><b>Γιατί το είχαμε σε HOLD (Τι Περιμέναμε):</b> {witem.get('wait_reason', 'N/A')}</p>
            <p style="margin:0;"><b>Τιμή όταν μπήκε Hold:</b> ${witem.get('added_price', mkt['price']):.2f} &nbsp;→&nbsp; <b>Τώρα:</b> ${mkt['price']:.2f} &nbsp;|&nbsp; <b>Τελευταίο Σχετικό Νέο:</b> {radar['lead_headline']}</p>
        </div>
        """, unsafe_allow_html=True)

    # 1. VERDICT BANNER + 🕶️ PUT ON HOLD / REMOVE BUTTON
    col_v, col_hbtn = st.columns([4, 1.35])
    with col_v:
        st.markdown(f"""
        <div class="{ev['css_cls']}">
            <h3 style="margin:0;">🦅 {mkt['ticker']} ({sec.get('company_name', mkt['ticker'])}) — {ev['action_grade']}  |  SCORE: {ev['score']}/100</h3>
            <p style="margin:6px 0 0 0;"><b>Τιμή:</b> ${mkt['price']:.2f} ({mkt['day_chg_pct']:+.2f}%) &nbsp;|&nbsp; <b>Dilution:</b> {ev['dilution_risk']} &nbsp;|&nbsp; <b>Insiders:</b> {ins_sum.get('status', 'N/A')} &nbsp;|&nbsp; <b>Breakout:</b> ${mkt['breakout_lvl']:.2f}</p>
        </div>
        """, unsafe_allow_html=True)
    with col_hbtn:
        if not is_watched:
            if st.button("🕶️ ΒΑΛΕ ΣΕ HOLD", key=f"{key_prefix}_add_hold_{ticker}", type="primary", use_container_width=True):
                wl[ticker] = {
                    "ticker": ticker,
                    "added_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "added_price": round(mkt["price"], 2),
                    "target_breakout": round(mkt["breakout_lvl"], 2),
                    "wait_reason": ev["default_wait_reason"],
                    "keywords": "contract, refinancing, fda, approval, guidance, offering, dilution, buyout, earnings",
                    "saved_headlines": [n["title"] for n in mkt.get("news", [])[:8]],
                }
                save_watchlist(wl)
                st.toast(f"🕶️ Το {ticker} μπήκε στο Radar Παρακολούθησης!")
                st.rerun()
        else:
            if st.button("❌ ΒΓΑΛΕ ΑΠΟ HOLD", key=f"{key_prefix}_rem_hold_{ticker}", use_container_width=True):
                wl.pop(ticker, None)
                save_watchlist(wl)
                st.toast(f"Αφαιρέθηκε το {ticker} από το HOLD.")
                st.rerun()
        st.caption("🕶️ Κρατάει τη μετοχή στο Radar & χτυπάει BUY NOW ή ΜΑΚΡΥΑ στα νέα!")

    # 2. KPI METRICS
    k1, k2, k3, k4, k5 = st.columns(5)
    mcap_s = f"${mkt['market_cap']/1e9:.2f}B" if (mkt.get("market_cap") or 0) >= 1e9 else (f"${mkt['market_cap']/1e6:.1f}M" if mkt.get("market_cap") else "N/A")
    flt_s = f"{mkt['float_shares']/1e6:.1f}M" if mkt.get("float_shares") else "N/A"
    cash_s = f"${ev['cash']/1e6:.1f}M" if ev["cash"] else "N/A"
    debt_s = f"${ev['debt']/1e6:.1f}M" if ev["debt"] else "N/A"
    rw_s = "CF+ 💪" if ev["runway_months"] == 999.0 else (f"{ev['runway_months']:.1f} mo" if ev["runway_months"] else "N/A")

    k1.metric("Market Cap", mcap_s)
    k2.metric("Float", flt_s)
    k3.metric("Cash / Debt", f"{cash_s} / {debt_s}")
    k4.metric("Cash Runway", rw_s)
    k5.metric("Max 5d RVOL", f"{mkt['rvol_5d_max']:.2f}x", "SQUEEZE" if mkt["is_squeezed"] else "Normal")

    # 3. EXECUTIVE ANIMAL PROFILER (🦈 SHARK | 🐒 MONKEY | 🤡 CLOWN)
    st.markdown("### 🦈 / 🐒 / 🤡 Ακτινογραφία Διοίκησης (CEO, CFO & Κρίσιμα Στελέχη)")
    exec_cols = st.columns(min(4, max(1, len(ev["exec_profiles"]))))
    for col, ex in zip(exec_cols, ev["exec_profiles"]):
        c_cls = f"exec-card-{ex['tier']}"
        f4_txt = ""
        if ex["buys_usd"] > 0:
            f4_txt += f" | 🟢 Buy ${ex['buys_usd']:,.0f}"
        if ex["sells_usd"] > 0:
            f4_txt += f" | 🔴 Sell ${ex['sells_usd']:,.0f}"
        with col:
            st.markdown(f"""
            <div class="{c_cls}">
                <div style="font-size:1.1rem; font-weight:700;">{ex['animal']} &nbsp;<span style="font-size:0.85rem; opacity:0.85;">({ex['score']}/100)</span></div>
                <div style="font-weight:600; margin-top:4px;">{ex['name']}</div>
                <div style="font-size:0.80rem; color:#94A3B8;">{ex['title']} | Pay: {ex['pay_str']}{f4_txt}</div>
                <div style="font-size:0.84rem; margin-top:6px;">{ex['reason']}</div>
            </div>
            """, unsafe_allow_html=True)

    # 4. CHART
    st.plotly_chart(plot_inspector_chart(mkt), use_container_width=True)

    # 5. COMPANY ANATOMY ("ΜΕΧΡΙ ΚΑΙ ΤΟΥΣ ΤΟΙΧΟΥΣ") + SECTOR MACRO RADAR
    c_anat, c_mac = st.columns(2)
    with c_anat:
        st.markdown("### 🏢 Μέχρι και τους Τοίχους (Τι Είναι η Εταιρεία)")
        emp_s = f"{mkt['employees']:,}" if mkt.get("employees") else "N/A"
        st.markdown(f"**Κλάδος:** `{mkt['sector']} — {mkt['industry']}` | **Χώρα:** `{mkt['country']}` | **Υπάλληλοι:** `{emp_s}`")
        st.write((mkt.get("summary") or "Δεν υπάρχει διαθέσιμη περιγραφή.")[:650] + ("..." if len(mkt.get("summary") or "") > 650 else ""))
    with c_mac:
        st.markdown(f"### 🌍 Κλαδικό Macro Radar — {macro['sector_tag']}")
        st.markdown(f"<div class='macro-box'><b>Καθεστώς ISM PMI:</b> Mfg {ism_mfg:.1f} / Srv {ism_srv:.1f}<br>{macro['regime_note']}</div>", unsafe_allow_html=True)
        for ind in macro["indicators"]:
            st.markdown(f"- {ind}")

    # 6. FORM 4 INSIDER AUDIT + GREEN/RED FLAGS + DEAL-MAKER LESSONS
    st.markdown("### 🕵️ Έλεγχος Ύποπτων Κινήσεων CEO/CFO (SEC Form 4 XML)")
    ist = ins_sum.get("status", "NEUTRAL")
    ialert_cls = "insider-alert-red" if ist == "SUSPICIOUS_DUMP" else ("insider-alert-green" if ist == "BULLISH_CLUSTER" else "insider-alert-neutral")
    st.markdown(f"<div class='{ialert_cls}'><b>{ins_sum.get('headline', 'Δεν βρέθηκαν πρόσφατα Form 4.')}</b></div>", unsafe_allow_html=True)

    txns = ins_sum.get("txns", [])
    if txns:
        tx_df = pd.DataFrame(txns)[["Date", "Insider", "Role", "Action", "Shares", "Price", "Value_USD", "Plan_10b5_1"]].sort_values("Date", ascending=False).head(12)
        tx_df["Value_USD"] = tx_df["Value_USD"].map(lambda x: f"${x:,.0f}")
        tx_df["Shares"] = tx_df["Shares"].map(lambda x: f"{x:,.0f}")
        tx_df["Price"] = tx_df["Price"].map(lambda x: f"${x:.2f}")
        tx_df = tx_df.rename(columns={"Value_USD": "Αξία ($)", "Plan_10b5_1": "10b5-1;"})
        st.dataframe(tx_df, use_container_width=True, hide_index=True)

    c_l, c_r = st.columns(2)
    with c_l:
        st.markdown("### ✅ Green Flags")
        for g in ev["green_flags"]:
            st.markdown(f"- <span class='flag-green'>{g}</span>", unsafe_allow_html=True)
        st.markdown("### 🚩 Red Flags")
        for r in ev["red_flags"]:
            st.markdown(f"- <span class='flag-red'>{r}</span>", unsafe_allow_html=True)
        if ev["lessons"]:
            st.markdown("### ⚖️ Μαθήματα Δικηγόρου / Οικονομολόγου")
            for ls in ev["lessons"]:
                st.markdown(f"<div class='lesson-box'>{ls}</div>", unsafe_allow_html=True)
    with c_r:
        st.markdown("### 📑 Επίσημες Καταθέσεις SEC EDGAR")
        if sec.get("found"):
            if sec.get("latest_10k"):
                st.markdown(f"- **10-K:** [{sec['latest_10k']['form']} ({sec['latest_10k']['date']})]({sec['latest_10k']['url']})")
            if sec.get("latest_10q"):
                st.markdown(f"- **10-Q:** [{sec['latest_10q']['form']} ({sec['latest_10q']['date']})]({sec['latest_10q']['url']})")
            st.markdown(f"- **Dilution Filings (12μ):** `{len(sec['dilution_filings_12m'])}` | **Form 4 (6μ):** `{len(sec['form4_6m'])}` | **8-K:** `{len(sec['recent_8k'])}`")
        st.markdown("### 📰 Πρόσφατα Νέα")
        for n in mkt["news"][:6]:
            st.markdown(f"- **{n['title']}** *({n['provider']} — {n['date']})*")

    # 7. BOARDROOM SIMULATION WITH TONE & WHISPERER TRANSLATION
    st.divider()
    doc_obj = (sec.get("latest_10q") or sec.get("latest_10k")) if sec.get("found") else None
    excerpt = fetch_10k_excerpt(doc_obj["url"]) if doc_obj else ""

    if gemini_key:
        with st.spinner("🧠 Ο v3 Ultimate Whisperer συνθέτει διάλογο Δ.Σ. (με ύφος & μετάφραση δικηγόρου) πάνω στο 10-K..."):
            try:
                ai_memo = run_gemini_whisperer_ai(gemini_key, mkt, sec, ev, macro, ism_mfg, ism_srv, excerpt, hold_ctx=hold_ctx)
                st.markdown(f"<div class='boardroom-box'>\n\n{ai_memo}\n\n</div>", unsafe_allow_html=True)
            except Exception as ex:
                st.error(f"Σφάλμα Gemini API: {ex}")
                local_sim = generate_local_boardroom_sim(mkt, sec, ev, ism_mfg, ism_srv)
                st.markdown(f"<div class='boardroom-box'>\n\n{local_sim}\n\n</div>", unsafe_allow_html=True)
    else:
        local_sim = generate_local_boardroom_sim(mkt, sec, ev, ism_mfg, ism_srv)
        st.markdown(f"<div class='boardroom-box'>\n\n{local_sim}\n\n</div>", unsafe_allow_html=True)
        st.caption("💡 Με ένα δωρεάν Gemini API Key στο αριστερό μενού, ο Whisperer διαβάζει ζωντανά όλο το 10-K και βγάζει πλήρη διάλογο Δ.Σ.!")

    st.caption("⚠️ Διαχείριση Κινδύνου: Στις μετοχές (ειδικά penny/small-caps) το Stop Loss ΔΕΝ προστατεύει από overnight offerings ή earnings gaps. Κράτα το ξεχωριστά από τους prop firm λογαριασμούς σου.")


# ==============================================================================
# SIDEBAR CONTROLS
# ==============================================================================
with st.sidebar:
    st.markdown("## 🦅 v3 ULTIMATE WHISPERER")
    st.info(f"📱 **Κινητό (ίδιο Wi-Fi):**\n`http://{get_local_ip()}:8501`")

    st.divider()
    st.markdown("### 🌍 Macro Regime (ISM PMI)")
    ism_mfg = st.number_input("ISM Manufacturing PMI", value=55.5, step=0.1, format="%.1f")
    ism_srv = st.number_input("ISM Services PMI", value=54.5, step=0.1, format="%.1f")
    if ism_mfg >= 50 and ism_srv >= 50:
        st.success("REGIME: RISK-ON EXPANSION (>50)")
    else:
        st.warning("REGIME: CAUTIOUS / CONTRACTION (<50)")

    st.divider()
    st.markdown("### 🎯 Φίλτρα Scanner")
    scope = st.selectbox("Αγορά Σάρωσης", [
        "Όλη η Αγορά ($0.20 – $120)",
        "Μόνο Penny / Micro-Caps ($0.20 – $3.00)",
        "Mid & Large Caps ($3.00 – $120)"
    ])
    if "Penny" in scope:
        s_min, s_max, s_pool = 0.20, 3.00, PENNY_UNIVERSE
    elif "Mid" in scope:
        s_min, s_max, s_pool = 3.00, 120.00, MID_LARGE_UNIVERSE
    else:
        s_min, s_max, s_pool = 0.20, 120.00, FULL_UNIVERSE

    min_price = st.number_input("Min Price ($)", value=s_min, step=0.10)
    max_price = st.number_input("Max Price ($)", value=s_max, step=5.00)
    min_vol = st.number_input("Min 20d Avg Volume", value=100_000, step=50_000)

    st.divider()
    st.markdown("### 🤖 AI Whisperer (Προαιρετικό)")
    gemini_key = st.text_input("Gemini API Key (aistudio.google.com)", type="password")

    st.divider()
    st.markdown("### 💾 Backup 🕶️ Watchlist")
    wl_now = load_watchlist()
    st.download_button(
        "⬇️ Κατέβασε τη Λίστα HOLD (.json)",
        data=json.dumps(wl_now, ensure_ascii=False, indent=2),
        file_name="whisperer_watchlist.json",
        mime="application/json",
        use_container_width=True,
    )
    up_wl = st.file_uploader("⬆️ Επαναφορά Λίστας HOLD (.json)", type=["json"])
    if up_wl is not None:
        try:
            loaded = json.load(up_wl)
            if isinstance(loaded, dict):
                save_watchlist(loaded)
                st.success(f"Φορτώθηκαν {len(loaded)} μετοχές!")
        except Exception:
            st.error("Μη έγκυρο αρχείο JSON.")


# ==============================================================================
# TOP PERMANENT SEARCH BAR (ALWAYS VISIBLE)
# ==============================================================================
st.markdown("### 🦅 LIBE FUND — v3 ULTIMATE WHISPERER *(Buy Now • 🕶️ Hold Radar • 🦈/🐒/🤡 C-Suite)*")

s_col1, s_col2 = st.columns([3.2, 1.2])
with s_col1:
    top_ticker = st.text_input(
        "🔍 Αναζήτηση οποιουδήποτε Ticker ($0.20 έως $120+ — π.χ. SOFI, EGHT, RKLB, KBH, INTC):",
        value=st.session_state.get("active_ticker", ""),
        placeholder="Γράψε Ticker (π.χ. SOFI, EGHT, RKLB, KBH)...",
        label_visibility="collapsed",
    ).upper().strip()
with s_col2:
    if st.button("🔬 ΕΛΕΓΧΟΣ TICKER", type="primary", use_container_width=True):
        if top_ticker:
            st.session_state["active_ticker"] = top_ticker

wl_count = len(load_watchlist())
tab_ins, tab_scan, tab_hold = st.tabs([
    "🔬 INSPECTOR & 🦈/🐒/🤡",
    "⚡ AUTO-HUNT & 1-ΚΛΙΚ SCANNER",
    f"🕶️ RADAR / HOLD ({wl_count})"
])

# ==============================================================================
# TAB 1: DEEP INSPECTOR (ACTIVE TICKER)
# ==============================================================================
with tab_ins:
    act = st.session_state.get("active_ticker", "")
    if act:
        render_full_inspection(act, ism_mfg, ism_srv, gemini_key, key_prefix="tab1")
    else:
        st.info("👆 Γράψε ένα Ticker στην μπάρα αναζήτησης πάνω-πάνω (π.χ. **SOFI**, **EGHT**, **RKLB**, **KBH**) ή πάτα στο **⚡ AUTO-HUNT & 1-ΚΛΙΚ SCANNER** για να βρει το σύστημα μόνο του τα Top 3 λαβράκια!")

# ==============================================================================
# TAB 2: ⚡ AUTO-HUNT TOP 3 & 1-CLICK SCANNER
# ==============================================================================
with tab_scan:
    st.markdown("Σαρώνει αυτόματα τους σημερινούς **Live Movers** της αγοράς + τη βάση δεδομένων (`$0.20 – $120`), κόβει τις παγίδες dilution και βαθμολογεί με `🔥 BUY NOW / 🟢 BUY / 🕶️ HOLD / 🔴 ΜΑΚΡΥΑ`.")
    c_b1, c_b2 = st.columns(2)
    with c_b1:
        btn_autohunt = st.button("⚡ AUTO-HUNT TOP 3 (Αυτόματο Κυνήγι + Πλήρης Ανάλυση!)", type="primary", use_container_width=True)
    with c_b2:
        btn_scan = st.button("📡 1-ΚΛΙΚ ΣΑΡΩΣΗ ΠΙΝΑΚΑ (Top 15 Αγοράς)", use_container_width=True)

    if btn_autohunt or btn_scan:
        with st.spinner("Τράβηγμα Live Movers από την αγορά..."):
            live_m = fetch_live_movers()
        pool = list(dict.fromkeys(live_m + s_pool))[:55]

        prog = st.progress(0.0, text=f"Γρήγορο τεχνικό σκανάρισμα {len(pool)} μετοχών...")
        tech_hits = []
        for idx, tk in enumerate(pool):
            prog.progress((idx + 1) / max(1, len(pool)), text=f"Τεχνικό φίλτρο {tk} ({idx+1}/{len(pool)})...")
            try:
                m = fetch_market_snapshot(tk)
                if not m.get("ok"):
                    continue
                if not (min_price <= m["price"] <= max_price) or m["avg_vol_20d"] < min_vol:
                    continue
                t_score = (20 if m["is_squeezed"] else 0) + min(25, m["rvol_5d_max"] * 8) + (12 if m["above_ema20"] else 0) + (10 if m["above_ema50"] else 0)
                tech_hits.append((t_score, m))
            except Exception:
                continue

        tech_hits.sort(key=lambda x: x[0], reverse=True)
        shortlist = [m for _, m in tech_hits[:12]]

        rows = []
        for idx, m in enumerate(shortlist):
            tk = m["ticker"]
            prog.progress((idx + 1) / max(1, len(shortlist)), text=f"Έλεγχος SEC EDGAR & Στελεχών για {tk} ({idx+1}/{len(shortlist)})...")
            try:
                s = fetch_sec_company_data(tk, parse_form4_xml=False)
                ev = score_company(m, s, ism_mfg, ism_srv)
                ceo_badge = ev["exec_profiles"][0]["animal"] if ev["exec_profiles"] else "🐒"
                rows.append({
                    "Ticker": tk,
                    "Βαθμολογία": ev["action_grade"],
                    "Score": ev["score"],
                    "CEO": ceo_badge,
                    "Price ($)": round(m["price"], 2),
                    "Day %": round(m["day_chg_pct"], 2),
                    "5d RVOL": round(m["rvol_5d_max"], 2),
                    "Squeeze": "YES" if m["is_squeezed"] else "No",
                    "Dilution": ev["dilution_risk"],
                    "Breakout ($)": round(m["breakout_lvl"], 2),
                })
            except Exception:
                continue
        prog.empty()

        if rows:
            res_df = pd.DataFrame(rows).sort_values("Score", ascending=False).reset_index(drop=True)
            st.session_state["scan_df"] = res_df
            if btn_autohunt:
                # Pick Top 3 non-trap stocks automatically for full deep inspection!
                clean_top = res_df[res_df["Dilution"] != "HIGH - OFFERING DANGER"]["Ticker"].head(3).tolist()
                if len(clean_top) < 3:
                    clean_top = res_df["Ticker"].head(3).tolist()
                st.session_state["autohunt_top3"] = clean_top
        else:
            st.warning("Καμία μετοχή δεν πέρασε τα φίλτρα τιμής/όγκου.")

    # Render saved scan table
    if "scan_df" in st.session_state:
        df_show = st.session_state["scan_df"]
        st.markdown("#### 📊 Αποτελέσματα Σάρωσης")
        st.dataframe(df_show, use_container_width=True, hide_index=True)

        p1, p2 = st.columns([2, 1])
        with p1:
            pick_tk = st.selectbox("Επίλεξε μετοχή για πλήρη έλεγχο στο Tab 1:", df_show["Ticker"].tolist(), key="pick_from_scan")
        with p2:
            st.write("")
            if st.button("🔎 ΑΝΟΙΓΜΑ ΣΤΟ INSPECTOR", use_container_width=True):
                st.session_state["active_ticker"] = pick_tk
                st.toast(f"Φορτώθηκε το {pick_tk} στο Tab 1 (🔬 INSPECTOR)!")
                st.rerun()

    # Render AUTO-HUNT TOP 3 deep dives directly below!
    if st.session_state.get("autohunt_top3"):
        st.divider()
        st.markdown("## ⚡ AUTO-HUNT TOP 3 — ΠΛΗΡΗΣ ΑΝΑΛΥΣΗ ΛΑΒΡΑΚΙΩΝ")
        for rank, tk3 in enumerate(st.session_state["autohunt_top3"], 1):
            with st.expander(f"🏆 #{rank} ΛΑΒΡΑΚΙ: {tk3} — Πάτα για Πλήρη Έλεγχο, 🦈/🐒/🤡 & Boardroom", expanded=(rank == 1)):
                render_full_inspection(tk3, ism_mfg, ism_srv, gemini_key, key_prefix=f"ah{rank}")

# ==============================================================================
# TAB 3: 🕶️ RADAR / HOLD WATCHLIST (MONITORS NEWS -> 🔥 BUY NOW or 🚨 ΜΑΚΡΥΑ!)
# ==============================================================================
with tab_hold:
    wl = load_watchlist()
    st.markdown("### 🕶️ Radar Παρακολούθησης (HOLD) — Ειδοποιήσεις Νέων `🔥 BUY NOW` / `🚨 ΜΑΚΡΥΑ`")

    if not wl:
        st.info("Η λίστα HOLD είναι άδεια. Όταν ελέγχεις μια μετοχή στο Tab 1, πάτα το κουμπί **🕶️ ΒΑΛΕ ΣΕ HOLD** — ο Inspector θα θυμάται ακριβώς τι περιμένουμε και θα σε ειδοποιεί μόλις σκάσει σχετικό νέο!")
    else:
        if st.button("📡 ΕΛΕΓΧΟΣ ΝΕΩΝ & SEC ΓΙΑ ΟΛΑ ΤΑ HOLD ΤΩΡΑ", type="primary", use_container_width=True):
            alerts = {}
            prog_h = st.progress(0.0, text="Έλεγχος ειδήσεων & SEC 8-K/S-3...")
            tks = list(wl.keys())
            for i, tk in enumerate(tks):
                prog_h.progress((i + 1) / len(tks), text=f"Radar scan: {tk}...")
                alerts[tk] = evaluate_watched_stock_signal(tk, wl[tk], ism_mfg, ism_srv)
            prog_h.empty()
            st.session_state["hold_radar_results"] = alerts

        radar_cache = st.session_state.get("hold_radar_results", {})

        for tk, item in list(wl.items()):
            res = radar_cache.get(tk)
            sig_label = res["signal"] if res else "🕶️ Πάτα «Έλεγχος Νέων» για ζωντανό σήμα"
            sig_type = res["signal_type"] if res else "hold"
            lead_hl = res["lead_headline"] if res else "—"

            box_cls = "alert-trigger-buy" if sig_type == "buy" else ("alert-trigger-avoid" if sig_type == "avoid" else "hold-context-box")
            st.markdown(f"""
            <div class="{box_cls}">
                <div style="font-size:1.1rem; font-weight:700;">🕶️ {tk} &nbsp;|&nbsp; {sig_label}</div>
                <div style="margin-top:4px;"><b>Γιατί την περιμένουμε:</b> {item.get('wait_reason', '')}</div>
                <div style="font-size:0.86rem; margin-top:4px; opacity:0.9;">
                    Μπήκε Hold: {item.get('added_at', '')} @ <b>${item.get('added_price', 0):.2f}</b> | Target Breakout: <b>${item.get('target_breakout', 0):.2f}</b><br>
                    <b>Τελευταίο Σχετικό Νέο:</b> {lead_hl}
                </div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander(f"⚙️ Επεξεργασία κριτηρίων αναμονής / Ενέργειες για {tk}"):
                new_reason = st.text_input("Τι περιμένουμε να γίνει:", value=item.get("wait_reason", ""), key=f"wr_{tk}")
                new_kws = st.text_input("Λέξεις-κλειδιά ειδήσεων (αγγλικά, με κόμμα):", value=item.get("keywords", ""), key=f"kw_{tk}")
                new_bo = st.number_input("Τιμή Breakout Trigger ($):", value=float(item.get("target_breakout", 1.0)), step=0.10, key=f"bo_{tk}")
                b1, b2, b3 = st.columns(3)
                with b1:
                    if st.button("💾 Αποθήκευση Κριτηρίων", key=f"sv_{tk}", use_container_width=True):
                        wl[tk]["wait_reason"] = new_reason
                        wl[tk]["keywords"] = new_kws
                        wl[tk]["target_breakout"] = new_bo
                        save_watchlist(wl)
                        st.success("Αποθηκεύτηκε!")
                        st.rerun()
                with b2:
                    if st.button("🔬 Άνοιγμα στο Inspector", key=f"op_{tk}", use_container_width=True):
                        st.session_state["active_ticker"] = tk
                        st.toast(f"Άνοιξε το Tab 1 (🔬 INSPECTOR) για το {tk}!")
                        st.rerun()
                with b3:
                    if st.button("🗑️ Αφαίρεση από HOLD", key=f"dl_{tk}", use_container_width=True):
                        wl.pop(tk, None)
                        save_watchlist(wl)
                        st.rerun()
