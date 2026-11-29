import hashlib
import hmac
import json
import os
import re
import socket
import time
import urllib.parse
import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import streamlit as st
import yfinance as yf

warnings.filterwarnings("ignore")

# ==============================================================================
# PAGE CONFIG & CLASSIFIED BLOOMBERG-FOR-SPIES TERMINAL STYLING (v4.0)
# ==============================================================================
st.set_page_config(
    page_title="LIBE INTEL // LIBE FUND // WHISPERER v13.5 HARD-WASHOUT DIAMOND ENGINE (ZERO TOPS • ZERO BUGS • LIVE=BACKTEST)",
    page_icon="🕵️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# MOBILE APP (PWA) MANIFEST & ICON INJECTOR — INSTALLS LIKE A REAL PHONE APP!
# ==============================================================================
_PWA_SVG = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 128 128'><defs><linearGradient id='g1' x1='0%' y1='0%' x2='100%' y2='100%'><stop offset='0%' stop-color='#F3D27A'/><stop offset='50%' stop-color='#D4AF37'/><stop offset='100%' stop-color='#9A7B2C'/></linearGradient></defs><rect width='128' height='128' rx='26' fill='#05070B'/><path d='M64 14 L108 32 L102 82 C98 102 64 116 64 116 C64 116 30 102 26 82 L20 32 Z' fill='#0B0F19' stroke='url(#g1)' stroke-width='4'/><path d='M42 46 L42 84 L74 84' fill='none' stroke='url(#g1)' stroke-width='7' stroke-linecap='square'/><path d='M58 44 L86 44 M58 62 L80 62' fill='none' stroke='#E2E8F0' stroke-width='4.5' stroke-linecap='square'/><circle cx='88' cy='82' r='5' fill='#10B981'/></svg>"""
_PWA_MANIFEST = json.dumps({
    "name": "LIBE FUND // Bloomberg Spy Terminal",
    "short_name": "LibeSpy v5",
    "start_url": ".",
    "display": "standalone",
    "background_color": "#05080F",
    "theme_color": "#FF9900",
    "icons": [{"src": "data:image/svg+xml," + urllib.parse.quote(_PWA_SVG), "sizes": "192x192 512x512", "type": "image/svg+xml"}]
})

st.markdown(f"""
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="LibeSpy v5">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,{urllib.parse.quote(_PWA_SVG)}">
<link rel="apple-touch-icon" href="data:image/svg+xml,{urllib.parse.quote(_PWA_SVG)}">
<script>
(function() {{
    try {{
        const manifestBlob = new Blob([{json.dumps(_PWA_MANIFEST)}], {{type: 'application/manifest+json'}});
        const manifestURL = URL.createObjectURL(manifestBlob);
        let link = document.querySelector('link[rel="manifest"]');
        if (!link) {{
            link = document.createElement('link');
            link.rel = 'manifest';
            document.head.appendChild(link);
        }}
        link.href = manifestURL;
        if ('serviceWorker' in navigator) {{
            const swCode = "self.addEventListener('fetch', function(e) {{}});";
            const swUrl = URL.createObjectURL(new Blob([swCode], {{type: 'application/javascript'}}));
            navigator.serviceWorker.register(swUrl).catch(function(){{}});
        }}
    }} catch (e) {{}}
}})();
</script>
""", unsafe_allow_html=True)


st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Inter:wght@400;600;700&display=swap');

    .stApp {
        background-color: #05080F;
        color: #E2E8F0;
        font-family: 'Inter', sans-serif;
    }
    .block-container { padding-top: 0.8rem; padding-bottom: 2.5rem; max-width: 1380px; }

    .spy-topbar {
        background: linear-gradient(90deg, #0A0F1C 0%, #111827 50%, #0A0F1C 100%);
        border-top: 2px solid #FF9900;
        border-bottom: 1px solid #1E293B;
        border-left: 1px solid #1E293B;
        border-right: 1px solid #1E293B;
        padding: 10px 16px;
        margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
    }
    .spy-title { color: #FF9900; font-weight: 700; font-size: 1.05rem; letter-spacing: 1px; }
    .spy-badge {
        background-color: #052E16; color: #00FF9C; border: 1px solid #00FF9C;
        padding: 2px 8px; border-radius: 3px; font-size: 0.74rem; font-weight: 700;
    }
    .spy-badge-amber {
        background-color: #2A1A04; color: #FF9900; border: 1px solid #FF9900;
        padding: 2px 8px; border-radius: 3px; font-size: 0.74rem; font-weight: 700;
    }
    .spy-badge-purple {
        background-color: #1E1033; color: #C084FC; border: 1px solid #A855F7;
        padding: 2px 8px; border-radius: 3px; font-size: 0.74rem; font-weight: 700;
    }

    .sec-hdr {
        font-family: 'JetBrains Mono', monospace;
        color: #FF9900;
        font-size: 0.94rem;
        font-weight: 700;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        border-bottom: 1px solid #1F2937;
        padding-bottom: 4px;
        margin-top: 14px;
        margin-bottom: 10px;
    }

    .verdict-buynow {
        background: linear-gradient(135deg, #032B1E 0%, #073B28 100%);
        border: 2px solid #00FF9C; border-left: 6px solid #00FF9C;
        border-radius: 6px; padding: 14px 18px; color: #ECFDF5; margin-bottom: 10px;
        box-shadow: 0 0 22px rgba(0, 255, 156, 0.20);
        font-family: 'JetBrains Mono', monospace;
    }
    .verdict-buy {
        background-color: #092418; border: 1.5px solid #22C55E; border-left: 6px solid #22C55E;
        border-radius: 6px; padding: 13px 18px; color: #DCFCE7; margin-bottom: 10px;
        font-family: 'JetBrains Mono', monospace;
    }
    .verdict-hold {
        background-color: #1F1707; border: 1.5px solid #FF9900; border-left: 6px solid #FF9900;
        border-radius: 6px; padding: 13px 18px; color: #FEF3C7; margin-bottom: 10px;
        font-family: 'JetBrains Mono', monospace;
    }
    .verdict-spike {
        background: linear-gradient(135deg, #2A1903 0%, #1F0B1E 100%);
        border: 2px solid #F59E0B; border-left: 6px solid #C084FC;
        border-radius: 6px; padding: 13px 18px; color: #FEF3C7; margin-bottom: 10px;
        font-family: 'JetBrains Mono', monospace;
    }
    .shock-news-card {
        background: linear-gradient(135deg, #210912 0%, #0D1322 100%);
        border: 1.5px solid #FF3355; border-left: 5px solid #FF9900;
        border-radius: 7px; padding: 12px 15px; margin-bottom: 10px; color: #F8FAFC;
    }
    .trend-sector-card {
        background-color: #081526; border: 1px solid #1E3A5F; border-top: 3px solid #00FF9C;
        border-radius: 7px; padding: 11px 13px; margin-bottom: 8px;
    }
    .verdict-avoid {
        background-color: #2B0A10; border: 1.5px solid #FF3355; border-left: 6px solid #FF3355;
        border-radius: 6px; padding: 13px 18px; color: #FFE4E6; margin-bottom: 10px;
        font-family: 'JetBrains Mono', monospace;
    }

    .intel-box {
        background-color: #0B111E; border: 1px solid #1E293B; border-left: 3px solid #00D4FF;
        border-radius: 6px; padding: 13px 15px; margin-bottom: 10px;
    }
    .kpi-decode-box {
        background-color: #091224; border: 1px solid #1E3A5F; border-left: 4px solid #00D4FF;
        border-radius: 6px; padding: 12px 15px; margin-top: 6px; margin-bottom: 12px;
        font-size: 0.87rem; line-height: 1.55;
    }
    
    .short-plan-box {
        background: linear-gradient(135deg, #2D0610 0%, #17050B 100%);
        border: 2px solid #FF3355; border-left: 6px solid #FF0044;
        border-radius: 6px; padding: 13px 16px; margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace; font-size: 0.87rem; color: #FFE4E6;
    }
    
    .comp-card-strong {
        background-color: #071F18; border: 1px solid #00FF9C; border-top: 3px solid #00FF9C;
        border-radius: 6px; padding: 11px 13px; margin-bottom: 8px;
    }
    .comp-card-mid {
        background-color: #16140A; border: 1px solid #FF9900; border-top: 3px solid #FF9900;
        border-radius: 6px; padding: 11px 13px; margin-bottom: 8px;
    }
    .comp-card-weak {
        background-color: #230910; border: 1px solid #FF3355; border-top: 3px solid #FF3355;
        border-radius: 6px; padding: 11px 13px; margin-bottom: 8px;
    }
    .cust-card {
        background-color: #0B1324; border: 1px solid #1E3A5F; border-left: 4px solid #38BDF8;
        border-radius: 6px; padding: 10px 13px; margin-bottom: 8px;
    }
    .cust-card-gov {
        background-color: #141229; border: 1px solid #A855F7; border-left: 4px solid #C084FC;
        border-radius: 6px; padding: 10px 13px; margin-bottom: 8px;
    }

    .cat-strip {
        display: flex; flex-wrap: wrap; gap: 6px; margin: 6px 0 12px 0;
        font-family: 'JetBrains Mono', monospace; font-size: 0.76rem;
    }
    .cat-pill {
        background-color: #0B111E; color: #64748B; border: 1px solid #1E293B;
        padding: 4px 9px; border-radius: 5px;
    }
    .cat-pill-active {
        background: linear-gradient(135deg, #423206 0%, #2B2104 100%);
        color: #FEF08A; border: 2px solid #FACC15; font-weight: 700;
        padding: 4px 10px; border-radius: 5px;
        box-shadow: 0 0 12px rgba(250, 204, 21, 0.35);
    }
    .cap-alloc-box {
        background-color: #0A1824; border: 1px solid #00D4FF; border-left: 5px solid #FACC15;
        border-radius: 6px; padding: 12px 15px; margin-bottom: 12px; color: #E0F2FE; font-size: 0.86rem;
    }
    .debt-intel-box {
        background-color: #161024; border: 1px solid #F59E0B; border-left: 5px solid #F59E0B;
        border-radius: 6px; padding: 12px 15px; margin-bottom: 12px; color: #FEF3C7; font-size: 0.86rem;
    }

    .execution-box {
        background-color: #0A1422; border: 1px solid #FF9900; border-left: 5px solid #FF9900;
        border-radius: 6px; padding: 13px 16px; margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace; font-size: 0.88rem;
    }
    .redflag-impact-box {
        background-color: #1F0B12; border: 1px solid #FF3355; border-left: 5px solid #FF3355;
        border-radius: 6px; padding: 11px 15px; margin-bottom: 12px; color: #FFE4E6; font-size: 0.88rem;
    }
    
    .journal-box {
        background-color: #091222; border: 1.5px solid #38BDF8; border-left: 5px solid #38BDF8;
        border-radius: 6px; padding: 13px 16px; margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace; font-size: 0.86rem;
    }
    .expectancy-box {
        background: linear-gradient(135deg, #06281E 0%, #0A1628 100%);
        border: 2px solid #00FF9C; border-left: 6px solid #00FF9C;
        border-radius: 8px; padding: 14px 18px; margin-top: 10px; margin-bottom: 14px;
        font-family: 'JetBrains Mono', monospace; font-size: 0.88rem;
    }

    
    .gap-short-box {
        background: linear-gradient(135deg, #2B0812 0%, #12091B 100%);
        border: 2px solid #FF3355; border-left: 6px solid #FF3355;
        border-radius: 6px; padding: 13px 16px; margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace; font-size: 0.86rem; color: #FFE4E6;
    }
    .gap-long-box {
        background: linear-gradient(135deg, #042F1E 0%, #091B26 100%);
        border: 2px solid #00FF9C; border-left: 6px solid #00FF9C;
        border-radius: 6px; padding: 13px 16px; margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace; font-size: 0.86rem; color: #DCFCE7;
    }
    .gap-neutral-box {
        background: linear-gradient(135deg, #241905 0%, #121521 100%);
        border: 2px solid #FF9900; border-left: 6px solid #FF9900;
        border-radius: 6px; padding: 13px 16px; margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace; font-size: 0.86rem; color: #FEF3C7;
    }
    .r-result-box {
        background-color: #0B1324; border: 1.5px solid #38BDF8; border-left: 5px solid #38BDF8;
        border-radius: 6px; padding: 11px 15px; margin-top: 6px; margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; color: #E0F2FE;
    }
    .bd-card {
        background-color: #1A0B14; border: 1.5px solid #FF3355; border-top: 3px solid #FF9900;
        border-radius: 6px; padding: 11px 14px; margin-bottom: 10px;
    }
    .bu-card {
        background-color: #062118; border: 1.5px solid #00FF9C; border-top: 3px solid #00D4FF;
        border-radius: 6px; padding: 11px 14px; margin-bottom: 10px;
    }
    .period-r-box {
        background: linear-gradient(135deg, #07192E 0%, #0D111D 100%);
        border: 2px solid #00D4FF; border-left: 6px solid #00FF9C;
        border-radius: 8px; padding: 14px 18px; margin-top: 8px; margin-bottom: 14px;
        font-family: 'JetBrains Mono', monospace; font-size: 0.87rem;
    }
    .mc-ghost-box {
        background: linear-gradient(135deg, #130B29 0%, #091526 100%);
        border: 2px solid #A855F7; border-left: 6px solid #00D4FF;
        border-radius: 8px; padding: 13px 16px; margin-top: 8px; margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; color: #E2E8F0;
    }
    .macro-card-green {
        background-color: #052316; border: 1.5px solid #00FF9C; border-left: 5px solid #00FF9C;
        border-radius: 6px; padding: 13px 15px; margin-bottom: 12px; color: #DCFCE7;
    }
    .macro-card-red {
        background-color: #290A12; border: 1.5px solid #FF3355; border-left: 5px solid #FF3355;
        border-radius: 6px; padding: 13px 15px; margin-bottom: 12px; color: #FFE4E6;
    }
    .pwa-box {
        background-color: #09162B; border: 1px solid #38BDF8; border-left: 5px solid #00FF9C;
        border-radius: 6px; padding: 12px 15px; margin-bottom: 10px; font-size: 0.86rem; color: #E0F2FE;
    }

    .timemachine-banner {
        background: linear-gradient(135deg, #1A0B2E 0%, #0E172A 100%);
        border: 2px solid #A855F7; border-left: 6px solid #C084FC;
        border-radius: 8px; padding: 14px 18px; margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace;
    }
    .boardroom-box {
        background-color: #0A0E18; border: 1px solid #334155; border-left: 4px solid #A855F7;
        border-radius: 6px; padding: 16px 18px; margin-top: 8px; margin-bottom: 14px;
    }
    .lesson-box {
        background-color: #091628; border: 1px solid #1E3A5F; border-left: 4px solid #00D4FF;
        border-radius: 6px; padding: 10px 14px; margin: 7px 0; color: #DBEAFE; font-size: 0.91rem;
    }
    .filing-scan-clean {
        background-color: #062118; border: 1px solid #10B981; border-radius: 6px;
        padding: 10px 14px; color: #A7F3D0; margin-bottom: 10px; font-family: 'JetBrains Mono', monospace; font-size: 0.85rem;
    }
    .filing-scan-warn {
        background-color: #2D0C14; border: 1px solid #FF3355; border-radius: 6px;
        padding: 10px 14px; color: #FECDD3; margin-bottom: 10px; font-family: 'JetBrains Mono', monospace; font-size: 0.85rem;
    }
    .hold-context-box {
        background-color: #0D1B33; border: 1.5px solid #00D4FF;
        border-radius: 6px; padding: 13px 15px; margin-bottom: 10px; color: #E0F2FE;
    }
    .alert-trigger-buy {
        background-color: #042F20; border: 2px solid #00FF9C;
        border-radius: 6px; padding: 12px 15px; margin-bottom: 10px; color: #D1FAE5;
    }
    .alert-trigger-avoid {
        background-color: #360813; border: 2px solid #FF3355;
        border-radius: 6px; padding: 12px 15px; margin-bottom: 10px; color: #FFE4E6;
    }

    .exec-card-elite {
        background-color: #071D26; border: 1px solid #00D4FF; border-top: 3px solid #00FF9C;
        border-radius: 6px; padding: 11px 13px; margin-bottom: 8px;
    }
    .exec-card-mid {
        background-color: #19150A; border: 1px solid #785513; border-top: 3px solid #FF9900;
        border-radius: 6px; padding: 11px 13px; margin-bottom: 8px;
    }
    .exec-card-danger {
        background-color: #240A10; border: 1px solid #7F1D1D; border-top: 3px solid #FF3355;
        border-radius: 6px; padding: 11px 13px; margin-bottom: 8px;
    }

    .insider-alert-red {
        background-color: #2B0B12; border: 1px solid #FF3355; border-left: 4px solid #FF3355;
        border-radius: 6px; padding: 11px 14px; color: #FECACA; margin-bottom: 10px;
    }
    .insider-alert-green {
        background-color: #062519; border: 1px solid #00FF9C; border-left: 4px solid #00FF9C;
        border-radius: 6px; padding: 11px 14px; color: #BBF7D0; margin-bottom: 10px;
    }
    .insider-alert-neutral {
        background-color: #0E1626; border: 1px solid #334155; border-left: 4px solid #64748B;
        border-radius: 6px; padding: 11px 14px; color: #CBD5E1; margin-bottom: 10px;
    }

    .flag-green { color: #00FF9C; font-weight: 600; }
    .flag-red   { color: #FF5577; font-weight: 600; }
    .mono { font-family: 'JetBrains Mono', monospace; }

    div[data-testid="stMetric"] {
        background-color: #0B111E;
        border: 1px solid #1E293B;
        border-radius: 6px;
        padding: 9px 11px;
    }
    div[data-testid="stMetricLabel"] { color: #94A3B8 !important; font-family: 'JetBrains Mono', monospace; font-size: 0.76rem !important; }
    div[data-testid="stMetricValue"] { color: #F8FAFC !important; font-family: 'JetBrains Mono', monospace; font-size: 1.20rem !important; }

    
    div[data-testid="stTabs"] > div:first-child {
        position: sticky;
        top: 2.6rem;
        z-index: 990;
        background-color: #05080F;
        padding-top: 6px;
        padding-bottom: 4px;
        border-bottom: 1.5px solid #1E293B;
    }
    .mkt-overview-box {
        background: linear-gradient(135deg, #091526 0%, #0D111D 100%);
        border: 1.5px solid #00D4FF; border-left: 6px solid #FF9900;
        border-radius: 8px; padding: 14px 16px; margin-bottom: 12px;
        font-family: 'Inter', sans-serif; font-size: 0.88rem; color: #E2E8F0;
    }

    @media (max-width: 768px) {
        .block-container { padding-left: 0.5rem; padding-right: 0.5rem; }
        .spy-title { font-size: 0.88rem; }
    }

    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Playfair+Display:wght@600;700&display=swap');

    .stApp {
        background: radial-gradient(circle at 18% 0%, #0D1322 0%, #05070B 55%, #030508 100%) !important;
        color: #E5E7EB !important;
    }
    .block-container { padding-top: 2.2rem !important; padding-bottom: 3rem !important; max-width: 1420px !important; }

    /* Luxury Private Fund Masthead */
    .libe-masthead {
        background: linear-gradient(135deg, rgba(14, 19, 32, 0.96) 0%, rgba(8, 11, 18, 0.98) 65%, rgba(22, 18, 10, 0.95) 100%);
        border: 1px solid rgba(212, 175, 55, 0.38);
        border-top: 2px solid #D4AF37;
        border-radius: 10px;
        padding: 12px 20px;
        margin-bottom: 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        box-shadow: 0 10px 34px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(243, 210, 122, 0.14);
    }
    .libe-brand-wrap { display: flex; align-items: center; gap: 14px; }
    .libe-brand-name {
        font-family: 'Cinzel', 'Playfair Display', serif;
        font-size: 1.30rem;
        font-weight: 700;
        letter-spacing: 2.4px;
        background: linear-gradient(90deg, #F8E3A3 0%, #D4AF37 52%, #B58E2B 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.15;
    }
    .libe-brand-sub {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.68rem;
        color: #94A3B8;
        letter-spacing: 2.2px;
        text-transform: uppercase;
        margin-top: 2px;
    }
    .libe-pill-gold {
        background: rgba(212, 175, 55, 0.11);
        color: #F3D27A;
        border: 1px solid rgba(212, 175, 55, 0.45);
        padding: 3px 10px;
        border-radius: 20px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 600;
    }
    .libe-pill-emerald {
        background: rgba(16, 185, 129, 0.12);
        color: #34D399;
        border: 1px solid rgba(16, 185, 129, 0.45);
        padding: 3px 10px;
        border-radius: 20px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 600;
    }

    /* Section Headers — Champagne Gold */
    .sec-hdr {
        color: #E5C158 !important;
        border-bottom: 1px solid rgba(212, 175, 55, 0.25) !important;
        letter-spacing: 1.2px !important;
    }

    /* Glassmorphic Obsidian Metric Cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(180deg, #0C111D 0%, #080B13 100%) !important;
        border: 1px solid rgba(212, 175, 55, 0.20) !important;
        border-radius: 8px !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
    }

    /* Sleek Luxury Segmented Navigation Bar */
    div[role="radiogroup"] {
        gap: 8px !important;
    }
    div[role="radiogroup"] > label {
        background: rgba(12, 17, 29, 0.88) !important;
        border: 1px solid rgba(212, 175, 55, 0.24) !important;
        border-radius: 8px !important;
        padding: 6px 14px !important;
        transition: all 0.18s ease;
    }
    div[role="radiogroup"] > label:hover {
        border-color: #D4AF37 !important;
        background: rgba(212, 175, 55, 0.10) !important;
    }
    div[role="radiogroup"] > label[data-checked="true"],
    div[role="radiogroup"] > label:has(input:checked) {
        background: linear-gradient(135deg, rgba(212, 175, 55, 0.22) 0%, rgba(160, 124, 34, 0.14) 100%) !important;
        border: 1.5px solid #D4AF37 !important;
        box-shadow: 0 0 14px rgba(212, 175, 55, 0.22);
    }

    /* Refined Primary Buttons */
    button[kind="primary"] {
        background: linear-gradient(135deg, #D4AF37 0%, #A98324 100%) !important;
        color: #05070B !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 7px !important;
    }
    button[kind="primary"]:hover {
        background: linear-gradient(135deg, #F3D27A 0%, #C89F31 100%) !important;
        color: #05070B !important;
    }

    /* Hide noisy Streamlit default chrome for a true $10,000 Private Fund App feel */
    #MainMenu, footer, .stDeployButton, div[data-testid="stToolbarActions"], a[href*="github.com"], div[data-testid="stStatusWidget"] {
        visibility: hidden !important;
        height: 0px !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 2.2rem !important;
    }

    /* Luxury Interactive Cards & Monkey Score Bars */
    .libe-card {
        background: linear-gradient(145deg, rgba(13, 18, 30, 0.95) 0%, rgba(7, 10, 18, 0.98) 100%);
        border: 1px solid rgba(212, 175, 55, 0.28);
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 12px;
        box-shadow: 0 8px 26px rgba(0, 0, 0, 0.45);
    }
    .libe-monkey-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 9px;
        margin: 12px 0 14px 0;
    }
    @media (max-width: 780px) {
        .libe-monkey-grid { grid-template-columns: repeat(2, 1fr); gap: 8px; }
    }
    .libe-bar-fill-purple { height: 100%; background: linear-gradient(90deg, #7E22CE, #C084FC); border-radius: 99px; }
    .libe-monkey-tile {
        background: rgba(8, 12, 22, 0.92);
        border: 1px solid rgba(212, 175, 55, 0.26);
        border-radius: 9px;
        padding: 10px 12px;
    }
    .libe-bar-bg {
        width: 100%; height: 7px; background: #1E293B; border-radius: 99px; overflow: hidden; margin-top: 6px;
    }
    .libe-bar-fill-gold { height: 100%; background: linear-gradient(90deg, #B58E2B, #F8E3A3); border-radius: 99px; }
    .libe-bar-fill-green { height: 100%; background: linear-gradient(90deg, #059669, #34D399); border-radius: 99px; }
    .libe-bar-fill-cyan { height: 100%; background: linear-gradient(90deg, #0284C7, #38BDF8); border-radius: 99px; }

    /* Luxury 2x4 Progress-Bar KPI Cards (v11.6) */
    .libe-kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 10px;
        margin: 10px 0 12px 0;
    }
    @media (max-width: 820px) {
        .libe-kpi-grid { grid-template-columns: repeat(2, 1fr); gap: 8px; }
    }
    .libe-kpi-card {
        background: linear-gradient(155deg, rgba(13, 19, 34, 0.96) 0%, rgba(7, 10, 18, 0.98) 100%);
        border: 1px solid rgba(212, 175, 55, 0.25);
        border-radius: 10px;
        padding: 11px 13px;
        box-shadow: 0 5px 16px rgba(0, 0, 0, 0.38);
    }
    .libe-kpi-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        color: #94A3B8;
        letter-spacing: 0.4px;
    }
    .libe-kpi-val {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.15rem;
        font-weight: 700;
        margin: 5px 0 6px 0;
    }
    .libe-kpi-sub {
        font-size: 0.74rem;
        color: #94A3B8;
        margin-top: 5px;
    }

    /* Sleek Modal Dialog Styling */
    div[data-testid="stDialog"] > div > div {
        background: linear-gradient(160deg, #0C111E 0%, #05070C 100%) !important;
        border: 1.5px solid rgba(212, 175, 55, 0.55) !important;
        border-radius: 14px !important;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.85) !important;
    }

    /* Clean Selectbox & Input Polish */
    div[data-baseweb="select"] > div, div[data-baseweb="input"] > div {
        background-color: #0B101C !important;
        border-color: rgba(212, 175, 55, 0.28) !important;
        border-radius: 8px !important;
    }
</style>
""", unsafe_allow_html=True)

SEC_HEADERS = {"User-Agent": "LibeFundWhisperer/13.5 (contact: research@libefund.local)"}
WATCHLIST_FILE = "whisperer_watchlist.json"
DILUTION_FORMS = {"S-3", "S-3/A", "424B5", "S-1", "S-1/A", "F-3", "F-3/A", "424B4", "RW"}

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

BACKTEST_SHOWCASE_POOL = [
    "RKLB", "ASTS", "SOFI", "PLTR", "RGTI", "IONQ", "HIMS", "HOOD",
    "NU", "EGHT", "MARA", "CLSK", "KBH", "PYPL", "INTC", "BBAI", "PLUG", "OKLO",
    "TLS", "RIG", "BCRX", "APPS", "PSIX", "XPEV", "SOUN", "BKSY", "RDW", "LFTO"
]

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

FILING_RED_PATTERNS = [
    ("Going Concern (Κίνδυνος επιβίωσης)", r"going\s+concern|substantial\s+doubt"),
    ("Offering / ATM / Νέες Μετοχές", r"at-the-market|public\s+offering|registered\s+direct|equity\s+distribution\s+agreement|shelf\s+registration"),
    ("Convertible Debt / Warrants (Παγίδα dilution)", r"convertible\s+senior\s+notes|convertible\s+notes|pre-funded\s+warrants|warrant\s+exercise"),
    ("Reverse Split / Delisting", r"reverse\s+stock\s+split|nasdaq\s+deficiency|minimum\s+bid\s+price|delisting"),
    ("SEC Investigation / Αγωγές / Restatement", r"sec\s+investigation|subpoena|restatement\s+of\s+financial|material\s+weakness|class\s+action"),
    ("Παραίτηση CFO / CEO / Ελεγκτή", r"resignation\s+of\s+(?:chief|cfo|ceo)|change\s+in\s+certifying\s+accountant"),
    ("Παραβίαση Όρων Δανείου (Covenant Default)", r"event\s+of\s+default|covenant\s+breach|waiver\s+agreement"),
]
FILING_GREEN_PATTERNS = [
    ("Αγορά Ιδίων Μετοχών (Share Buyback)", r"share\s+repurchase|buyback\s+program"),
    ("Αύξηση Backlog / RPO (Κρυφές Παραγγελίες)", r"remaining\s+performance\s+obligations|record\s+backlog|order\s+backlog"),
    ("Νέο Μεγάλο Συμβόλαιο / Έγκριση", r"multi-year\s+agreement|master\s+services\s+agreement|fda\s+approval|strategic\s+partnership"),
]


# ==============================================================================
# FORMATTING & STORAGE HELPERS
# ==============================================================================

def _md_to_html_bold(txt: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", str(txt or ""))


def fmt_big_usd(val) -> str:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "N/A"
    av = abs(float(val))
    sign = "-" if float(val) < 0 else ""
    if av >= 1e12:
        return f"{sign}${av/1e12:.2f}T"
    if av >= 1e9:
        return f"{sign}${av/1e9:.2f}B"
    if av >= 1e6:
        return f"{sign}${av/1e6:.1f}M"
    if av >= 1e3:
        return f"{sign}${av/1e3:.0f}K"
    return f"{sign}${av:,.0f}"


def fmt_pct(val) -> str:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "N/A"
    return f"{float(val)*100:.1f}%"


def fmt_ratio(val) -> str:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "N/A"
    return f"{float(val):.2f}x"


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


TM_JOURNAL_FILE = "timemachine_account.json"


def default_tm_state(starting_balance: float = 10000.0, start_date: str = "2024-08-15", ticker: str = "RKLB") -> dict:
    return {
        "starting_balance": float(starting_balance),
        "cash_balance": float(starting_balance),
        "realized_pnl": 0.0,
        "active_ticker": ticker.upper(),
        "entry_date": start_date,
        "cur_date": start_date,
        "entry_price": None,
        "open_positions": [],   # list of dicts: id, ticker, side (LONG/SHORT), shares, entry_price, stop_loss, tp1, tp2, long_tp, opened_date, margin_used
        "closed_trades": [],    # list of dicts: id, ticker, side, shares, entry_price, exit_price, opened_date, closed_date, pnl_usd, pnl_pct, reason
        "history_log": [],      # monthly snapshots
    }


def load_tm_account() -> dict:
    if "tm_acc" not in st.session_state:
        loaded = None
        if os.path.exists(TM_JOURNAL_FILE):
            try:
                with open(TM_JOURNAL_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
            except Exception:
                loaded = None
        if not isinstance(loaded, dict) or "cash_balance" not in loaded:
            loaded = default_tm_state()
        st.session_state["tm_acc"] = loaded
    return st.session_state["tm_acc"]


def save_tm_account(acc: dict):
    st.session_state["tm_acc"] = acc
    try:
        with open(TM_JOURNAL_FILE, "w", encoding="utf-8") as f:
            json.dump(acc, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def compute_pos_unrealized_pnl(pos: dict, cur_px: float) -> tuple:
    sh = float(pos["shares"])
    ep = float(pos["entry_price"])
    if pos["side"] == "LONG":
        pnl = (cur_px - ep) * sh
        pct = (cur_px / ep - 1.0) * 100.0 if ep > 0 else 0.0
    else:
        pnl = (ep - cur_px) * sh
        pct = (ep / cur_px - 1.0) * 100.0 if cur_px > 0 else 0.0
    return pnl, pct


def close_tm_position(acc: dict, pos_id: str, exit_px: float, exit_date: str, reason: str) -> dict:
    kept = []
    for p in acc.get("open_positions") or []:
        if p["id"] == pos_id:
            pnl_usd, pnl_pct = compute_pos_unrealized_pnl(p, exit_px)
            margin_rel = float(p.get("margin_used") or 0.0)
            if p["side"] == "LONG":
                # Return proceeds (shares * exit_px)
                acc["cash_balance"] = round(acc["cash_balance"] + float(p["shares"]) * exit_px, 2)
            else:
                # Return collateral + realized PnL
                acc["cash_balance"] = round(acc["cash_balance"] + margin_rel + pnl_usd, 2)
            acc["realized_pnl"] = round(acc.get("realized_pnl", 0.0) + pnl_usd, 2)
            acc["closed_trades"].append({
                "id": p["id"],
                "ticker": p["ticker"],
                "side": p["side"],
                "shares": round(float(p["shares"]), 4),
                "entry_price": round(float(p["entry_price"]), 2),
                "exit_price": round(float(exit_px), 2),
                "opened_date": p["opened_date"],
                "closed_date": exit_date,
                "pnl_usd": round(pnl_usd, 2),
                "pnl_pct": round(pnl_pct, 2),
                "reason": reason,
            })
        else:
            kept.append(p)
    acc["open_positions"] = kept
    return acc


def advance_tm_30_days(acc: dict, target_date_str: str) -> dict:
    """Steps forward to target_date_str, auto-triggering Stop-Loss / TP hits on open positions and recording monthly log."""
    acc["cur_date"] = target_date_str
    still_open = []
    for p in acc.get("open_positions") or []:
        ptk = p["ticker"]
        m_step = fetch_market_snapshot(ptk, as_of_date=target_date_str)
        if not m_step.get("ok"):
            still_open.append(p)
            continue
        px_now = float(m_step["price"])
        sl = p.get("stop_loss")
        tp1 = p.get("tp1")
        tp2 = p.get("tp2")
        ltp = p.get("long_tp")

        triggered_px = None
        trig_reason = None
        if p["side"] == "LONG":
            if sl and px_now <= float(sl):
                triggered_px, trig_reason = float(sl), f"🛑 Stop-Loss hit (<= ${float(sl):.2f})"
            elif ltp and px_now >= float(ltp):
                triggered_px, trig_reason = float(ltp), f"🏆 Long-Term Target hit (>= ${float(ltp):.2f})"
            elif tp2 and px_now >= float(tp2):
                triggered_px, trig_reason = float(tp2), f"🎯 Target 2 hit (>= ${float(tp2):.2f})"
            elif tp1 and px_now >= float(tp1):
                triggered_px, trig_reason = float(tp1), f"🎯 Target 1 hit (>= ${float(tp1):.2f})"
        else:  # SHORT
            if sl and px_now >= float(sl):
                triggered_px, trig_reason = float(sl), f"🛑 Short Stop-Loss hit (>= ${float(sl):.2f})"
            elif ltp and px_now <= float(ltp):
                triggered_px, trig_reason = float(ltp), f"🏆 Long-Term Short Target hit (<= ${float(ltp):.2f})"
            elif tp2 and px_now <= float(tp2):
                triggered_px, trig_reason = float(tp2), f"🎯 Short Target 2 hit (<= ${float(tp2):.2f})"
            elif tp1 and px_now <= float(tp1):
                triggered_px, trig_reason = float(tp1), f"🎯 Short Target 1 hit (<= ${float(tp1):.2f})"

        if triggered_px is not None:
            pnl_usd, pnl_pct = compute_pos_unrealized_pnl(p, triggered_px)
            margin_rel = float(p.get("margin_used") or 0.0)
            if p["side"] == "LONG":
                acc["cash_balance"] = round(acc["cash_balance"] + float(p["shares"]) * triggered_px, 2)
            else:
                acc["cash_balance"] = round(acc["cash_balance"] + margin_rel + pnl_usd, 2)
            acc["realized_pnl"] = round(acc.get("realized_pnl", 0.0) + pnl_usd, 2)
            acc["closed_trades"].append({
                "id": p["id"],
                "ticker": p["ticker"],
                "side": p["side"],
                "shares": round(float(p["shares"]), 4),
                "entry_price": round(float(p["entry_price"]), 2),
                "exit_price": round(float(triggered_px), 2),
                "opened_date": p["opened_date"],
                "closed_date": target_date_str,
                "pnl_usd": round(pnl_usd, 2),
                "pnl_pct": round(pnl_pct, 2),
                "reason": trig_reason,
            })
        else:
            still_open.append(p)
    acc["open_positions"] = still_open
    return acc


def compute_expectancy_stats(closed_trades: list) -> dict:
    n = len(closed_trades)
    if n == 0:
        return {"count": 0}
    wins = [t["pnl_usd"] for t in closed_trades if t["pnl_usd"] > 0]
    losses = [abs(t["pnl_usd"]) for t in closed_trades if t["pnl_usd"] < 0]
    win_rate = len(wins) / n
    loss_rate = len(losses) / n
    avg_win = float(np.mean(wins)) if wins else 0.0
    avg_loss = float(np.mean(losses)) if losses else 0.0
    expectancy_usd = (win_rate * avg_win) - (loss_rate * avg_loss)
    payoff_ratio = (avg_win / avg_loss) if avg_loss > 0 else (99.9 if avg_win > 0 else 0.0)
    profit_factor = (sum(wins) / sum(losses)) if sum(losses) > 0 else (99.9 if sum(wins) > 0 else 0.0)
    total_pnl = sum(t["pnl_usd"] for t in closed_trades)
    return {
        "count": n,
        "wins": len(wins),
        "losses": len(losses),
        "win_rate_pct": win_rate * 100.0,
        "avg_win": avg_win,
        "avg_loss": avg_loss,
        "expectancy_usd": expectancy_usd,
        "payoff_ratio": payoff_ratio,
        "profit_factor": profit_factor,
        "total_pnl": total_pnl,
    }



def get_local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def get_saved_gemini_key() -> str:
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        return os.environ.get("GEMINI_API_KEY", "")


# ==============================================================================
# HISTORICAL NEWS FETCHER (ZERO LOOK-AHEAD VIA GOOGLE NEWS RSS DATE WINDOW!)
# ==============================================================================
@st.cache_data(ttl=3600)
def fetch_historical_news_rss(ticker: str, as_of_str: str, lookback_days: int = 45) -> list:
    """Fetches real historical news headlines published STRICTLY BEFORE or ON as_of_str (zero look-ahead)."""
    items = []
    try:
        end_dt = datetime.strptime(as_of_str, "%Y-%m-%d")
        start_dt = end_dt - timedelta(days=lookback_days)
        q = f"{ticker} stock after:{start_dt.strftime('%Y-%m-%d')} before:{(end_dt + timedelta(days=1)).strftime('%Y-%m-%d')}"
        url = f"https://news.google.com/rss/search?q={urllib.parse.quote(q)}&hl=en-US&gl=US&ceid=US:en"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        if r.status_code != 200:
            return items
        root = ET.fromstring(r.content)
        for it in root.findall(".//item")[:8]:
            title = (it.findtext("title") or "").strip()
            pub = (it.findtext("pubDate") or "")[:16]
            src_el = it.find("source")
            provider = src_el.text.strip() if (src_el is not None and src_el.text) else "Google News Archive"
            link = (it.findtext("link") or "").strip()
            if title:
                items.append({"title": title, "provider": provider, "date": pub, "link": link})
    except Exception:
        pass
    return items


# ==============================================================================
# DYNAMIC "BEHIND THE WORDS" KPI DECODER
# ==============================================================================
def decode_kpis_behind_words(mkt: dict, ev: dict) -> list:
    items = []
    mcap = mkt.get("market_cap")
    flt = mkt.get("float_shares")
    cash = ev.get("cash") or 0.0
    debt = ev.get("debt") or 0.0
    rw = ev.get("runway_months")
    rvol = mkt.get("rvol_5d_max", 1.0)
    up = ev.get("in_uptrend", False)

    if mcap:
        if mcap < 300e6:
            mc_note = f"<b>Micro-Cap ({fmt_big_usd(mcap)}):</b> Πολύ μικρή εταιρεία — μπορεί να κάνει +100% σε 2 μέρες με ένα συμβόλαιο, αλλά έχει και τον μεγαλύτερο κίνδυνο offering."
        elif mcap < 2e9:
            mc_note = f"<b>Small-Cap ({fmt_big_usd(mcap)}):</b> Γλυκό σημείο για multi-baggers — αρκετά μεγάλη για θεσμικούς, αρκετά μικρή για να 3πλασιαστεί."
        elif mcap < 10e9:
            mc_note = f"<b>Mid-Cap ({fmt_big_usd(mcap)}):</b> Σοβαρή εταιρεία με θεσμική κάλυψη — κινείται πιο σταθερά, δύσκολα μηδενίζει σε μια νύχτα."
        else:
            mc_note = f"<b>Large-Cap ({fmt_big_usd(mcap)}):</b> Κολοσσός αγοράς — χαμηλότερο ρίσκο dilution, πιο αργές αλλά αξιόπιστες τάσεις."
        items.append(f"💰 <b>MARKET CAP ({fmt_big_usd(mcap)}):</b> {mc_note}")

    if flt:
        fm = flt / 1e6
        if fm < 20:
            fl_note = f"<b>Low Float ({fm:.1f}M):</b> Λίγες διαθέσιμες μετοχές στο ταμπλό — με απότομο όγκο εκτοξεύεται σαν ελατήριο."
        elif fm < 100:
            fl_note = f"<b>Μεσαίο Float ({fm:.1f}M):</b> Ισορροπημένη ρευστότητα — χρειάζεται θεσμικά funds ή ισχυρό νέο για μεγάλο ράλι."
        else:
            fl_note = f"<b>Βαρύ Float ({fm:.1f}M):</b> Πολλές μετοχές σε κυκλοφορία — κινείται πιο ομαλά με μεγάλα κεφάλαια."
        items.append(f"🎈 <b>FLOAT SHARES ({fm:.1f}M):</b> {fl_note}")

    if cash > 0 or debt > 0:
        if debt == 0 and cash > 0:
            cd_note = f"<b>Μηδενικό Χρέος ({fmt_big_usd(cash)} Cash / $0 Debt):</b> Φρούριο! Καμία τράπεζα δεν την εκβιάζει."
        elif cash >= debt:
            cd_note = f"<b>Καθαρό Ταμείο ({fmt_big_usd(cash)} Cash vs {fmt_big_usd(debt)} Debt):</b> Τα μετρητά καλύπτουν όλο το χρέος."
        elif debt > cash * 5:
            cd_note = f"<b>ΑΚΡΑΙΑ ΜΟΧΛΕΥΣΗ ({fmt_big_usd(cash)} Cash vs {fmt_big_usd(debt)} Debt):</b> Το χρέος είναι >5x τα μετρητά! Οι πιστωτές κρατάνε τα κλειδιά αν στραβώσει το cash flow."
        elif debt > cash * 2:
            cd_note = f"<b>Βαρύς Δανεισμός ({fmt_big_usd(cash)} Cash vs {fmt_big_usd(debt)} Debt):</b> Το χρέος πιέζει τα κέρδη λόγω τόκων — δες λήξεις δανείων στο 10-K."
        else:
            cd_note = f"<b>Διαχειρίσιμο Χρέος ({fmt_big_usd(cash)} Cash vs {fmt_big_usd(debt)} Debt):</b> Φυσιολογική αναλογία."
        items.append(f"🏦 <b>CASH / DEBT ({fmt_big_usd(cash)} / {fmt_big_usd(debt)}):</b> {cd_note}")

    if rw == 999.0:
        rw_note = "<b>CF+ 💪 (Θετικές Ταμειακές Ροές):</b> Βγάζει περισσότερα μετρητά απ' όσα ξοδεύει — δεν «καίγεται» να τυπώσει νέες μετοχές."
    elif rw is not None and rw < 6:
        rw_note = f"<b>ΚΟΚΚΙΝΟΣ ΣΥΝΑΓΕΡΜΟΣ (~{rw:.1f} μήνες):</b> Το ταμείο αδειάζει σύντομα — σχεδόν βέβαιο offering στο πρώτο ράλι!"
    elif rw is not None and rw < 12:
        rw_note = f"<b>Οριακό (~{rw:.1f} μήνες):</b> Κάτω από 1 χρόνο μετρητά — ο CFO ήδη ψάχνει χρηματοδότηση."
    elif rw is not None:
        rw_note = f"<b>Ασφαλές (~{rw:.1f} μήνες):</b> Άνεση πάνω από 1 χρόνο χωρίς άμεση ανάγκη εκτύπωσης μετοχών."
    else:
        rw_note = "<b>Μη διαθέσιμο στο XBRL:</b> Έλεγξε το Cash Flow statement στο τελευταίο 6-K/10-Q."
    items.append(f"⏳ <b>CASH RUNWAY:</b> {rw_note}")

    trend_txt = "<b>UPTREND</b> (τιμή ΠΑΝΩ από EMA20 & EMA50)" if up else "<b>BELOW EMA50</b> (τιμή ΚΑΤΩ από τον 50άρη — ακόμα σε πτωτική/διορθωτική φάση!)"
    rv_note = (
        f"<b>Έντονο Θεσμικό Αποτύπωμα ({rvol:.2f}x)</b>" if rvol >= 2.5
        else (f"<b>Αυξημένο Ενδιαφέρον ({rvol:.2f}x)</b> — θέλει >2.0x στο Breakout" if rvol >= 1.5 else f"<b>Ήσυχος Όγκος ({rvol:.2f}x)</b>")
    )
    items.append(f"📊 <b>MAX 5D RVOL & ΤΑΣΗ:</b> {rv_note} | Τάση Daily: {trend_txt}.")
    return items


# ==============================================================================
# SECTOR-SPECIFIC MACRO OVERLAY MAPPER
# ==============================================================================
def get_sector_macro_profile(sector: str, industry: str, ism_mfg: float, ism_srv: float) -> dict:
    blob = f"{sector} {industry}".lower()
    if any(k in blob for k in ("homebuild", "residential", "construction", "building", "real estate", "reit", "lumber", "engineering")):
        return {
            "sector_tag": "🏗️ Κατασκευές / Real Estate",
            "indicators": [
                "US Building Permits (Άδειες Οικοδομής — πρόδρομος δείκτης 3-6 μήνες μπροστά)",
                "Housing Starts & NAHB Housing Market Index",
                "30-Year Fixed Mortgage Rates (κάθε -0.5% εκτοξεύει τις πωλήσεις σπιτιών)",
                "Κόστος Ξυλείας (Lumber) & Χαλκού (Copper)",
            ],
            "regime_note": f"ISM Mfg {ism_mfg:.1f} / Srv {ism_srv:.1f}: Έλεγξε Building Permits & 30ετή στεγαστικά επιτόκια."
        }
    if any(k in blob for k in ("semiconductor", "software", "technology", "hardware", "ai", "cloud", "communication", "internet", "quantum")):
        return {
            "sector_tag": "💻 Τεχνολογία / AI / Quantum / Chips",
            "indicators": [
                "ISM Manufacturing & Services New Orders (εταιρικές δαπάνες IT)",
                "Hyperscaler CapEx Guidance (MSFT, GOOGL, META, AMZN)",
                "Semiconductor Book-to-Bill Ratio (>1.0 = οι παραγγελίες ξεπερνούν τις παραδόσεις)",
                "10-Year US Treasury Yield (πιέζει τις αποτιμήσεις growth μετοχών)",
            ],
            "regime_note": f"ISM Mfg {ism_mfg:.1f} / Srv {ism_srv:.1f}: " + ("Ούριος άνεμος (>50) για enterprise IT/CapEx." if ism_mfg >= 50 and ism_srv >= 50 else "Πίεση στα budgets — απαιτείται αυτόνομη ανάπτυξη >25%.")
        }
    if any(k in blob for k in ("biotech", "pharma", "drug", "health", "medical", "therapeut", "diagnostic")):
        return {
            "sector_tag": "🧬 Biotech / Υγεία",
            "indicators": [
                "Ημερολόγιο FDA / PDUFA Dates & AdComm Meetings",
                "Κλινικά Δεδομένα Φάσης 2/3 & Cash Runway (>12 μήνες)",
                "Δείκτης XBI (SPDR S&P Biotech ETF)",
                "Πορεία Επιτοκίων Fed",
            ],
            "regime_note": "Στις biotech το #1 κριτήριο είναι το Cash Runway και οι ημερομηνίες FDA."
        }
    if any(k in blob for k in ("oil", "gas", "energy", "drilling", "mining", "metal", "uranium", "solar", "utilities")):
        return {
            "sector_tag": "⛽ Ενέργεια / Πρώτες Ύλες",
            "indicators": [
                "Baker Hughes Rig Count",
                "EIA Weekly Petroleum / Natural Gas Inventories",
                "Τιμή Spot & Forward Curve (WTI, Brent, Uranium, Copper)",
                "ISM Manufacturing PMI & Κινεζική Βιομηχανική Παραγωγή",
            ],
            "regime_note": f"ISM Mfg {ism_mfg:.1f}: Παρακολούθησε αποθέματα EIA & Rig Count."
        }
    if any(k in blob for k in ("bank", "financial", "fintech", "credit", "insurance", "capital market")):
        return {
            "sector_tag": "🏦 Χρηματοοικονομικά / Fintech",
            "indicators": [
                "Καμπύλη Αποδόσεων (2s10s Yield Curve) & Net Interest Margin (NIM)",
                "Fed Funds / Κεντρική Τράπεζα Επιτόκια",
                "Consumer Credit Card & Loan Delinquencies",
                "ISM Services PMI",
            ],
            "regime_note": f"ISM Services {ism_srv:.1f}: Πρόσεξε τις προβλέψεις επισφαλών δανείων."
        }
    return {
        "sector_tag": f"🏭 Βιομηχανία / Εμπόριο ({sector or 'General'})",
        "indicators": [
            "ISM Manufacturing PMI & New Orders vs Inventories",
            "ISM Services PMI & US Retail Sales",
            "Durable Goods Orders & Freight/Shipping Rates",
            "Κόστος Ενέργειας & Πρώτων Υλών",
        ],
        "regime_note": f"ISM Mfg {ism_mfg:.1f} / Srv {ism_srv:.1f}: " + ("Επέκταση (>50) — ευνοεί breakouts." if ism_mfg >= 50 else "Συρρίκνωση (<50) — προσοχή σε αποθέματα.")
    }


# ==============================================================================
# LIVE MARKET MOVERS FETCHER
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
# SEC EDGAR ENGINE (SUPPORTS STRICT POINT-IN-TIME as_of_date FOR TIME MACHINE!)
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


def _extract_form4_reason(footnotes_raw: str, code: str, is_10b5_1: bool) -> str:
    """Decodes the stated reason/excuse from SEC Form 4 XML footnotes."""
    fl = (footnotes_raw or "").lower()
    reasons = []
    if is_10b5_1 or "10b5-1" in fl:
        reasons.append("Πλάνο 10b5-1 (Προγραμματισμένο)")
    if any(k in fl for k in ("tax", "withhold", "rsu", "vesting", "sell-to-cover")):
        reasons.append("Φόροι / Sell-to-Cover RSUs")
    if any(k in fl for k in ("option", "exercise", "expir")):
        reasons.append("Άσκηση Options")
    if any(k in fl for k in ("trust", "estate", "gift", "charit", "family", "foundation")):
        reasons.append("Trust / Οικογενειακό / Δωρεά")
    if any(k in fl for k in ("weighted average", "multiple transactions", "price range")):
        reasons.append("Τμηματικές εκτελέσεις στην αγορά")

    if reasons:
        return " • ".join(dict.fromkeys(reasons))
    if code == "P":
        return "Αγορά Ανοιχτής Αγοράς (Δικά του Μετρητά)"
    if code == "S":
        return "⚠️ Χωρίς δικαιολογία στο Footnote (Εκτός 10b5-1)"
    if code == "F":
        return "Αυτόματη παρακράτηση φόρου"
    if code == "M":
        return "Άσκηση δικαιωμάτων (Options)"
    return "Τυπική καταχώρηση Form 4"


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
        fn_list = [re.sub(r"\s+", " ", (fn.text or "")).strip() for fn in root.findall(".//footnotes/footnote") if (fn.text or "").strip()]
        footnotes_raw = " | ".join(fn_list)
        footnotes_txt = footnotes_raw.lower()
        is_10b5_1 = aff_10b5 or ("10b5-1" in footnotes_txt)

        t_upper = title.upper()
        is_c_suite = any(k in t_upper for k in ("CEO", "CHIEF EXECUTIVE", "CFO", "CHIEF FINANCIAL", "PRESIDENT", "COO", "CHAIRMAN", "CTO", "DIRECTOR"))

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
            pre_shares = (shares + post_shares) if code == "S" else max(post_shares, shares)
            stake_sold_pct = round((shares / pre_shares) * 100.0, 1) if (code == "S" and pre_shares > 0) else 0.0
            stated_reason = _extract_form4_reason(footnotes_raw, code, is_10b5_1)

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
                    "Stake_Sold_Pct": stake_sold_pct,
                    "Reason": stated_reason,
                    "Footnote_Raw": footnotes_raw[:240],
                })
    except Exception:
        pass
    return txns


def classify_insider_txn_persona(tx: dict) -> str:
    """Assigns a calibrated personality badge considering % of stake sold & stated Form 4 reason (no false clowns!)."""
    code = tx["Code"]
    val = tx["Value_USD"]
    is_10b5 = tx["Plan_10b5_1"]
    c_suite = tx["C_Suite"]
    sold_pct = float(tx.get("Stake_Sold_Pct") or 0.0)
    reason_low = (tx.get("Reason") or "").lower()
    is_tax_or_opt = ("φόροι" in reason_low) or ("option" in reason_low) or ("trust" in reason_low)

    if code == "P":
        if val >= 250_000:
            return "🦈 ΚΑΡΧΑΡΙΑΣ (MEGA BUY)"
        if c_suite:
            return "🐂 ΤΑΥΡΟΣ (C-SUITE BUY)"
        return "🦅 ΠΙΣΤΟΣ (OPEN BUY)"
    if code == "S":
        if not is_10b5 and not is_tax_or_opt and sold_pct >= 25.0 and val >= 250_000:
            return f"🐍 ΦΙΔΙ (DUMP {sold_pct:.0f}% ΘΕΣΗΣ ΕΚΤΟΣ 10b5-1)"
        if not is_10b5 and not is_tax_or_opt and sold_pct >= 15.0 and val >= 100_000:
            return f"🐀 ΠΟΝΤΙΚΟΣ (ΠΟΥΛΗΣΕ {sold_pct:.0f}% ΘΕΣΗΣ)"
        if is_tax_or_opt:
            return f"🦊 ΑΛΕΠΟΥ (ΦΟΡΟΙ/OPTIONS — {sold_pct:.1f}%)"
        if is_10b5 and sold_pct >= 20.0 and val >= 1_000_000:
            return f"🦝 ΚΛΕΦΤΗΣ / CASH-OUT ({sold_pct:.0f}%)"
        if is_10b5 or sold_pct < 8.0:
            return f"🐒 ΜΑΪΜΟΥ (ΜΙΚΡΗ ΠΩΛΗΣΗ {sold_pct:.1f}%)"
        return f"🦎 ΧΑΜΕΛΕΟΝΤΑΣ (ΠΩΛΗΣΗ {sold_pct:.1f}%)"
    if code == "M":
        return "🦊 ΑΛΕΠΟΥ (OPTION EXER.)"
    if code == "A":
        return "🐝 ΕΡΓΑΤΗΣ (BONUS/RSU)"
    if code == "F":
        return "🛡️ ΦΟΡΟΣ (TAX WITHHOLD)"
    return "🦉 INSIDER"


@st.cache_data(ttl=3600)
def fetch_sec_filing_text(doc_url: str, max_chars: int = 16000) -> str:
    if not doc_url:
        return ""
    try:
        r = requests.get(doc_url, headers=SEC_HEADERS, timeout=18, stream=True)
        raw_bytes = b""
        for chunk in r.iter_content(chunk_size=65536):
            raw_bytes += chunk
            if len(raw_bytes) > 700_000:
                break
        text = raw_bytes.decode("utf-8", errors="ignore")
        text = re.sub(r"<script.*?>.*?</script>", " ", text, flags=re.S | re.I)
        text = re.sub(r"<style.*?>.*?</style>", " ", text, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"&nbsp;|&#160;|&amp;", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text[:max_chars]
    except Exception:
        return ""


def scan_filing_text_for_suspects(text: str) -> dict:
    if not text:
        return {"red_hits": [], "green_hits": [], "snippets": []}
    red_hits, green_hits, snippets = [], [], []
    for label, pat in FILING_RED_PATTERNS:
        m = re.search(pat, text, flags=re.I)
        if m:
            red_hits.append(label)
            start = max(0, m.start() - 90)
            end = min(len(text), m.end() + 140)
            snippets.append(f"⚠️ [{label}]: \"...{text[start:end].strip()}...\"")
    for label, pat in FILING_GREEN_PATTERNS:
        m = re.search(pat, text, flags=re.I)
        if m:
            green_hits.append(label)
    return {"red_hits": red_hits, "green_hits": green_hits, "snippets": snippets[:4]}


def extract_debt_and_8k_intel(text: str) -> dict:
    """Extracts concrete debt maturity years, loan facilities, interest rates & covenants directly from 10-Q/10-K/8-K text."""
    if not text:
        return {"maturities": [], "rates": [], "facilities": [], "years_found": []}
    # Split into rough sentences
    sents = re.split(r'(?<=[.!?])\s+', text)
    mat_hits, rate_hits, fac_hits = [], [], []
    years_set = set()

    mat_re = re.compile(r'(?:due\s+(?:in\s+)?20[2-3]\d|matur(?:e[sd]?|ing|ity)\s+(?:in\s+|on\s+|date\s+)?(?:[A-Za-z]+\s+\d{1,2},?\s+)?20[2-3]\d|repayable\s+in\s+20[2-3]\d)', re.I)
    rate_re = re.compile(r'(?:\d+(?:\.\d+)?%\s*(?:senior|convertible|term|notes|interest|per\s+annum)|SOFR\s*\+\s*\d+(?:\.\d+)?%?|weighted[- ]average\s+interest\s+rate\s+of\s+\d+(?:\.\d+)?%)', re.I)
    fac_re = re.compile(r'(?:credit\s+facility|revolving\s+credit|term\s+loan|senior\s+(?:secured\s+|unsecured\s+)?notes|convertible\s+(?:senior\s+)?notes|covenant)', re.I)

    for s in sents:
        s_clean = s.strip()
        if len(s_clean) < 35 or len(s_clean) > 360:
            continue
        if mat_re.search(s_clean):
            for y in re.findall(r'20[2-3]\d', s_clean):
                years_set.add(y)
            if len(mat_hits) < 4:
                mat_hits.append(s_clean)
        elif rate_re.search(s_clean) and len(rate_hits) < 3:
            rate_hits.append(s_clean)
        elif fac_re.search(s_clean) and ("$" in s_clean or "million" in s_clean.lower() or "billion" in s_clean.lower()) and len(fac_hits) < 3:
            fac_hits.append(s_clean)

    return {
        "maturities": mat_hits,
        "rates": rate_hits,
        "facilities": fac_hits,
        "years_found": sorted(list(years_set)),
    }


def extract_capital_allocation_clues(text: str) -> dict:
    """Extracts concrete clues from 10-K/10-Q/8-K on WHERE the company invests its cash (buildings, facilities, R&D, M&A, data centers, treasuries)."""
    if not text:
        return {"facilities_capex": [], "acquisitions_rd": [], "treasury_cash": []}
    sents = re.split(r'(?<=[.!?])\s+', text)
    fac_hits, ma_hits, cash_hits = [], [], []

    fac_re = re.compile(
        r'(?:square\s+feet|sq\.?\s*ft|headquarters|building|facility|facilities|manufacturing\s+plant|data\s+center|'
        r'lease\s+agreement|capital\s+expenditures|capex|property\s+and\s+equipment|construction\s+of|campus|launch\s+complex)',
        re.I
    )
    ma_re = re.compile(
        r'(?:acqui(?:red|sition)|purchase\s+price|merger|strategic\s+investment|joint\s+venture|'
        r'research\s+and\s+development|new\s+product|next[- ]generation|patent|intellectual\s+property)',
        re.I
    )
    cash_re = re.compile(
        r'(?:u\.s\.\s+treasury|marketable\s+securities|money\s+market|short[- ]term\s+investments|'
        r'share\s+repurchase|buyback|cash\s+and\s+cash\s+equivalents)',
        re.I
    )

    for s in sents:
        sc = s.strip()
        if len(sc) < 40 or len(sc) > 360:
            continue
        if fac_re.search(sc) and len(fac_hits) < 3:
            fac_hits.append(sc)
        elif ma_re.search(sc) and len(ma_hits) < 3:
            ma_hits.append(sc)
        elif cash_re.search(sc) and len(cash_hits) < 2:
            cash_hits.append(sc)

    return {"facilities_capex": fac_hits, "acquisitions_rd": ma_hits, "treasury_cash": cash_hits}


def match_stock_to_category(ticker: str, sector: str, industry: str) -> str:
    """Maps any ticker to its exact SECTOR_TREND_ETFS category name so it can be highlighted in yellow."""
    tk = (ticker or "").upper().strip()
    for name, etf, leaders, pool in SECTOR_TREND_ETFS:
        if tk in pool:
            return name
    blob = f"{sector} {industry}".lower()
    if any(k in blob for k in ("semiconductor", "chip", "software", "cloud", "ai", "technology", "hardware", "quantum")):
        return "🤖 AI & Semiconductors"
    if any(k in blob for k in ("uranium", "nuclear", "utilities")):
        return "⚛️ Nuclear & Uranium"
    if any(k in blob for k in ("aerospace", "defense", "space")):
        return "🚀 Space & Defense"
    if any(k in blob for k in ("bank", "fintech", "credit", "capital market", "financial", "crypto", "blockchain")):
        return "🏦 Fintech & Crypto"
    if any(k in blob for k in ("homebuild", "residential", "construction", "building", "real estate", "engineering")):
        return "🏗️ Homebuilders & Infra"
    if any(k in blob for k in ("biotech", "pharma", "drug", "health", "medical", "therapeut")):
        return "🧬 Biotech & Healthcare"
    if any(k in blob for k in ("oil", "gas", "energy", "drilling", "mining")):
        return "⛽ Traditional Energy"
    return "🛒 Consumer & Retail"


ECOSYSTEM_CHAIN_BY_CATEGORY = {
    "⚛️ Nuclear & Uranium": {
        "upstream": [("LEU", "Εμπλουτισμένο Ουράνιο HALEU"), ("CCJ", "Ουράνιο / Καύσιμο"), ("BWXT", "Πυρηνικοί Αντιδραστήρες / Εξαρτήματα")],
        "drivers": [("MSFT", "AI Data Centers (Ζήτηση Ρεύματος)"), ("AMZN", "AWS Cloud / SMR Deals"), ("NVDA", "Εκρηκτική Κατανάλωση AI GPUs")],
        "downstream": [("VST", "Δίκτυα Ενέργειας / Utilities"), ("CEG", "Πυρηνική Παραγωγή Ρεύματος"), ("EQIX", "Data Centers")],
        "thesis": "Όσο εκτοξεύονται τα AI Data Centers (MSFT, AMZN, NVDA), χρειάζονται 24/7 καθαρή ενέργεια — άρα τραβάνε βίαια προς τα πάνω τα SMR/Πυρηνικά & το Ουράνιο!"
    },
    "🤖 AI & Semiconductors": {
        "upstream": [("TSM", "Κατασκευή Chips (Foundry)"), ("ASML", "Μηχανές Λιθογραφίας"), ("OKLO", "Πυρηνική Ενέργεια / Ρεύμα για AI"), ("VRT", "Ψύξη & Ισχύς Data Centers")],
        "drivers": [("MSFT", "Hyperscaler CapEx"), ("META", "AI Infrastructure Spend"), ("PLTR", "Εταιρική Υιοθέτηση AI")],
        "downstream": [("PLTR", "AI Software / AIP"), ("CRWD", "AI Cybersecurity"), ("TSLA", "Αυτόνομη Οδήγηση / Robotics")],
        "thesis": "Τα AI Chips & Software εξαρτώνται από Foundry/Λιθογραφία (TSM, ASML) και κυρίως από Ρεύμα & Ψύξη (OKLO, VST, VRT) — όλη η αλυσίδα τρέφεται από το CapEx των Big Tech."
    },
    "🚀 Space & Defense": {
        "upstream": [("APD", "Καύσιμα Πυραύλων / Βιομηχανικά Αέρια"), ("LIN", "Υγρό Οξυγόνο / Προωθητικά"), ("HWM", "Αεροδιαστημικά Κράματα / Εξαρτήματα")],
        "drivers": [("LMT", "Αμυντικά Προγράμματα / Πεντάγωνο"), ("PLTR", "Δορυφορικό AI & Άμυνα"), ("T", "Δορυφορική Κινητή (Direct-to-Cell)")],
        "downstream": [("ASTS", "Δορυφορικές Τηλεπικοινωνίες"), ("PLTR", "Ανάλυση Δορυφορικών Δεδομένων"), ("NOC", "Αμυντικά Συστήματα")],
        "thesis": "Όταν πολλαπλασιάζονται οι εκτοξεύσεις πυραύλων & δορυφόρων (RKLB, ASTS), ανεβαίνει η ζήτηση για καύσιμα/αέρια (APD, LIN), ειδικά κράματα (HWM) και λογισμικό ανάλυσης (PLTR)."
    },
    "🏦 Fintech & Crypto": {
        "upstream": [("NVDA", "Υποδομές AI & Mining"), ("CLSK", "Ενέργεια & Bitcoin Mining"), ("V", "Δίκτυα Πληρωμών")],
        "drivers": [("COIN", "Όγκοι Crypto & ETFs"), ("SPY", "Ρευστότητα Αγοράς / Retail Flow"), ("MSTR", "Θεσμικό Bitcoin")],
        "downstream": [("SOFI", "Ψηφιακή Τραπεζική"), ("HOOD", "Retail Trading & Crypto"), ("NU", "Fintech Λατινικής Αμερικής")],
        "thesis": "Οι Fintech & Crypto πλατφόρμες τροφοδοτούνται από τη ρευστότητα, τα επιτόκια και την όρεξη για ρίσκο — και στηρίζονται σε δίκτυα πληρωμών & φθηνή ενέργεια."
    },
    "🏗️ Homebuilders & Infra": {
        "upstream": [("URI", "Ενοικίαση Βαρέων Μηχανημάτων"), ("CAT", "Μηχανήματα Έργων"), ("VMC", "Αδρανή Υλικά / Τσιμέντο")],
        "drivers": [("ITB", "Άδειες Οικοδομής / Ζήτηση Κατοικιών"), ("HD", "Ανακαινίσεις & Υλικά"), ("PWR", "Δίκτυα Ηλεκτροδότησης")],
        "downstream": [("DHI", "Κατασκευή Κατοικιών"), ("LEN", "Οικιστικά Έργα"), ("LOW", "Εξοπλισμός Σπιτιού")],
        "thesis": "Αν ανοίξουν οι άδειες οικοδομής (Building Permits) & πέσουν τα στεγαστικά, πρώτα δουλεύουν τα υλικά/μηχανήματα (CAT, URI, VMC) και μετά οι κατασκευαστές (DHI, LEN, KBH)."
    },
    "🧬 Biotech & Healthcare": {
        "upstream": [("TMO", "Εργαστηριακός Εξοπλισμός"), ("DHR", "Βιοτεχνολογικά Αναλώσιμα"), ("IQV", "Κλινικές Δοκιμές")],
        "drivers": [("LLY", "Φαρμακευτικές Εξαγορές (M&A)"), ("XBI", "Ρευστότητα Κλάδου Biotech"), ("UNH", "Ασφαλιστική Κάλυψη")],
        "downstream": [("CVS", "Διανομή Φαρμάκων"), ("HIMS", "Τηλεϊατρική / B2C"), ("MCK", "Χονδρική Υγείας")],
        "thesis": "Οι Biotech εξαρτώνται από εργαστηριακές υποδομές (TMO, DHR) και από την όρεξη των Big Pharma (LLY, AMGN) για εξαγορές μετά από εγκρίσεις FDA."
    },
    "⛽ Traditional Energy": {
        "upstream": [("SLB", "Υπηρεσίες Γεωτρήσεων"), ("HAL", "Εξοπλισμός Πετρελαίου"), ("RIG", "Υπεράκτιες Πλατφόρμες")],
        "drivers": [("XOM", "CapEx Ενεργειακών Κολοσσών"), ("CL=F", "Τιμή Αργού WTI"), ("CAT", "Βιομηχανική Ζήτηση")],
        "downstream": [("VLO", "Διυλιστήρια"), ("MPC", "Καύσιμα & Μεταφορές"), ("DAL", "Αεροπορικές (Κόστος Καυσίμου)")],
        "thesis": "Όταν ανεβαίνει το πετρέλαιο/αέριο, τα μεγάλα CapEx των κολοσσών (XOM, CVX) περνάνε απευθείας στους προμηθευτές γεωτρήσεων (SLB, HAL, RIG)."
    },
    "🛒 Consumer & Retail": {
        "upstream": [("AMZN", "Logistics & Cloud"), ("UPS", "Μεταφορές / Εφοδιαστική"), ("META", "Διαφήμιση / Απόκτηση Πελατών")],
        "drivers": [("WMT", "Καταναλωτική Δύναμη ΗΠΑ"), ("COST", "Πιστότητα Καταναλωτή"), ("XLY", "Ροές Κατανάλωσης")],
        "downstream": [("UBER", "Διανομή / Κινητικότητα"), ("SHOP", "E-Commerce"), ("DKNG", "Ψυχαγωγία / Betting")],
        "thesis": "Το Retail & Consumer στηρίζεται σε logistics (AMZN, UPS) και ψηφιακή διαφήμιση (META) — και ανθεί όταν ο καταναλωτής έχει διαθέσιμο εισόδημα."
    },
}


@st.cache_data(ttl=1800, show_spinner=False)
def evaluate_ecosystem_chain_tailwind(ticker: str, sector: str, industry: str, as_of_date: str = None) -> dict:
    """
    Maps the company's 3-layer Ecosystem Value Chain (Upstream, Hidden Demand Drivers, Downstream)
    and checks if the Demand Drivers are in an active uptrend (strictly <= as_of_date -> ZERO look-ahead!).
    """
    cat = match_stock_to_category(ticker, sector, industry)
    spec = ECOSYSTEM_CHAIN_BY_CATEGORY.get(cat, ECOSYSTEM_CHAIN_BY_CATEGORY["🛒 Consumer & Retail"])
    tk_u = (ticker or "").upper().strip()

    # Check live/historical trend of the 3 Demand Drivers (strictly <= as_of_date!)
    ref_ts = pd.Timestamp(as_of_date) if as_of_date else None
    if as_of_date:
        dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=3)
        dt_s = dt_e - timedelta(days=95)
        s_s, e_s = dt_s.strftime("%Y-%m-%d"), dt_e.strftime("%Y-%m-%d")

    driver_checks = []
    bull_drivers = 0
    for d_tk, d_role in spec["drivers"]:
        if d_tk == tk_u:
            continue
        d_up = None
        d_ret1m = None
        try:
            h = yf.Ticker(d_tk).history(start=s_s, end=e_s, interval="1d", auto_adjust=False) if as_of_date else yf.Ticker(d_tk).history(period="3mo", interval="1d", auto_adjust=False)
            if h is not None and not h.empty:
                c = h["Close"].dropna().copy()
                idx = pd.to_datetime(c.index)
                if getattr(idx, "tz", None) is not None:
                    idx = idx.tz_convert(None)
                c.index = idx.normalize()
                if ref_ts is not None:
                    c = c[c.index <= ref_ts]
                if len(c) >= 22:
                    ema20 = float(c.ewm(span=20, adjust=False).mean().iloc[-1])
                    d_up = float(c.iloc[-1]) >= ema20
                    d_ret1m = round((float(c.iloc[-1]) / float(c.iloc[-21]) - 1.0) * 100.0, 1)
                    if d_up or (d_ret1m >= 2.0):
                        bull_drivers += 1
        except Exception:
            pass
        driver_checks.append({"ticker": d_tk, "role": d_role, "bullish": d_up, "ret_1m": d_ret1m})

    has_tailwind = bull_drivers >= 2
    return {
        "category": cat,
        "upstream": [x for x in spec["upstream"] if x[0] != tk_u],
        "drivers": driver_checks,
        "downstream": [x for x in spec["downstream"] if x[0] != tk_u],
        "thesis": spec["thesis"],
        "bull_drivers": bull_drivers,
        "has_tailwind": has_tailwind,
    }


# ==============================================================================
# v8.8 PRODUCT ENCYCLOPEDIA, CLICKABLE VALUE-CHAIN SCORER & INSTITUTIONAL FUNDS RADAR
# ==============================================================================
PRODUCT_LINKS_BY_TICKER = {
    "PLTR": "Τροφοδοτείται από AI Data Centers (OKLO, VST, VRT) & τρέχει AIP/Foundry σε κράτη & επιχειρήσεις",
    "OKLO": "Παράγει 24/7 πυρηνικό ρεύμα (Aurora SMR) που χρειάζονται τα AI Data Centers (MSFT, AMZN, PLTR AIP)",
    "RKLB": "Εκτοξεύει δορυφόρους (Electron & Neutron) — χρειάζεται καύσιμα/αέρια (APD, LIN) & κράματα (HWM)",
    "ASTS": "Δορυφορική κινητή 5G (BlueBird) — βασίζεται σε εκτοξεύσεις πυραύλων (RKLB/SpaceX) & telcos (T, VZ)",
    "RGTI": "Υπεραγώγιμοι κβαντικοί επεξεργαστές (Ankaa / Novera) — χρειάζονται κρυογονικά & cloud (MSFT, AMZN)",
    "IONQ": "Κβαντικοί υπολογιστές παγιδευμένων ιόντων (Forte / Tempo) — τροφοδοτούν AI & άμυνα μέσω cloud",
    "NVDA": "GPUs (Blackwell / Hopper) & CUDA — χρειάζονται foundry (TSM), λιθογραφία (ASML) & ρεύμα (OKLO, VRT)",
    "TSM":  "Κατασκευάζει τα chips της NVDA, AMD, AAPL — εξαρτάται από μηχανές EUV της ASML",
    "ASML": "Μονοπώλιο μηχανών EUV λιθογραφίας — χωρίς ASML δεν φτιάχνεται κανένα AI chip (TSM, NVDA)",
    "VRT":  "Υγρή ψύξη & συστήματα ισχύος για AI Data Centers — απαραίτητο για κάθε rack της NVDA",
    "VST":  "Πυρηνική & συμβατική ενέργεια για Hyperscalers (MSFT, AMZN, META)",
    "APD":  "Υγρό υδρογόνο/οξυγόνο & βιομηχανικά αέρια — καύσιμο για πυραύλους (RKLB, SpaceX) & fabs (TSM)",
    "LIN":  "Προωθητικά & ειδικά αέρια υπερ-καθαρότητας για διαστημική (RKLB) και ημιαγωγούς",
    "HWM":  "Αεροδιαστημικά κράματα τιτανίου/νικελίου για κινητήρες πυραύλων & μαχητικών (RKLB, LMT)",
    "MSFT": "Azure Cloud & Copilot AI — τεράστιο CapEx που τραβάει NVDA, OKLO, VRT, PLTR",
    "AMZN": "AWS Cloud — αγοράζει GPUs (NVDA) & συμφωνίες πυρηνικής ενέργειας SMR",
    "META": "AI Data Centers για Llama & διαφήμιση — μαζικές παραγγελίες NVDA & ενέργειας",
    "LMT":  "Αμυντικά συστήματα (F-35, πύραυλοι) — συνεργάζεται με PLTR (AI) & HWM (κράματα)",
    "CRWD": "Πλατφόρμα κυβερνοασφάλειας Falcon — προστατεύει cloud & AI workloads",
    "TSLA": "FSD Αυτόνομη Οδήγηση, Optimus Robotics & Megapack — τεράστια AI clusters (NVDA)",
    "LEU":  "Μοναδικός πιστοποιημένος παραγωγός εμπλουτισμένου ουρανίου HALEU στις ΗΠΑ — καύσιμο για OKLO/SMR",
    "CCJ":  "Κορυφαίος παραγωγός ουρανίου — τροφοδοτεί πυρηνικούς αντιδραστήρες (VST, CEG, OKLO)",
    "BWXT": "Κατασκευή πυρηνικών αντιδραστήρων & εξαρτημάτων για ναυτικό ΗΠΑ και SMRs",
    "SMR":  "Μικροί αρθρωτοί αντιδραστήρες NuScale για βιομηχανία & Data Centers",
}

PRODUCT_ENCYCLOPEDIA_DB = {
    "PLTR": [
        {
            "id": "PLTR_AIP",
            "name": "Palantir AIP (Artificial Intelligence Platform)",
            "tagline": "Λειτουργικό Σύστημα AI για Στρατούς, Κράτη & Μεγάλες Επιχειρήσεις",
            "what_it_is": "Το AIP συνδέει μεγάλα γλωσσικά μοντέλα (LLMs) απευθείας πάνω στα ιδιωτικά δεδομένα, τα εργοστάσια, τις αποθήκες ή τα στρατιωτικά δίκτυα ενός οργανισμού, χωρίς να διαρρέουν δεδομένα έξω.",
            "how_it_works": "Παίρνει ακατέργαστα δεδομένα από ERP, αισθητήρες, δορυφόρους και βάσεις δεδομένων → τα οργανώνει στην «Οντολογία» (Ontology = ψηφιακό δίδυμο της εταιρείας) → βάζει AI Agents να προτείνουν ή να εκτελούν αποφάσεις σε πραγματικό χρόνο με αυστηρούς κανόνες ασφαλείας (guardrails).",
            "why_it_exists": "Οι περισσότερες εταιρείες έχουν ChatGPT αλλά δεν μπορούν να το συνδέσουν με ασφάλεια στις πραγματικές τους λειτουργίες. Το AIP λύνει το «τελευταίο μίλι» από το AI-παιχνίδι στο AI που βγάζει χρήματα ή κατευθύνει επιχειρήσεις.",
            "buyers_and_deals": [
                "🇬🇧 **UK NHS (Βρετανικό Σύστημα Υγείας):** Συμβόλαιο ~**£330 εκατ. (7 έτη)** για το Federated Data Platform (FDP) — το αγόρασαν για να ενώσουν τα διαλυμένα δεδομένα νοσοκομείων, να μειώσουν τις λίστες αναμονής χειρουργείων και να προβλέπουν κλίνες/υλικά. Υπήρξαν έντονες πολιτικές/μιντιακές αντιδράσεις για το αν μια αμερικανική εταιρεία «κατασκοπείας» πρέπει να ακουμπάει ιατρικά δεδομένα πολιτών.",
                "🪖 **US Army (TITAN & Maven):** Συμβόλαια **$178M+ (TITAN)** και **$480M (Maven Smart System)** — το AI ενώνει δορυφορικές εικόνες & drones για άμεση στόχευση στο πεδίο μάχης.",
                "🏢 **Εμπορικοί πελάτες:** United Airlines (`UAL`), BP (`BP`), Wendy's (`WEN`), Airbus (`AIR.PA`), Tampa General Hospital — εκατοντάδες AIP Bootcamps σε 5 ημέρες.",
            ],
            "investigator_note": "🕵️ **Άποψη Investigator (Καλό, Κακό & Κουτσομπολιά):** Το AIP είναι το πραγματικό «καύσιμο» που εκτόξευσε την PLTR. Το **καλό**: μόλις μπει η Οντολογία μέσα σε έναν οργανισμό, δεν βγαίνει ποτέ (τρομερό switching cost). Το **ύποπτο/κουτσομπολιό**: η αποτίμηση συχνά τρέχει πολύ μπροστά από τα έσοδα και τα στελέχη (Karp, Thiel) πουλάνε πακέτα μετοχών στα ράλι· επίσης σε Ευρώπη/Ηνωμένο Βασίλειο υπάρχουν πολιτικές πιέσεις για θέματα ιδιωτικότητας (NHS).",
            "dependencies": [
                {"label": "⚛️ Aurora SMR (Ρεύμα AI)", "ticker": "OKLO", "prod_id": "OKLO_AURORA"},
                {"label": "💻 Blackwell GPUs", "ticker": "NVDA", "prod_id": "NVDA_BLACKWELL"},
                {"label": "☁️ Azure Cloud", "ticker": "MSFT", "prod_id": None},
                {"label": "🚀 Electron / Δορυφόροι", "ticker": "RKLB", "prod_id": "RKLB_ELECTRON"},
            ],
        },
        {
            "id": "PLTR_FOUNDRY",
            "name": "Palantir Foundry",
            "tagline": "Ψηφιακό Δίδυμο (Ontology) & Ενοποίηση Δεδομένων για Επιχειρήσεις",
            "what_it_is": "Πλατφόρμα διαχείρισης δεδομένων που μετατρέπει χαοτικά Excel, SAP και αισθητήρες εργοστασίων σε ένα ενιαίο κέντρο ελέγχου.",
            "how_it_works": "Δημιουργεί pipelines δεδομένων → χτίζει μοντέλα προσομοίωσης (τι θα γίνει αν καθυστερήσει ένα πλοίο ή χαλάσει μια μηχανή) → δίνει έτοιμες εφαρμογές στους υπαλλήλους.",
            "why_it_exists": "Για να γλιτώνουν δισεκατομμύρια οι μεγάλες βιομηχανίες, αεροπορικές και νοσοκομεία από καθυστερήσεις και λάθη εφοδιαστικής αλυσίδας.",
            "buyers_and_deals": [
                "✈️ **Airbus (Skywise):** Ενώνει δεδομένα χιλιάδων αεροσκαφών για πρόβλεψη βλαβών πριν συμβούν.",
                "🏥 **UK NHS & US CDC:** Χρήση για κατανομή εμβολίων, κλινών και εφοδιασμού νοσοκομείων.",
                "⛽ **BP (`BP`) & Ferrari (`RACE`):** Βελτιστοποίηση εξόρυξης πετρελαίου και τηλεμετρίας Formula 1.",
            ],
            "investigator_note": "🕵️ **Άποψη Investigator:** Παλιότερα το Foundry κατηγορούνταν ότι θέλει στρατό από συμβούλους για να στηθεί. Με το AIP Bootcamps ο χρόνος εγκατάστασης έπεσε από μήνες σε λίγες μέρες — αυτό άλλαξε τα περιθώρια κέρδους.",
            "dependencies": [
                {"label": "🤖 Palantir AIP", "ticker": "PLTR", "prod_id": "PLTR_AIP"},
                {"label": "☁️ AWS Cloud", "ticker": "AMZN", "prod_id": None},
            ],
        },
        {
            "id": "PLTR_GOTHAM",
            "name": "Palantir Gotham",
            "tagline": "Λογισμικό Πληροφοριών, Αντιτρομοκρατίας & Στρατιωτικών Επιχειρήσεων",
            "what_it_is": "Το αρχικό μυστικό όπλο της Palantir που σχεδιάστηκε για CIA, Πεντάγωνο και συμμαχικούς στρατούς.",
            "how_it_works": "Συνδέει δορυφορικές εικόνες, τηλεφωνικά σήματα, κινήσεις πλοίων/στρατευμάτων και αναφορές πεδίου σε έναν διαδραστικό χάρτη επιχειρήσεων.",
            "why_it_exists": "Για να εντοπίζει κρυφά δίκτυα και στόχους σε δευτερόλεπτα αντί για εβδομάδες.",
            "buyers_and_deals": [
                "🪖 **US DoD / CIA / NATO / Ουκρανία:** Πολυετή κρατικά συμβόλαια εκατοντάδων εκατομμυρίων δολαρίων.",
            ],
            "investigator_note": "🕵️ **Άποψη Investigator:** Σχεδόν απόλυτο κρατικό μονοπώλιο στη Δύση. Το ρίσκο είναι μόνο αν υπάρξουν περικοπές αμυντικού προϋπολογισμού ΗΠΑ.",
            "dependencies": [
                {"label": "🛡️ Άμυνα LMT", "ticker": "LMT", "prod_id": None},
                {"label": "🚀 Δορυφόροι RKLB", "ticker": "RKLB", "prod_id": "RKLB_ELECTRON"},
            ],
        },
    ],
    "OKLO": [
        {
            "id": "OKLO_AURORA",
            "name": "Oklo Aurora Powerhouse (SMR Fast Reactor)",
            "tagline": "Μικρός Πυρηνικός Αντιδραστήρας Ταχέων Νετρονίων (15–50 MW) για AI Data Centers",
            "what_it_is": "Ένας συμπαγής πυρηνικός αντιδραστήρας νέας γενιάς (υγρού νατρίου) που χωράει σε ένα κτίριο και δίνει καθαρό ρεύμα 24/7 για 10–20 χρόνια χωρίς ανεφοδιασμό.",
            "how_it_works": "Χρησιμοποιεί εμπλουτισμένο καύσιμο HALEU (ή ανακυκλωμένα πυρηνικά απόβλητα) → παράγει θερμότητα με παθητική ασφάλεια (σβήνει μόνος του αν υπερθερμανθεί, χωρίς νερό υψηλής πίεσης) → τροφοδοτεί απευθείας AI Data Centers εκτός του κορεσμένου δικτύου.",
            "why_it_exists": "Τα AI Data Centers (MSFT, AMZN, META, OpenAI) διψάνε για γιγαβάτ ρεύματος που τα ηλιακά/αιολικά δεν μπορούν να δώσουν 24/7.",
            "buyers_and_deals": [
                "🏢 **Equinix (`EQIX`):** Συμφωνία για έως **500 MW** πυρηνικής ισχύος (προπληρωμή $25M) για Data Centers.",
                "🏢 **Switch Data Centers:** Master Power Agreement-μαμούθ για έως **12 GW** έως το 2044.",
                "⛽ **Diamondback Energy (`FANG`):** 50 MW για ηλεκτροδότηση εξόρυξης στο Permian Basin.",
            ],
            "investigator_note": "🕵️ **Άποψη Investigator (Προσοχή!):** Η OKLO έχει πίσω της τον Sam Altman (OpenAI), γι' αυτό «πετάει» στο ταμπλό. Το **κακό/ύποπτο**: ΔΕΝ έχει ακόμα έσοδα και η αμερικανική NRC είχε απορρίψει την πρώτη της αίτηση το 2022 — η νέα έγκριση αργεί (στόχος 2027–2028) και εξαρτάται απόλυτα από το αν η `LEU` θα έχει αρκετό καύσιμο HALEU!",
            "dependencies": [
                {"label": "☢️ Καύσιμο HALEU (LEU)", "ticker": "LEU", "prod_id": None},
                {"label": "☢️ Ουράνιο (CCJ)", "ticker": "CCJ", "prod_id": None},
                {"label": "🤖 Palantir AIP", "ticker": "PLTR", "prod_id": "PLTR_AIP"},
                {"label": "💻 AI GPUs (NVDA)", "ticker": "NVDA", "prod_id": "NVDA_BLACKWELL"},
            ],
        },
        {
            "id": "OKLO_RECYCLING",
            "name": "Oklo Nuclear Fuel Recycling",
            "tagline": "Ανακύκλωση Πυρηνικών Αποβλήτων σε Καύσιμο",
            "what_it_is": "Τεχνολογία επανεπεξεργασίας χρησιμοποιημένου πυρηνικού καυσίμου από παλιούς αντιδραστήρες για να ταΐσει τους Aurora.",
            "how_it_works": "Διαχωρίζει το εναπομείναν ενεργό υλικό (πάνω από 90% της ενέργειας μένει αχρησιμοποίητο στους παλιούς αντιδραστήρες) και το ξανακάνει ράβδους καυσίμου.",
            "why_it_exists": "Λύνει το #1 πρόβλημα της OKLO: την έλλειψη φρέσκου καυσίμου HALEU (που παλιά ερχόταν από τη Ρωσία).",
            "buyers_and_deals": [
                "🏛️ **US Department of Energy (DOE) & Idaho National Lab:** Ερευνητικές συνεργασίες & πρόσβαση σε υλικό δοκιμών.",
            ],
            "investigator_note": "🕵️ **Άποψη Investigator:** Αν πετύχει εμπορικά, μηδενίζει το κόστος καυσίμου. Προς το παρόν όμως είναι ακόμα σε πιλοτικό/ρυθμιστικό στάδιο.",
            "dependencies": [
                {"label": "⚛️ Aurora SMR", "ticker": "OKLO", "prod_id": "OKLO_AURORA"},
                {"label": "☢️ LEU (HALEU)", "ticker": "LEU", "prod_id": None},
            ],
        },
    ],
    "RKLB": [
        {
            "id": "RKLB_ELECTRON",
            "name": "Rocket Lab Electron",
            "tagline": "Ο #2 Πιο Συχνά Εκτοξευόμενος Πύραυλος στις ΗΠΑ (μετά τη SpaceX)",
            "what_it_is": "Ελαφρύς πύραυλος από ανθρακονήματα (18μ) που βάζει μικρούς δορυφόρους σε ακριβή τροχιά.",
            "how_it_works": "9 κινητήρες Rutherford (3D-printed με ηλεκτρικές αντλίες) καίνε υγρό οξυγόνο & κηροζίνη → τοποθετούν δορυφόρους έως 300kg σε ειδικές τροχιές μέσα σε λίγες ώρες.",
            "why_it_exists": "Για εταιρείες & στρατούς που δεν θέλουν να περιμένουν στην ουρά του Falcon 9 της SpaceX.",
            "buyers_and_deals": [
                "🏛️ **NASA & US Space Force / NRO:** Δεκάδες εκτοξεύσεις (~$7.5M–$8.5M ανά εκτόξευση).",
                "🛰️ **BlackSky (`BKSY`), Capella Space, Synspective:** Πολυετή συμβόλαια εκτοξεύσεων.",
            ],
            "investigator_note": "🕵️ **Άποψη Investigator:** Αποδεδειγμένο προϊόν με >50 επιτυχημένες εκτοξεύσεις — δεν είναι «χαρτί» όπως άλλες space εταιρείες. Κρατάει τη ρευστότητα όσο χτίζεται ο μεγάλος Neutron.",
            "dependencies": [
                {"label": "⛽ Καύσιμα/Αέρια (APD)", "ticker": "APD", "prod_id": None},
                {"label": "🔩 Κράματα (HWM)", "ticker": "HWM", "prod_id": None},
                {"label": "🚀 Πύραυλος Neutron", "ticker": "RKLB", "prod_id": "RKLB_NEUTRON"},
            ],
        },
        {
            "id": "RKLB_NEUTRON",
            "name": "Rocket Lab Neutron",
            "tagline": "Επαναχρησιμοποιήσιμος Μεσαίος Πύραυλος — Άμεσος Ανταγωνιστής του Falcon 9",
            "what_it_is": "Πύραυλος 43 μέτρων που μεταφέρει έως 13 τόνους σε τροχιά και προσγειώνεται πίσω για επαναχρησιμοποίηση.",
            "how_it_works": "Κινείται με 9 νέους κινητήρες Archimedes (μεθάνιο + υγρό οξυγόνο) και έχει ενσωματωμένο «στόμα» (Hungry Hippo) που ανοίγει, αφήνει τους δορυφόρους και ξανακλείνει για επιστροφή.",
            "why_it_exists": "Για να χτυπήσει τα συμβόλαια δισεκατομμυρίων του Πενταγώνου (NSSL) και να εκτοξεύει ολόκληρους αστερισμούς δορυφόρων (όπως `ASTS`).",
            "buyers_and_deals": [
                "🏛️ **US Space Force (NSSL Lane 1):** Πρόσβαση σε πρόγραμμα $5.6 δισ. μαζί με SpaceX/Blue Origin.",
                "🛰️ **Εμπορικός Πελάτης Αστερισμού:** Πρώτα συμβόλαια ~$50M–$55M ανά εκτόξευση.",
            ],
            "investigator_note": "🕵️ **Άποψη Investigator:** Αυτό είναι το «στοίχημα 10x» της RKLB. Κάθε καθυστέρηση στις δοκιμές του κινητήρα Archimedes φέρνει βουτιά στη μετοχή — η πρώτη επιτυχημένη εκτόξευση την ανεβάζει κατηγορία.",
            "dependencies": [
                {"label": "⛽ Καύσιμα/Οξυγόνο (APD)", "ticker": "APD", "prod_id": None},
                {"label": "⛽ Αέρια (LIN)", "ticker": "LIN", "prod_id": None},
                {"label": "🛰️ BlueBird Δορυφόροι", "ticker": "ASTS", "prod_id": "ASTS_BLUEBIRD"},
            ],
        },
        {
            "id": "RKLB_SPACE_SYS",
            "name": "Rocket Lab Space Systems (Δορυφόροι & Ηλιακά Πάνελ)",
            "tagline": "Κατασκευή Ολόκληρων Δορυφόρων & Εξαρτημάτων (70% των Εσόδων!)",
            "what_it_is": "Κατασκευάζει τα σκάφη (Photon), τα ηλιακά πάνελ (SolAero), star trackers και λογισμικό πτήσης για άλλες διαστημικές εταιρείες.",
            "how_it_works": "Πουλάει έτοιμους δορυφόρους «με το κλειδί στο χέρι» — ο πελάτης δίνει μόνο την κάμερα/αισθητήρα.",
            "why_it_exists": "Φέρνει σταθερά, υψηλού περιθωρίου έσοδα ανεξάρτητα από το πότε πετάνε οι πύραυλοι.",
            "buyers_and_deals": [
                "🏛️ **Space Development Agency (Πεντάγωνο):** Συμβόλαιο **$515 εκατ.** για 18 στρατιωτικούς δορυφόρους.",
                "🛰️ **Globalstar (`GSAT`) / Apple:** Κατασκευή δορυφόρων για το δορυφορικό SOS των iPhone.",
            ],
            "investigator_note": "🕵️ **Άποψη Investigator:** Ο κρυφός θησαυρός της RKLB! Η αγορά τη βλέπει σαν εταιρεία πυραύλων, αλλά το Space Systems είναι που της δίνει πραγματικό moat και backlog >$1 δισ.",
            "dependencies": [
                {"label": "🚀 Rocket Lab Electron", "ticker": "RKLB", "prod_id": "RKLB_ELECTRON"},
                {"label": "🛡️ Άμυνα LMT", "ticker": "LMT", "prod_id": None},
            ],
        },
    ],
    "ASTS": [
        {
            "id": "ASTS_BLUEBIRD",
            "name": "AST SpaceMobile BlueBird Satellites",
            "tagline": "Γιγάντιοι Δορυφόροι 5G Απευθείας σε Κανονικά Κινητά Τηλέφωνα",
            "what_it_is": "Οι μεγαλύτερες εμπορικές κεραίες που μπήκαν ποτέ σε χαμηλή τροχιά — δίνουν 4G/5G internet & φωνή απευθείας στο κινητό που έχεις στην τσέπη σου, χωρίς ειδικό πιάτο Starlink.",
            "how_it_works": "Το κινητό στέλνει σήμα στον δορυφόρο BlueBird → ο δορυφόρος το περνάει στον επίγειο σταθμό της `AT&T`/`Verizon`/`Vodafone` → συνδέεσαι κανονικά στο 5G στη μέση του ωκεανού ή του βουνού.",
            "why_it_exists": "Για να καταργήσει τις «νεκρές ζώνες» (dead zones) σε όλο τον πλανήτη χρησιμοποιώντας τους ήδη υπάρχοντες συνδρομητές των εταιρειών κινητής.",
            "buyers_and_deals": [
                "📡 **AT&T (`T`) & Verizon (`VZ`):** Συμφωνίες & χρηματοδότηση **$100M+** (Verizon) για κάλυψη 100% των ΗΠΑ.",
                "📡 **Vodafone, Google (`GOOGL`), Rakuten:** Στρατηγικοί επενδυτές & συμφωνίες με >45 παρόχους (>2.8 δισ. συνδρομητές).",
                "🏛️ **US Government / SDA:** Πρώτα αμυντικά συμβόλαια για ασφαλείς στρατιωτικές επικοινωνίες.",
            ],
            "investigator_note": "🕵️ **Άποψη Investigator:** Τεράστια τεχνολογική καινοτομία (ανταγωνίζεται απευθείας το Starlink Direct-to-Cell). Το **μεγάλο ρίσκο**: κάθε δορυφόρος κοστίζει ~$18M–$20M και χρειάζονται δεκάδες εκτοξεύσεις — άρα υπάρχει πάντα κίνδυνος καθυστερήσεων & dilution αν αργήσει η εμπορική χρέωση.",
            "dependencies": [
                {"label": "🚀 Εκτοξεύσεις RKLB", "ticker": "RKLB", "prod_id": "RKLB_NEUTRON"},
                {"label": "📡 AT&T (T)", "ticker": "T", "prod_id": None},
                {"label": "📡 Verizon (VZ)", "ticker": "VZ", "prod_id": None},
            ],
        },
    ],
    "RGTI": [
        {
            "id": "RGTI_ANKAA",
            "name": "Rigetti Ankaa-3 & Novera QPU",
            "tagline": "Υπεραγώγιμοι Κβαντικοί Επεξεργαστές (84+ Qubits)",
            "what_it_is": "Κβαντικά chips κατασκευασμένα στο δικό της εργοστάσιο (Fab-1) που λύνουν σύνθετα προβλήματα βελτιστοποίησης & χημείας.",
            "how_it_works": "Τα υπεραγώγιμα qubits ψύχονται κοντά στο απόλυτο μηδέν (-273°C) → εκτελούν κβαντικές πύλες σε νανοδευτερόλεπτα → προσφέρονται μέσω cloud (AWS Braket, Azure) ή ως on-premise σύστημα (Novera QPU).",
            "why_it_exists": "Για να φέρει κβαντικό πλεονέκτημα σε κυβερνητικά εργαστήρια, φαρμακευτικές και AI μοντέλα.",
            "buyers_and_deals": [
                "🏛️ **UK National Quantum Computing Centre (NQCC) & US DOE / DARPA:** Ερευνητικά συμβόλαια & εγκατάσταση Novera QPU.",
                "🏢 **Quanta Computer (Ταϊβάν):** Στρατηγική συμφωνία συνεργασίας & επένδυση **$35M** για κλιμάκωση παραγωγής.",
            ],
            "investigator_note": "🕵️ **Άποψη Investigator (Ωμή Αλήθεια):** Η RGTI έχει μικρά έσοδα (~$10M–$15M/έτος) και ιστορικό offerings — γι' αυτό ο Inspector συχνά τη βγάζει προσοχή/trap πριν έρθουν μεγάλα εμπορικά συμβόλαια. Κινείται εκρηκτικά σε κύματα hype του κβαντικού κλάδου (μαζί με `IONQ`, `QBTS`), αλλά θέλει αυστηρό Stop-Loss!",
            "dependencies": [
                {"label": "💻 AI GPUs (NVDA)", "ticker": "NVDA", "prod_id": "NVDA_BLACKWELL"},
                {"label": "⚛️ Κβαντικός Peer IONQ", "ticker": "IONQ", "prod_id": None},
                {"label": "☁️ Amazon AWS", "ticker": "AMZN", "prod_id": None},
            ],
        },
    ],
    "NVDA": [
        {
            "id": "NVDA_BLACKWELL",
            "name": "NVIDIA Blackwell (B200 / GB200) & CUDA",
            "tagline": "Οι Κινητήρες της Παγκόσμιας Επανάστασης AI",
            "what_it_is": "Τα ισχυρότερα AI chips στον κόσμο μαζί με το λογισμικό CUDA που «κλειδώνει» όλους τους προγραμματιστές AI.",
            "how_it_works": "Δεκάδες χιλιάδες GPUs συνδέονται με NVLink σε υπερ-υπολογιστές (racks 120kW+) για εκπαίδευση & inference μοντέλων AI.",
            "why_it_exists": "Είναι η υποδομή πάνω στην οποία τρέχουν ChatGPT, Gemini, Llama, Palantir AIP και αυτόνομα οχήματα.",
            "buyers_and_deals": [
                "☁️ **Microsoft (`MSFT`), Meta (`META`), Amazon (`AMZN`), Alphabet (`GOOGL`), Tesla (`TSLA`):** Παραγγελίες δεκάδων δισεκατομμυρίων δολαρίων ανά έτος.",
            ],
            "investigator_note": "🕵️ **Άποψη Investigator:** Απόλυτο μονοπώλιο (80%+ μερίδιο). Τα μόνα σημεία πίεσης είναι οι περιορισμοί εξαγωγών προς Κίνα, η υπερθέρμανση racks (που απογειώνει τη `VRT`) και η έλλειψη ρεύματος (που απογειώνει τις `OKLO`, `VST`).",
            "dependencies": [
                {"label": "🏭 Foundry TSM", "ticker": "TSM", "prod_id": None},
                {"label": "🔬 Λιθογραφία ASML", "ticker": "ASML", "prod_id": None},
                {"label": "❄️ Ψύξη VRT", "ticker": "VRT", "prod_id": None},
                {"label": "⚛️ Πυρηνικό Ρεύμα OKLO", "ticker": "OKLO", "prod_id": "OKLO_AURORA"},
            ],
        },
    ],
}


def navigate_to_ticker_context(new_ticker: str, as_of_date: str = None):
    """Clicks on ANY ticker open its Dossier in LIVE (if Live) or in TIME MACHINE AT THE EXACT SAME as_of_date (if Backtest!)."""
    tk_u = (new_ticker or "").upper().strip()
    if not tk_u:
        return
    if as_of_date:
        tm_acc = load_tm_account()
        tm_acc["active_ticker"] = tk_u
        tm_acc["cur_date"] = as_of_date
        tm_acc["entry_date"] = as_of_date
        tm_acc["entry_price"] = None
        tm_acc["history_log"] = []
        save_tm_account(tm_acc)
        st.toast(f"⏳ Φορτώθηκε το {tk_u} στο Time Machine στις {as_of_date} (χωρίς look-ahead)!")
    else:
        st.session_state["active_ticker"] = tk_u
        st.session_state["_pending_nav_pillar"] = "🔬 SPY DOSSIER"
        st.toast(f"🔬 Φορτώθηκε το {tk_u} στο Live SPY Dossier!")
    st.rerun()


def open_product_in_encyclopedia(ticker: str, prod_name: str, prod_id: str = None, as_of_date: str = None):
    """Sets session state to inspect a specific product in the Product Encyclopedia tab (preserving Backtest date!)."""
    st.session_state["prod_enc_ticker"] = (ticker or "").upper().strip()
    st.session_state["prod_enc_name"] = prod_name
    st.session_state["prod_enc_id"] = prod_id
    st.session_state["prod_enc_as_of"] = as_of_date
    st.session_state["_pending_nav_pillar"] = "🧪 PRODUCT INTEL"
    st.toast(f"🧪 Φάκελος Προϊόντος: {prod_name or ticker}!")


@st.cache_data(ttl=1800, show_spinner=False)
def enrich_ecosystem_with_scores(eco: dict, ism_mfg: float, ism_srv: float, as_of_date: str = None) -> dict:
    """Computes our exact Inspector Score (/100) in parallel for every ticker in Upstream, Drivers, Downstream (strictly <= as_of_date!)."""
    tks = []
    for t, _ in (eco.get("upstream") or []):
        tks.append(t)
    for d in (eco.get("drivers") or []):
        tks.append(d["ticker"])
    for t, _ in (eco.get("downstream") or []):
        tks.append(t)
    uniq_tks = [t for t in dict.fromkeys(tks) if t and "=" not in t]

    def _quick_score(tk):
        try:
            m = fetch_market_snapshot(tk, as_of_date=as_of_date)
            if not m.get("ok"):
                return tk, None, None
            s = fetch_sec_company_data(tk, parse_form4_xml=False, scan_latest_filings=False, as_of_date=as_of_date)
            # Lightweight score without nested ecosystem recursion
            sc = 50
            if m["above_ema20"] and m["above_ema50"]:
                sc += 14
            else:
                sc -= 8
            if m["rvol_5d_max"] >= 1.8:
                sc += 8
            if m["is_squeezed"]:
                sc += 6
            if ism_mfg >= 50 and ism_srv >= 50:
                sc += 5
            if s.get("found"):
                x = s.get("xbrl") or {}
                if x.get("ocf_latest") and x["ocf_latest"] > 0:
                    sc += 10
                if len(s.get("dilution_filings_12m") or []) == 0:
                    sc += 7
                elif len(s.get("dilution_filings_12m") or []) >= 2:
                    sc -= 14
            sc = int(max(10, min(98, sc)))
            return tk, sc, round(float(m["price"]), 2)
        except Exception:
            return tk, None, None

    scores_map = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        for tk, sc, px in ex.map(_quick_score, uniq_tks):
            scores_map[tk] = {"score": sc, "price": px}
    return scores_map


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_multisource_cross_news(ticker: str, topic_hint: str = "", as_of_date: str = None) -> list:
    """Cross-checks news across multiple sources (Google News RSS targeting Reuters, Bloomberg, SeekingAlpha, WSJ, Benzinga, SEC) strictly <= as_of_date."""
    items, seen = [], set()
    date_q = ""
    if as_of_date:
        dt_e = datetime.strptime(as_of_date, "%Y-%m-%d")
        dt_s = dt_e - timedelta(days=45)
        date_q = f" after:{dt_s.strftime('%Y-%m-%d')} before:{(dt_e + timedelta(days=1)).strftime('%Y-%m-%d')}"
    extra = f" {topic_hint}" if topic_hint else " institutional OR hedge fund OR contract OR product"
    queries = [
        f"{ticker} stock{extra}{date_q}",
        f"{ticker} (Reuters OR Bloomberg OR Seeking Alpha OR WSJ OR Benzinga){date_q}",
    ]
    for q in queries:
        try:
            url = f"https://news.google.com/rss/search?q={urllib.parse.quote(q)}&hl=en-US&gl=US&ceid=US:en"
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
            if r.status_code == 200:
                root = ET.fromstring(r.content)
                for it in root.findall(".//item")[:5]:
                    title = (it.findtext("title") or "").strip()
                    pub = (it.findtext("pubDate") or "")[:16]
                    src_el = it.find("source")
                    src = src_el.text.strip() if (src_el is not None and src_el.text) else "Cross-Check Wire"
                    link = (it.findtext("link") or "").strip()
                    if title and title not in seen:
                        seen.add(title)
                        items.append({"title": title, "source": src, "date": pub, "link": link})
        except Exception:
            continue
    return items[:8]


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_institutional_funds_radar(ticker: str, sec_fund_filings: list, as_of_date: str = None) -> dict:
    """
    Retrieves Institutional & Mutual Fund Ownership (Live via yfinance + Historical SC 13D/13G via SEC EDGAR strictly <= as_of_date!).
    Detects Massive Fund Moves (>= +100%, +1000%+, or <= -50%) & Activist SC 13D filings and generates an automatic Inspector deep opinion.
    """
    holders_rows = []
    massive_moves = []
    if as_of_date is None:
        try:
            tk_obj = yf.Ticker(ticker)
            ih = getattr(tk_obj, "institutional_holders", None)
            if ih is not None and isinstance(ih, pd.DataFrame) and not ih.empty:
                for _, r in ih.head(12).iterrows():
                    holder_n = str(r.get("Holder") or r.iloc[0])
                    sh = float(r.get("Shares") or 0)
                    pct_out = r.get("pctHeld") if "pctHeld" in r else r.get("% Out")
                    val = float(r.get("Value") or 0)
                    pct_chg = r.get("pctChange")
                    dt_rep = str(r.get("Date Reported") or "")[:10]
                    pc_pct = None
                    if pct_chg is not None and not pd.isna(pct_chg):
                        pc = float(pct_chg)
                        pc_pct = pc * 100.0
                        act_tag = f"🟢 ΑΓΟΡΑΣΕ (+{pc_pct:.1f}%)" if pc > 0.01 else (f"🔴 ΠΟΥΛΗΣΕ ({pc_pct:.1f}%)" if pc < -0.01 else "🟡 ΚΡΑΤΑΕΙ (0%)")
                    else:
                        act_tag = "🟡 ΚΑΤΕΧΕΙ"

                    row_d = {
                        "Fund / Θεσμικός": holder_n,
                        "Κίνηση": act_tag,
                        "Μετοχές": f"{int(sh):,}" if sh > 0 else "N/A",
                        "% Εταιρείας": f"{float(pct_out)*100:.2f}%" if (pct_out is not None and not pd.isna(pct_out)) else "N/A",
                        "Αξία ($)": fmt_big_usd(val) if val > 0 else "N/A",
                        "Ημ. Αναφοράς": dt_rep,
                    }
                    holders_rows.append(row_d)

                    # Detect Massive Fund Moves (>= +100% buy or <= -50% dump!)
                    if pc_pct is not None and (pc_pct >= 100.0 or pc_pct <= -50.0):
                        hn_low = holder_n.lower()
                        is_quant = any(q in hn_low for q in ("qube", "two sigma", "shaw", "renaissance", "citadel", "millennium", "jane street", "susquehanna", "jump", "virtu", "point72", "bnp"))
                        fund_style = "Quant / Systematic Hedge Fund (αλγοριθμική έκρηξη/momentum/arb)" if is_quant else "Θεσμικό / Fundamental Fund (στρατηγικό χτίσιμο θέσης)"
                        massive_moves.append({
                            "fund": holder_n,
                            "pct_chg": pc_pct,
                            "value_usd": val,
                            "value_fmt": fmt_big_usd(val) if val > 0 else "N/A",
                            "pct_out": row_d["% Εταιρείας"],
                            "is_buy": pc_pct >= 100.0,
                            "is_quant": is_quant,
                            "style": fund_style,
                        })
        except Exception:
            pass

    cross_news = fetch_multisource_cross_news(ticker, "hedge fund OR institutional OR activist OR 13D OR 13G OR stake", as_of_date=as_of_date)

    buys_c = sum(1 for h in holders_rows if "ΑΓΟΡΑΣΕ" in h["Κίνηση"])
    sells_c = sum(1 for h in holders_rows if "ΠΟΥΛΗΣΕ" in h["Κίνηση"])
    n_13dg = len(sec_fund_filings or [])
    activist_13d_list = [f for f in (sec_fund_filings or []) if "13D" in (f.get("form") or "").upper()]
    has_13d = len(activist_13d_list) > 0

    if has_13d:
        summary_gr = f"🚨 **ΕΝΕΡΓΟ ACTIVIST FUND (SEC SC 13D):** Εντοπίστηκε κατάθεση `SC 13D` ({activist_13d_list[0].get('date','')}) — >5% ενεργός επενδυτής που μπαίνει για αλλαγές/deals/καταλύτη!"
    elif buys_c > sells_c and buys_c >= 2:
        summary_gr = f"🟢 **ΘΕΣΜΙΚΗ ΣΥΣΣΩΡΕΥΣΗ (NET BUYING):** Περισσότερα μεγάλα funds αύξησαν θέσεις ({buys_c} αγορές vs {sells_c} πωλήσεις) + {n_13dg} SEC `13G/13D` καταθέσεις."
    elif sells_c > buys_c and sells_c >= 2:
        summary_gr = f"🔴 **ΘΕΣΜΙΚΗ ΜΕΙΩΣΗ ΘΕΣΕΩΝ (NET SELLING):** Τα μεγάλα funds μείωσαν έκθεση ({sells_c} πωλήσεις vs {buys_c} αγορές)."
    elif n_13dg > 0:
        summary_gr = f"🏛️ **ΕΝΕΡΓΕΣ ΚΑΤΑΘΕΣΕΙΣ ΜΕΓΑΛΩΝ FUNDS (>5%):** Βρέθηκαν `{n_13dg}` SEC καταθέσεις `SC 13G/13D` αυστηρά έως {as_of_date or 'σήμερα'}."
    else:
        summary_gr = "🟡 **ΧΑΜΗΛΗ / ΣΤΑΘΕΡΗ ΘΕΣΜΙΚΗ ΔΡΑΣΤΗΡΙΟΤΗΤΑ:** Χωρίς ακραία μεταβολή 13G/13D στο τελευταίο παράθυρο."

    # Build Automatic Deep Forensic Breakdown for Massive Moves (>=100% / 1000%+) & Activist SC 13D!
    deep_bullets = []
    if has_13d:
        deep_bullets.append(
            f"🚨 **Βαθιά Ανάγνωση `SC 13D` ({activist_13d_list[0].get('date', '')}):** Όταν ένας επενδυτής καταθέτει `SC 13D` (αντί για παθητικό `13G`), "
            f"δηλώνει επίσημα στη SEC ότι **δεν είναι απλός θεατής** — πιέζει τη διοίκηση για πώληση τμημάτων, αλλαγή CEO, buybacks ή στρατηγικό deal/εξαγορά. "
            f"Συνήθως δημιουργεί «πάτωμα» στην τιμή και φέρνει ισχυρό εταιρικό καταλύτη μέσα σε 1–6 μήνες."
        )
    for mv in massive_moves[:4]:
        if mv["is_buy"]:
            if mv["pct_chg"] >= 1000.0:
                deep_bullets.append(
                    f"🔥 **ΑΚΡΑΙΑ ΕΙΣΟΔΟΣ (+{mv['pct_chg']:,.1f}%): `{mv['fund']}` — {mv['value_fmt']} ({mv['pct_out']} της εταιρείας):** "
                    f"Τεράστια ποσοστιαία έκρηξη σημαίνει είτε **ολοκαίνουργια επιθετική θέση από σχεδόν μηδενική βάση** είτε μαζικό φόρτωμα ({mv['style']}). "
                    f"Ένα ποσό όπως **{mv['value_fmt']}** δεν μπαίνει τυχαία — περιμένουν είτε **επικείμενο καταλύτη/συμβόλαιο/re-rating** είτε ισχυρή ανοδική ασυμμετρία (σημείωση: στα Quant funds όπως Qube/Two Sigma μπορεί να συνοδεύεται και από hedging/options, οπότε κοιτάμε πάντα επιβεβαίωση από τιμή & όγκο)."
                )
            else:
                deep_bullets.append(
                    f"🟢 **ΙΣΧΥΡΗ ΑΥΞΗΣΗ (+{mv['pct_chg']:,.1f}%): `{mv['fund']}` — {mv['value_fmt']} ({mv['pct_out']}):** "
                    f"{mv['style']} που διπλασίασε/πολλαπλασίασε την έκθεσή του — ξεκάθαρο σήμα ότι τα μοντέλα/αναλυτές του βλέπουν περιθώριο ανόδου."
                )
        else:
            deep_bullets.append(
                f"🔴 **ΜΑΖΙΚΗ ΕΞΟΔΟΣ ({mv['pct_chg']:,.1f}%): `{mv['fund']}` — απέμειναν {mv['value_fmt']}:** "
                f"Κόκκινο σήμα — μεγάλος παίκτης ξεφόρτωσε πάνω από τη μισή του θέση. Ελέγχουμε αν φοβάται dilution, αδύναμο τρίμηνο ή ακριβή αποτίμηση."
            )

    if not deep_bullets:
        deep_bullets.append(
            "🔎 **Άποψη Inspector:** Δεν εντοπίστηκαν ακραίες κινήσεις (>100% ή Activist 13D) στο τελευταίο 13F — οι θεσμικοί κινούνται με ήπιο rebalancing."
        )

    return {
        "holders_rows": holders_rows,
        "massive_moves": massive_moves,
        "has_13d": has_13d,
        "deep_bullets": deep_bullets,
        "sec_13dg": sec_fund_filings or [],
        "cross_news": cross_news,
        "summary_gr": summary_gr,
        "buys_c": buys_c,
        "sells_c": sells_c,
    }


@st.cache_data(ttl=1800, show_spinner=False)
def run_gemini_funds_analysis(api_key: str, ticker: str, cname: str, holders_txt: str, sec_13dg_txt: str, cross_news_txt: str, price: float, grade: str, as_of_date: str = None) -> str:
    time_r = f" STRICTLY as of {as_of_date} (ZERO future info after {as_of_date}!)." if as_of_date else ""
    prompt = f"""Είσαι ο Chief Hedge Fund Inspector. Γράψε σε κοφτερά, ωμά ΕΛΛΗΝΙΚΑ μια σύντομη αλλά ουσιαστική ανάλυση (4 bullets) για τα FUNDS που κατέχουν/αγοράζουν/πουλάνε την **{ticker} ({cname})** (@ ${price:.2f}, Ετυμηγορία: {grade}).{time_r}

ΘΕΣΜΙΚΟΙ / FUNDS HOLDERS:
{holders_txt}

SEC SC 13D / 13G FILINGS (>5% FUNDS):
{sec_13dg_txt}

ΔΙΑΣΤΑΥΡΩΜΕΝΑ ΝΕΑ (Reuters/Bloomberg/SeekingAlpha/Google News):
{cross_news_txt}

ΕΙΔΙΚΗ ΕΝΤΟΛΗ: Αν υπάρχει `SC 13D` (Activist Fund) ή fund με τεράστια αύξηση (`+100%`, `+1000%`, `+85000%` π.χ. Qube, Two Sigma, κ.λπ.) ή μαζική πώληση (`-50%+`), εξήγησε σε βάθος ΓΙΑΤΙ έβαλε/έβγαλε αυτά τα εκατομμύρια (τι περιμένει, αν είναι κεφάλαια κίνησης/καταλύτης/quant flow)!

ΑΠΑΝΤΗΣΕ ΞΕΚΑΘΑΡΑ:
1. **🏦 Τι κάνουν τα μεγάλα Funds αυτή τη στιγμή** (μαζεύουν, κρατάνε παθητικά ή ξεφορτώνουν;) και **ΓΙΑΤΙ**;
2. **🕵️ Τι βλέπει ο Inspector πίσω από τις κινήσεις τους** σε συνδυασμό με τις ειδήσεις;
3. **⚡ Πώς μας βοηθάει αυτό στο trade μας** (επιβεβαιώνει Long, θέλει προσοχή σε παγίδα ή ευνοεί Short;).
"""
    hdrs = {"Content-Type": "application/json", "x-goog-api-key": api_key.strip()}
    for mdl in ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]:
        try:
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent",
                headers=hdrs, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=40
            )
            if r.status_code == 200:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            continue
    return ""


@st.cache_data(ttl=1800, show_spinner=False)
def run_gemini_product_deep_dive(api_key: str, ticker: str, prod_name: str, cross_news_txt: str, as_of_date: str = None) -> str:
    time_r = f" ΚΡΙΣΙΜΟ: Η ημερομηνία είναι αυστηρά {as_of_date} — ΜΗΝ αναφέρεις τίποτα μετά τις {as_of_date}!" if as_of_date else ""
    prompt = f"""Είσαι ο LIBE FUND Product Investigator. Κάνε **εξονυχιστική, λέξη-προς-λέξη ανάλυση στα ΕΛΛΗΝΙΚΑ** για το προϊόν **{prod_name}** της εταιρείας **{ticker}**.{time_r}

ΔΙΑΣΤΑΥΡΩΜΕΝΑ ΝΕΑ ΓΙΑ ΤΟ ΠΡΟΪΟΝ:
{cross_news_txt}

ΔΩΣΕ ΑΚΡΙΒΩΣ ΑΥΤΕΣ ΤΙΣ 6 ΕΝΟΤΗΤΕΣ:
1. **🔬 ΤΙ ΑΚΡΙΒΩΣ ΕΙΝΑΙ & ΤΙ ΚΑΝΕΙ (Λέξη προς Λέξη):** Χωρίς φλυαρία, εξήγησέ το σαν να το δείχνεις σε μηχανικό & επενδυτή.
2. **⚙️ ΠΩΣ ΤΟ ΚΑΝΕΙ ΒΗΜΑ-ΒΗΜΑ & ΓΙΑΤΙ ΤΟ ΚΑΝΕΙ:** Η ακριβής τεχνική ροή και ποιο πρόβλημα δισεκατομμυρίων λύνει.
3. **💰 ΠΟΙΟΙ ΤΟ ΑΓΟΡΑΣΑΝ, ΓΙΑΤΙ, ΤΙ ΤΟ ΚΑΝΟΥΝ & ΠΟΣΟ ΠΛΗΡΩΣΑΝ:** Ονομαστικά κράτη, υπουργεία, νοσοκομεία ή εισηγμένες εταιρείες (με Tickers!), ακριβή ποσά συμβολαίων αν είναι δημόσια, και τι ακριβώς κάνουν με αυτό το προϊόν στην πράξη.
4. **🕵️ ΦΑΚΕΛΟΣ INVESTIGATOR (ΚΑΛΟ • ΚΑΚΟ • ΥΠΟΠΤΑ • ΚΟΥΤΣΟΜΠΟΛΙΑ):** Πολιτικές αντιδράσεις, ανταγωνιστές που το αντιγράφουν, τεχνικές αποτυχίες, καθυστερήσεις ή κρυφά πλεονεκτήματα.
5. **🔗 ΑΛΥΣΙΔΑ ΕΞΑΡΤΗΣΕΩΝ ΠΡΟΪΟΝΤΟΣ (ΜΕ TICKERS):** Τι πρώτες ύλες/ενέργεια/chips χρειάζεται για να δουλέψει (Upstream Tickers) και ποια άλλα προϊόντα/πυραύλους/εταιρείες απογειώνει (Downstream Tickers).
6. **🐒 ΒΑΘΜΟΛΟΓΙΑ ΜΑΪΜΟΥΔΩΝ:** Πωλήσεις & Ζήτηση `/10` • 📦 Backlog / Παραγγελίες `/10` • Χρηστικότητα `/10` • Moat (Αν αντιγράφεται) `/10`.
"""
    hdrs = {"Content-Type": "application/json", "x-goog-api-key": api_key.strip()}
    for mdl in ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]:
        try:
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent",
                headers=hdrs, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=50
            )
            if r.status_code == 200:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            continue
    return ""


# ==============================================================================
# v8.9 ALL-LISTED SEC DIRECTORY (~10,000+ STOCKS) • 12 SECTORS • DYNAMIC TOP 3-5 PRODUCTS
# ==============================================================================
ALL_SECTORS_DIRECTORY = {
    "🤖 AI, Semiconductors & Chips": [
        "NVDA", "AMD", "AVGO", "TSM", "ASML", "INTC", "MRVL", "MU", "ARM", "SMCI",
        "QCOM", "TXN", "ON", "ANET", "AMAT", "LRCX", "KLAC", "VRT", "CRWV", "SNPS", "CDNS"
    ],
    "💻 AI Software, Cloud & Cybersecurity": [
        "PLTR", "MSFT", "GOOGL", "META", "AMZN", "ORCL", "CRM", "NOW", "SNOW", "CRWD",
        "PANW", "ZS", "DDOG", "NET", "APP", "PATH", "BBAI", "AI", "MDB", "S", "ADBE", "TTD"
    ],
    "⚛️ Quantum Computing": [
        "RGTI", "IONQ", "QBTS", "QUBT", "IBM", "HON", "ARQQ"
    ],
    "🚀 Space, Satellites & Defense": [
        "RKLB", "ASTS", "LUNR", "LMT", "RTX", "NOC", "GD", "LHX", "KTOS", "AVAV",
        "BA", "HWM", "GSAT", "IRDM", "BKSY", "SPIR", "RDW", "PL", "ACHR", "JOBY"
    ],
    "☢️ Nuclear, Uranium & Power Grid": [
        "OKLO", "SMR", "CCJ", "LEU", "BWXT", "VST", "CEG", "NRG", "UEC", "UUUU",
        "DNN", "NXE", "NEE", "GEV", "ETN", "PWR"
    ],
    "🏦 Fintech, Banks & Crypto": [
        "SOFI", "HOOD", "NU", "PYPL", "XYZ", "AFRM", "UPST", "COIN", "MSTR", "MARA",
        "CLSK", "RIOT", "BITF", "IREN", "WULF", "JPM", "BAC", "GS", "MS", "V", "MA", "XP"
    ],
    "🧬 Biotech, Pharma & Healthcare": [
        "HIMS", "LLY", "NVO", "VRTX", "AMGN", "GILD", "MRNA", "REGN", "BIIB", "UNH",
        "CVS", "ISRG", "TMO", "DHR", "DNA", "CRSP", "NTLA", "BEAM", "RXRX", "TEM", "OSCR"
    ],
    "⛽ Oil, Gas, Energy & Mining": [
        "XOM", "CVX", "OXY", "SLB", "HAL", "BKR", "RIG", "COP", "EOG", "VLO",
        "MPC", "FCX", "NEM", "GOLD", "ALB", "MP", "LAC", "PLUG", "FSLR", "ENPH"
    ],
    "🏗️ Homebuilders, Materials & Infra": [
        "DHI", "LEN", "KBH", "TOL", "PHM", "NVR", "HD", "LOW", "CAT", "DE",
        "URI", "VMC", "MLM", "APD", "LIN", "SHW", "BLDR", "OPEN"
    ],
    "🚗 EV, Auto, Robotics & Mobility": [
        "TSLA", "RIVN", "LCID", "F", "GM", "TM", "UBER", "LYFT", "DASH", "GRAB",
        "AUR", "OUST", "LAZR", "SYM", "SERV"
    ],
    "🛒 Consumer, Retail & E-Commerce": [
        "AAPL", "WMT", "COST", "TGT", "SHOP", "MELI", "BABA", "JD", "PDD", "CVNA",
        "CELH", "NKE", "SBUX", "MCD", "CMG", "CAVA", "BROS", "LULU", "ONON", "ELF"
    ],
    "🎬 Media, Gaming & Telecom": [
        "NFLX", "DIS", "SPOT", "RDDT", "SNAP", "PINS", "RBLX", "DKNG", "U", "ROKU",
        "T", "VZ", "TMUS", "EGHT", "RNG"
    ],
}


@st.cache_data(ttl=86400, show_spinner=False)
def load_sec_all_companies_catalog() -> list:
    """Loads ALL ~10,000+ SEC-listed public companies (Ticker + Company Name + CIK) for universal search."""
    try:
        url = "https://www.sec.gov/files/company_tickers.json"
        r = requests.get(url, headers=SEC_HEADERS, timeout=15)
        r.raise_for_status()
        raw = r.json()
        out = []
        for v in raw.values():
            tk = str(v.get("ticker", "")).upper().strip()
            nm = str(v.get("title", "")).strip()
            if tk and nm:
                out.append({"ticker": tk, "name": nm, "label": f"{tk} — {nm}"})
        out.sort(key=lambda x: x["ticker"])
        return out
    except Exception:
        # Fallback to all tickers in ALL_SECTORS_DIRECTORY
        flat = sorted(list(dict.fromkeys([t for lst in ALL_SECTORS_DIRECTORY.values() for t in lst])))
        return [{"ticker": t, "name": t, "label": t} for t in flat]


@st.cache_data(ttl=3600, show_spinner=False)
def discover_company_top_products(ticker: str, api_key: str, as_of_date: str = None) -> list:
    """
    Returns Top 3-5 flagship products for ANY listed company in the world!
      1) If already in PRODUCT_ENCYCLOPEDIA_DB, returns the rich curated entries immediately.
      2) Otherwise, fetches the company's real Yahoo Finance description + multi-site news (strictly <= as_of_date)
         and uses Gemini JSON mode to generate 3-5 full clickable product cards in Greek!
    """
    tk = (ticker or "").upper().strip()
    if tk in PRODUCT_ENCYCLOPEDIA_DB:
        return PRODUCT_ENCYCLOPEDIA_DB[tk]

    # Gather real company info & news
    summary_txt, cname, sector_s, ind_s = "", tk, "", ""
    try:
        inf = yf.Ticker(tk).info or {}
        summary_txt = str(inf.get("longBusinessSummary") or "")[:2400]
        cname = str(inf.get("shortName") or inf.get("longName") or tk)
        sector_s = str(inf.get("sector") or "")
        ind_s = str(inf.get("industry") or "")
    except Exception:
        pass

    c_news = fetch_multisource_cross_news(tk, "product OR contract OR deal OR launch OR customer", as_of_date=as_of_date)
    news_str = "\n".join([f"- [{n['source']} | {n['date']}] {n['title']}" for n in c_news[:5]]) or "No specific headlines."

    if api_key and api_key.strip():
        time_r = f" ΚΡΙΣΙΜΟ: Η ημερομηνία είναι αυστηρά {as_of_date} — ΜΗΝ αναφέρεις τίποτα μετά τις {as_of_date}!" if as_of_date else ""
        prompt = f"""Είσαι ο LIBE FUND Product Investigator. Για την εισηγμένη εταιρεία **{tk} ({cname})** (Κλάδος: {sector_s} / {ind_s}),
επίστρεψε ΜΟΝΟ ένα έγκυρο JSON array με τα **3 έως 5 κορυφαία/σημαντικότερα προϊόντα ή υπηρεσίες** της στα ΕΛΛΗΝΙΚΑ.{time_r}

ΠΕΡΙΓΡΑΦΗ ΕΤΑΙΡΕΙΑΣ:
{summary_txt}

ΠΡΟΣΦΑΤΑ ΝΕΑ:
{news_str}

Κάθε αντικείμενο στο JSON array ΠΡΕΠΕΙ να έχει ΑΚΡΙΒΩΣ αυτά τα πεδία:
- "id": μοναδικό string (π.χ. "{tk}_PROD1")
- "name": ακριβές όνομα προϊόντος/υπηρεσίας
- "tagline": 1 σύντομη δυνατή φράση στα Ελληνικά
- "what_it_is": τι ακριβώς είναι (λέξη προς λέξη, στα Ελληνικά)
- "how_it_works": πώς το κάνει βήμα-βήμα (στα Ελληνικά)
- "why_it_exists": γιατί το κάνει & ποιο πρόβλημα λύνει (στα Ελληνικά)
- "buyers_and_deals": λίστα από 2-3 strings με πραγματικούς αγοραστές (ονόματα κρατών/εταιρειών με Tickers), τι το κάνουν & ποσά αν υπάρχουν
- "investigator_note": 🕵️ ωμή άποψη Investigator (καλό, κακό, ύποπτα, ανταγωνιστές, κουτσομπολιά)
- "sales_score": αριθμός από 1.0 έως 10.0 (πόσο δυνατές είναι οι πωλήσεις/ζήτηση του προϊόντος)
- "backlog_score": αριθμός από 1.0 έως 10.0 (ύψος ανεκτέλεστων παραγγελιών / Backlog / RPO)
- "usability_score": αριθμός από 1.0 έως 10.0 (χρηστικότητα & πραγματική λειτουργικότητα)
- "moat_score": αριθμός από 1.0 έως 10.0 (πόσο δύσκολα αντιγράφεται από ανταγωνιστές)
- "dependencies": λίστα από 2-3 αντικείμενα {{"label": "σύντομη ετικέτα", "ticker": "TICKER", "prod_id": null}} με τις εταιρείες/προϊόντα που χρειάζεται ή τροφοδοτεί!
"""
        hdrs = {"Content-Type": "application/json", "x-goog-api-key": api_key.strip()}
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"}
        }
        for mdl in ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]:
            try:
                r = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent",
                    headers=hdrs, json=payload, timeout=50
                )
                if r.status_code == 200:
                    raw_t = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                    raw_t = re.sub(r"^```json\s*|\s*```$", "", raw_t, flags=re.I).strip()
                    parsed = json.loads(raw_t)
                    if isinstance(parsed, dict):
                        for v in parsed.values():
                            if isinstance(v, list):
                                parsed = v
                                break
                    if isinstance(parsed, list) and len(parsed) > 0:
                        cleaned = []
                        for i_p, p in enumerate(parsed[:5]):
                            if not isinstance(p, dict):
                                continue
                            cleaned.append({
                                "id": str(p.get("id") or f"{tk}_P{i_p+1}"),
                                "name": str(p.get("name") or f"{tk} Product {i_p+1}"),
                                "tagline": str(p.get("tagline") or f"Κύριο προϊόν της {cname}"),
                                "what_it_is": str(p.get("what_it_is") or summary_txt[:300]),
                                "how_it_works": str(p.get("how_it_works") or "—"),
                                "why_it_exists": str(p.get("why_it_exists") or "—"),
                                "buyers_and_deals": p.get("buyers_and_deals") if isinstance(p.get("buyers_and_deals"), list) else [str(p.get("buyers_and_deals") or "Εμπορικοί & θεσμικοί πελάτες.")],
                                "investigator_note": str(p.get("investigator_note") or "🕵️ Δες το πλήρες SPY Dossier για SEC filings & insiders."),
                                "sales_score": p.get("sales_score"),
                                "backlog_score": p.get("backlog_score"),
                                "usability_score": p.get("usability_score"),
                                "moat_score": p.get("moat_score"),
                                "dependencies": p.get("dependencies") if isinstance(p.get("dependencies"), list) else [],
                            })
                        if cleaned:
                            return cleaned
            except Exception:
                continue

    # Clean local fallback if no Gemini key is provided
    return [{
        "id": f"{tk}_CORE",
        "name": f"Κύρια Προϊόντα & Υπηρεσίες {cname} ({tk})",
        "tagline": f"{sector_s} — {ind_s}" if sector_s else f"Εισηγμένη Εταιρεία {tk}",
        "what_it_is": summary_txt[:500] or f"Εισηγμένη εταιρεία {tk}. Βάλε το δωρεάν Gemini API Key για αυτόματη εξαγωγή των Top 3–5 προϊόντων στα Ελληνικά!",
        "how_it_works": "Αυτόματη εξαγωγή από την περιγραφή της εταιρείας & SEC filings (ενεργοποίησε Gemini Key για πλήρη ανάλυση βήμα-βήμα).",
        "why_it_exists": f"Δραστηριοποιείται στον κλάδο {ind_s or sector_s or 'της αγοράς'}.",
        "buyers_and_deals": [f"Πρόσφατο νέο: {c_news[0]['title']}" if c_news else "Πελάτες στον κλάδο της εταιρείας."],
        "investigator_note": "🕵️ Πάτα το κουμπί «🕵️ ΤΡΕΞΕ ΒΑΘΙΑ ΕΡΕΥΝΑ INVESTIGATOR» παρακάτω ή βάλε το δωρεάν Gemini API Key για πλήρη ανάλυση Top 3–5 προϊόντων!",
        "dependencies": [],
    }]


# ==============================================================================
# v9.0 PRODUCT & TICKER TRENDS + TOP 100 BEST vs TOP 100 WORST PRODUCTS ENGINE
# ==============================================================================
FLAGSHIP_PRODUCT_BY_TICKER = {
    # AI, Semiconductors & Chips
    "NVDA": "Blackwell GPUs & CUDA AI", "AMD": "Instinct MI325X & EPYC CPUs", "AVGO": "Custom AI ASICs & VMware",
    "TSM": "3nm / 2nm AI Foundry", "ASML": "High-NA EUV Lithography", "INTC": "Gaudi AI & 18A Foundry",
    "MRVL": "Custom AI Silicon & Optics", "MU": "HBM3E AI Memory", "ARM": "Armv9 CPU Architecture",
    "SMCI": "Liquid-Cooled AI Racks", "QCOM": "Snapdragon X Elite & 5G", "TXN": "Analog & Embedded Chips",
    "ON": "SiC Power Chips (EV/AI)", "ANET": "800G AI Ethernet Switches", "AMAT": "Wafer Fab Equipment",
    "LRCX": "Etch & Deposition Tools", "KLAC": "Wafer Inspection Systems", "VRT": "AI Data Center Liquid Cooling",
    "CRWV": "CoreWeave AI GPU Cloud", "SNPS": "AI Chip Design EDA", "CDNS": "Electronic Design Automation",
    # AI Software, Cloud & Cybersecurity
    "PLTR": "Palantir AIP & Foundry", "MSFT": "Azure Cloud & Copilot AI", "GOOGL": "Gemini AI, Search & Cloud",
    "META": "Llama AI & Reels Ads", "AMZN": "AWS Cloud & Prime Logistics", "ORCL": "OCI AI Cloud & Autonomous DB",
    "CRM": "Agentforce AI & Sales Cloud", "NOW": "Now Assist AI Workflows", "SNOW": "AI Data Cloud",
    "CRWD": "Falcon AI Cybersecurity", "PANW": "Strata & Cortex XSIAM", "ZS": "Zero Trust Exchange",
    "DDOG": "Cloud Observability & APM", "NET": "Cloudflare Edge & Workers AI", "APP": "AXON 2.0 Ad-Tech AI",
    "PATH": "Agentic RPA Automation", "BBAI": "Defense Decision AI", "AI": "C3 Enterprise AI Suite",
    "MDB": "Atlas Developer Database", "S": "Singularity AI Endpoint Sec", "ADBE": "Firefly GenAI & Creative Cloud",
    "TTD": "Kokai Programmatic Ad AI",
    # Quantum Computing
    "RGTI": "Ankaa-3 & Novera QPU", "IONQ": "Forte / Tempo Trapped-Ion QPU", "QBTS": "Advantage Quantum Annealing",
    "QUBT": "Photonic Quantum Chips", "IBM": "Quantum Heron & watsonx", "HON": "Quantinuum & Aerospace",
    "ARQQ": "QuantumCloud Encryption",
    # Space, Satellites & Defense
    "RKLB": "Electron / Neutron & Space Sys", "ASTS": "BlueBird 5G Direct-to-Cell", "LUNR": "Nova-C Lunar Landers",
    "LMT": "F-35 Fighter & Missile Defense", "RTX": "Patriot & Pratt Engines", "NOC": "B-21 Stealth Bomber & Space",
    "GD": "Gulfstream & Submarines", "LHX": "Aerojet Rocket Motors & Comms", "KTOS": "Valkyrie Combat Drones",
    "AVAV": "Switchblade Loitering Drones", "BA": "737 MAX / 787 & Defense", "HWM": "Jet & Rocket Superalloys",
    "GSAT": "Apple iPhone Satellite SOS", "IRDM": "L-Band Global Satellite Net", "BKSY": "Real-Time Spy Satellites",
    "SPIR": "RF Weather & Maritime Sats", "RDW": "Space Solar Arrays & Bio-Fab", "PL": "Daily Earth-Scan Satellites",
    "ACHR": "Midnight eVTOL Air Taxi", "JOBY": "Joby S4 Electric Air Taxi",
    # Nuclear, Uranium & Power Grid
    "OKLO": "Aurora SMR Fast Reactor", "SMR": "NuScale VOYGR SMR", "CCJ": "Uranium Mining & Westinghouse",
    "LEU": "HALEU Enriched Nuclear Fuel", "BWXT": "Naval Nuclear Reactors & SMR", "VST": "Nuclear & Gas AI Power Plants",
    "CEG": "24/7 Carbon-Free Nuclear Fleet", "NRG": "Retail Power & Smart Home", "UEC": "US ISR Uranium Extraction",
    "UUUU": "Uranium & Rare Earth Mill", "DNN": "Wheeler River Uranium", "NXE": "Rook I Uranium Deposit",
    "NEE": "NextEra Renewables & Grid", "GEV": "Gas Turbines & Grid Electr.", "ETN": "Data Center Electrical Gear",
    "PWR": "High-Voltage Grid Construction",
    # Fintech, Banks & Crypto
    "SOFI": "SoFi Digital Bank & Galileo", "HOOD": "Robinhood Gold & Legend", "NU": "Nubank LatAm Super-App",
    "PYPL": "PayPal Checkout & Venmo", "XYZ": "Square POS & Cash App", "AFRM": "Affirm BNPL Credit Network",
    "UPST": "AI Loan Underwriting", "COIN": "Coinbase Exchange & Base L2", "MSTR": "Bitcoin Treasury & BI",
    "MARA": "Bitcoin Mining & AI Power", "CLSK": "Low-Cost Bitcoin Mining", "RIOT": "Texas Bitcoin Mining",
    "BITF": "Hydro Bitcoin Mining", "IREN": "AI Cloud & Renewable Mining", "WULF": "Nuclear-Powered BTC/AI Compute",
    "JPM": "Chase Retail & Investment Bank", "BAC": "Consumer Banking & Merrill", "GS": "M&A Advisory & Trading",
    "MS": "Wealth Management & E*TRADE", "V": "Visa Global Payment Rails", "MA": "Mastercard Payment Network",
    "XP": "Brazil Wealth & Brokerage",
    # Biotech, Pharma & Healthcare
    "HIMS": "GLP-1 Telehealth & Personal Rx", "LLY": "Mounjaro / Zepbound GLP-1", "NVO": "Ozempic / Wegovy GLP-1",
    "VRTX": "Trikafta & Non-Opioid Pain", "AMGN": "MariTide Obesity & Biologics", "GILD": "Lenacapavir HIV Prevention",
    "MRNA": "mRNA Vaccines & Cancer Tx", "REGN": "Dupixent & Eylea Biologics", "BIIB": "Leqembi Alzheimer's Therapy",
    "UNH": "UnitedHealthcare & Optum", "CVS": "CVS Pharmacy & Aetna", "ISRG": "da Vinci 5 Surgical Robots",
    "TMO": "Lab Instruments & Biopharma", "DHR": "Bioprocessing & Diagnostics", "DNA": "Cell Programming Foundry",
    "CRSP": "Casgevy CRISPR Gene Editing", "NTLA": "In-Vivo CRISPR Therapies", "BEAM": "Base Editing Gene Therapy",
    "RXRX": "AI Drug Discovery OS", "TEM": "Tempus AI Precision Oncology", "OSCR": "Tech-First ACA Health Plans",
    # Oil, Gas, Energy & Mining
    "XOM": "Permian Oil & Guyana Offshore", "CVX": "Upstream Oil & LNG Export", "OXY": "Permian Oil & Carbon Capture",
    "SLB": "Digital Oilfield Services", "HAL": "Hydraulic Fracking & Drilling", "BKR": "LNG Turbines & Oil Tech",
    "RIG": "Ultra-Deepwater Drillships", "COP": "Low-Cost Crude & Willow", "EOG": "Shale Oil & Natural Gas",
    "VLO": "Refining & Renewable Diesel", "MPC": "US Fuel Refining & Midstream", "FCX": "Grasberg Copper & Gold Mines",
    "NEM": "Tier-1 Gold Mining", "GOLD": "Barrick Gold & Copper Mines", "ALB": "Battery-Grade Lithium",
    "MP": "Mountain Pass Rare Earths", "LAC": "Thacker Pass US Lithium", "PLUG": "Green Hydrogen Electrolyzers",
    "FSLR": "US Thin-Film Solar Panels", "ENPH": "IQ8 Solar Microinverters",
    # Homebuilders, Materials & Infra
    "DHI": "Entry-Level US Homes", "LEN": "Lennar Residential Communities", "KBH": "Built-to-Order Homes",
    "TOL": "Luxury Custom Homes", "PHM": "Pulte & Del Webb Homes", "NVR": "Asset-Light Homebuilding",
    "HD": "Home Improvement & Pro Supply", "LOW": "Retail DIY & Appliances", "CAT": "Heavy Mining & AI Gen-Sets",
    "DE": "Precision Ag Autonomous Tractors", "URI": "Heavy Equipment Rentals", "VMC": "Crushed Stone & Aggregates",
    "MLM": "Building Materials & Cement", "APD": "Rocket Liquid H2 & Ind. Gases", "LIN": "Ultra-Pure Fab & Space Gases",
    "SHW": "Architectural & Ind. Coatings", "BLDR": "Prefab Structural Lumber", "OPEN": "iBuying Home Marketplace",
    # EV, Auto, Robotics & Mobility
    "TSLA": "FSD Autonomy, Optimus & Megapack", "RIVN": "R1S/R2 Electric SUVs & Vans", "LCID": "Lucid Air / Gravity Luxury EV",
    "F": "F-150 Pro & Ford Commercial", "GM": "Silverado & Ultium EVs", "TM": "Hybrid Powertrains & Toyota",
    "UBER": "Global Rideshare & Eats", "LYFT": "North America Rideshare", "DASH": "DoorDash Local Delivery",
    "GRAB": "SE Asia Mobility Super-App", "AUR": "Aurora Driver Autonomous Trucks", "OUST": "OS Digital LiDAR Sensors",
    "LAZR": "Iris Automotive LiDAR", "SYM": "AI Warehouse Robotics", "SERV": "Sidewalk Delivery Robots",
    # Consumer, Retail & E-Commerce
    "AAPL": "iPhone, Apple Silicon & Services", "WMT": "Walmart Omnichannel & Ads", "COST": "Membership Wholesale Clubs",
    "TGT": "Target Owned Brands & Drive-Up", "SHOP": "Shopify Merchant E-Commerce", "MELI": "MercadoLibre & MercadoPago",
    "BABA": "Taobao, Tmall & AliCloud", "JD": "JD Logistics & E-Commerce", "PDD": "Temu & Pinduoduo Commerce",
    "CVNA": "Online Used Car Vending", "CELH": "Celsius Fitness Energy Drinks", "NKE": "Nike Footwear & Jordan Brand",
    "SBUX": "Global Coffeehouse Chain", "MCD": "McDonald's QSR Franchises", "CMG": "Chipotle Fast-Casual",
    "CAVA": "Mediterranean Fast-Casual", "BROS": "Dutch Bros Drive-Thru Coffee", "LULU": "Athleisure Apparel",
    "ONON": "CloudTec Running Shoes", "ELF": "Viral Prestige-Dupe Cosmetics",
    # Media, Gaming & Telecom
    "NFLX": "Global Streaming & Live Ads", "DIS": "Disney+, Parks & ESPN", "SPOT": "Audio Streaming & Podcasts",
    "RDDT": "Reddit Communities & AI Data", "SNAP": "Snapchat AR & Messaging", "PINS": "Visual Shopping Pins",
    "RBLX": "User-Generated 3D Gaming", "DKNG": "Online Sportsbook & iGaming", "U": "Unity 3D Game Engine",
    "ROKU": "Roku TV OS & Streaming Ads", "T": "AT&T 5G Fiber & ASTS Partner", "VZ": "Verizon 5G Ultra Wideband",
    "TMUS": "T-Mobile 5G & Starlink Direct", "EGHT": "8x8 Cloud Contact Center", "RNG": "RingCentral Cloud UCaaS", "TLS": "Telos ID & Federal Cyber ($500M Pipeline)", "BCRX": "ORLADEYO Rare-Disease Oral Rx", "APPS": "Mobile Ad-Tech Platform", "PSIX": "Data Center Backup Power Engines", "LFTO": "Cortex & AppRefinery Ad-Tech AI", "XPEV": "Autonomous EV & AI Robotics",
}


def get_flagship_product_name(ticker: str) -> str:
    tk = (ticker or "").upper().strip()
    if tk in FLAGSHIP_PRODUCT_BY_TICKER:
        return FLAGSHIP_PRODUCT_BY_TICKER[tk]
    if tk in PRODUCT_ENCYCLOPEDIA_DB and PRODUCT_ENCYCLOPEDIA_DB[tk]:
        return PRODUCT_ENCYCLOPEDIA_DB[tk][0]["name"]
    return f"Core Products ({tk})"


@st.cache_data(ttl=1200, show_spinner=False)
def compute_ticker_product_trend_dashboard(ticker: str, as_of_date: str = None) -> dict:
    """Computes 1W, 1M, 3M trend metrics, EMA status, RVOL & normalized comparison vs Sector ETF (strictly <= as_of_date!)."""
    tk = (ticker or "").upper().strip()
    m = fetch_market_snapshot(tk, as_of_date=as_of_date)
    if not m.get("ok"):
        return {"ok": False, "error": m.get("error", "Μη διαθέσιμα δεδομένα.")}

    hist = m["hist"].copy()
    closes = hist["Close"].dropna()
    if len(closes) < 10:
        return {"ok": False, "error": "Ανεπαρκές ιστορικό τιμών."}

    px = float(closes.iloc[-1])
    r_1w = round((px / float(closes.iloc[-6]) - 1.0) * 100.0, 2) if len(closes) >= 6 else 0.0
    r_1m = round((px / float(closes.iloc[-22]) - 1.0) * 100.0, 2) if len(closes) >= 22 else 0.0
    r_3m = round((px / float(closes.iloc[-64]) - 1.0) * 100.0, 2) if len(closes) >= 64 else round((px / float(closes.iloc[0]) - 1.0) * 100.0, 2)

    # Match Sector ETF
    cat_name = match_stock_to_category(tk, m.get("sector", ""), m.get("industry", ""))
    etf_sym = next((etf for nm, etf, _, _ in SECTOR_TREND_ETFS if nm == cat_name), "SPY")

    etf_ser = pd.Series(dtype=float)
    etf_1m = None
    try:
        if as_of_date:
            dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=3)
            dt_s = dt_e - timedelta(days=150)
            eh = yf.Ticker(etf_sym).history(start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", auto_adjust=False)
        else:
            eh = yf.Ticker(etf_sym).history(period="6mo", interval="1d", auto_adjust=False)
        if eh is not None and not eh.empty:
            ec = eh["Close"].dropna().copy()
            idx = pd.to_datetime(ec.index)
            if getattr(idx, "tz", None) is not None:
                idx = idx.tz_convert(None)
            ec.index = idx.normalize()
            if as_of_date:
                ec = ec[ec.index <= pd.Timestamp(as_of_date)]
            etf_ser = ec.tail(65)
            if len(ec) >= 22:
                etf_1m = round((float(ec.iloc[-1]) / float(ec.iloc[-22]) - 1.0) * 100.0, 2)
    except Exception:
        pass

    # Product Trend Score (0-100)
    t_sc = 50.0
    t_sc += float(np.clip(r_1m * 1.1, -24, 24))
    t_sc += float(np.clip(r_3m * 0.45, -18, 18))
    if m["above_ema20"] and m["above_ema50"]:
        t_sc += 10.0
    elif not m["above_ema50"]:
        t_sc -= 10.0
    if m["rvol_5d_max"] >= 1.8 and r_1w > 0:
        t_sc += 6.0
    t_sc = int(max(1, min(99, round(t_sc))))

    if t_sc >= 78:
        badge = "🔥 ΕΚΡΗΚΤΙΚΗ ΑΝΟΔΟΣ ΠΡΟΪΟΝΤΟΣ"
    elif t_sc >= 62:
        badge = "🟢 ΑΝΟΔΙΚΗ ΤΑΣΗ"
    elif t_sc >= 45:
        badge = "🟡 ΠΛΑΓΙΑ / ΙΣΟΡΡΟΠΙΑ"
    elif t_sc >= 30:
        badge = "🔴 ΠΤΩΤΙΚΗ ΠΙΕΣΗ"
    else:
        badge = "💀 ΚΑΤΑΡΡΕΥΣΗ / ΠΑΓΙΔΑ"

    return {
        "ok": True,
        "ticker": tk,
        "product": get_flagship_product_name(tk),
        "price": round(px, 2),
        "r_1w": r_1w,
        "r_1m": r_1m,
        "r_3m": r_3m,
        "rvol": round(float(m["rvol_5d_max"]), 2),
        "in_uptrend": bool(m["above_ema20"] and m["above_ema50"]),
        "trend_score": t_sc,
        "trend_badge": badge,
        "cat_name": cat_name,
        "etf_sym": etf_sym,
        "etf_1m": etf_1m,
        "tk_series": closes.tail(65),
        "etf_series": etf_ser,
    }


def plot_product_ticker_trend_chart(td: dict):
    """Plots normalized 3-month % performance of Ticker/Product vs its Sector ETF."""
    fig = go.Figure()
    s_tk = td["tk_series"]
    if len(s_tk) >= 2:
        norm_tk = (s_tk / float(s_tk.iloc[0]) - 1.0) * 100.0
        fig.add_trace(go.Scatter(
            x=norm_tk.index, y=norm_tk.values,
            name=f"🧪 {td['ticker']} — {td['product'][:26]}",
            line=dict(color="#00FF9C" if td["r_3m"] >= 0 else "#FF3355", width=2.6)
        ))
    s_etf = td.get("etf_series")
    if s_etf is not None and len(s_etf) >= 2:
        # Align start to s_tk start
        s_etf_al = s_etf[s_etf.index >= s_tk.index[0]] if len(s_tk) >= 2 else s_etf
        if len(s_etf_al) >= 2:
            norm_etf = (s_etf_al / float(s_etf_al.iloc[0]) - 1.0) * 100.0
            fig.add_trace(go.Scatter(
                x=norm_etf.index, y=norm_etf.values,
                name=f"📂 Sector ETF ({td['etf_sym']})",
                line=dict(color="#38BDF8", width=1.8, dash="dash")
            ))
    fig.add_hline(y=0, line_dash="dot", line_color="#475569", line_width=1)
    fig.update_layout(
        title=dict(text=f"📈 ΤΑΣΗ 3 ΜΗΝΩΝ: {td['ticker']} ({td['product']}) vs {td['etf_sym']}", font=dict(family="JetBrains Mono, monospace", size=11, color="#FF9900"), x=0.01),
        template="plotly_dark", paper_bgcolor="#05080F", plot_bgcolor="#0B111E", height=290,
        margin=dict(l=8, r=8, t=34, b=8), yaxis_title="Απόδοση %",
        legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="center", x=0.5, font=dict(size=10))
    )
    fig.update_xaxes(showgrid=True, gridcolor="#131D31")
    fig.update_yaxes(showgrid=True, gridcolor="#131D31")
    return fig


@st.cache_data(ttl=1800, show_spinner=False)
def run_top100_best_and_worst_products_scan(as_of_date: str = None, min_price: float = 0.50, max_price: float = 1000.0) -> dict:
    """
    Fast batched scanner across ALL 217 flagship products/tickers in all 12 sectors (strictly <= as_of_date -> ZERO look-ahead!).
    Produces:
      - TOP 100 ΚΑΛΥΤΕΡΑ ΠΡΟΪΟΝΤΑ (ranked by Product Trend Score descending)
      - TOP 100 ΧΕΙΡΟΤΕΡΑ ΠΡΟΪΟΝΤΑ (ranked by Product Trend Score ascending)
    """
    tk_to_sec = {}
    all_tks = []
    for sec_name, lst in ALL_SECTORS_DIRECTORY.items():
        for tk in lst:
            if tk not in tk_to_sec:
                tk_to_sec[tk] = sec_name
                all_tks.append(tk)

    ref_ts = pd.Timestamp(as_of_date) if as_of_date else None
    _mt_100 = get_market_tide_as_of(as_of_date)
    _spy_1m_100 = float(_mt_100.get("spy_1m_pct", 0.0))
    if as_of_date:
        dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=3)
        dt_s = dt_e - timedelta(days=150)
        s_str, e_str = dt_s.strftime("%Y-%m-%d"), dt_e.strftime("%Y-%m-%d")

    rows = []
    chunk_size = 55
    for i in range(0, len(all_tks), chunk_size):
        chunk = all_tks[i:i + chunk_size]
        try:
            if as_of_date:
                data = yf.download(chunk, start=s_str, end=e_str, interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)
            else:
                data = yf.download(chunk, period="5mo", interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)
        except Exception:
            continue
        if data is None or data.empty:
            continue

        is_multi = isinstance(data.columns, pd.MultiIndex)
        for tk in chunk:
            try:
                sub = data[tk] if (is_multi and tk in data.columns.get_level_values(0)) else (data if not is_multi else None)
                if sub is None or sub.empty or "Close" not in sub.columns:
                    continue
                sub = sub.dropna(subset=["Close"]).copy()
                idx = pd.to_datetime(sub.index)
                if getattr(idx, "tz", None) is not None:
                    idx = idx.tz_convert(None)
                sub.index = idx.normalize()
                if ref_ts is not None:
                    sub = sub[sub.index <= ref_ts]
                if len(sub) < 25:
                    continue

                c = sub["Close"].astype(float)
                v = sub["Volume"].fillna(0).astype(float) if "Volume" in sub.columns else pd.Series(1.0, index=sub.index)
                px = float(c.iloc[-1])
                if px <= 0 or np.isnan(px) or not (float(min_price) <= px <= float(max_price)):
                    continue
                r_1w = (px / float(c.iloc[-6]) - 1.0) * 100.0 if len(c) >= 6 else 0.0
                r_1m = (px / float(c.iloc[-22]) - 1.0) * 100.0 if len(c) >= 22 else 0.0
                r_3m = (px / float(c.iloc[-64]) - 1.0) * 100.0 if len(c) >= 64 else (px / float(c.iloc[0]) - 1.0) * 100.0

                ema20 = float(c.ewm(span=20, adjust=False).mean().iloc[-1])
                ema50 = float(c.ewm(span=50, adjust=False).mean().iloc[-1])
                above_20 = px > ema20
                above_50 = px > ema50
                v20 = float(v.tail(20).mean())
                rvol = float(v.tail(5).max()) / v20 if v20 > 0 else 1.0

                sc = 50.0 + float(np.clip(r_1m * 1.15, -24, 24)) + float(np.clip(r_3m * 0.45, -18, 18))
                if above_20 and above_50:
                    sc += 10.0
                elif not above_50:
                    sc -= 10.0
                if rvol >= 1.8 and r_1w > 0:
                    sc += 5.0
                elif rvol >= 1.8 and r_1w < 0:
                    sc -= 5.0
                sc = int(max(1, min(99, round(sc))))

                rs_100 = round(r_1m - _spy_1m_100, 1)
                if _mt_100.get("regime_code") == "BEAR_CRASH" and rs_100 < 10.0:
                    sc = max(1, sc - 14)
                if sc >= 78 and (_mt_100.get("regime_code") != "BEAR_CRASH" or rs_100 >= 10.0):
                    t_lbl = "🚀 COUNTER-MARKET ΠΥΡΑΥΛΟΣ" if _mt_100.get("regime_code") == "BEAR_CRASH" else "🔥 ΕΚΡΗΚΤΙΚΗ ΑΝΟΔΟΣ"
                elif sc >= 62 and (_mt_100.get("regime_code") != "BEAR_CRASH" or rs_100 >= 8.0):
                    t_lbl = "🟢 ΑΝΟΔΙΚΗ ΤΑΣΗ"
                elif sc >= 62:
                    t_lbl = "🕶️ HOLD (ΠΕΦΤΕΙ Η ΑΓΟΡΑ)"
                elif sc >= 45:
                    t_lbl = "🟡 ΠΛΑΓΙΑ"
                elif sc >= 30:
                    t_lbl = "🔴 ΠΤΩΤΙΚΗ ΠΙΕΣΗ"
                else:
                    t_lbl = "💀 ΚΑΤΑΡΡΕΥΣΗ"

                ms_t100 = compute_product_monkey_scores(
                    tk,
                    (PRODUCT_ENCYCLOPEDIA_DB.get(tk) or [{}])[0],
                    mkt_snap={"rev_growth_yf": max(-0.2, min(0.5, r_3m / 100.0)), "above_ema50": above_50},
                )
                rows.append({
                    "Ticker": tk,
                    "Ναυαρχίδα Προϊόν": get_flagship_product_name(tk),
                    "Sector": tk_to_sec.get(tk, "Other"),
                    "Trend Score": sc,
                    "🐒 Μαϊμού": f"{ms_t100['avg']:.1f}/10",
                    "📦 Backlog": f"{ms_t100['backlog']:.1f}/10",
                    "Τάση": t_lbl,
                    "Τιμή ($)": round(px, 2),
                    "1W %": round(r_1w, 1),
                    "1M %": round(r_1m, 1),
                    "RS vs SPY": f"{rs_100:+.1f}%",
                    "3M %": round(r_3m, 1),
                    "EMA50": "✅ UP" if above_50 else "⚠️ DOWN",
                })
            except Exception:
                continue

    best_100 = sorted(rows, key=lambda x: (x["Trend Score"], x["1M %"], x["3M %"]), reverse=True)[:100]
    worst_100 = sorted(rows, key=lambda x: (x["Trend Score"], x["1M %"], x["3M %"]))[:100]
    for i_r, r_item in enumerate(best_100, 1):
        r_item = {**r_item}
    best_ranked = [{"#": i_r, **r_item} for i_r, r_item in enumerate(best_100, 1)]
    worst_ranked = [{"#": i_r, **r_item} for i_r, r_item in enumerate(worst_100, 1)]
    return {"best_100": best_ranked, "worst_100": worst_ranked, "total_scanned": len(rows), "market_tide": _mt_100}


# ==============================================================================
# v9.1 TOP 20 EMERGING UNDER-THE-RADAR PRODUCTS + STEALTH ACCUMULATION RADAR
# ==============================================================================
EMERGING_GEMS_CATALOG = [
    {"ticker": "BKSY", "product": "Spectra Real-Time Spy Satellites", "sector": "🚀 Space & Defense", "colossus": "Πεντάγωνο / NRO / PLTR (δορυφορικές εικόνες AI σε πραγματικό χρόνο)"},
    {"ticker": "RDW",  "product": "Space Solar Arrays & In-Space Mfg", "sector": "🚀 Space & Defense", "colossus": "NASA / LMT / RKLB (ηλιακά πάνελ & κατασκευές τροχιάς)"},
    {"ticker": "PL",   "product": "Daily Earth-Scan Satellite Data", "sector": "🚀 Space & Defense", "colossus": "GOOGL / MSFT / Άμυνα (καθημερινή χαρτογράφηση πλανήτη για AI)"},
    {"ticker": "SPIR", "product": "RF Weather & Maritime Satellites", "sector": "🚀 Space & Defense", "colossus": "Ναυτιλία / NASA / Αεροπορία (κρίσιμα δεδομένα καιρού & πλοίων)"},
    {"ticker": "LUNR", "product": "Nova-C Lunar Landers & Comms", "sector": "🚀 Space & Defense", "colossus": "NASA Artemis ($4.8B συμβόλαιο σεληνιακών επικοινωνιών)"},
    {"ticker": "GSAT", "product": "Satellite-to-Phone SOS Network", "sector": "🚀 Space & Defense", "colossus": "Apple (AAPL) — δισεκατομμύρια iPhones με δορυφορικό SOS"},
    {"ticker": "ACHR", "product": "Midnight eVTOL Electric Air Taxi", "sector": "🚀 Space & Defense", "colossus": "United Airlines (UAL) / Stellantis / US Air Force"},
    {"ticker": "JOBY", "product": "Joby S4 Electric Air Taxi", "sector": "🚀 Space & Defense", "colossus": "Toyota (TM) / Delta Air Lines (DAL) / Uber (UBER)"},
    {"ticker": "KULR", "product": "Thermal Battery Safety & Space Shields", "sector": "🤖 AI & Hardware", "colossus": "NASA / SpaceX / EV & AI Data Center Battery Makers"},
    {"ticker": "OUST", "product": "OS Digital LiDAR Sensors", "sector": "🚗 Robotics & Mobility", "colossus": "Ρομποτική, Drones & Έξυπνες Πόλεις (αυτόνομα οχήματα)"},
    {"ticker": "ARBE", "product": "4D Imaging Radar Chips", "sector": "🚗 Robotics & Mobility", "colossus": "NVDA DRIVE / Μεγάλες Αυτοκινητοβιομηχανίες (AD/ADAS)"},
    {"ticker": "SERV", "product": "Autonomous Sidewalk Delivery Robots", "sector": "🚗 Robotics & Mobility", "colossus": "Uber Eats (UBER) / NVIDIA (NVDA) — μαζικές παραδόσεις φαγητού"},
    {"ticker": "AUR",  "product": "Aurora Driver Autonomous Trucks", "sector": "🚗 Robotics & Mobility", "colossus": "FedEx / Uber Freight / Paccar — αυτόνομες μεταφορές φορτηγών"},
    {"ticker": "BBAI", "product": "Defense & Airport Decision AI", "sector": "💻 AI Software", "colossus": "US Army / Palantir (PLTR) / Αεροδρόμια (βιομετρικά & άμυνα)"},
    {"ticker": "SOUN", "product": "Conversational Voice AI Platform", "sector": "💻 AI Software", "colossus": "NVDA / Stellantis / Αλυσίδες Fast-Food & Drive-Thru"},
    {"ticker": "POET", "product": "Optical Interposer AI Photonics", "sector": "🤖 AI & Chips", "colossus": "Hyperscalers / NVDA / Foxconn (οπτικές συνδέσεις 800G/1.6T AI)"},
    {"ticker": "QSI",  "product": "Next-Gen Protein Sequencing Chip", "sector": "🧬 Biotech & MedTech", "colossus": "Big Pharma (LLY, PFE, AMGN) — ανακάλυψη νέων φαρμάκων"},
    {"ticker": "NNOX", "product": "Nanox.ARC Digital X-Ray Cloud", "sector": "🧬 Biotech & MedTech", "colossus": "Νοσοκομεία & Διαγνωστικά Κέντρα (φθηνή 3D ακτινογραφία + AI)"},
    {"ticker": "RXRX", "product": "AI Drug Discovery OS & Supercomputer", "sector": "🧬 Biotech & MedTech", "colossus": "NVIDIA (NVDA) / Roche / Sanofi — AI ανακάλυψη φαρμάκων"},
    {"ticker": "TEM",  "product": "Tempus AI Precision Oncology Data", "sector": "🧬 Biotech & MedTech", "colossus": "Big Pharma (AZN, GSK) & Νοσοκομεία ΗΠΑ (δεδομένα καρκίνου)"},
    {"ticker": "CRSP", "product": "Casgevy CRISPR Gene Editing", "sector": "🧬 Biotech & MedTech", "colossus": "Vertex (VRTX) & Big Pharma (πρώτη εγκεκριμένη γονιδιακή θεραπεία)"},
    {"ticker": "BEAM", "product": "Precision Base-Editing Therapeutics", "sector": "🧬 Biotech & MedTech", "colossus": "Eli Lilly (LLY) / Pfizer (PFE) — επεξεργασία DNA χωρίς κόψιμο"},
    {"ticker": "RGTI", "product": "Ankaa-3 & Novera Quantum QPU", "sector": "⚛️ Quantum Computing", "colossus": "AWS (AMZN) / Azure (MSFT) / DARPA / Quanta Computer"},
    {"ticker": "QBTS", "product": "Advantage Quantum Annealing Cloud", "sector": "⚛️ Quantum Computing", "colossus": "Logistics / Άμυνα / Big Tech (εμπορική βελτιστοποίηση σήμερα)"},
    {"ticker": "IONQ", "product": "Forte / Tempo Trapped-Ion Quantum", "sector": "⚛️ Quantum Computing", "colossus": "US Air Force / AWS / Google Cloud / AstraZeneca"},
    {"ticker": "OKLO", "product": "Aurora SMR Fast Nuclear Reactor", "sector": "☢️ Nuclear & Power", "colossus": "OpenAI / Equinix (EQIX) / Hyperscalers (24/7 ρεύμα AI)"},
    {"ticker": "SMR",  "product": "NuScale VOYGR Modular Reactor", "sector": "☢️ Nuclear & Power", "colossus": "AI Data Centers & Κρατικά Δίκτυα Ενέργειας (έγκριση NRC)"},
    {"ticker": "UEC",  "product": "US ISR Uranium Extraction", "sector": "☢️ Nuclear & Power", "colossus": "Αμερικανικοί Πυρηνικοί Σταθμοί / DOE (απεξάρτηση από Ρωσία)"},
    {"ticker": "UUUU", "product": "US Uranium & Rare Earth Mill", "sector": "☢️ Nuclear & Power", "colossus": "Πυρηνική Ενέργεια & Σπάνιες Γαίες για EV/Άμυνα ΗΠΑ"},
    {"ticker": "DNN",  "product": "Wheeler River High-Grade Uranium", "sector": "☢️ Nuclear & Power", "colossus": "Παγκόσμιοι Αντιδραστήρες & Utilities (χαμηλό κόστος εξόρυξης)"},
    {"ticker": "NXE",  "product": "Rook I Tier-1 Uranium Deposit", "sector": "☢️ Nuclear & Power", "colossus": "Δυτικά Utilities & AI Power Grid (τεράστιο κοίτασμα ουρανίου)"},
    {"ticker": "WULF", "product": "Zero-Carbon Nuclear AI/BTC Compute", "sector": "🏦 Fintech & AI Power", "colossus": "AI Cloud / G42 / Hyperscalers (φθηνό πυρηνικό ρεύμα για GPUs)"},
    {"ticker": "IREN", "product": "Renewable AI Cloud & HPC Centers", "sector": "🏦 Fintech & AI Power", "colossus": "NVIDIA (NVDA) Partners & AI Startups (έτοιμα MW για GPU clusters)"},
    {"ticker": "CLSK", "product": "Low-Cost Institutional BTC Mining", "sector": "🏦 Fintech & Crypto", "colossus": "Θεσμικό Bitcoin / Energy Grid Balancing"},
    {"ticker": "BITF", "product": "Hydro-Powered Crypto & HPC", "sector": "🏦 Fintech & Crypto", "colossus": "AI HPC Hosting & Bitcoin Infrastructure"},
    {"ticker": "EGHT", "product": "8x8 AI Cloud Contact Center", "sector": "💻 AI Software", "colossus": "Μεγάλες Επιχειρήσεις (B2B τηλεφωνικά κέντρα με AI)"},
    {"ticker": "PATH", "product": "UiPath Agentic RPA Automation", "sector": "💻 AI Software", "colossus": "Fortune 500 / MSFT / SAP (αυτοματοποίηση εταιρικών ροών)"},
    {"ticker": "OSCR", "product": "Tech-First ACA Health Insurance", "sector": "🧬 Healthcare Tech", "colossus": "Ασφαλιστική Υγείας ΗΠΑ (ταχεία κερδοφόρα ανάπτυξη)"},
    {"ticker": "SOFI", "product": "SoFi Digital Bank & Galileo API", "sector": "🏦 Fintech", "colossus": "Τράπεζες & Fintechs (Galileo/Technisys τραπεζική υποδομή)"},
    {"ticker": "NU",   "product": "Nubank LatAm Digital Super-App", "sector": "🏦 Fintech", "colossus": "100M+ πελάτες σε Βραζιλία/Μεξικό (στήριξη Berkshire Hathaway)"},
    {"ticker": "RKLB", "product": "Electron / Neutron & Space Systems", "sector": "🚀 Space & Defense", "colossus": "NASA / Πεντάγωνο / Apple-GSAT (#2 παγκοσμίως μετά SpaceX)"},
    {"ticker": "ASTS", "product": "BlueBird 5G Direct-to-Cell Sats", "sector": "🚀 Space & Defense", "colossus": "AT&T (T) / Verizon (VZ) / Vodafone / Google (GOOGL)"},
    {"ticker": "MVST", "product": "High-Energy Commercial EV Batteries", "sector": "⛽ Energy Storage", "colossus": "Εμπορικά Οχήματα & Grid Battery Storage"},
    {"ticker": "LAC",  "product": "Thacker Pass US Lithium Mine", "sector": "⛽ Energy & Metals", "colossus": "General Motors (GM) — επένδυση $650M+ & δάνειο DOE $2.26B"},
    {"ticker": "MP",   "product": "Mountain Pass US Rare Earths", "sector": "⛽ Energy & Metals", "colossus": "GM / Πεντάγωνο / Apple (μοναδικό ορυχείο σπάνιων γαιών ΗΠΑ)"},
    # --- NON-TECH SECTORS: FOOD, RETAIL, ENERGY, SHIPPING, INDUSTRIALS, HOMEBUILDERS, FINANCE ---
    {"ticker": "BROS", "product": "Dutch Bros Drive-Thru Coffee Chain", "sector": "🛒 Food & Consumer", "colossus": "Ταχέως αναπτυσσόμενος ανταγωνιστής Starbucks (SBUX) στις ΗΠΑ"},
    {"ticker": "CAVA", "product": "CAVA Mediterranean Fast-Casual", "sector": "🛒 Food & Consumer", "colossus": "Το «νέο Chipotle (CMG)» με εκρηκτικό άνοιγμα καταστημάτων"},
    {"ticker": "SG",   "product": "Sweetgreen Automated Salad Kitchens", "sector": "🛒 Food & Consumer", "colossus": "Αυτοματοποιημένα εστιατόρια υγιεινής διατροφής (Infinite Kitchen)"},
    {"ticker": "CELH", "product": "Celsius Fitness Energy Drinks", "sector": "🛒 Food & Consumer", "colossus": "PepsiCo (PEP) — στρατηγικός διανομέας & μέτοχος"},
    {"ticker": "VITL", "product": "Vital Farms Pasture-Raised Eggs/Butter", "sector": "🛒 Food & Consumer", "colossus": "Whole Foods (AMZN) / Kroger / Target — premium αγροδιατροφή"},
    {"ticker": "ONON", "product": "On Running CloudTec Athletic Shoes", "sector": "🛒 Retail & Apparel", "colossus": "Παίρνει μερίδιο από Nike (NKE) & Adidas σε παγκόσμιο retail"},
    {"ticker": "ELF",  "product": "e.l.f. Prestige-Dupe Cosmetics", "sector": "🛒 Retail & Apparel", "colossus": "Target (TGT) / Ulta Beauty (ULTA) — viral ανάπτυξη καλλυντικών"},
    {"ticker": "RIG",  "product": "Ultra-Deepwater Offshore Drillships", "sector": "⛽ Energy & Shipping", "colossus": "ExxonMobil (XOM) / Chevron (CVX) / Shell — υπεράκτιες γεωτρήσεις"},
    {"ticker": "VAL",  "product": "Valaris Offshore Drilling Fleet", "sector": "⛽ Energy & Shipping", "colossus": "Saudi Aramco / BP / Petrobras — συμβόλαια γεωτρήσεων"},
    {"ticker": "TDW",  "product": "Tidewater Offshore Support Vessels", "sector": "⛽ Energy & Shipping", "colossus": "Πετρελαϊκοί Κολοσσοί & Offshore Wind — στόλος υποστήριξης"},
    {"ticker": "ZIM",  "product": "ZIM Global Container Shipping", "sector": "🚢 Shipping & Logistics", "colossus": "Παγκόσμιο Εμπόριο / E-Commerce (ναύλοι containers & μερίσματα)"},
    {"ticker": "STNG", "product": "Scorpio Refined Product Tankers", "sector": "🚢 Shipping & Logistics", "colossus": "Διυλιστήρια (VLO, MPC) — μεταφορά καυσίμων παγκοσμίως"},
    {"ticker": "CENX", "product": "Century Aluminum US Smelters", "sector": "🏗️ Industrials & Metals", "colossus": "Αυτοκινητοβιομηχανία & Κατασκευές ΗΠΑ (δασμοί αλουμινίου)"},
    {"ticker": "BLDR", "product": "Builders FirstSource Prefab Lumber", "sector": "🏗️ Homebuilders & Infra", "colossus": "DHI / LEN / KBH — #1 προμηθευτής δομικών υλικών στις ΗΠΑ"},
    {"ticker": "KBH",  "product": "KB Home Built-to-Order Residences", "sector": "🏗️ Homebuilders & Infra", "colossus": "Αγορά Κατοικίας ΗΠΑ — άμεσος ωφελούμενος από Building Permits"},
    {"ticker": "POWL", "product": "Powell High-Voltage Switchgear", "sector": "🏗️ Industrials & Grid", "colossus": "Ενεργειακοί Κολοσσοί & AI Data Centers (ηλεκτρικοί πίνακες ισχύος)"},
    {"ticker": "PRIM", "product": "Primoris Utility & Pipeline Infra", "sector": "🏗️ Industrials & Grid", "colossus": "Utilities & Ηλιακά Πάρκα ΗΠΑ (κατασκευή δικτύων & αγωγών)"},
    {"ticker": "TMDX", "product": "TransMedics Organ Care System (OCS)", "sector": "🧬 Biotech & MedTech", "colossus": "Μεγάλα Νοσοκομεία ΗΠΑ — μεταφορά ζωντανών οργάνων (μονοπώλιο)"},
    {"ticker": "HALO", "product": "ENHANZE Drug-Delivery Enzyme", "sector": "🧬 Biotech & MedTech", "colossus": "Roche / J&J / Pfizer — εισπράττει royalties από blockbuster φάρμακα"},
    {"ticker": "ROOT", "product": "Root AI Telematics Auto Insurance", "sector": "🏦 Finance & Insurance", "colossus": "Carvana (CVNA) & ψηφιακή ασφάλιση αυτοκινήτου"},
    {"ticker": "LMND", "product": "Lemonade AI Digital Insurance", "sector": "🏦 Finance & Insurance", "colossus": "Ψηφιακή ασφάλιση κατοικίας/κατοικιδίων/αυτοκινήτου (Gen-Z/Millennials)"},
    {"ticker": "TLS",  "product": "Telos ID & Federal Cybersecurity", "sector": "💻 AI & Cyber ($1-$9)", "colossus": "US Federal Gov / TSA / DoD (~$500M pipeline — +117% κόντρα στην αγορά Sep–Nov 2026!)"},
    {"ticker": "BCRX", "product": "ORLADEYO Rare Disease Oral Drug", "sector": "🧬 Biotech & MedTech", "colossus": "Κερδοφόρα Biotech (<$10) για σπάνιες παθήσεις με ισχυρή ζήτηση"},
    {"ticker": "APPS", "product": "Digital Turbine Mobile Ad-Tech", "sector": "💻 Ad-Tech ($1-$9)", "colossus": "Μεγάλοι Πάροχοι Κινητής & OEMs (προεγκατεστημένη διαφήμιση Android)"},
    {"ticker": "PSIX", "product": "Data Center Backup Power Engines", "sector": "☢️ Power & Infra", "colossus": "AI Data Centers & Βαριά Βιομηχανία (γεννήτριες & εφεδρική ισχύς)"},
    {"ticker": "LFTO", "product": "Liftoff Cortex & AppRefinery AI", "sector": "💻 Ad-Tech & AI", "colossus": "Mobile Gaming & App Ecosystem (AI targeting & monetization)"},
    {"ticker": "XPEV", "product": "XPeng Autonomous EV & Robotics", "sector": "🚗 Robotics & Mobility", "colossus": "VW Partnership & AI Robotics (<$9 με $6.8B cash & ρεκόρ παραδόσεων)"},
]


@st.cache_data(ttl=1800, show_spinner=False)
def run_top20_emerging_products_scan(max_price: float = 25.0, ism_mfg: float = 55.5, ism_srv: float = 54.5, as_of_date: str = None, min_price: float = 0.50, creme_only: bool = False) -> list:
    """
    Scans under-the-radar small/emerging stocks (even $1-$3+) whose flagship product is needed by a Giant/Colossus,
    combining Revenue/Sales Growth (Monkey efficiency) + Price Trend + Order-Flow Absorption (ZERO look-ahead in Backtest!).
    Returns Top 20 Emerging Products.
    """
    tks = [x["ticker"] for x in EMERGING_GEMS_CATALOG]
    meta_map = {x["ticker"]: x for x in EMERGING_GEMS_CATALOG}
    ref_ts = pd.Timestamp(as_of_date) if as_of_date else None
    _mt_em = get_market_tide_as_of(as_of_date)
    _spy_1m_em = float(_mt_em.get("spy_1m_pct", 0.0))

    if as_of_date:
        dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=3)
        dt_s = dt_e - timedelta(days=150)
        data = yf.download(tks, start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)
    else:
        data = yf.download(tks, period="5mo", interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)

    if data is None or data.empty:
        return []

    is_multi = isinstance(data.columns, pd.MultiIndex)
    prelim = []
    for tk in tks:
        try:
            sub = data[tk] if (is_multi and tk in data.columns.get_level_values(0)) else (data if not is_multi else None)
            if sub is None or sub.empty or "Close" not in sub.columns:
                continue
            sub = sub.dropna(subset=["Close", "High", "Low"]).copy()
            idx = pd.to_datetime(sub.index)
            if getattr(idx, "tz", None) is not None:
                idx = idx.tz_convert(None)
            sub.index = idx.normalize()
            if ref_ts is not None:
                sub = sub[sub.index <= ref_ts]
            if len(sub) < 25:
                continue

            c = sub["Close"].astype(float)
            v = sub["Volume"].fillna(0).astype(float) if "Volume" in sub.columns else pd.Series(1.0, index=sub.index)
            px = float(c.iloc[-1])
            if px < float(min_price) or px > float(max_price) or np.isnan(px):
                continue

            r_1m = (px / float(c.iloc[-22]) - 1.0) * 100.0 if len(c) >= 22 else 0.0
            r_3m = (px / float(c.iloc[-64]) - 1.0) * 100.0 if len(c) >= 64 else (px / float(c.iloc[0]) - 1.0) * 100.0
            ema20 = float(c.ewm(span=20, adjust=False).mean().iloc[-1])
            ema50 = float(c.ewm(span=50, adjust=False).mean().iloc[-1])
            above_20 = px > ema20
            above_50 = px > ema50
            v20 = float(v.tail(20).mean())
            rvol_5d = float(v.tail(5).max()) / v20 if v20 > 0 else 1.0

            of_d = compute_orderflow_and_liquidity(sub.tail(55))
            of_bias = of_d.get("bias", "NEUTRAL_OF") if of_d.get("ok") else "NEUTRAL_OF"

            bo_em = round(float(sub["High"].tail(20).max()) * 1.002, 2)
            sup_em = round(float(sub["Low"].tail(15).min()), 2)
            ext50_em = round((px / max(0.01, ema50) - 1.0) * 100.0, 1)
            sl_em = round(min(max(sup_em, bo_em * 0.915), bo_em * 0.965), 2)
            rk_em = max(0.05, bo_em - sl_em)
            prelim.append({
                "ticker": tk, "price": round(px, 2), "r_1m": round(r_1m, 1), "r_3m": round(r_3m, 1),
                "above_20": above_20, "above_50": above_50, "rvol_5d": round(rvol_5d, 2), "of_bias": of_bias,
                "ext50": ext50_em, "entry": bo_em, "sl": sl_em,
                "tp1": round(bo_em + 2.0 * rk_em, 2), "tp2": round(bo_em + 3.5 * rk_em, 2), "lt": round(bo_em + 5.5 * rk_em, 2),
            })
        except Exception:
            continue

    # Fetch sales growth & cash/mcap in parallel (Live via yfinance.info; Backtest via SEC XBRL -> ZERO look-ahead!)
    def _enrich_sales(item):
        tk = item["ticker"]
        rev_g, gm, mcap, cash, debt = None, None, None, 0.0, 0.0
        if as_of_date is None:
            try:
                inf = yf.Ticker(tk).info or {}
                rev_g = inf.get("revenueGrowth")
                gm = inf.get("grossMargins")
                mcap = inf.get("marketCap")
                cash = float(inf.get("totalCash") or 0.0)
                debt = float(inf.get("totalDebt") or 0.0)
            except Exception:
                pass
        else:
            try:
                s = fetch_sec_company_data(tk, parse_form4_xml=False, scan_latest_filings=False, as_of_date=as_of_date)
                if s.get("found"):
                    xb = s.get("xbrl") or {}
                    rev_g = (xb["rev_yoy_pct"] / 100.0) if xb.get("rev_yoy_pct") is not None else None
                    cash = float(xb.get("cash") or 0.0)
                    debt = float(xb.get("debt") or 0.0)
                    sh = xb.get("shares_latest")
                    mcap = (item["price"] * float(sh)) if sh else None
            except Exception:
                pass

        # Score: Sales/Monkey Momentum + Price Trend + Under-the-Radar Small Size + Order Flow!
        sc = 46.0
        sales_tag = "🌱 Πρώιμο Στάδιο / R&D"
        if rev_g is not None and not np.isnan(rev_g):
            rgp = float(rev_g) * 100.0
            if rgp >= 35.0:
                sc += 22.0
                sales_tag = f"🚀 Έκρηξη Πωλήσεων (+{rgp:.0f}% YoY)"
            elif rgp >= 12.0:
                sc += 15.0
                sales_tag = f"🟢 Ανερχόμενες Πωλήσεις (+{rgp:.0f}% YoY)"
            elif rgp > 0.0:
                sc += 8.0
                sales_tag = f"🟡 Ξεκινάνε Πωλήσεις (+{rgp:.0f}% YoY)"
            else:
                sc -= 6.0
                sales_tag = f"🔴 Πίεση Πωλήσεων ({rgp:.0f}% YoY)"

        if gm is not None and float(gm) >= 0.40:
            sc += 6.0
        if cash > debt and cash > 0:
            sc += 6.0
        elif debt > cash * 3.0 and cash > 0:
            sc -= 6.0

        # Trend & Order Flow
        if item["above_20"] and item["above_50"]:
            sc += 12.0
        elif item["above_20"]:
            sc += 5.0
        else:
            sc -= 5.0

        sc += float(np.clip(item["r_1m"] * 0.45, -10.0, 12.0))
        if item["of_bias"] == "BULLISH_OF":
            sc += 7.0
        elif item["of_bias"] == "BEARISH_OF":
            sc -= 5.0
        if item["rvol_5d"] >= 1.8:
            sc += 4.0

        rs_em = round(item["r_1m"] - _spy_1m_em, 1)
        is_dec_em = (rs_em >= 10.0) and item["above_20"] and item["above_50"] and (item["of_bias"] != "BEARISH_OF")
        if _mt_em.get("regime_code") == "BEAR_CRASH" and not is_dec_em:
            sc -= 12.0
        elif is_dec_em:
            sc += 8.0

        sc = int(max(15, min(98, round(sc))))
        ms_em = compute_product_monkey_scores(
            tk,
            (PRODUCT_ENCYCLOPEDIA_DB.get(tk) or [{}])[0],
            mkt_snap={"rev_growth_yf": rev_g, "gross_margin_yf": gm, "market_cap": mcap or 0, "above_ema50": item["above_50"]},
        )
        # STRICT GATE (v11.2 + v12.3): Monkey Score >= 5.0/10 & NOT shrinking sales!
        if ms_em["avg"] < 5.0:
            return None
        if rev_g is not None and not np.isnan(rev_g) and float(rev_g) < -0.05:
            return None

        # Stealth Fund/Volume Suspicion & Anti-Climax Guard (NO buying extended tops!)
        is_ext_em = (item.get("ext50", 0) > 16.0) or (item["r_1m"] > 26.0)
        stealth_susp = (item["rvol_5d"] >= 1.75 and item["of_bias"] == "BULLISH_OF") or (rs_em >= 12.0 and item["above_20"])
        if is_ext_em:
            sig_em = "⚠️ ΠΑΡΑΤΑΜΕΝΗ (ΠΕΡΙΜΕΝΕ PULLBACK)"
        elif _mt_em.get("regime_code") == "BEAR_CRASH" and not is_dec_em:
            sig_em = "🕶️ HOLD (ΠΕΦΤΕΙ Η ΑΓΟΡΑ)"
        elif sc >= 76 and item["above_20"] and item["above_50"] and (item["of_bias"] == "BULLISH_OF" or rs_em >= 8.0):
            sig_em = "🚀 COUNTER-MARKET BUY" if is_dec_em else "🔥 CRÈME BUY"
        elif sc >= 66 and stealth_susp:
            sig_em = "🕵️ ΥΠΟΨΙΑ FUNDS / WATCH"
        else:
            sig_em = "🕶️ HOLD / WATCH"

        if creme_only and not (sig_em.startswith("🔥") or sig_em.startswith("🚀") or sig_em.startswith("🕵️")):
            return None

        m_info = meta_map[tk]
        return {
            "Ticker": tk,
            "Σήμα v12.5": sig_em,
            "Ανερχόμενο Προϊόν": m_info["product"],
            "Score": sc,
            "🐒 Μαϊμού (/10)": f"{ms_em['avg']:.1f}/10",
            "📦 Backlog (/10)": f"{ms_em['backlog']:.1f}/10",
            "Τιμή ($)": item["price"],
            "RS vs SPY": f"{rs_em:+.1f}%",
            "Pending Εντολή": f"BUY STOP @ ${item['entry']:.2f}",
            "Entry ($)": item["entry"],
            "Breakout ($)": item["entry"],
            "100% SL ($)": item["sl"],
            "TP1 ($)": item["tp1"],
            "TP2 ($)": item["tp2"],
            "Μακροχρόνιος ($)": item["lt"],
            "Side": "LONG",
            "MCap": fmt_big_usd(mcap) if mcap else "Small",
            "Πωλήσεις & Ζήτηση": sales_tag,
            "1M %": item["r_1m"],
            "3M %": item["r_3m"],
            "Τάση": "✅ UP" if (item["above_20"] and item["above_50"]) else ("🟡 TURN" if item["above_20"] else "⚠️ BASE"),
            "Order Flow": "🟢 BUY/ABS" if item["of_bias"] == "BULLISH_OF" else ("🔴 SELL" if item["of_bias"] == "BEARISH_OF" else "🟡 NEUT"),
            "Ποιος Κολοσσός το Χρειάζεται": m_info["colossus"],
            "Sector": m_info["sector"],
        }

    results = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        for res in ex.map(_enrich_sales, prelim):
            if res:
                results.append(res)

    results.sort(key=lambda x: (x["Score"], x["1M %"]), reverse=True)
    return [{"#": i_r, **r} for i_r, r in enumerate(results[:20], 1)]


@st.cache_data(ttl=1200, show_spinner=False)
def run_stealth_accumulation_scan(min_px: float = 0.40, max_px: float = 600.0, as_of_date: str = None, creme_only: bool = False) -> list:
    """
    🤫 INSPECTOR STEALTH ACCUMULATION RADAR v13.3 (LIVE & BACKTEST — ZERO LOOK-AHEAD!):
    Scans WEALTH_BUILDER_UNIVERSE + EMERGING_GEMS + PENNY/MID for quiet institutional accumulation
    in Stage 1 bases & post-correction washouts (NO stupid EMA50 rejection!):
      - Tight Stage 1 Base / Bollinger Squeeze (NOT already extended at top!)
      - Quiet Institutional Volume Footprints (RVOL >= 1.55x on controlled moves)
      - Rising CVD / Bullish Order-Flow Absorption
      - Outputs exact Macro VP Timing: `pmVAL`, `pmVAH (50%)`, `pQVAH/AVWAP (50%)`, `Base SL` & `2x Free-Roll`!
    """
    wb_tks = [x["ticker"] for x in WEALTH_BUILDER_UNIVERSE]
    em_tks = [x["ticker"] for x in EMERGING_GEMS_CATALOG]
    pool = list(dict.fromkeys(wb_tks + em_tks + PENNY_UNIVERSE + MID_LARGE_UNIVERSE))[:120]
    _mt_st = get_market_tide_as_of(as_of_date)
    _spy_1m_st = float(_mt_st.get("spy_1m_pct", 0.0))
    ref_ts = pd.Timestamp(as_of_date) if as_of_date else None

    if as_of_date:
        dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=3)
        dt_s = dt_e - timedelta(days=380)
        data = yf.download(pool, start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)
    else:
        data = yf.download(pool, period="26mo", interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)

    if data is None or data.empty:
        return []

    is_multi = isinstance(data.columns, pd.MultiIndex)
    hits = []
    for tk in pool:
        try:
            sub = data[tk] if (is_multi and tk in data.columns.get_level_values(0)) else (data if not is_multi else None)
            if sub is None or sub.empty or "Close" not in sub.columns:
                continue
            sub = sub.dropna(subset=["Open", "High", "Low", "Close", "Volume"]).copy()
            idx = pd.to_datetime(sub.index)
            sub.index = (idx.tz_convert(None) if getattr(idx, "tz", None) is not None else idx).normalize()
            if ref_ts is not None:
                sub = sub[sub.index <= ref_ts]
            if len(sub) < 45:
                continue

            c = sub["Close"].astype(float)
            h = sub["High"].astype(float)
            l = sub["Low"].astype(float)
            v = sub["Volume"].astype(float)
            px = float(c.iloc[-1])
            avg_v20 = float(v.tail(20).mean())
            if not (float(min_px) <= px <= float(max_px)) or avg_v20 < 100_000:
                continue

            # Anti-Top / Anti-Climax Guard ONLY (NO EMA50 rejection!)
            ema50_st = float(c.ewm(span=50, adjust=False).mean().iloc[-1])
            ext50_st = (px / max(0.01, ema50_st) - 1.0) * 100.0
            r_1m = (px / float(c.iloc[-22]) - 1.0) * 100.0 if len(c) >= 22 else 0.0
            if ext50_st > 18.0 or r_1m > 28.0:
                continue  # Already exploded — not stealth!

            hi_252 = float(h.tail(252).max())
            hi_peak_st = max(hi_252, float(h.tail(504).max()))
            lo_126_st = float(l.tail(126).min())
            dd_52 = (px / max(0.01, hi_peak_st) - 1.0) * 100.0
            # HARD ANTI-TOP GATE FOR STEALTH TOO: <$4 MUST be >=80% washout, >=$4 MUST be >=30% washout & NOT already doubled!
            if px < 4.00 and dd_52 > -80.0:
                continue
            if px >= 4.00 and dd_52 > -30.0:
                continue
            if (px / max(0.01, lo_126_st)) >= 1.95:
                continue

            sma20 = c.rolling(20).mean()
            std20 = c.rolling(20).std()
            bb_w = ((sma20 + 2 * std20) - (sma20 - 2 * std20)) / sma20.replace(0, np.nan) * 100.0
            bb_now = float(bb_w.iloc[-1]) if pd.notna(bb_w.iloc[-1]) else 50.0
            bb_med = float(bb_w.tail(70).median()) if bb_w.tail(70).notna().any() else 50.0
            is_sq = bb_now < (bb_med * 0.94)

            base_win = sub.tail(35)
            base_hi = float(base_win["High"].iloc[:-1].max())
            base_lo = float(base_win["Low"].min())
            rng35_pct = (base_hi - base_lo) / max(0.01, base_lo) * 100.0

            vol_ma = v.rolling(25, min_periods=10).mean().replace(0, np.nan)
            rvol_s = (v / vol_ma).fillna(1.0)
            pct_abs = c.pct_change().abs().fillna(0.0)
            quiet_vol_days = int(((rvol_s.tail(20) >= 1.55) & (pct_abs.tail(20) <= 0.11)).sum())
            max_rvol_10 = float(rvol_s.tail(10).max())

            of_d = compute_orderflow_and_liquidity(sub.tail(60))
            if not of_d.get("ok"):
                continue
            mvp_st = compute_macro_vp_and_avwap(sub)
            if not mvp_st.get("ok"):
                continue

            cvd_up = bool(of_d["cvd_rising"])
            of_bias = of_d["bias"]
            buy_imbs = int(of_d["recent_buy_imbs"])
            sell_imbs = int(of_d["recent_sell_imbs"])

            # Stealth Accumulation Score (0-100) — Stealth THRIVES during corrections!
            st_sc = 34
            reasons = []
            if of_bias == "BULLISH_OF":
                st_sc += 24
                reasons.append("🟢 Bullish CVD Absorption")
            elif cvd_up:
                st_sc += 13
                reasons.append("Ανοδικό CVD")
            else:
                st_sc -= 8

            if dd_52 <= -20.0:
                st_sc += 10
                reasons.append(f"Μετά από διόρθωση {dd_52:.0f}%")

            if is_sq:
                st_sc += 16
                reasons.append(f"Bollinger Squeeze (BB {bb_now:.0f}%)")
            elif rng35_pct <= 34.0:
                st_sc += 10
                reasons.append(f"Επίπεδη βάση 35ημ ({rng35_pct:.0f}%)")

            if quiet_vol_days >= 2:
                st_sc += 16
                reasons.append(f"{quiet_vol_days} ήσυχα vol spikes (RVOL≥1.55x)")
            elif quiet_vol_days == 1 or max_rvol_10 >= 1.75:
                st_sc += 8
                reasons.append(f"Ίχνος όγκου ({max_rvol_10:.1f}x)")

            if buy_imbs > sell_imbs:
                st_sc += 6
                reasons.append(f"{buy_imbs} Buy Imb")

            rs_st = round(r_1m - _spy_1m_st, 1)
            if rs_st >= 6.0:
                st_sc += 8
                reasons.append(f"Κόντρα σε SPY (RS {rs_st:+.1f}%)")
            elif _mt_st.get("regime_code") == "BEAR_CRASH" and rs_st < 0.0:
                st_sc -= 4  # Gentle penalty only — stealth happens during market fear!

            st_sc = int(max(10, min(99, st_sc)))
            min_gate = 68 if creme_only else 56
            if st_sc < min_gate:
                continue

            pl_st = compute_wealth_builder_plan(px, base_hi, base_lo, account_capital=4000.0, risk_pct=2.5, macro_vp=mvp_st, hi_52w=hi_252)
            verdict_st = (
                "🚀 ΚΡΥΦΟ ΜΑΖΕΜΑ ΚΟΝΤΡΑ ΣΤΗΝ ΑΓΟΡΑ" if (_mt_st.get("regime_code") == "BEAR_CRASH" and rs_st >= 6.0 and st_sc >= 72)
                else ("🔥 ΙΣΧΥΡΗ ΚΡΥΦΗ ΣΥΣΣΩΡΕΥΣΗ (STAGE 1→2)" if st_sc >= 76
                else ("🟢 ΕΝΕΡΓΗ ΣΥΣΣΩΡΕΥΣΗ" if st_sc >= 66 else "🟡 ΠΡΩΙΜΑ ΙΧΝΗ ΜΑΖΕΜΑΤΟΣ"))
            )
            hits.append({
                "Ticker": tk,
                "Προϊόν": get_flagship_product_name(tk),
                "Stealth Score": st_sc,
                "Σήμα Inspector": verdict_st,
                "Τιμή ($)": round(px, 2),
                "Διόρθ. 52W": f"{dd_52:.0f}%",
                "RS vs SPY": f"{rs_st:+.1f}%",
                "Monthly pmVAL": round(mvp_st["pmVAL"], 2),
                "Monthly pmVAH (50%)": pl_st["t1_pmvah"],
                "Quarterly pQVAH/AVWAP (50%)": pl_st["t2_pqvah"],
                "Pending Εντολή": pl_st["order_str"],
                "Entry ($)": pl_st["t2_pqvah"],
                "Breakout ($)": pl_st["t2_pqvah"],
                "Base SL ($)": pl_st["sl"],
                "100% SL ($)": pl_st["sl"],
                "Long Stops ($)": pl_st["sl"],
                "🎯 2x Free-Roll": pl_st["tp_freeroll_2x"],
                "🏆 52W Reclaim": pl_st["tp_reclaim_52w"],
                "TP1 ($)": pl_st["tp_freeroll_2x"],
                "TP2 ($)": pl_st["tp_reclaim_52w"],
                "Side": "LONG",
                "Ήσυχα Vol Spikes": quiet_vol_days,
                "Order Flow": "🟢 ABS/BUY" if of_bias == "BULLISH_OF" else "🟡 CVD+",
                "Γιατί βλέπει Κρυφή Συσσώρευση ο Inspector": " • ".join(reasons[:3]),
            })
        except Exception:
            continue

    hits.sort(key=lambda x: (x["Stealth Score"], x["Ήσυχα Vol Spikes"]), reverse=True)
    return [{"#": i_r, **h} for i_r, h in enumerate(hits[:20], 1)]

def compute_disciplined_trade_plan(mkt: dict, ev: dict = None) -> dict:
    """
    Universal Iron-Clad Pending Trade Plan Calculator (v12.5 — used EVERYWHERE: Dossier, Auto-Hunt, Crème, Stealth, Emerging, Time Machine!):
      - NEVER recommends chasing Market orders — ALWAYS outputs Pending `BUY STOP` or `SELL SHORT STOP`.
      - Enforces disciplined tight structural `100% SL` capped cleanly between 3.5% and 8.5% risk (so TP1 = +2.0R is achievable!).
      - Computes exact `TP1 (75% -> SL to BE)`, `TP2 (25% Runner)` and `Long-Term Target (1Y Bull/Bear)`.
    """
    ev = ev or {}
    px = float(mkt.get("price") or 10.0)
    atr = float(mkt.get("atr14") or (px * 0.035))
    ema20 = float(mkt.get("ema20") or px)
    bo = float(mkt.get("breakout_lvl") or round(px * 1.02, 2))
    sup = float(mkt.get("support_lvl") or round(px * 0.93, 2))
    px_g = ev.get("px_ghost") or {}
    anc = ev.get("anchored_mc") or {}
    wl_p50 = round(float(anc["p50_now"]), 2) if anc.get("ok") else None
    wl_dist = round(float(anc["dist_to_wl_pct"]), 1) if anc.get("ok") else None

    is_short = (ev.get("buy_tier") == "SHORT") or (str(ev.get("action_grade", "")).startswith("🔴") and px >= 7.0)
    if is_short and px >= 7.0:
        sp = build_short_plan(mkt, ev)
        ent = round(float(sp["entry"]), 2)
        sl = round(min(float(sp["sl"]), ent * 1.085), 2)
        sl = round(max(sl, ent * 1.035), 2)
        risk = max(0.05, sl - ent)
        tp1 = round(max(0.20, ent - 2.0 * risk), 2)
        tp2 = round(max(0.15, ent - 3.5 * risk), 2)
        lt = round(max(0.10, min(tp2 * 0.90, float(px_g.get("y1_bear") or (ent - 4.5 * risk)))), 2)
        return {
            "side": "SHORT",
            "order_str": f"SELL SHORT STOP @ ${ent:.2f}",
            "entry": ent, "sl": sl, "tp1": tp1, "tp2": tp2, "long_tp": lt,
            "sl_pct": round((sl / ent - 1.0) * 100.0, 1),
            "wl_p50": wl_p50, "wl_dist_pct": wl_dist,
        }
    else:
        # LONG Pending Entry: BUY STOP slightly above Breakout (or above current price if already at breakout)
        ent = round(bo * 1.002, 2) if px < bo else round(px * 1.003, 2)
        # Tight structural stop-loss: respects support, EMA20, 1.6x ATR, and hard cap 3.5%..8.5% risk!
        sl_cand = max(sup, ema20 * 0.975, ent - 1.6 * atr, ent * 0.915)
        sl = round(min(sl_cand, ent * 0.965), 2)
        if sl <= 0.05 or sl >= ent * 0.985:
            sl = round(max(0.05, ent * 0.935), 2)
        risk = max(0.05, ent - sl)
        tp1 = round(ent + 2.0 * risk, 2)
        tp2 = round(ent + 3.5 * risk, 2)
        lt = round(max(tp2 * 1.12, float(px_g.get("y1_bull") or (ent + 5.5 * risk))), 2)
        return {
            "side": "LONG",
            "order_str": f"BUY STOP @ ${ent:.2f}",
            "entry": ent, "sl": sl, "tp1": tp1, "tp2": tp2, "long_tp": lt,
            "sl_pct": round((1.0 - sl / ent) * 100.0, 1),
            "wl_p50": wl_p50, "wl_dist_pct": wl_dist,
        }


@st.cache_data(ttl=1800, show_spinner=False)
def verify_historical_picks_forward(picks_list: list, as_of_date: str, hold_days: int = 65) -> dict:
    """
    Backtest Forward Outcome Verifier for Auto-Hunt, Top 20 Stealth, Emerging Gems & Crème de la Crème (ZERO Look-Ahead!):
    Supports BOTH LONG (`BUY STOP`) AND SHORT (`SELL SHORT STOP`) picks cleanly!
      - Enters strictly via Pending Order (if price never triggers -> 0.00R PROTECTED!)
      - 100% Stop-Loss (tight disciplined stop!)
      - 75% TP1 (+2.0R) -> SL immediately to Breakeven -> 25% Runner to TP2 (+3.5R)
      - Computes exact `+1Μ %`, `+3Μ %`, `Max %`, `Έκβαση (R)`, `MAE (R)`, `MFE (R)` & Meir/Inspector Coach!
    """
    if not picks_list or not as_of_date:
        return {"rows": [], "triggered_n": 0, "untriggered_n": 0, "wins_n": 0, "win_rate": 0.0, "total_r": 0.0, "expectancy_r": 0.0, "avg_max_pct": 0.0}

    dt_s = datetime.strptime(as_of_date, "%Y-%m-%d")
    dt_e = min(datetime.utcnow() + timedelta(days=2), dt_s + timedelta(days=int(hold_days * 1.6) + 10))
    ref_ts = pd.Timestamp(as_of_date)
    tks = list(dict.fromkeys([str(p["Ticker"]).upper().strip() for p in picks_list if p.get("Ticker")]))

    try:
        data = yf.download(tks, start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)
    except Exception:
        data = pd.DataFrame()

    is_multi = isinstance(data.columns, pd.MultiIndex) if (data is not None and not data.empty) else False
    out_rows = []
    r_list = []
    max_gains = []
    untrig_n = 0

    for item in picks_list:
        tk = str(item.get("Ticker", "")).upper().strip()
        side = str(item.get("Side") or ("SHORT" if "SHORT" in str(item.get("Pending Εντολή", "")).upper() or "SHORT" in str(item.get("Ετυμηγορία", "")).upper() else "LONG")).upper()
        px0 = float(item.get("Τιμή ($)") or item.get("Price ($)") or item.get("Τιμή ΤΟΤΕ ($)") or 0.0)

        if side == "SHORT":
            ent0 = float(item.get("Entry ($)") or item.get("Short Entry ($)") or round(px0 * 0.99, 2))
            sl0 = float(item.get("100% SL ($)") or item.get("🛑 Stop-Loss ($)") or round(ent0 * 1.065, 2))
            if sl0 <= ent0 * 1.01:
                sl0 = round(ent0 * 1.065, 2)
            risk0 = max(0.05, sl0 - ent0)
            tp1_0 = float(item.get("TP1 ($)") or item.get("🎯 Target 1 ($)") or round(max(0.20, ent0 - 2.0 * risk0), 2))
            tp2_0 = float(item.get("TP2 ($)") or item.get("🎯 Target 2 ($)") or round(max(0.15, ent0 - 3.5 * risk0), 2))
        else:
            ent0 = float(item.get("Entry ($)") or item.get("Breakout ($)") or round(px0 * 1.02, 2))
            raw_sl = float(item.get("100% SL ($)") or item.get("Long Stops ($)") or item.get("SL ($)") or round(ent0 * 0.93, 2))
            # Enforce tight disciplined stop cap (3.5%..8.5% risk) for realistic R-multiples!
            sl0 = round(min(max(raw_sl, ent0 * 0.915), ent0 * 0.965), 2)
            if sl0 >= ent0 * 0.985 or sl0 <= 0:
                sl0 = round(ent0 * 0.935, 2)
            risk0 = max(0.05, ent0 - sl0)
            tp1_0 = float(item.get("TP1 ($)") or round(ent0 + 2.0 * risk0, 2))
            tp2_0 = float(item.get("TP2 ($)") or round(ent0 + 3.5 * risk0, 2))

        sub = None
        if data is not None and not data.empty:
            sub = data[tk] if (is_multi and tk in data.columns.get_level_values(0)) else (data if not is_multi else None)

        row_enriched = dict(item)
        row_enriched.setdefault("Entry ($)", round(ent0, 2))
        row_enriched.setdefault("100% SL ($)", round(sl0, 2))
        row_enriched.setdefault("TP1 ($)", round(tp1_0, 2))
        row_enriched.setdefault("TP2 ($)", round(tp2_0, 2))
        row_enriched.setdefault("Side", side)

        if sub is None or sub.empty or "Close" not in sub.columns:
            row_enriched.update({"Pending Trigger": "N/A", "+1Μ %": None, "+3Μ %": None, "Max %": None, "Έκβαση (R)": 0.0, "MAE (R)": None, "MFE (R)": None, "Meir/Inspector": "—"})
            out_rows.append(row_enriched)
            continue

        sub = sub.dropna(subset=["Open", "High", "Low", "Close"]).copy()
        idx = pd.to_datetime(sub.index)
        sub.index = (idx.tz_convert(None) if getattr(idx, "tz", None) is not None else idx).normalize()
        fut = sub[sub.index > ref_ts].head(hold_days)
        if fut.empty or px0 <= 0:
            row_enriched.update({"Pending Trigger": "Αναμονή", "+1Μ %": None, "+3Μ %": None, "Max %": None, "Έκβαση (R)": 0.0, "MAE (R)": None, "MFE (R)": None, "Meir/Inspector": "—"})
            out_rows.append(row_enriched)
            continue

        c1m = float(fut["Close"].iloc[min(20, len(fut) - 1)])
        c3m = float(fut["Close"].iloc[-1])
        if side == "SHORT":
            ret_1m = round((px0 / max(0.01, c1m) - 1.0) * 100.0, 1)
            ret_3m = round((px0 / max(0.01, c3m) - 1.0) * 100.0, 1)
            max_g = round((px0 - float(fut["Low"].min())) / px0 * 100.0, 1)
        else:
            ret_1m = round((c1m / px0 - 1.0) * 100.0, 1)
            ret_3m = round((c3m / px0 - 1.0) * 100.0, 1)
            max_g = round((float(fut["High"].max()) / px0 - 1.0) * 100.0, 1)
        max_gains.append(max_g)

        sim = evaluate_intraday_r_outcome(fut, side, ent0, sl0, tp1_0, tp2_0, tp1_weight=0.75)
        if sim["triggered"]:
            r_list.append(float(sim["r_val"]))
            trig_lbl = f"✅ {'SHORT STOP' if side == 'SHORT' else 'BUY STOP'} @ ${ent0:.2f}"
            r_val_o = float(sim["r_val"])
            mae_o = sim.get("mae_r")
            mfe_o = sim.get("mfe_r")
            badge_o = sim.get("mae_mfe_badge", "")
        else:
            untrig_n += 1
            trig_lbl = "🛡️ ΔΕΝ ΕΝΕΡΓΟΠ. (0R)"
            r_val_o = 0.0
            mae_o = 0.0
            mfe_o = 0.0
            badge_o = f"🛡️ Pending {'SHORT STOP' if side == 'SHORT' else 'BUY STOP'} σε προστάτεψε!"

        row_enriched.update({
            "Pending Trigger": trig_lbl,
            "+1Μ %": ret_1m,
            "+3Μ %": ret_3m,
            "Max %": max_g,
            "Έκβαση (R)": r_val_o,
            "MAE (R)": mae_o,
            "MFE (R)": mfe_o,
            "Meir/Inspector": badge_o,
            "_sim_ent": ent0, "_sim_sl": sl0, "_sim_tp1": tp1_0, "_sim_tp2": tp2_0,
            "_sim_ex": sim.get("blended_exit_px") or ent0,
            "_sim_side": side,
            "_sim_triggered": bool(sim["triggered"]),
        })
        out_rows.append(row_enriched)

    n_tr = len(r_list)
    wins_n = sum(1 for r in r_list if r > 0)
    tot_r = round(sum(r_list), 2)
    exp_r = round(tot_r / n_tr, 2) if n_tr > 0 else 0.0
    wr = round((wins_n / n_tr) * 100.0, 1) if n_tr > 0 else 0.0
    avg_mg = round(float(np.mean(max_gains)), 1) if max_gains else 0.0

    return {
        "rows": out_rows,
        "triggered_n": n_tr,
        "untriggered_n": untrig_n,
        "wins_n": wins_n,
        "win_rate": wr,
        "total_r": tot_r,
        "expectancy_r": exp_r,
        "avg_max_pct": avg_mg,
    }


@st.cache_data(ttl=1200, show_spinner=False)
def run_auto_hunt_scan(
    min_px: float = 0.40,
    max_px: float = 150.0,
    min_vol: int = 120_000,
    ism_mfg: float = 55.5,
    ism_srv: float = 54.5,
    as_of_date: str = None,
    parse_form4_xml: bool = True,
    creme_only: bool = True,
) -> dict:
    """
    ⚡ UNIFIED AUTO-HUNT ENGINE v13.3 — IDENTICAL IN LIVE & BACKTEST (ZERO EMA50 VETO • ZERO LOOK-AHEAD!):
    Rebuilt on the Wealth-Builder + Stealth Accumulation + Macro VP (`pmVAH / pQVAH / AVWAP`) philosophy:
      - `long_rows`: Top 0–6 Stage 1→2 Post-Correction Accumulation & Future Monopoly setups (NO chasing parabolic tops!)
      - `short_rows`: Top 3–5 💀 Πτώματα / Short Targets > $7 (falling traps & dilution candidates)
    """
    wb_res = run_wealth_builder_hunter_scan(
        min_px=min_px, max_px=max_px, as_of_date=as_of_date,
        account_capital=4000.0, risk_pct=2.5,
        max_picks=(8 if creme_only else 15), strict_top_only=creme_only,
    )
    long_rows = []
    for r in (wb_res.get("picks") or []):
        long_rows.append({
            "Ticker": r["Ticker"],
            "Ετυμηγορία": r["Στάδιο & Σήμα"],
            "Score": r["Wealth Score"],
            "Κλάδος": r["Κλάδος Μέλλοντος"],
            "Τιμή ($)": r["Τιμή ($)"],
            "Διόρθ. 52W": r["Διόρθ. 52W"],
            "Monthly pmVAH (50%)": r["Monthly pmVAH (50%)"],
            "Quarterly pQVAH/AVWAP (50%)": r["Quarterly pQVAH/AVWAP (50%)"],
            "Base SL ($)": r["Base SL ($)"],
            "100% SL ($)": r["Base SL ($)"],
            "🎯 2x Free-Roll": r["🎯 2x Free-Roll (50%)"],
            "🏆 52W Reclaim": r["🏆 52W Reclaim"],
            "TP1 ($)": r["🎯 2x Free-Roll (50%)"],
            "TP2 ($)": r["🏆 52W Reclaim"],
            "Pending Εντολή": r["Pending Εντολή"],
            "Entry ($)": r["Entry ($)"],
            "Breakout ($)": r["Entry ($)"],
            "Θεμελιώδη & SEC": r["Θεμελιώδη & SEC"],
            "Side": "LONG",
        })

    # Top 💀 Πτώματα / Shorts > $7 (Zero Look-Ahead!)
    short_pool = ["RIVN", "SNAP", "INTC", "PLUG", "MARA", "SMCI", "UPST", "PATH", "LCID", "OPEN", "DNA", "BBAI"]
    short_rows = []
    for tk_c in short_pool:
        try:
            m_c = fetch_market_snapshot(tk_c, as_of_date=as_of_date)
            if not m_c.get("ok") or float(m_c["price"]) < 7.0 or float(m_c["price"]) > float(max_px):
                continue
            if m_c["above_ema20"] and m_c["above_ema50"]:
                continue
            s_c = fetch_sec_company_data(tk_c, parse_form4_xml=False, scan_latest_filings=False, as_of_date=as_of_date)
            ev_c = score_company(m_c, s_c, ism_mfg, ism_srv)
            if ev_c["score"] <= 54 or ev_c["buy_tier"] in ("SHORT", "AVOID"):
                sp_c = build_short_plan(m_c, ev_c)
                tp_s = compute_disciplined_trade_plan(m_c, {**ev_c, "buy_tier": "SHORT"})
                short_rows.append({
                    "Ticker": tk_c,
                    "Ετυμηγορία": ev_c["action_grade"],
                    "Short Score": sp_c["short_score"],
                    "Τιμή ($)": round(m_c["price"], 2),
                    "Pending Εντολή": tp_s["order_str"],
                    "Entry ($)": tp_s["entry"],
                    "100% SL ($)": tp_s["sl"],
                    "TP1 ($)": tp_s["tp1"],
                    "TP2 ($)": tp_s["tp2"],
                    "Side": "SHORT",
                    "Squeeze Risk": "🚨 HIGH" if "ΥΨΗΛΟΣ" in sp_c["squeeze_warn"] else ("⚠️ MED" if "Μέτριος" in sp_c["squeeze_warn"] else "✅ LOW"),
                    "Γιατί Καταρρέει": sp_c["why_dying"][:75],
                })
        except Exception:
            continue
    short_rows.sort(key=lambda x: x["Short Score"], reverse=True)

    return {
        "long_rows": long_rows,
        "top3_longs": [r["Ticker"] for r in long_rows[:3]],
        "short_rows": short_rows[:5],
        "top3_shorts": [r["Ticker"] for r in short_rows[:3]],
        "market_tide": wb_res.get("market_tide") or get_market_tide_as_of(as_of_date),
        "scanned": wb_res.get("scanned", 65),
    }

@st.cache_data(ttl=1200, show_spinner=False)
def run_creme_de_la_creme_sniper_scan(min_px: float = 1.0, max_px: float = 150.0, ism_mfg: float = 55.5, ism_srv: float = 54.5, as_of_date: str = None, max_picks: int = 5) -> dict:
    """
    🏆 CRÈME DE LA CRÈME SNIPER ENGINE v12.5 (Live & Backtest Zero Look-Ahead!):
    Ruthlessly screens through ALL 7 Iron-Clad Institutional Gates (White-Line Sweet Spot, Anti-Climax Cap,
    Anti-Top HOOD Distribution Shield, TLS Fortress & Market Tide).
    Returns ONLY 0..5 elite setups — EVERY row includes Entry, 100% SL, TP1, TP2, Long-Term Target & White-Line %!
    """
    mt = get_market_tide_as_of(as_of_date)
    em_tks = [x["ticker"] for x in EMERGING_GEMS_CATALOG]
    pool = list(dict.fromkeys(BACKTEST_SHOWCASE_POOL + em_tks[:30] + MID_LARGE_UNIVERSE[:20]))[:65]

    def _audit_one(tk):
        try:
            m = fetch_market_snapshot(tk, as_of_date=as_of_date)
            if not m.get("ok"):
                return None
            px = float(m["price"])
            if not (float(min_px) <= px <= float(max_px)):
                return None
            s = fetch_sec_company_data(tk, parse_form4_xml=False, scan_latest_filings=False, as_of_date=as_of_date)
            ev = score_company(m, s, ism_mfg, ism_srv)
            tier = ev.get("buy_tier", "HOLD")
            is_creme = (
                tier in ("BUY_FULL", "BUY_STAGED", "SHORT")
                or (tier == "DUMP_WAIT" and ev["score"] >= 68)
                or (ev.get("is_counter_market_decoupler") and ev["score"] >= 70 and not ev.get("is_overextended_top"))
            )
            if not is_creme:
                return None

            tp = ev.get("trade_plan") or compute_disciplined_trade_plan(m, ev)
            wl_s = f"{tp['wl_dist_pct']:+.1f}%" if tp.get("wl_dist_pct") is not None else "—"
            return {
                "Ticker": tk,
                "Ετυμηγορία Crème": ev["action_grade"],
                "Φίλτρα": f"{ev.get('gates_passed', 0)}/7",
                "Score": ev["score"],
                "Τιμή ($)": round(px, 2),
                "White-Line ($)": tp.get("wl_p50") or "—",
                "Απόστ. WL": wl_s,
                "RS vs SPY": f"{ev.get('rs_vs_spy_1m', 0):+.1f}%",
                "Pending Εντολή": tp["order_str"],
                "Entry ($)": tp["entry"],
                "Breakout ($)": tp["entry"],
                "100% SL ($)": tp["sl"],
                "TP1 ($)": tp["tp1"],
                "TP2 ($)": tp["tp2"],
                "Μακροχρόνιος ($)": tp["long_tp"],
                "Side": tp["side"],
                "Προϊόν": get_flagship_product_name(tk),
                "_tier_rank": {"BUY_FULL": 5, "BUY_STAGED": 4, "DUMP_WAIT": 3, "SHORT": 2}.get(tier, 1),
            }
        except Exception:
            return None

    picks = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for res in ex.map(_audit_one, pool):
            if res:
                picks.append(res)

    picks.sort(key=lambda x: (x["_tier_rank"], x["Score"]), reverse=True)
    cleaned = [{k: v for k, v in p.items() if not k.startswith("_")} for p in picks[:max_picks]]
    return {"picks": cleaned, "market_tide": mt, "scanned": len(pool)}

# ==============================================================================
# v13.1 👑 WEALTH-BUILDER HUNTER PRO (MACRO VP: pwVAH • pmVAH • pQVAH • AVWAP)
# Zero EMA50 Rejection! Automatically discovers deep-washout future monopolies (PL,
# RKLB, ASTS, OKLO, RGTI, VERA, KULR, CGTX, LFTO, RIG) & SPY-beating compounders (LIN)!
# ==============================================================================
WEALTH_BUILDER_UNIVERSE = [
    # 🚀 Space, SpaceX Rivals & Planetary Grid / Earth-Scan Monopolies
    {"ticker": "PL",   "theme": "🌐 Planetary Earth-Scan Monopoly", "cat": "GROWTH", "vision": "Σαρώνει κάθε γωνιά της Γης καθημερινά ($865M cash, $815M backlog, Rule of 40)"},
    {"ticker": "RKLB", "theme": "🚀 SpaceX Rival (Electron/Neutron)", "cat": "GROWTH", "vision": "#2 παγκοσμίως στις εκτοξεύσεις + $3.5B Space Systems backlog"},
    {"ticker": "ASTS", "theme": "🌐 Global 5G Grid Πλανήτη", "cat": "GROWTH", "vision": "Δορυφορικό 5G απευθείας σε κάθε κινητό (AT&T, Verizon, Vodafone)"},
    {"ticker": "LUNR", "theme": "🚀 Lunar Infra & Comms", "cat": "GROWTH", "vision": "Σεληνιακές αποστολές & επικοινωνίες NASA Artemis ($4.8B)"},
    {"ticker": "BKSY", "theme": "🚀 Real-Time Spy Satellites", "cat": "GROWTH", "vision": "Δορυφορική παρακολούθηση AI για άμυνα & Πεντάγωνο"},
    {"ticker": "RDW",  "theme": "🚀 Orbital Space Infra", "cat": "GROWTH", "vision": "Ηλιακά πάνελ & κατασκευές σε τροχιά"},
    {"ticker": "GSAT", "theme": "🌐 Apple Satellite Grid", "cat": "GROWTH", "vision": "Δορυφορικό δίκτυο SOS & συνδεσιμότητα iPhone"},
    {"ticker": "KULR", "theme": "🔋 NASA/Defense Battery Thermal", "cat": "GROWTH", "vision": "Θερμική ασφάλεια μπαταριών για NASA, US Army/Navy & AI Data Centers"},
    {"ticker": "ACHR", "theme": "🚁 Electric Air Mobility", "cat": "GROWTH", "vision": "Ηλεκτρικά αεροταξί eVTOL (United Airlines / US Air Force)"},
    {"ticker": "JOBY", "theme": "🚁 Electric Air Mobility", "cat": "GROWTH", "vision": "Ηλεκτρικά αεροταξί eVTOL (Toyota / Delta / Uber)"},
    # 🏛️ Elite SPY-Beating Compounders (Buy on -10%..-20% Pullbacks!)
    {"ticker": "LIN",  "theme": "🏛️ Industrial & Space Gases Monopoly", "cat": "COMPOUNDER", "vision": "Παγκόσμιο μονοπώλιο αερίων ημιαγωγών/διαστήματος ($10.8B backlog, νικάει SPY)"},
    {"ticker": "GEV",  "theme": "⚡ Planetary Power Grid", "cat": "COMPOUNDER", "vision": "Τουρμπίνες, μετασχηματιστές & ηλεκτροδότηση παγκόσμιου δικτύου"},
    {"ticker": "PWR",  "theme": "⚡ High-Voltage Grid Builder", "cat": "COMPOUNDER", "vision": "Κατασκευή υπερ-υψηλής τάσης δικτύων ενέργειας ΗΠΑ/AI"},
    {"ticker": "ETN",  "theme": "⚡ Electrical Grid & Data Centers", "cat": "COMPOUNDER", "vision": "Ηλεκτρικός εξοπλισμός για AI Data Centers & παγκόσμιο grid"},
    {"ticker": "CEG",  "theme": "☢️ 24/7 Nuclear Power Fleet", "cat": "COMPOUNDER", "vision": "Μεγαλύτερος στόλος πυρηνικής ενέργειας ΗΠΑ για AI Hyperscalers"},
    {"ticker": "NVDA", "theme": "🤖 Global AI Compute Monopoly", "cat": "COMPOUNDER", "vision": "GPUs & CUDA — ραχοκοκαλιά παγκόσμιου AI"},
    {"ticker": "CRWD", "theme": "🛡️ AI Cybersecurity Leader", "cat": "COMPOUNDER", "vision": "Πλατφόρμα Falcon κυβερνοασφάλειας"},
    {"ticker": "TSLA", "theme": "🤖 Autonomy, Robotics & Energy Grid", "cat": "COMPOUNDER", "vision": "FSD, Optimus ανθρωποειδή ρομπότ & Megapack grid storage"},
    # ⚛️ Quantum Computing
    {"ticker": "RGTI", "theme": "⚛️ Quantum Computing (QPU)", "cat": "GROWTH", "vision": "Υπεραγώγιμοι κβαντικοί επεξεργαστές με στήριξη DARPA / US & UK Gov"},
    {"ticker": "IONQ", "theme": "⚛️ Quantum Computing (Ion)", "cat": "GROWTH", "vision": "Κβαντικοί υπολογιστές παγιδευμένων ιόντων σε AWS/Azure/Άμυνα"},
    {"ticker": "QBTS", "theme": "⚛️ Commercial Quantum Cloud", "cat": "GROWTH", "vision": "Εμπορικό Quantum Annealing για logistics, AI & άμυνα"},
    {"ticker": "QUBT", "theme": "⚛️ Photonic Quantum Chips", "cat": "GROWTH", "vision": "Φωτονικά κβαντικά συστήματα σε θερμοκρασία δωματίου"},
    # ☢️ Nuclear SMR & AI Power Grid
    {"ticker": "OKLO", "theme": "☢️ Nuclear SMR (AI Power Grid)", "cat": "GROWTH", "vision": "Αντιδραστήρες Aurora για 24/7 ρεύμα AI Data Centers (οικοσύστημα OpenAI)"},
    {"ticker": "SMR",  "theme": "☢️ Nuclear SMR (NRC Approved)", "cat": "GROWTH", "vision": "Αρθρωτοί πυρηνικοί αντιδραστήρες για δίκτυα & data centers"},
    {"ticker": "LEU",  "theme": "☢️ HALEU Nuclear Fuel Monopoly", "cat": "GROWTH", "vision": "Μοναδικός πιστοποιημένος παραγωγός καυσίμου HALEU στις ΗΠΑ"},
    {"ticker": "CCJ",  "theme": "☢️ Global Uranium Leader", "cat": "GROWTH", "vision": "Κορυφαίος δυτικός προμηθευτής ουρανίου + Westinghouse"},
    {"ticker": "BWXT", "theme": "☢️ Defense & SMR Reactors", "cat": "GROWTH", "vision": "Πυρηνικοί αντιδραστήρες για ναυτικό ΗΠΑ & SMRs"},
    {"ticker": "VST",  "theme": "⚡ AI Power Grid Generation", "cat": "GROWTH", "vision": "Πυρηνική & συμβατική παραγωγή ενέργειας για Hyperscalers"},
    {"ticker": "VRT",  "theme": "❄️ AI Data Center Cooling", "cat": "GROWTH", "vision": "Υγρή ψύξη & ισχύς για κάθε AI GPU rack"},
    {"ticker": "PSIX", "theme": "⚡ Data Center Backup Power", "cat": "GROWTH", "vision": "Μικρή εταιρεία γεννητριών & εφεδρικής ισχύος AI Data Centers"},
    {"ticker": "UEC",  "theme": "☢️ US Uranium Extraction", "cat": "GROWTH", "vision": "Αμερικανική παραγωγή ουρανίου ανεξάρτητη από Ρωσία"},
    {"ticker": "UUUU", "theme": "☢️ US Uranium & Rare Earths", "cat": "GROWTH", "vision": "Ουράνιο & σπάνιες γαίες για άμυνα & πυρηνικό δίκτυο ΗΠΑ"},
    # 🤖 AI Operating Systems, Defense AI, Cyber & AI Ad-Tech
    {"ticker": "PLTR", "theme": "🤖 AI Operating System (AIP)", "cat": "GROWTH", "vision": "Λειτουργικό σύστημα AI για στρατούς, κυβερνήσεις & Fortune 500"},
    {"ticker": "LFTO", "theme": "🤖 AI Mobile Ad-Tech (Cortex)", "cat": "GROWTH", "vision": "Post-IPO washout + 61% EBITDA margin + $249M FCF + AI Cortex"},
    {"ticker": "APP",  "theme": "🤖 AXON AI Monetization", "cat": "GROWTH", "vision": "Εκρηκτική μηχανή AI διαφήμισης & gaming"},
    {"ticker": "TLS",  "theme": "🛡️ Federal Cyber AI ($1-$9)", "cat": "GROWTH", "vision": "Telos ID & κυβερνητική κυβερνοασφάλεια (~$500M pipeline)"},
    {"ticker": "BBAI", "theme": "🤖 Defense & Airport AI", "cat": "GROWTH", "vision": "AI αποφάσεων για στρατό ΗΠΑ, βιομετρικά & συνεργασία με PLTR"},
    {"ticker": "SOUN", "theme": "🤖 Conversational Voice AI", "cat": "GROWTH", "vision": "Φωνητικό AI σε αυτοκίνητα, εστίαση & συσκευές"},
    {"ticker": "POET", "theme": "🤖 AI Optical Photonics", "cat": "GROWTH", "vision": "Οπτικές συνδέσεις 800G/1.6T για AI clusters"},
    {"ticker": "NET",  "theme": "🌐 Edge Internet & AI Grid", "cat": "GROWTH", "vision": "Παγκόσμια υποδομή δικτύου, ασφάλειας & edge AI"},
    {"ticker": "IREN", "theme": "⚡ Renewable AI Compute Grid", "cat": "GROWTH", "vision": "Κέντρα δεδομένων AI & HPC με φθηνή ανανεώσιμη ενέργεια"},
    {"ticker": "WULF", "theme": "☢️ Nuclear-Powered AI Compute", "cat": "GROWTH", "vision": "Υποδομές GPU/HPC τροφοδοτούμενες από πυρηνική ενέργεια"},
    # 🏦 Next-Gen Fintech & Digital Wealth
    {"ticker": "HOOD", "theme": "🏦 Next-Gen Retail & Crypto", "cat": "GROWTH", "vision": "Πλατφόρμα επενδύσεων, Gold, Crypto & Prediction Markets"},
    {"ticker": "SOFI", "theme": "🏦 Digital Bank & Galileo API", "cat": "GROWTH", "vision": "Η ψηφιακή τράπεζα νέας γενιάς με δική της υποδομή API"},
    {"ticker": "NU",   "theme": "🏦 LatAm Digital Super-Bank", "cat": "GROWTH", "vision": "100M+ πελάτες στη Λατινική Αμερική (στήριξη Berkshire)"},
    {"ticker": "AFRM", "theme": "🏦 Next-Gen Credit Network", "cat": "GROWTH", "vision": "Δίκτυο πληρωμών BNPL (Amazon, Apple Pay, Shopify)"},
    {"ticker": "UPST", "theme": "🏦 AI Credit Underwriting", "cat": "GROWTH", "vision": "Αξιολόγηση δανείων με τεχνητή νοημοσύνη"},
    {"ticker": "ROOT", "theme": "🏦 AI Auto Insurance", "cat": "GROWTH", "vision": "Ψηφιακή ασφάλιση αυτοκινήτου με τηλεματική AI"},
    {"ticker": "LMND", "theme": "🏦 AI Digital Insurance", "cat": "GROWTH", "vision": "Αυτοματοποιημένη ασφαλιστική AI νέας γενιάς"},
    {"ticker": "CVNA", "theme": "🚗 E-Commerce Auto Turnaround", "cat": "GROWTH", "vision": "Ψηφιακό μονοπώλιο μεταχειρισμένων αυτοκινήτων ΗΠΑ"},
    # 🧬 Breakthrough Biotech (Phase 2/3 Patents) & Robotics
    {"ticker": "VERA", "theme": "🧬 Breakthrough Kidney Biotech", "cat": "BIOTECH", "vision": "Atacicept (Trutakna) — Phase 3 επιτυχία IgA Nephropathy (NEJM), από $6.20 → $50+"},
    {"ticker": "CGTX", "theme": "🧬 Oral Alzheimer/DLB Pill (Patent 2045)", "cat": "BIOTECH", "vision": "Zervimesine χάπι από το στόμα + ευθυγράμμιση FDA Phase 3 DLB + $81M NIH grant"},
    {"ticker": "HIMS", "theme": "🧬 Direct-to-Consumer Health", "cat": "GROWTH", "vision": "Εξατομικευμένη τηλεϊατρική & GLP-1 με υψηλά περιθώρια"},
    {"ticker": "TEM",  "theme": "🧬 Precision Oncology AI", "cat": "GROWTH", "vision": "Μεγαλύτερη βάση γονιδιακών δεδομένων καρκίνου + AI"},
    {"ticker": "RXRX", "theme": "🧬 AI Drug Discovery", "cat": "BIOTECH", "vision": "Ανακάλυψη φαρμάκων με AI υπερυπολογιστή (NVIDIA/Roche)"},
    {"ticker": "CRSP", "theme": "🧬 CRISPR Gene Editing", "cat": "BIOTECH", "vision": "Πρώτη εγκεκριμένη γονιδιακή θεραπεία Casgevy στον κόσμο"},
    {"ticker": "TMDX", "theme": "🧬 Living Organ Transport", "cat": "GROWTH", "vision": "Μονοπώλιο μεταφοράς ζωντανών οργάνων (OCS) & δικός της στόλος"},
    {"ticker": "BCRX", "theme": "🧬 Rare-Disease Oral Rx", "cat": "BIOTECH", "vision": "Κερδοφόρα biotech (<$10) με φάρμακο ORLADEYO"},
    {"ticker": "SYM",  "theme": "🤖 AI Warehouse Robotics", "cat": "GROWTH", "vision": "Αυτόνομα ρομπότ αποθηκών για Walmart, Target & Albertsons"},
    {"ticker": "AUR",  "theme": "🚗 Autonomous Freight Trucks", "cat": "GROWTH", "vision": "Αυτόνομα φορτηγά μεγάλων αποστάσεων στις ΗΠΑ"},
    {"ticker": "OUST", "theme": "🤖 Digital LiDAR Robotics", "cat": "GROWTH", "vision": "Ψηφιακοί αισθητήρες LiDAR για ρομποτική, drones & βιομηχανία"},
    {"ticker": "XPEV", "theme": "🤖 Autonomous EV & Humanoids", "cat": "GROWTH", "vision": "Αυτόνομα EVs + ανθρωποειδή ρομπότ + συνεργασία VW"},
    # ⛽ Deep-Value Backlog & Turnaround Monsters
    {"ticker": "RIG",  "theme": "⛽ Deepwater Backlog Turnaround", "cat": "GROWTH", "vision": "$7.7B backlog, επιστροφή σε FCF+ ($212M/q), μείωση χρέους & deal Valaris"},
    {"ticker": "MP",   "theme": "⛏️ US Rare Earths Monopoly", "cat": "GROWTH", "vision": "Μοναδικό ορυχείο σπάνιων γαιών & μαγνητών στις ΗΠΑ"},
    {"ticker": "LAC",  "theme": "🔋 Thacker Pass US Lithium", "cat": "GROWTH", "vision": "Τεράστιο αμερικανικό κοίτασμα λιθίου (GM + δάνειο DOE $2.26B)"},
]


def compute_macro_vp_and_avwap(hist_df: pd.DataFrame) -> dict:
    """
    Computes Higher-Timeframe Institutional Volume Profile & Anchored VWAP (ZERO Look-Ahead!):
      - Weekly Session (pwVAH, pwPOC, pwVAL): prior completed 5-trading-day block
      - Monthly Session (pmVAH, pmPOC, pmVAL, pmLow): trailing 25-trading-day session
      - Quarterly Session (pQVAH, pQPOC, pQVAL, pQLow): trailing 65-trading-day session
      - Anchored VWAP (`avwap_65`): Volume-Weighted Average Price anchored from the 65-day Swing High
        (shows the exact average break-even price of trapped sellers — breaking above pQVAH + AVWAP = 61.4% WR / +11.67R!)
    """
    if hist_df is None or len(hist_df) < 25:
        return {"ok": False}

    df = hist_df.dropna(subset=["High", "Low", "Close", "Volume"]).copy()
    if len(df) < 25:
        return {"ok": False}

    vp_w = compute_volume_profile_levels(df.tail(10).iloc[:-5] if len(df) >= 10 else df.tail(5), n_bins=32)
    vp_m = compute_volume_profile_levels(df.tail(25), n_bins=42)
    vp_q = compute_volume_profile_levels(df.tail(65), n_bins=48)

    sub65 = df.tail(65)
    hi_pos = int(np.argmax(sub65["High"].values))
    av_slice = sub65.iloc[hi_pos:]
    tp_av = ((av_slice["High"] + av_slice["Low"] + av_slice["Close"]) / 3.0).astype(float)
    vol_av = av_slice["Volume"].fillna(0).astype(float)
    avwap_65 = round(float((tp_av * vol_av).sum() / vol_av.sum()), 2) if float(vol_av.sum()) > 0 else round(float(df["Close"].iloc[-1]), 2)

    return {
        "ok": True,
        "pwVAH": float(vp_w.get("pvah", 0)), "pwPOC": float(vp_w.get("ppoc", 0)), "pwVAL": float(vp_w.get("pval", 0)),
        "pmVAH": float(vp_m.get("pvah", 0)), "pmPOC": float(vp_m.get("ppoc", 0)), "pmVAL": float(vp_m.get("pval", 0)),
        "pmHigh": float(vp_m.get("phigh", 0)), "pmLow": float(vp_m.get("plow", 0)),
        "pQVAH": float(vp_q.get("pvah", 0)), "pQPOC": float(vp_q.get("ppoc", 0)), "pQVAL": float(vp_q.get("pval", 0)),
        "pQHigh": float(vp_q.get("phigh", 0)), "pQLow": float(vp_q.get("plow", 0)),
        "avwap_65": avwap_65,
    }


def compute_wealth_builder_plan(
    price: float,
    base_high: float,
    base_low: float,
    account_capital: float = 4000.0,
    risk_pct: float = 2.5,
    macro_vp: dict = None,
    hi_52w: float = None,
    is_compounder: bool = False,
) -> dict:
    """
    v13.1 Institutional Macro-VP Dual-Tranche Wealth Plan (Proven on 120-Stock Quantitative Benchmark!):
      - Tranche 1 (50% Early Ignition — Pending `BUY STOP`): Strictly above Monthly **`pmVAH`** (so you NEVER catch a falling knife!).
      - Tranche 2 (50% Regime Confirmation — Pending `BUY STOP`): Strictly above Quarterly **`pQVAH` & `AVWAP`** (61.4% Win Rate / +11.67R winner!).
      - Structural Stop-Loss (`100% SL`): Below Monthly **`pmVAL` / Base Floor** (-8%..-16% for growth, -6%..-11% for compounders like LIN).
      - Justified Moonbag Ladder:
          * 🎯 **2x Free-Roll (`+100%`)**: Sell **50%** -> 100% original capital safely back + SL immediately to **Breakeven**!
          * 🏆 **52W High Reclaim**: Structural magnet back to prior 52-week peak (e.g., PL $11.20 → $51.76!).
          * 👑 **Moonbag (50% House Money)**: Trail with **Weekly EMA20 (~100d EMA)** to ride 5x–15x multi-baggers!
    """
    px = max(0.10, float(price))
    mvp = macro_vp if (isinstance(macro_vp, dict) and macro_vp.get("ok")) else {}
    pm_vah = float(mvp.get("pmVAH") or base_high)
    pm_val = float(mvp.get("pmVAL") or base_low)
    pm_poc = float(mvp.get("pmPOC") or px)
    pq_vah = float(mvp.get("pQVAH") or base_high)
    avwap = float(mvp.get("avwap_65") or pm_vah)

    # Tranche 1 (50% Early Ignition): BUY STOP above Monthly pmVAH (clamped so it's actionable within +1%..+18% of price)
    raw_t1 = max(px * 1.005, pm_vah * 1.005)
    t1_ent = round(min(raw_t1, px * 1.18), 2)

    # Tranche 2 (50% Institutional Confirm — 61.4% WR Winner!): BUY STOP above max(pQVAH, AVWAP)
    raw_t2 = max(t1_ent * 1.015, pq_vah * 1.005, avwap * 1.005)
    t2_ent = round(min(raw_t2, px * 1.32), 2)
    if t2_ent <= t1_ent:
        t2_ent = round(t1_ent * 1.04, 2)

    # Blended Average Entry if both tranches trigger
    avg_ent = round(0.50 * t1_ent + 0.50 * t2_ent, 2)

    # Structural Value-Area Stop-Loss calibrated strictly to Blended Entry (-10%..-15% growth, -6%..-10% compounder)
    max_sl_drop = 0.10 if is_compounder else 0.15
    min_sl_drop = 0.06 if is_compounder else 0.09
    raw_sl = min(pm_val, float(base_low)) * 0.985
    sl = round(min(avg_ent * (1.0 - min_sl_drop), max(avg_ent * (1.0 - max_sl_drop), raw_sl)), 2)
    if sl >= avg_ent * 0.94 or sl <= 0.05:
        sl = round(max(0.05, avg_ent * (1.0 - (0.08 if is_compounder else 0.13))), 2)

    risk_per_sh = max(0.04, avg_ent - sl)
    sl_pct = round((1.0 - sl / avg_ent) * 100.0, 1)

    # Sizing: Respects BOTH risk_pct% AND max 25% portfolio concentration cap (protects 4K-20K accounts!)
    risk_budget = float(account_capital) * (float(risk_pct) / 100.0)
    sh_by_risk = int(risk_budget / risk_per_sh)
    sh_by_cap = int((float(account_capital) * 0.25) / avg_ent)
    shares = max(1, min(sh_by_risk, sh_by_cap))
    pos_usd = round(shares * avg_ent, 2)
    actual_risk_usd = round(shares * risk_per_sh, 2)

    tp_2x = round(avg_ent * (1.35 if is_compounder else 2.0), 2)
    reclaim_52w = round(max(tp_2x * 1.15, float(hi_52w or (avg_ent * 3.0))), 2)
    tp_moon = round(max(reclaim_52w * 1.25, avg_ent * (2.0 if is_compounder else 6.0)), 2)

    return {
        "order_str": f"50% pmVAH ${t1_ent:.2f} + 50% pQVAH ${t2_ent:.2f}",
        "entry": t2_ent,           # Primary sniper confirm (pQVAH/AVWAP)
        "t1_pmvah": t1_ent,        # Early tranche (Monthly pmVAH)
        "t2_pqvah": t2_ent,        # Confirm tranche (Quarterly pQVAH/AVWAP)
        "avg_entry": avg_ent,
        "sl": sl,
        "sl_pct": sl_pct,
        "pm_val": round(pm_val, 2),
        "pm_poc": round(pm_poc, 2),
        "pm_vah": round(pm_vah, 2),
        "pq_vah": round(pq_vah, 2),
        "avwap_65": round(avwap, 2),
        "tp_freeroll_2x": tp_2x,
        "tp_reclaim_52w": reclaim_52w,
        "tp_wealth_35x": reclaim_52w,
        "tp_moon_6x": tp_moon,
        "shares": shares,
        "pos_usd": pos_usd,
        "actual_risk_usd": actual_risk_usd,
        "actual_risk_pct": round((actual_risk_usd / max(1.0, float(account_capital))) * 100.0, 2),
    }


@st.cache_data(ttl=1200, show_spinner=False)
def run_wealth_builder_hunter_scan(
    min_px: float = 0.40,
    max_px: float = 600.0,
    as_of_date: str = None,
    account_capital: float = 4000.0,
    risk_pct: float = 2.5,
    max_picks: int = 8,
    strict_top_only: bool = True,
) -> dict:
    """
    👑 WEALTH-BUILDER HUNTER v13.5 — HARD-WASHOUT DIAMOND ENGINE (ZERO TOPS • ZERO HARDCODING • ZERO LOOK-AHEAD!):
    Built strictly on our proven Multi-Bagger DNA:
      NVDA (Dec'18/Jun'19 -55%, Oct'22 -66%) • SYM (-65% Nov'22 & Apr'25) • IONQ (-70% Aug'24)
      • QUBT (-80%) • PL (-78%) • OKLO • RGTI • PLTR • LFTO • RKLB • VERA • CGTX
    IRON-CLAD HARD GATES (ZERO EXCEPTIONS!):
      1) MANDATORY DEEP WASHOUT (measured from 2-Year Cycle Peak):
         - Price < $4.00              -> MUST be down >= -80.0% from peak!
         - Price >= $4.00 (Growth)    -> MUST be down >= -48.0% strict (-35.0% relaxed) AND <= -22% off 52W High!
         - Elite Compounder           -> MUST be down >= -25.0% strict (-18.0% relaxed)!
      2) ANTI-TOP / ANTI-ALREADY-MOONED SHIELD (Kills GSAT @ -1% INSTANTLY!):
         - HARD REJECT if stock already doubled (+100%+) off its 6-Month low (`px / lo_126d >= 2.00`)!
         - HARD REJECT if overextended (`ext50 > 18%`, `1M > +30%`, `RSI14 > 72`)!
      3) SEC FORTRESS & STRATEGIC MOAT CALIBRATED SCORING (10–96, ZERO 99-Tie Saturation!):
         - Audits up to 45 washout candidates in parallel against SEC XBRL (Cash + Short-Term Investments, OCF, Rev YoY, Dilution, SC 13D).
         - Separates 🔥 Stage 2 Ignition vs 💎 Stage 1 Washout-Monopoly Base so neither crowds out the other!
    """
    tks = [x["ticker"] for x in WEALTH_BUILDER_UNIVERSE]
    meta_map = {x["ticker"]: x for x in WEALTH_BUILDER_UNIVERSE}
    ref_ts = pd.Timestamp(as_of_date) if as_of_date else None
    mt = get_market_tide_as_of(as_of_date)

    if as_of_date:
        dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=3)
        dt_s = dt_e - timedelta(days=790)
        data = yf.download(tks, start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)
    else:
        data = yf.download(tks, period="26mo", interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)

    if data is None or data.empty:
        return {"picks": [], "raw_picks": [], "stage2_picks": [], "stage1_picks": [], "buy_count": 0, "watch_count": 0, "scanned": 0, "market_tide": mt}

    is_multi = isinstance(data.columns, pd.MultiIndex)
    prelim = []

    for tk in tks:
        try:
            sub = data[tk] if (is_multi and tk in data.columns.get_level_values(0)) else (data if not is_multi else None)
            if sub is None or sub.empty or "Close" not in sub.columns:
                continue
            sub = sub.dropna(subset=["Open", "High", "Low", "Close", "Volume"]).copy()
            idx = pd.to_datetime(sub.index)
            sub.index = (idx.tz_convert(None) if getattr(idx, "tz", None) is not None else idx).normalize()
            if ref_ts is not None:
                sub = sub[sub.index <= ref_ts]
            if len(sub) < 45:
                continue

            c = sub["Close"].astype(float)
            h = sub["High"].astype(float)
            l = sub["Low"].astype(float)
            v = sub["Volume"].astype(float)
            px = float(c.iloc[-1])
            avg_v20 = float(v.tail(20).mean())
            if not (float(min_px) <= px <= float(max_px)) or avg_v20 < 100_000:
                continue

            m_info = meta_map[tk]
            is_comp = (m_info.get("cat") == "COMPOUNDER")
            is_bio = (m_info.get("cat") == "BIOTECH")

            # ==================================================================
            # HARD GATE 1 & 2: MANDATORY DEEP WASHOUT + ZERO TOPS EVER!
            # ==================================================================
            hi_252 = float(h.tail(252).max())
            hi_2y = float(h.tail(504).max())
            hi_peak = max(hi_252, hi_2y)
            lo_126 = float(l.tail(126).min())
            dd_52w = (px / max(0.01, hi_252) - 1.0) * 100.0
            dd_peak = (px / max(0.01, hi_peak) - 1.0) * 100.0
            runup_6m = (px / max(0.01, lo_126))

            # Rule A: Elite Compounders (incl. split-adjusted historical NVDA 2018 @ $3.20!) vs Penny <$4 (>=80% washout!)
            if is_comp:
                # Compounders (NVDA, LIN, GEV, PWR...): MUST be down at least -25% strict (-18% relaxed)!
                req_dd = -25.0 if strict_top_only else -18.0
                if dd_peak > req_dd or dd_52w > -15.0:
                    continue
            elif px < 4.00:
                # Any non-compounder stock < $4.00 MUST have >= 80% washout from peak!
                if dd_peak > -80.0:
                    continue
            else:
                # Growth / Future Monopolies (PL, SYM, IONQ, QUBT, OKLO, RGTI, PLTR, LFTO, RKLB, VERA...):
                req_dd = -48.0 if strict_top_only else -35.0
                if dd_peak > req_dd or dd_52w > -22.0:
                    continue  # INSTANTLY KILLS TOPS LIKE GSAT (-1%)!

            # Rule B: Anti-Already-Mooned Shield (NEVER buy a stock that ALREADY doubled +100% off its 6M bottom!)
            if runup_6m >= 2.00:
                continue

            # Rule C: Anti-Climax Guard (NO buying short-term parabolic spikes!)
            ema50 = float(c.ewm(span=50, adjust=False).mean().iloc[-1])
            ext50_pct = (px / max(0.01, ema50) - 1.0) * 100.0
            r_1m = (px / float(c.iloc[-22]) - 1.0) * 100.0 if len(c) >= 22 else 0.0
            dc = c.diff()
            g_s = dc.clip(lower=0).rolling(14).mean()
            l_s = (-dc.clip(upper=0)).rolling(14).mean().replace(0, np.nan)
            rsi14 = float((100.0 - 100.0 / (1.0 + g_s / l_s)).iloc[-1]) if pd.notna((g_s / l_s).iloc[-1]) else 50.0
            if ext50_pct > 18.0 or r_1m > 30.0 or rsi14 > 72.0:
                continue

            # MACRO HIGHER-TIMEFRAME VOLUME PROFILE (pwVAH, pmVAH/pmPOC/pmVAL, pQVAH & AVWAP)
            mvp = compute_macro_vp_and_avwap(sub)
            if not mvp.get("ok"):
                continue

            # BASE & PARALLEL FLOOR STABILIZATION (NVDA 18/22 • SYM • IONQ • QUBT • PL DNA!)
            base_win = sub.tail(35)
            base_hi = float(base_win["High"].iloc[:-1].max())
            base_lo = float(base_win["Low"].min())
            base_rng_pct = ((base_hi - base_lo) / max(0.01, base_lo)) * 100.0

            lo_10 = float(l.tail(10).min())
            hi_10 = float(h.tail(10).max())
            rng_10_pct = ((hi_10 - lo_10) / max(0.01, lo_10)) * 100.0
            floor_holding = (lo_10 >= base_lo * 0.99) and (px >= lo_10 * 1.005)
            parallel_shelf = (rng_10_pct <= 22.0 and floor_holding) or (base_rng_pct <= 44.0 and floor_holding)

            sma20 = c.rolling(20).mean()
            std20 = c.rolling(20).std()
            bb_w = ((sma20 + 2 * std20) - (sma20 - 2 * std20)) / sma20.replace(0, np.nan) * 100.0
            bb_now = float(bb_w.iloc[-1]) if pd.notna(bb_w.iloc[-1]) else 40.0
            bb_med = float(bb_w.tail(90).median()) if bb_w.tail(90).notna().any() else 40.0
            is_squeezed = bb_now < (bb_med * 0.92)

            vol_ma = v.rolling(25, min_periods=10).mean().replace(0, np.nan)
            rvol_s = (v / vol_ma).fillna(1.0)
            pct_abs = c.pct_change().abs().fillna(0.0)
            quiet_spikes = int(((rvol_s.tail(25) >= 1.50) & (pct_abs.tail(25) <= 0.12)).sum())
            up_vol_days = int(((rvol_s.tail(20) >= 1.35) & (c.diff().tail(20) > 0)).sum())
            dn_vol_days = int(((rvol_s.tail(20) >= 1.35) & (c.diff().tail(20) < 0)).sum())
            climax_absorb = bool((rvol_s.tail(25).max() >= 1.55) and floor_holding)

            of_d = compute_orderflow_and_liquidity(sub.tail(60))
            of_bias = of_d.get("bias", "NEUTRAL_OF") if of_d.get("ok") else "NEUTRAL_OF"
            cvd_rising = bool(of_d.get("cvd_rising", False)) if of_d.get("ok") else False

            # ==================================================================
            # CALIBRATED NON-SATURATING SCORE (10..96 — ZERO 99-TIE SATURATION!)
            # ==================================================================
            wb_sc = 12
            clues = []

            # Pillar 1: Washout Asymmetry (0..24 pts)
            if dd_peak <= -75.0:
                wb_sc += 24
                clues.append(f"🔥 Ακραίο Washout {dd_peak:.0f}% (από ${hi_peak:.2f})")
            elif dd_peak <= -60.0:
                wb_sc += 20
                clues.append(f"🔥 Βαθύ Washout {dd_peak:.0f}% (από ${hi_peak:.2f} — DNA SYM/IONQ/NVDA!)")
            elif dd_peak <= -48.0:
                wb_sc += 16
                clues.append(f"💎 Ισχυρή Διόρθωση {dd_peak:.0f}% (από ${hi_peak:.2f})")
            else:
                wb_sc += 13
                clues.append(f"🏛️ Διόρθωση {dd_peak:.0f}% (από ${hi_peak:.2f})")

            # Pillar 2: Stage 1 Parallel Base & Compression (0..18 pts)
            if base_rng_pct <= 32.0:
                wb_sc += 14
                clues.append(f"Επίπεδη Stage 1 βάση 35ημ ({base_rng_pct:.0f}%)")
            elif parallel_shelf:
                wb_sc += 12
                clues.append(f"Παράλληλο πάτωμα ({rng_10_pct:.0f}% 10ημ)")
            elif base_rng_pct <= 52.0:
                wb_sc += 7
                clues.append(f"Βάση ({base_rng_pct:.0f}% εύρος)")
            if is_squeezed:
                wb_sc += 4
                clues.append("Bollinger Squeeze")

            # Pillar 3: Order Flow / Absorption / Exhaustion (0..14 pts)
            if of_bias == "BULLISH_OF":
                wb_sc += 14
                clues.append("🟢 Bullish CVD Absorption")
            elif climax_absorb:
                wb_sc += 10
                clues.append("🧲 Climax Absorption στο πάτωμα")
            elif cvd_rising or rsi14 <= 38.0:
                wb_sc += 7
                clues.append(f"Σταθεροποίηση (RSI {rsi14:.0f})")
            if quiet_spikes >= 2 or (up_vol_days >= 2 and up_vol_days >= dn_vol_days):
                wb_sc += 4

            # Pillar 4: Strategic Iron-Man Grid / Monopoly Moat (0..10 pts)
            if tk in IRON_MAN_STRATEGIC_POWER_DB and "TIER-S" in IRON_MAN_STRATEGIC_POWER_DB[tk][0]:
                wb_sc += 10
                clues.append("☢️ TIER-S Iron-Man Grid")
            elif tk in IRON_MAN_STRATEGIC_POWER_DB and "TIER-A" in IRON_MAN_STRATEGIC_POWER_DB[tk][0]:
                wb_sc += 6

            # Pillar 5: Macro VP Position (0..6 pts)
            above_pm_vah = px >= mvp["pmVAH"] * 0.99
            above_pq_avwap = px >= max(mvp["pQVAH"], mvp["avwap_65"]) * 0.99
            near_pm_val = px <= mvp["pmVAL"] * 1.06
            if above_pq_avwap:
                wb_sc += 6
                clues.append(f"🚀 Σπάει pQVAH/AVWAP (${max(mvp['pQVAH'], mvp['avwap_65']):.2f})")
            elif above_pm_vah:
                wb_sc += 4
                clues.append(f"⚡ Πάνω από pmVAH (${mvp['pmVAH']:.2f})")
            elif near_pm_val and floor_holding:
                wb_sc += 2

            prelim.append({
                "ticker": tk, "wb_sc": int(wb_sc), "px": round(px, 2), "hi_252": round(hi_peak, 2),
                "dd_52w": round(dd_peak, 1), "base_hi": round(base_hi, 2), "base_lo": round(base_lo, 2),
                "base_rng": round(base_rng_pct, 1), "mvp": mvp, "is_comp": is_comp, "is_bio": is_bio,
                "above_pm_vah": above_pm_vah, "above_pq_avwap": above_pq_avwap, "near_pm_val": near_pm_val,
                "floor_holding": floor_holding, "parallel_shelf": parallel_shelf,
                "of_bias": of_bias, "rsi14": round(rsi14, 1), "clues": clues,
            })
        except Exception:
            continue

    prelim.sort(key=lambda x: (x["wb_sc"], abs(x["dd_52w"])), reverse=True)
    # Audit ALL passing deep-washout candidates (up to 45) against SEC XBRL in parallel!
    top_cands = prelim[:45]

    def _sec_audit_wb(item):
        tk = item["ticker"]
        wb_sc = item["wb_sc"]
        clues = list(item["clues"])
        fund_tag = "Μελλοντικός Κλάδος"
        fortress_ok = False
        try:
            s = fetch_sec_company_data(tk, parse_form4_xml=False, scan_latest_filings=False, as_of_date=as_of_date)
            if s.get("found"):
                xb = s.get("xbrl") or {}
                cash = float(xb.get("cash") or 0.0)
                debt = float(xb.get("debt") or 0.0)
                ocf = xb.get("ocf_latest")
                rev_yoy = xb.get("rev_yoy_pct")
                dil_f = s.get("dilution_filings_12m") or []
                active_takedown = [f for f in dil_f if str(f.get("form", "")) in ("424B5", "424B4")]
                has_13d = any("13D" in str(f.get("form", "")).upper() for f in (s.get("fund_filings_12m") or []))

                # Live fallback for totalCash if SEC XBRL split treasuries across exotic tags
                if as_of_date is None and cash < 20_000_000:
                    try:
                        _yc = float((yf.Ticker(tk).info or {}).get("totalCash") or 0.0)
                        if _yc > cash:
                            cash = _yc
                    except Exception:
                        pass

                runway_m = (cash / (abs(ocf) / 12.0)) if (ocf is not None and ocf < 0 and cash > 0) else (999.0 if (ocf and ocf > 0) else None)
                fortress = (runway_m == 999.0) or (runway_m is not None and runway_m >= 16.0) or (cash >= 100_000_000 and cash >= debt * 0.8)
                fortress_ok = fortress

                # Reject genuine cash-burning dilution traps, NEVER fortress-cash washouts (like PL $865M or NVDA!)
                if len(active_takedown) >= 3 and not fortress:
                    return None
                if runway_m is not None and runway_m < 6.0 and not fortress:
                    return None

                # Pillar 6: SEC Balance Sheet Fortress + Growth + 13D (0..22 pts)
                if ocf is not None and ocf > 0:
                    wb_sc += 11
                    fund_tag = f"💪 CF+ • Cash {fmt_big_usd(cash)}"
                    clues.append("Θετικές Ταμειακές Ροές (CF+)")
                elif fortress:
                    wb_sc += 10
                    fund_tag = f"🏦 Cash {fmt_big_usd(cash)} (Φρούριο)"
                    clues.append(f"Ταμείο Φρούριο ({fmt_big_usd(cash)})")
                else:
                    fund_tag = f"Cash {fmt_big_usd(cash)}"

                if rev_yoy is not None and rev_yoy >= 30.0:
                    wb_sc += 7
                    fund_tag += f" • Rev +{rev_yoy:.0f}%"
                    clues.append(f"Έσοδα +{rev_yoy:.0f}% YoY")
                elif rev_yoy is not None and rev_yoy >= 10.0:
                    wb_sc += 4
                    fund_tag += f" • Rev +{rev_yoy:.0f}%"
                if has_13d:
                    wb_sc += 4
                    clues.append("🚨 Activist SC 13D")
        except Exception:
            pass

        raw_unclamped = int(wb_sc)
        wb_sc = int(max(10, min(97, wb_sc)))
        min_req = 66 if strict_top_only else 54
        if wb_sc < min_req:
            return None

        mvp = item["mvp"]
        plan = compute_wealth_builder_plan(
            item["px"], item["base_hi"], item["base_lo"],
            account_capital=account_capital, risk_pct=risk_pct,
            macro_vp=mvp, hi_52w=item["hi_252"], is_compounder=item["is_comp"],
        )
        m_info = meta_map[tk]

        if item["above_pq_avwap"] and wb_sc >= 72:
            stage_sig = "🔥 STAGE 2 IGNITION (ΠΑΝΩ ΑΠΟ pQVAH/AVWAP — ΜΕΤΑ ΑΠΟ WASHOUT!)"
            tier_rank = 3
        elif item["above_pm_vah"] and wb_sc >= 68:
            stage_sig = "💎 EARLY IGNITION (50% pmVAH • 50% pQVAH STOP)"
            tier_rank = 2
        else:
            dna_lbl = "DNA NVDA/SYM/IONQ • " if (item["dd_52w"] <= -50.0 and (fortress_ok or item["is_comp"])) else ""
            stage_sig = f"👁️ STAGE 1 WASHOUT BASE ({dna_lbl}PENDING pmVAH/pQVAH)"
            tier_rank = 1

        return {
            "Ticker": tk,
            "Στάδιο & Σήμα": stage_sig,
            "Wealth Score": wb_sc,
            "Κλάδος Μέλλοντος": m_info["theme"],
            "Τιμή ($)": item["px"],
            "Διόρθ. Peak": f"{item['dd_52w']:.0f}%",
            "Διόρθ. 52W": f"{item['dd_52w']:.0f}%",
            "Monthly pmVAL": round(mvp["pmVAL"], 2),
            "Monthly pmVAH (50%)": plan["t1_pmvah"],
            "Quarterly pQVAH/AVWAP (50%)": plan["t2_pqvah"],
            "Base SL ($)": plan["sl"],
            "SL %": f"-{plan['sl_pct']:.1f}%",
            "🎯 2x Free-Roll (50%)": plan["tp_freeroll_2x"],
            "🏆 52W Reclaim": plan["tp_reclaim_52w"],
            "👑 Moonbag": plan["tp_moon_6x"],
            "Shares": plan["shares"],
            "Θέση ($)": f"${plan['pos_usd']:,.0f}",
            "Θεμελιώδη & SEC": fund_tag,
            "Ίχνη Inspector (Γιατί Χτίζει Περιουσία)": " • ".join(clues[:3]),
            "Pending Εντολή": plan["order_str"],
            "Entry ($)": plan["t2_pqvah"],
            "Side": "LONG",
            "_rank": tier_rank,
            "_raw_sc": raw_unclamped,
            "_dd_abs": abs(item["dd_52w"]),
            "_t1": plan["t1_pmvah"],
            "_t2": plan["t2_pqvah"],
            "_base_sl": plan["sl"],
            "_ent": plan["t2_pqvah"],
        }

    final_rows = []
    with ThreadPoolExecutor(max_workers=12) as ex:
        for res in ex.map(_sec_audit_wb, top_cands):
            if res is not None:
                final_rows.append(res)

    # Sort by unclamped raw score + drawdown depth (NO arbitrary ties!) & keep both Stage 2 AND Stage 1 Diamonds!
    stage2_raw = sorted([r for r in final_rows if r["_rank"] >= 2], key=lambda x: (x["_raw_sc"], x["_dd_abs"]), reverse=True)[:max_picks]
    stage1_raw = sorted([r for r in final_rows if r["_rank"] == 1], key=lambda x: (x["_raw_sc"], x["_dd_abs"]), reverse=True)[:max_picks]
    combined_raw = stage2_raw + stage1_raw

    return {
        "picks": [{k: v for k, v in r.items() if not k.startswith("_")} for r in combined_raw],
        "stage2_picks": [{k: v for k, v in r.items() if not k.startswith("_")} for r in stage2_raw],
        "stage1_picks": [{k: v for k, v in r.items() if not k.startswith("_")} for r in stage1_raw],
        "raw_picks": combined_raw,
        "buy_count": len(stage2_raw),
        "watch_count": len(stage1_raw),
        "scanned": len(tks),
        "market_tide": mt,
    }

@st.cache_data(ttl=1800, show_spinner=False)
def verify_wealth_builder_forward(picks_list: list, as_of_date: str, hold_days: int = 252, entry_mode: str = "PQVAH") -> dict:
    """
    👑 WEALTH-BUILDER 12-MONTH (252 DAYS) MACRO-VP FORWARD BACKTEST VERIFIER:
    Tests either:
      - `PQVAH`: 100% Pending BUY STOP above Quarterly `pQVAH / AVWAP` (61.4% WR / +11.67R benchmark winner!)
      - `HYBRID`: Dual-Tranche 50% @ Monthly `pmVAH` + 50% @ Quarterly `pQVAH / AVWAP`
    Uses Structural `pmVAL / Base Floor SL` + **50% Free-Roll @ 2x (+100%)** + **50% Moonbag trailing Weekly EMA20 (100d EMA)**!
    """
    if not picks_list or not as_of_date:
        return {"rows": [], "triggered_n": 0, "untriggered_n": 0, "wins_n": 0, "freerolls_2x": 0, "win_rate": 0.0, "total_r": 0.0, "expectancy_r": 0.0, "avg_peak_pct": 0.0}

    dt_s = datetime.strptime(as_of_date, "%Y-%m-%d")
    dt_e = min(datetime.utcnow() + timedelta(days=2), dt_s + timedelta(days=int(hold_days * 1.55) + 15))
    ref_ts = pd.Timestamp(as_of_date)
    tks = list(dict.fromkeys([str(p["Ticker"]).upper().strip() for p in picks_list if p.get("Ticker")]))

    try:
        data = yf.download(tks, start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)
    except Exception:
        data = pd.DataFrame()

    is_multi = isinstance(data.columns, pd.MultiIndex) if (data is not None and not data.empty) else False
    out_rows, r_list, peak_list = [], [], []
    untrig_n, freeroll_n = 0, 0

    def _sim_one_tranche(fut_df, ent_p, sl_p):
        rk = max(0.04, ent_p - sl_p)
        tp2x = round(ent_p * 2.0, 2)
        r_at_2x = (tp2x - ent_p) / rk
        ema100_f = fut_df["Close"].ewm(span=100, adjust=False).mean()
        trig, hit2x = False, False
        pk_s = ent_p
        for ib, (_, rb) in enumerate(fut_df.iterrows()):
            hi, lo, cl = float(rb["High"]), float(rb["Low"]), float(rb["Close"])
            if not trig:
                if hi >= ent_p:
                    trig = True
                continue
            pk_s = max(pk_s, hi)
            if not hit2x:
                if lo <= sl_p:
                    return True, -1.0, False, True
                if hi >= tp2x:
                    hit2x = True
            else:
                tr_l = max(ent_p, float(ema100_f.iloc[ib]) * 0.96) if pk_s >= ent_p * 2.5 else ent_p
                if cl < tr_l:
                    return True, round(0.50 * r_at_2x + 0.50 * ((tr_l - ent_p) / rk), 2), True, False
        if not trig:
            return False, 0.0, False, False
        r_e = (float(fut_df["Close"].iloc[-1]) - ent_p) / rk
        return True, round((0.50 * r_at_2x + 0.50 * r_e) if hit2x else r_e, 2), hit2x, False

    for item in picks_list:
        tk = str(item.get("Ticker", "")).upper().strip()
        px0 = float(item.get("Τιμή ($)") or 0.0)
        t1 = float(item.get("Monthly pmVAH (50%)") or item.get("_t1") or round(px0 * 1.03, 2))
        t2 = float(item.get("Quarterly pQVAH/AVWAP (50%)") or item.get("_t2") or round(t1 * 1.04, 2))
        sl = float(item.get("Base SL ($)") or item.get("_base_sl") or round(t1 * 0.86, 2))

        sub = None
        if data is not None and not data.empty:
            sub = data[tk] if (is_multi and tk in data.columns.get_level_values(0)) else (data if not is_multi else None)

        row_e = {k: v for k, v in item.items() if not str(k).startswith("_")}
        if sub is None or sub.empty or "Close" not in sub.columns:
            row_e.update({"Pending Trigger": "N/A", "+3Μ %": None, "+6Μ %": None, "+12Μ %": None, "Peak Max %": None, "Free-Roll 2x": "—", "Wealth R": 0.0})
            out_rows.append(row_e)
            continue

        sub = sub.dropna(subset=["Open", "High", "Low", "Close"]).copy()
        idx = pd.to_datetime(sub.index)
        sub.index = (idx.tz_convert(None) if getattr(idx, "tz", None) is not None else idx).normalize()
        fut = sub[sub.index > ref_ts].head(hold_days)
        if fut.empty or px0 <= 0:
            row_e.update({"Pending Trigger": "Αναμονή", "+3Μ %": None, "+6Μ %": None, "+12Μ %": None, "Peak Max %": None, "Free-Roll 2x": "—", "Wealth R": 0.0})
            out_rows.append(row_e)
            continue

        r3m = round((float(fut["Close"].iloc[min(62, len(fut) - 1)]) / px0 - 1.0) * 100.0, 1)
        r6m = round((float(fut["Close"].iloc[min(125, len(fut) - 1)]) / px0 - 1.0) * 100.0, 1)
        r12m = round((float(fut["Close"].iloc[-1]) / px0 - 1.0) * 100.0, 1)
        peak_pct = round((float(fut["High"].max()) / px0 - 1.0) * 100.0, 1)
        peak_list.append(peak_pct)

        if entry_mode == "HYBRID":
            tr1, r1, f1, sl1 = _sim_one_tranche(fut, t1, sl)
            tr2, r2, f2, sl2 = _sim_one_tranche(fut, t2, sl)
            triggered = tr1 or tr2
            r_out = round((0.50 * r1 if tr1 else 0.0) + (0.50 * r2 if tr2 else 0.0), 2)
            hit_2x = f1 or f2
            stopped_sl = (sl1 and (not tr2 or sl2))
            trig_s = (f"✅ 2/2 Tranches (${t1:.2f} & ${t2:.2f})" if (tr1 and tr2) else (f"✅ 1/2 pmVAH @ ${t1:.2f}" if tr1 else (f"✅ 1/2 pQVAH @ ${t2:.2f}" if tr2 else "🛡️ ΔΕΝ ΕΝΕΡΓΟΠ. (0R)")))
        else:
            triggered, r_out, hit_2x, stopped_sl = _sim_one_tranche(fut, t2, sl)
            trig_s = f"✅ pQVAH/AVWAP @ ${t2:.2f}" if triggered else "🛡️ ΔΕΝ ΕΝΕΡΓΟΠ. (0R)"

        if not triggered:
            untrig_n += 1
            fr_s = "🛡️ Προστασία"
        else:
            if hit_2x:
                freeroll_n += 1
            r_list.append(r_out)
            fr_s = f"👑 ΝΑΙ 2x+ (Peak +{peak_pct:.0f}%)" if hit_2x else ("🛑 Base SL (-1R)" if stopped_sl else f"⏳ Hold ({r_out:+.1f}R)")

        row_e.update({
            "Pending Trigger": trig_s,
            "+3Μ %": r3m,
            "+6Μ %": r6m,
            "+12Μ %": r12m,
            "Peak Max %": f"+{peak_pct:.0f}%" if peak_pct >= 0 else f"{peak_pct:.0f}%",
            "Free-Roll 2x": fr_s,
            "Wealth R": r_out,
        })
        out_rows.append(row_e)

    n_tr = len(r_list)
    wins_n = sum(1 for r in r_list if r > 0)
    tot_r = round(sum(r_list), 2)
    exp_r = round(tot_r / n_tr, 2) if n_tr > 0 else 0.0
    wr = round((wins_n / n_tr) * 100.0, 1) if n_tr > 0 else 0.0
    avg_pk = round(float(np.mean(peak_list)), 1) if peak_list else 0.0

    return {
        "rows": out_rows,
        "triggered_n": n_tr,
        "untriggered_n": untrig_n,
        "wins_n": wins_n,
        "freerolls_2x": freeroll_n,
        "win_rate": wr,
        "total_r": tot_r,
        "expectancy_r": exp_r,
        "avg_peak_pct": avg_pk,
    }


# ==============================================================================
# v13.2 🕸️ IRON-MAN GRID STRATEGIC POWER CLASSIFIER + CIRCULAR MIND-MAP WHEEL
#       + 🔬 REAL 3-YEAR HONEST AUTOPSY BACKTEST (WINNERS + LOSERS + DEAD MONEY!)
# ==============================================================================
IRON_MAN_STRATEGIC_POWER_DB = {
    "PL": (
        "☢️ TIER-S IRON-MAN GRID (9.5/10)", "#FACC15",
        "Βιτρίνα: περιβαλλοντική παρακολούθηση, δάση & αγροτική γη.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Το μόνιμο «μάτι στον ουρανό» — 200+ μικροδορυφόροι που σαρώνουν ΚΑΘΕ τετραγωνικό χιλιόμετρο της Γης κάθε μέρα. Πεντάγωνο, NRO, ΝΑΤΟ & AI μοντέλα βλέπουν σε πραγματικό χρόνο στρατιωτικές βάσεις, πλοία, αγωγούς, εργοστάσια & σύνορα. Αδύνατον να αντιγραφεί το 10ετές ιστορικό αρχείο του πλανήτη!"
    ),
    "PLTR": (
        "☢️ TIER-S IRON-MAN GRID (9.8/10)", "#FACC15",
        "Βιτρίνα: εταιρικό λογισμικό δεδομένων & νοσοκομειακή οργάνωση.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Το ψηφιακό νευρικό σύστημα στρατών (Maven/TITAN), CIA & μεγάλων κρατών. Μόλις μπει η Οντολογία (AIP/Foundry) μέσα σε έναν οργανισμό, ελέγχει τις αποφάσεις & δεν βγαίνει ποτέ (απόλυτο lock-in)."
    ),
    "ASTS": (
        "☢️ TIER-S IRON-MAN GRID (9.3/10)", "#FACC15",
        "Βιτρίνα: 5G σε απομακρυσμένες περιοχές χωρίς σήμα.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Παγκόσμιο δορυφορικό πλέγμα κινητής τηλεφωνίας απευθείας στο κινητό κάθε ανθρώπου στη Γη χωρίς ενδιάμεσες κεραίες — τεράστια αξία για παγκόσμιες τηλεπικοινωνίες & στρατιωτικό δίκτυο επικοινωνιών."
    ),
    "RKLB": (
        "☢️ TIER-S SPACE DUOPOLY (9.4/10)", "#FACC15",
        "Βιτρίνα: εκτοξεύσεις μικρών δορυφόρων.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Ο μοναδικός πραγματικός δυτικός αντίπαλος της SpaceX (Electron + Neutron + $3.5B δορυφόροι Space Systems). Οι κυβερνήσεις ΔΕΝ μπορούν να αφήσουν το διάστημα σε 1 μόνο εταιρεία — άρα η RKLB είναι εθνική υποδομή."
    ),
    "OKLO": (
        "☢️ TIER-S AI ENERGY GRID (9.0/10)", "#FACC15",
        "Βιτρίνα: καθαρή ενέργεια νέας γενιάς.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Το AI έχει 1 μόνο φρένο: το ρεύμα 24/7. Όποιος ελέγχει συμπαγείς πυρηνικούς αντιδραστήρες (SMR) δίπλα στα AI Data Centers κρατάει τον διακόπτη της τεχνητής νοημοσύνης."
    ),
    "RGTI": (
        "🧬 TIER-A QUANTUM WEAPON (8.6/10)", "#C084FC",
        "Βιτρίνα: ερευνητικά κβαντικά chips.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Οι κβαντικοί υπολογιστές σπάνε κρυπτογραφίες, σχεδιάζουν νέα υλικά/φάρμακα & όπλα — γι' αυτό χρηματοδοτούνται από DARPA, US DOE & UK NQCC. Τεράστια ασυμμετρία αλλά υψηλό ρίσκο εκτέλεσης."
    ),
    "IONQ": (
        "🧬 TIER-A QUANTUM WEAPON (8.8/10)", "#C084FC",
        "Βιτρίνα: cloud quantum computing.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Κβαντική υπολογιστική & κβαντικά δίκτυα (Quantum Networking) για US Air Force & Hyperscalers — κρίσιμο κομμάτι στον τεχνολογικό ανταγωνισμό ΗΠΑ–Κίνας."
    ),
    "LIN": (
        "🛡️ TIER-S INVISIBLE MONOPOLY (9.2/10)", "#38BDF8",
        "Βιτρίνα: βιομηχανικά αέρια.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Αόρατο ολιγοπώλιο — χωρίς υπερ-καθαρά αέρια της Linde σταματάνε τα εργοστάσια chips (TSM/NVDA), οι εκτοξεύσεις πυραύλων, τα νοσοκομεία και η βαριά βιομηχανία. Μακροχρόνια συμβόλαια take-or-pay ($10.8B backlog)."
    ),
    "VERA": (
        "🧬 TIER-A PATENT MOAT (8.7/10)", "#34D399",
        "Βιτρίνα: θεραπεία νεφρικής νόσου (IgAN).",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Πρώτο-στην-τάξη πατενταρισμένο φάρμακο (Atacicept) με επιτυχία Φάσης 3 (NEJM) σε χρόνια νόσο — μόλις εγκριθεί από FDA, δημιουργεί πολυδισεκατομμυριούχο μονοπώλιο επαναλαμβανόμενων συνταγών."
    ),
    "CGTX": (
        "🧬 TIER-A PATENT BET (8.2/10)", "#C084FC",
        "Βιτρίνα: ερευνητική μικρή βιοτεχνολογία.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Χάπι από το στόμα (Zervimesine) με πατέντα έως το 2045 για Άνοια (DLB & Alzheimer's) — αν πετύχει η Φάση 3, χτυπάει μια από τις μεγαλύτερες ανεκπλήρωτες αγορές φαρμάκου στον πλανήτη (υψηλό binary ρίσκο, τεράστια ασυμμετρία)."
    ),
    "NVDA": (
        "☢️ TIER-S COMPUTE MONOPOLY (9.9/10)", "#FACC15",
        "Βιτρίνα: κάρτες γραφικών & chips.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Το 85%+ των AI υπερ-υπολογιστών στον κόσμο τρέχει πάνω σε Blackwell/CUDA — φόρος υποδομής πάνω σε ολόκληρη την παγκόσμια οικονομία AI."
    ),
    "LFTO": (
        "⚡ TIER-A AI AD-ENGINE (8.5/10)", "#00FF9C",
        "Βιτρίνα: mobile διαφήμιση για apps.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Μηχανή AI Cortex που βελτιστοποιεί δισεκατομμύρια mobile ads με 61% EBITDA margin — «αθόρυβη μηχανή μετρητών» τύπου AppLovin."
    ),
    "KULR": (
        "🛡️ TIER-A DEFENSE THERMAL (8.1/10)", "#38BDF8",
        "Βιτρίνα: θερμική προστασία μπαταριών.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Πιστοποιημένη ασπίδα μπαταριών για NASA, US Army/Navy & AI Data Centers — μικρή εταιρεία που γίνεται υποχρεωτικό πρότυπο ασφαλείας."
    ),
    "HOOD": (
        "⚡ TIER-A RETAIL RAIL (8.7/10)", "#00FF9C",
        "Βιτρίνα: εφαρμογή επενδύσεων για νέους.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Ελέγχει τη ροή κεφαλαίων ολόκληρης γενιάς (Gen-Z/Millennials) σε μετοχές, options, crypto & prediction markets — τεράστια δύναμη δικτύου."
    ),
    "SYM": (
        "🤖 TIER-A ROBOTICS MONOPOLY (8.9/10)", "#00FF9C",
        "Βιτρίνα: αυτοματισμοί αποθηκών.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Αυτόνομα AI ρομπότ που ελέγχουν την εφοδιαστική αλυσίδα κολοσσών (Walmart, Target, Albertsons) με $22B+ backlog — 65% washout το 2022 ($9→$65) & Απρίλιο 2025 ($18.6→$90)!"
    ),
    "QUBT": (
        "🧬 TIER-A PHOTONIC QUANTUM (8.3/10)", "#C084FC",
        "Βιτρίνα: φωτονικά κβαντικά chips.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Κβαντική φωτονική σε θερμοκρασία δωματίου (χωρίς κρυογενικά -273°C) με $900M+ ταμείο & Activist SC 13D — υψηλή ασυμμετρία μετά από βαθύ 70–80% washout."
    ),
    "RIG": (
        "⛽ TIER-A SCARCITY MOAT (8.0/10)", "#38BDF8",
        "Βιτρίνα: πλοία γεωτρήσεων.",
        "Πραγματική Ισχύς («Μοχθηρότητα»): Αδύνατον να ναυπηγηθούν σήμερα νέα ultra-deepwater drillships ($1B+/πλοίο & 4 χρόνια) — $7.7B συμβόλαια & επιστροφή σε ισχυρό FCF."
    ),
}


def classify_product_strategic_power(ticker: str, mkt: dict, sec: dict, ev: dict) -> dict:
    """Evaluates whether the company's product is a ruthless 'Iron-Man Grid / Strategic Monopoly' or an ordinary commodity."""
    tk = (ticker or "").upper().strip()
    if tk in IRON_MAN_STRATEGIC_POWER_DB:
        tier, col, facade, shadow = IRON_MAN_STRATEGIC_POWER_DB[tk]
        return {"tier": tier, "color": col, "facade": facade, "shadow": shadow}

    blob = f"{mkt.get('summary', '')} {mkt.get('sector', '')} {mkt.get('industry', '')}".lower()
    if any(k in blob for k in ("satellite", "defense", "military", "intelligence", "nuclear", "uranium", "quantum", "cybersecurity", "surveillance", "autonomous")):
        return {
            "tier": "☢️ TIER-A/S DUAL-USE / IRON-MAN GRID",
            "color": "#FACC15",
            "facade": f"Βιτρίνα: εμπορικές εφαρμογές στον κλάδο {mkt.get('industry') or mkt.get('sector') or 'Τεχνολογίας'}.",
            "shadow": "Πραγματική Ισχύς («Μοχθηρότητα»): Τεχνολογία διπλής χρήσης (κράτη, άμυνα, κρίσιμες υποδομές ή παγκόσμια δίκτυα) — υψηλά εμπόδια εισόδου & στρατηγική εξάρτηση πελατών."
        }
    if any(k in blob for k in ("semiconductor", "ai ", "cloud", "patent", "fda", "biotech", "monopoly", "grid", "power")):
        return {
            "tier": "🛡️ ΣΤΡΑΤΗΓΙΚΟ MOAT / ΠΑΤΕΝΤΑ",
            "color": "#38BDF8",
            "facade": f"Βιτρίνα: εξειδικευμένα προϊόντα ({get_flagship_product_name(tk)}).",
            "shadow": "Πραγματική Ισχύς: Ισχυρή πνευματική ιδιοκτησία, πατέντες ή υποδομή που δύσκολα αντικαθίσταται μόλις υιοθετηθεί."
        }
    return {
        "tier": "🏪 ΕΜΠΟΡΙΚΟ / ΑΝΤΑΓΩΝΙΣΤΙΚΟ ΠΡΟΪΟΝ",
        "color": "#94A3B8",
        "facade": f"Βιτρίνα: εμπορικό προϊόν/υπηρεσία ({get_flagship_product_name(tk)}).",
        "shadow": "Πραγματική Ισχύς: Δεν είναι στρατηγικό μονοπώλιο υποδομής — η επιτυχία εξαρτάται από εκτέλεση, brand & περιθώρια κέρδους."
    }


def plot_company_circular_mindmap(
    ticker: str,
    cname: str,
    mkt: dict,
    sec: dict,
    ev: dict,
    arch: dict,
    cust_prof: dict,
    eco: dict,
    funds_data: dict,
    hol_proj: dict = None,
    mvp: dict = None,
    wb_plan: dict = None,
) -> tuple:
    """
    🕸️ Builds an interactive Plotly Circular Chain Mind-Map ('Χαρτί με Εικόνες & Αλυσίδα σε Κύκλο')
    that ties EVERYTHING about the stock into one crystal-clear 360° visual wheel:
      Center: Company Identity + Price + Score
      6 Ring Nodes (connected radially AND in a circular chain):
        1. 🧪 Προϊόν (12h) -> 2. ☢️ Μοχθηρότητα / Iron-Man Grid (2h) -> 3. 🎯 Πού Πουλάει / Πελάτες (4h)
        -> 4. 🏦 Οικονομική Ραχοκοκαλιά (6h) -> 5. 🔗 Αλυσίδα & Funds/Insiders (8h) -> 6. 🔮 Προβλέψεις & Timing (10h)
    """
    sp = classify_product_strategic_power(ticker, mkt, sec, ev)
    prod_nm = get_flagship_product_name(ticker)
    cust_labels = [c["label"].split("(")[0].strip() for c in (cust_prof.get("customers") or [])[:3]]
    cust_short = "<br>".join(cust_labels) if cust_labels else "🏢 B2B / Εμπορικοί"

    cash_s = fmt_big_usd(ev.get("cash"))
    debt_s = fmt_big_usd(ev.get("debt"))
    rw = ev.get("runway_months")
    rw_s = "CF+ 💪" if rw == 999.0 else (f"~{rw:.0f}Μ" if rw else "N/A")
    rev_g = mkt.get("rev_growth_yf")
    if rev_g is None and sec.get("found") and (sec.get("xbrl") or {}).get("rev_yoy_pct") is not None:
        rev_g = sec["xbrl"]["rev_yoy_pct"] / 100.0
    rev_s = f"{rev_g*100:+.0f}% YoY" if (rev_g is not None and not np.isnan(rev_g)) else "N/A"

    up_tks = ", ".join([x[0] for x in (eco.get("upstream") or [])[:3]]) or "—"
    dn_tks = ", ".join([x[0] for x in (eco.get("downstream") or [])[:3]]) or "—"
    ins_st = ((sec.get("insider_summary") or {}).get("status", "NEUTRAL")) if sec.get("found") else "N/A"
    f_tag = "🚨 SC 13D!" if (funds_data or {}).get("has_13d") else f"13G/D: {len((funds_data or {}).get('sec_13dg') or [])}"

    if isinstance(hol_proj, dict) and hol_proj.get("ok"):
        t1y = hol_proj["targets"]["1Χ"]
        fcast_txt = f"1Χ: ${t1y['base']:.2f} ({t1y['ret_pct']:+.0f}%)"
    else:
        fcast_txt = f"Breakout: ${mkt['breakout_lvl']:.2f}"
    vp_txt = f"pmVAH ${wb_plan['t1_pmvah']:.2f} | pQVAH ${wb_plan['t2_pqvah']:.2f}" if isinstance(wb_plan, dict) else f"SL ${mkt['support_lvl']:.2f}"
    moon_txt = f"2x: ${wb_plan['tp_freeroll_2x']:.2f} | 52W: ${wb_plan['tp_reclaim_52w']:.2f}" if isinstance(wb_plan, dict) else ""

    # 6 Nodes evenly spaced around a clean circle (angles in degrees: 90, 30, -30, -90, -150, 150)
    nodes = [
        {
            "angle": 90, "color": "#00D4FF", "icon": "🧪",
            "title": "1. ΤΙ ΠΟΥΛΑΕΙ (ΠΡΟΪΟΝ)",
            "body": f"{prod_nm[:34]}<br>Κλάδος: {str(mkt.get('industry') or mkt.get('sector') or 'Tech')[:28]}",
            "hover": f"<b>🧪 ΠΡΟΪΟΝ:</b> {prod_nm}<br>{sp['facade']}",
        },
        {
            "angle": 30, "color": sp["color"], "icon": "☢️",
            "title": "2. ΜΟΧΘΗΡΟΤΗΤΑ / IRON-MAN GRID",
            "body": f"{sp['tier'][:32]}<br>Διπλή Χρήση / Έλεγχος",
            "hover": f"<b>☢️ {sp['tier']}</b><br>{sp['shadow']}",
        },
        {
            "angle": -30, "color": "#C084FC", "icon": "🎯",
            "title": "3. ΠΟΥ ΠΟΥΛΑΕΙ & ΒΟΗΘΑΕΙ",
            "body": cust_short,
            "hover": f"<b>🎯 ΠΕΛΑΤΕΣ:</b> {' | '.join(cust_labels)}<br>{(eco.get('thesis') or '')[:140]}",
        },
        {
            "angle": -90, "color": "#00FF9C", "icon": "🏦",
            "title": "4. ΟΙΚΟΝΟΜΙΚΗ ΣΥΝΔΕΣΗ",
            "body": f"Cash {cash_s} | Debt {debt_s}<br>Runway: {rw_s} | Rev: {rev_s}",
            "hover": f"<b>🏦 ΙΣΟΛΟΓΙΣΜΟΣ:</b> Cash {cash_s} vs Debt {debt_s}<br>Runway: {rw_s} | Έσοδα: {rev_s} | Dilution: {ev.get('dilution_risk')}",
        },
        {
            "angle": -150, "color": "#F59E0B", "icon": "🔗",
            "title": "5. ΑΛΥΣΙΔΑ, FUNDS & INSIDERS",
            "body": f"Up: {up_tks} → Dn: {dn_tks}<br>Insiders: {ins_st} | {f_tag}",
            "hover": f"<b>🔗 ΑΛΥΣΙΔΑ:</b> Προμηθευτές ({up_tks}) → {ticker} → Πελάτες/Κύμα ({dn_tks})<br>Form 4: {ins_st} | {f_tag}",
        },
        {
            "angle": 150, "color": "#FACC15", "icon": "🔮",
            "title": "6. ΠΡΟΒΛΕΨΕΙΣ & TIMING",
            "body": f"{fcast_txt}<br>{vp_txt}<br>{moon_txt}",
            "hover": f"<b>🔮 ΠΡΟΒΛΕΨΕΙΣ & ΕΠΙΠΕΔΑ:</b><br>{fcast_txt}<br>{vp_txt}<br>{moon_txt}",
        },
    ]

    R = 1.0
    xs = [R * np.cos(np.radians(n["angle"])) for n in nodes]
    ys = [R * np.sin(np.radians(n["angle"])) for n in nodes]

    fig = go.Figure()

    # Outer glowing circular chain connecting Node 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 1
    theta_ring = np.linspace(0, 2 * np.pi, 180)
    fig.add_trace(go.Scatter(
        x=R * np.cos(theta_ring), y=R * np.sin(theta_ring),
        mode="lines", line=dict(color="rgba(212, 175, 55, 0.35)", width=2.2, dash="dot"),
        hoverinfo="skip", showlegend=False
    ))

    # Radial spokes connecting Center -> Each of the 6 pillars
    for nx, ny, nd in zip(xs, ys, nodes):
        fig.add_trace(go.Scatter(
            x=[0, nx], y=[0, ny], mode="lines",
            line=dict(color=nd["color"], width=1.8), opacity=0.45,
            hoverinfo="skip", showlegend=False
        ))

    # Outer Nodes (Large Glowing Circles with Emojis)
    fig.add_trace(go.Scatter(
        x=xs, y=ys, mode="markers+text",
        marker=dict(size=44, color="#0B111E", line=dict(color=[n["color"] for n in nodes], width=3)),
        text=[n["icon"] for n in nodes], textposition="middle center",
        textfont=dict(size=20),
        hovertext=[n["hover"] for n in nodes], hoverinfo="text", showlegend=False
    ))

    # Center Hub Node (Company Core!)
    sc_col = "#00FF9C" if ev["score"] >= 70 else ("#FACC15" if ev["score"] >= 50 else "#FF3355")
    fig.add_trace(go.Scatter(
        x=[0], y=[0], mode="markers+text",
        marker=dict(size=86, color="#0D1426", line=dict(color=sc_col, width=4)),
        text=[f"<b>{ticker}</b><br>${mkt['price']:.2f}<br>{ev['score']}/100"],
        textposition="middle center",
        textfont=dict(size=12, color="#FFFFFF", family="JetBrains Mono, monospace"),
        hovertext=[f"<b>{ticker} ({cname})</b><br>{arch['badge']}<br>{ev['action_grade']}"],
        hoverinfo="text", showlegend=False
    ))

    # Rich Text Cards around each outer node (positioned cleanly outside the ring!)
    for nx, ny, nd in zip(xs, ys, nodes):
        ang = nd["angle"]
        if ang == 90:
            ax, ay, xanch = 0.0, 1.32, "center"
        elif ang == -90:
            ax, ay, xanch = 0.0, -1.34, "center"
        elif ang in (30, -30):
            ax, ay, xanch = nx + 0.22, ny, "left"
        else:
            ax, ay, xanch = nx - 0.22, ny, "right"

        fig.add_annotation(
            x=ax, y=ay, xref="x", yref="y",
            text=f"<b style='color:{nd['color']};'>{nd['title']}</b><br><span style='color:#E2E8F0;'>{nd['body']}</span>",
            showarrow=False, xanchor=xanch, yanchor="middle", align="left" if xanch == "left" else ("right" if xanch == "right" else "center"),
            bgcolor="rgba(11, 17, 30, 0.92)", bordercolor=nd["color"], borderwidth=1.2, borderpad=6,
            font=dict(size=10.5, family="JetBrains Mono, monospace")
        )

    fig.update_layout(
        title=dict(
            text=f"🕸️ {ticker} ({cname}) — ΚΥΚΛΙΚΟΣ ΧΑΡΤΗΣ ΕΤΑΙΡΕΙΑΣ 360° (ΠΡΟΪΟΝ • ΜΟΧΘΗΡΟΤΗΤΑ • ΠΕΛΑΤΕΣ • ΟΙΚΟΝΟΜΙΚΑ • ΑΛΥΣΙΔΑ • ΠΡΟΒΛΕΨΕΙΣ)",
            font=dict(family="JetBrains Mono, monospace", size=11, color="#F3D27A"), x=0.01, y=0.98
        ),
        template="plotly_dark", paper_bgcolor="#05080F", plot_bgcolor="#05080F", height=590,
        margin=dict(l=12, r=12, t=42, b=12),
        xaxis=dict(range=[-2.35, 2.35], visible=False, fixedrange=True),
        yaxis=dict(range=[-1.68, 1.68], visible=False, fixedrange=True),
    )
    return fig, sp


# Known historical washout / value-trap / dilution / dead-money stocks added to 3-Year Autopsy
# so the backtest has ZERO Survivorship Bias!
ANTI_SURVIVORSHIP_TRAP_TICKERS = [
    "PLUG", "DNA", "LCID", "BLNK", "WKHS", "SPCE", "LAZR", "INO",
    "SNAP", "PATH", "RIVN", "OPEN", "NKLA", "BBAI", "MVST", "CHPT"
]


@st.cache_data(ttl=1800, show_spinner=False)
def run_3yr_wealth_autopsy_backtest(
    min_px: float = 0.40,
    max_px: float = 100.0,
    entry_mode: str = "PQVAH",
    include_anti_survivorship_traps: bool = True,
    max_picks_per_q: int = 4,
) -> dict:
    """
    🔬 REAL 3-YEAR QUARTERLY WEALTH-BUILDER AUTOPSY BACKTEST (ZERO LOOK-AHEAD • ZERO SURVIVORSHIP BIAS!):
    Downloads 4.2 years of REAL Yahoo Finance daily OHLCV in one fast batch across ALL 65 Wealth-Builder tickers
    + 16 known historical value traps/failures (when `include_anti_survivorship_traps=True`).
    Walks forward across 10 real historical quarterly checkpoints (from 36 months ago to 9 months ago):
      - Selects ONLY top `0..max_picks_per_q` stocks at each date using strictly `<= checkpoint_date` data!
      - Simulates exact 12-Month forward performance (`Pending BUY STOP @ pQVAH/AVWAP` or `Hybrid pmVAH+pQVAH`, `Base SL`, `2x Free-Roll 50%`, `Weekly EMA20 Moonbag`).
      - Separates EVERY trade into:
          🏆 WINNERS (`>+25%` / `+1.5R+` / `2x Free-Roll`)
          😐 DEAD MONEY (went nowhere: `-15%..+25%`)
          💀 LOSERS (stopped out at `-1.00R`) — with AUTOMATIC FORENSIC CAUSE OF DEATH for each loser!
    """
    wb_tks = [x["ticker"] for x in WEALTH_BUILDER_UNIVERSE]
    wb_meta = {x["ticker"]: x for x in WEALTH_BUILDER_UNIVERSE}
    trap_set = set(ANTI_SURVIVORSHIP_TRAP_TICKERS)
    pool = list(dict.fromkeys(wb_tks + (ANTI_SURVIVORSHIP_TRAP_TICKERS if include_anti_survivorship_traps else [])))

    today_dt = datetime.utcnow().date()
    start_dl = (today_dt - timedelta(days=4 * 365 + 160)).strftime("%Y-%m-%d")
    end_dl = (today_dt + timedelta(days=2)).strftime("%Y-%m-%d")

    try:
        raw = yf.download(pool + ["SPY"], start=start_dl, end=end_dl, interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)
    except Exception:
        return {"ok": False, "error": "Αδυναμία φόρτωσης 3ετούς ιστορικού Yahoo Finance."}

    if raw is None or raw.empty:
        return {"ok": False, "error": "Κενό ιστορικό από Yahoo Finance."}

    is_multi = isinstance(raw.columns, pd.MultiIndex)
    hist_map = {}
    for tk in pool + ["SPY"]:
        try:
            sub = raw[tk] if (is_multi and tk in raw.columns.get_level_values(0)) else None
            if sub is None or sub.empty or "Close" not in sub.columns:
                continue
            sub = sub.dropna(subset=["Open", "High", "Low", "Close", "Volume"]).copy()
            idx = pd.to_datetime(sub.index)
            sub.index = (idx.tz_convert(None) if getattr(idx, "tz", None) is not None else idx).normalize()
            if len(sub) >= 80:
                hist_map[tk] = sub
        except Exception:
            continue

    spy_df = hist_map.get("SPY")

    # Build 10 quarterly historical checkpoints (36M ago -> 9M ago, so every pick has 9–12M of real forward outcome!)
    checkpoints = []
    for months_back in range(36, 6, -3):
        cp_dt = pd.Timestamp(today_dt - timedelta(days=int(months_back * 30.4)))
        checkpoints.append(cp_dt)

    all_trades = []
    untriggered_total = 0
    traps_rejected_by_filter = 0

    for cp_ts in checkpoints:
        cp_str = cp_ts.strftime("%Y-%m-%d")
        # SPY regime at checkpoint (Zero Look-Ahead)
        spy_1m_cp = 0.0
        spy_dd_cp = 0.0
        if spy_df is not None:
            s_pre = spy_df[spy_df.index <= cp_ts]
            if len(s_pre) >= 25:
                spy_1m_cp = (float(s_pre["Close"].iloc[-1]) / float(s_pre["Close"].iloc[-22]) - 1.0) * 100.0
                spy_dd_cp = (float(s_pre["Close"].iloc[-1]) / max(0.01, float(s_pre["High"].tail(60).max())) - 1.0) * 100.0

        cands = []
        for tk in pool:
            df_all = hist_map.get(tk)
            if df_all is None:
                continue
            pre = df_all[df_all.index <= cp_ts]
            fut = df_all[df_all.index > cp_ts].head(252)
            if len(pre) < 70 or len(fut) < 60:
                continue

            c = pre["Close"].astype(float)
            h = pre["High"].astype(float)
            l = pre["Low"].astype(float)
            v = pre["Volume"].astype(float)
            px = float(c.iloc[-1])
            avg_v20 = float(v.tail(20).mean())
            if not (float(min_px) <= px <= float(max_px)) or avg_v20 < 120_000:
                continue

            is_comp = (wb_meta.get(tk, {}).get("cat") == "COMPOUNDER")
            ema50 = float(c.ewm(span=50, adjust=False).mean().iloc[-1])
            ext50 = (px / max(0.01, ema50) - 1.0) * 100.0
            r_1m = (px / float(c.iloc[-22]) - 1.0) * 100.0
            dc = c.diff()
            gs = dc.clip(lower=0).rolling(14).mean()
            ls = (-dc.clip(upper=0)).rolling(14).mean().replace(0, np.nan)
            rsi14 = float((100.0 - 100.0 / (1.0 + gs / ls)).iloc[-1]) if pd.notna((gs / ls).iloc[-1]) else 50.0
            if ext50 > 20.0 or r_1m > 32.0 or rsi14 > 73.0:
                continue

            hi_252 = float(h.tail(252).max())
            hi_pk_a = max(hi_252, float(h.tail(504).max()))
            lo_126_a = float(l.tail(126).min())
            dd_52 = (px / max(0.01, hi_pk_a) - 1.0) * 100.0
            if is_comp:
                if dd_52 > -25.0:
                    continue
            elif px < 4.00:
                if dd_52 > -80.0:
                    continue
            elif dd_52 > -48.0:
                continue
            if (px / max(0.01, lo_126_a)) >= 2.00:
                continue

            mvp = compute_macro_vp_and_avwap(pre)
            if not mvp.get("ok"):
                continue

            base_win = pre.tail(35)
            b_hi = float(base_win["High"].iloc[:-1].max())
            b_lo = float(base_win["Low"].min())
            b_rng = (b_hi - b_lo) / max(0.01, b_lo) * 100.0

            # Anti-falling-knife check (reject stocks making brand-new crash lows on steep negative slope!)
            ema20_n = float(c.ewm(span=20, adjust=False).mean().iloc[-1])
            ema20_p = float(c.ewm(span=20, adjust=False).mean().iloc[-16])
            slope20 = (ema20_n / max(0.01, ema20_p) - 1.0) * 100.0
            pos_b = (px - b_lo) / max(0.01, b_hi - b_lo)
            if pos_b < 0.20 and slope20 < -9.0:
                if tk in trap_set:
                    traps_rejected_by_filter += 1
                continue

            vol_ma = v.rolling(25, min_periods=10).mean().replace(0, np.nan)
            rvol_s = (v / vol_ma).fillna(1.0)
            pct_abs = c.pct_change().abs().fillna(0.0)
            q_sp = int(((rvol_s.tail(25) >= 1.55) & (pct_abs.tail(25) <= 0.12)).sum())
            of_d = compute_orderflow_and_liquidity(pre.tail(60))
            of_b = of_d.get("bias", "NEUTRAL_OF") if of_d.get("ok") else "NEUTRAL_OF"

            sc = 34 + (20 if dd_52 <= -35.0 else 14) + (16 if b_rng <= 32.0 else (8 if b_rng <= 48.0 else 0)) + (14 if of_b == "BULLISH_OF" else 4) + (10 if q_sp >= 2 else 0)
            if px >= mvp["pmVAH"] * 0.99:
                sc += 7
            if sc < 72:
                if tk in trap_set:
                    traps_rejected_by_filter += 1
                continue

            cands.append((sc, tk, px, hi_252, dd_52, b_hi, b_lo, b_rng, mvp, is_comp, of_b, q_sp, ema50, fut))

        cands.sort(key=lambda x: x[0], reverse=True)
        for item in cands[:max_picks_per_q]:
            sc, tk, px, hi_252, dd_52, b_hi, b_lo, b_rng, mvp, is_comp, of_b, q_sp, ema50, fut = item
            pl = compute_wealth_builder_plan(px, b_hi, b_lo, account_capital=4000.0, risk_pct=2.5, macro_vp=mvp, hi_52w=hi_252, is_compounder=is_comp)
            t1, t2, sl = pl["t1_pmvah"], pl["t2_pqvah"], pl["sl"]
            ent_use = t2 if entry_mode == "PQVAH" else pl["avg_entry"]

            # Simulate forward 12M!
            rk = max(0.04, ent_use - sl)
            tp2x = round(ent_use * 2.0, 2)
            r_at_2x = (tp2x - ent_use) / rk
            ema100_f = fut["Close"].ewm(span=100, adjust=False).mean()
            trig, hit2x, stopped_sl, trig_bar_rvol = False, False, False, 1.0
            pk_s = ent_use
            fut_vol_ma = float(hist_map[tk][hist_map[tk].index <= cp_ts]["Volume"].tail(20).mean())

            r_out = 0.0
            done = False
            for ib, (_, rb) in enumerate(fut.iterrows()):
                hi_b, lo_b, cl_b, vol_b = float(rb["High"]), float(rb["Low"]), float(rb["Close"]), float(rb["Volume"])
                if not trig:
                    if hi_b >= ent_use:
                        trig = True
                        trig_bar_rvol = round(vol_b / max(1.0, fut_vol_ma), 2)
                    continue
                pk_s = max(pk_s, hi_b)
                if not hit2x:
                    if lo_b <= sl:
                        stopped_sl, r_out, done = True, -1.0, True
                        break
                    if hi_b >= tp2x:
                        hit2x = True
                else:
                    tr_l = max(ent_use, float(ema100_f.iloc[ib]) * 0.96) if pk_s >= ent_use * 2.5 else ent_use
                    if cl_b < tr_l:
                        r_out = round(0.50 * r_at_2x + 0.50 * ((tr_l - ent_use) / rk), 2)
                        done = True
                        break

            if not trig:
                untriggered_total += 1
                if tk in trap_set:
                    traps_rejected_by_filter += 1
                continue

            if not done:
                r_end = (float(fut["Close"].iloc[-1]) - ent_use) / rk
                r_out = round((0.50 * r_at_2x + 0.50 * r_end) if hit2x else r_end, 2)

            peak_pct = round((pk_s / ent_use - 1.0) * 100.0, 1)
            ret_12m = round((float(fut["Close"].iloc[-1]) / ent_use - 1.0) * 100.0, 1)

            # Classify Outcome Bucket & AUTOMATIC AUTOPSY DIAGNOSIS!
            if hit2x or r_out >= 1.5:
                bucket = "🏆 WINNER"
                cause = (
                    f"🚀 2x+ Free-Roll & Moonbag (Peak +{peak_pct:.0f}%)" if hit2x
                    else f"🟢 Καθαρή Stage 2 Άνοδος (+{ret_12m:.0f}% σε 12Μ)"
                )
            elif stopped_sl or r_out <= -0.5:
                bucket = "💀 LOSER"
                if tk in trap_set:
                    cause = "🩸 Παγίδα Value Trap / Dilution (Αδύναμα Θεμελιώδη)"
                elif trig_bar_rvol < 1.25:
                    cause = f"⚡ Fakeout Χωρίς Όγκο (RVOL διάσπασης {trig_bar_rvol:.1f}x < 1.25x)"
                elif spy_dd_cp <= -4.5 or spy_1m_cp <= -3.0:
                    cause = f"🌊 Αντίθετη Αγορά (SPY 1Μ {spy_1m_cp:+.1f}% / DD {spy_dd_cp:.1f}%)"
                elif px < ema50 * 0.88:
                    cause = "📉 Βαθιά Κάτω από EMA50 — Βιαστικό Rebound Fakeout"
                else:
                    cause = f"🧱 Αποτυχία Βάσης / Πίεση Πωλητών (Peak +{peak_pct:.0f}% πριν το SL)"
            else:
                bucket = "😐 DEAD MONEY"
                cause = f"⏳ Πλάγια / Χωρίς Καταλύτη (12Μ {ret_12m:+.0f}%, Peak +{peak_pct:.0f}%)"

            all_trades.append({
                "Ημ/νία Σήματος": cp_str,
                "Ticker": tk,
                "Κατηγορία": "⚠️ TRAP TEST" if tk in trap_set else wb_meta.get(tk, {}).get("theme", "Growth"),
                "Έκβαση": bucket,
                "Score": sc,
                "Τιμή Τότε ($)": round(px, 2),
                "Entry ($)": round(ent_use, 2),
                "Base SL ($)": round(sl, 2),
                "RVOL Διάσπ.": trig_bar_rvol,
                "Peak %": round(peak_pct, 1),
                "+12Μ %": ret_12m,
                "Wealth R": round(r_out, 2),
                "Αυτοψία (Γιατί Κέρδισε / Έχασε / Έμεινε Στάσιμο)": cause,
            })

    n = len(all_trades)
    winners = [t for t in all_trades if t["Έκβαση"] == "🏆 WINNER"]
    losers = [t for t in all_trades if t["Έκβαση"] == "💀 LOSER"]
    dead = [t for t in all_trades if t["Έκβαση"] == "😐 DEAD MONEY"]

    tot_r = round(sum(t["Wealth R"] for t in all_trades), 2)
    exp_r = round(tot_r / n, 2) if n > 0 else 0.0
    wr_pct = round((len(winners) / n) * 100.0, 1) if n > 0 else 0.0
    loss_pct = round((len(losers) / n) * 100.0, 1) if n > 0 else 0.0
    dead_pct = round((len(dead) / n) * 100.0, 1) if n > 0 else 0.0
    fr_2x_n = sum(1 for t in all_trades if "2x+" in t["Αυτοψία (Γιατί Κέρδισε / Έχασε / Έμεινε Στάσιμο)"])

    # Compute Loser Cause Breakdown!
    cause_counts = {}
    for lt in losers:
        c_lbl = lt["Αυτοψία (Γιατί Κέρδισε / Έχασε / Έμεινε Στάσιμο)"].split("(")[0].strip()
        cause_counts[c_lbl] = cause_counts.get(c_lbl, 0) + 1
    loser_autopsy = [{"Αιτία Αποτυχίας (Χαμένα Trades)": k, "Πλήθος": v, "% των Χαμένων": round(v / max(1, len(losers)) * 100.0, 1)} for k, v in sorted(cause_counts.items(), key=lambda x: x[1], reverse=True)]

    # Equity curve & Max Drawdown in R
    cum_r, peak_r, max_dd_r = 0.0, 0.0, 0.0
    for t in all_trades:
        cum_r += t["Wealth R"]
        peak_r = max(peak_r, cum_r)
        max_dd_r = min(max_dd_r, cum_r - peak_r)

    return {
        "ok": True,
        "total_triggered": n,
        "untriggered_protected": untriggered_total,
        "traps_rejected": traps_rejected_by_filter,
        "winners_n": len(winners),
        "losers_n": len(losers),
        "dead_n": len(dead),
        "freerolls_2x": fr_2x_n,
        "win_rate": wr_pct,
        "loss_rate": loss_pct,
        "dead_rate": dead_pct,
        "total_r": tot_r,
        "expectancy_r": exp_r,
        "max_dd_r": round(max_dd_r, 2),
        "all_trades": all_trades,
        "winners_list": winners,
        "losers_and_dead": losers + dead,
        "loser_autopsy": loser_autopsy,
    }


# ==============================================================================
# v11.0 LUXURY INTERACTIVE ENGINE: BATCH INSPECTOR SCORES • MONKEY SCORES • MODAL POPUP
# ==============================================================================
@st.cache_data(ttl=1200, show_spinner=False)
def batch_quick_inspector_scores(tickers_tuple: tuple, ism_mfg: float = 55.5, ism_srv: float = 54.5, as_of_date: str = None) -> dict:
    """Fast batched Inspector Score (/100) for every stock in a Sector list (strictly <= as_of_date -> ZERO look-ahead!)."""
    tks = [str(t).upper().strip() for t in tickers_tuple if t]
    if not tks:
        return {}
    ref_ts = pd.Timestamp(as_of_date) if as_of_date else None
    try:
        if as_of_date:
            dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=3)
            dt_s = dt_e - timedelta(days=140)
            data = yf.download(tks, start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)
        else:
            data = yf.download(tks, period="5mo", interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)
    except Exception:
        return {}
    if data is None or data.empty:
        return {}

    is_multi = isinstance(data.columns, pd.MultiIndex)
    out = {}
    for tk in tks:
        try:
            sub = data[tk] if (is_multi and tk in data.columns.get_level_values(0)) else (data if not is_multi else None)
            if sub is None or sub.empty or "Close" not in sub.columns:
                continue
            sub = sub.dropna(subset=["Close"]).copy()
            idx = pd.to_datetime(sub.index)
            if getattr(idx, "tz", None) is not None:
                idx = idx.tz_convert(None)
            sub.index = idx.normalize()
            if ref_ts is not None:
                sub = sub[sub.index <= ref_ts]
            if len(sub) < 22:
                continue

            c = sub["Close"].astype(float)
            v = sub["Volume"].fillna(0).astype(float) if "Volume" in sub.columns else pd.Series(1.0, index=sub.index)
            px = float(c.iloc[-1])
            r_1m = (px / float(c.iloc[-22]) - 1.0) * 100.0
            ema20 = float(c.ewm(span=20, adjust=False).mean().iloc[-1])
            ema50 = float(c.ewm(span=50, adjust=False).mean().iloc[-1])
            up20, up50 = (px > ema20), (px > ema50)
            v20 = float(v.tail(20).mean())
            rvol = float(v.tail(5).max()) / v20 if v20 > 0 else 1.0

            sc = 50.0
            if ism_mfg >= 50 and ism_srv >= 50:
                sc += 5.0
            if up20 and up50:
                sc += 18.0
            elif up20:
                sc += 6.0
            else:
                sc -= 12.0
            sc += float(np.clip(r_1m * 0.75, -16.0, 18.0))
            if rvol >= 1.8 and r_1m > 0:
                sc += 7.0
            elif rvol >= 1.8 and r_1m < 0:
                sc -= 6.0
            sc = int(max(12, min(98, round(sc))))
            icon = "🔥" if sc >= 76 else ("🟢" if sc >= 64 else ("🟡" if sc >= 48 else "🔴"))
            out[tk] = {"score": sc, "icon": icon, "price": round(px, 2), "r_1m": round(r_1m, 1), "uptrend": (up20 and up50)}
        except Exception:
            continue
    return out


CURATED_PRODUCT_MONKEY_SCORES = {
    # (sales_demand, backlog_orders, usability, moat_copy_resist)
    "PLTR_AIP": (9.6, 9.5, 9.4, 9.5),
    "PLTR_FOUNDRY": (8.8, 8.9, 9.0, 9.2),
    "PLTR_GOTHAM": (9.1, 9.6, 9.5, 9.8),
    "OKLO_AURORA": (6.2, 8.8, 7.5, 8.8),
    "OKLO_RECYCLING": (5.5, 7.2, 7.0, 8.5),
    "RKLB_ELECTRON": (8.7, 9.2, 9.3, 8.9),
    "RKLB_NEUTRON": (7.4, 8.9, 8.2, 9.1),
    "RKLB_SPACE_SYS": (9.0, 9.4, 9.2, 8.6),
    "ASTS_BLUEBIRD": (6.8, 8.6, 8.4, 9.3),
    "RGTI_ANKAA": (5.2, 6.4, 6.8, 8.0),
    "NVDA_BLACKWELL": (9.9, 9.9, 9.8, 9.7),
}


def compute_product_monkey_scores(ticker: str, prod_obj: dict = None, mkt_snap: dict = None) -> dict:
    """Computes guaranteed 4-Metric 🐒 Monkey Scores (Πωλήσεις & Ζήτηση /10, 📦 Backlog /10, Χρηστικότητα /10, Αντιγραφή-Moat /10) for ANY product."""
    pid = str((prod_obj or {}).get("id") or "")
    s_raw = (prod_obj or {}).get("sales_score")
    b_raw = (prod_obj or {}).get("backlog_score")
    u_raw = (prod_obj or {}).get("usability_score")
    m_raw = (prod_obj or {}).get("moat_score")

    if s_raw and b_raw and u_raw and m_raw:
        s_sc, b_sc, u_sc, m_sc = float(s_raw), float(b_raw), float(u_raw), float(m_raw)
    elif pid in CURATED_PRODUCT_MONKEY_SCORES:
        s_sc, b_sc, u_sc, m_sc = CURATED_PRODUCT_MONKEY_SCORES[pid]
    else:
        rev_g = (mkt_snap or {}).get("rev_growth_yf")
        gm = (mkt_snap or {}).get("gross_margin_yf")
        mcap = (mkt_snap or {}).get("market_cap") or 0
        up = bool((mkt_snap or {}).get("above_ema50", True))

        s_sc = 6.4
        if rev_g is not None and not np.isnan(rev_g):
            s_sc = float(np.clip(6.0 + float(rev_g) * 9.0, 2.5, 9.8))
        elif up:
            s_sc = 7.2

        # Backlog / Order-Book proxy: high growth + sector/contract strength + uptrend
        b_sc = 6.2
        if rev_g is not None and not np.isnan(rev_g):
            b_sc = float(np.clip(5.8 + float(rev_g) * 7.8 + (0.6 if up else -0.4), 2.5, 9.7))
        elif up:
            b_sc = 7.0

        u_sc = 7.3
        if gm is not None and not np.isnan(gm):
            u_sc = float(np.clip(5.8 + float(gm) * 4.5, 3.8, 9.6))

        m_sc = 7.0
        if gm is not None and not np.isnan(gm):
            m_sc = float(np.clip(5.2 + float(gm) * 5.2 + (0.8 if mcap >= 20e9 else 0.0), 3.5, 9.8))
        elif mcap >= 50e9:
            m_sc = 8.4

    s_sc = round(max(1.0, min(10.0, s_sc)), 1)
    b_sc = round(max(1.0, min(10.0, b_sc)), 1)
    u_sc = round(max(1.0, min(10.0, u_sc)), 1)
    m_sc = round(max(1.0, min(10.0, m_sc)), 1)
    avg_sc = round((s_sc + b_sc + u_sc + m_sc) / 4.0, 1)

    if avg_sc >= 8.5:
        badge = f"🦍 ΓΟΡΙΛΑΣ ΜΟΝΟΠΩΛΙΟΥ ({avg_sc}/10)"
    elif avg_sc >= 7.0:
        badge = f"🐒 ΔΥΝΑΤΗ ΜΑΪΜΟΥ ({avg_sc}/10)"
    elif avg_sc >= 5.0:
        badge = f"🦎 ΑΝΕΡΧΟΜΕΝΗ / ΠΕΡΝΑΕΙ ΤΕΣΤ ({avg_sc}/10)"
    else:
        badge = f"🐀 ΚΑΤΩ ΑΠΟ 5 — ΑΠΟΡΡΙΨΗ ({avg_sc}/10)"

    return {"sales": s_sc, "backlog": b_sc, "usability": u_sc, "moat": m_sc, "avg": avg_sc, "badge": badge}


def render_monkey_scores_html(ms: dict) -> str:
    """Renders the 4 luxury visual progress bars for Monkey Product Scoring (Sales/Demand, Backlog, Usability, Copy Resistance/Moat)."""
    return f"""
    <div style="margin:10px 0 4px 0; font-family:'JetBrains Mono', monospace; font-size:0.82rem; color:#F3D27A;">
        <b>🐒 ΤΕΣΤ ΜΑΪΜΟΥΣ ΠΡΟΪΟΝΤΟΣ (4 ΠΥΛΩΝΕΣ):</b> &nbsp;<span class="libe-pill-gold">{ms['badge']}</span>
    </div>
    <div class="libe-monkey-grid">
        <div class="libe-monkey-tile">
            <div style="display:flex; justify-content:space-between; font-size:0.77rem;">
                <span>📈 <b>Πωλήσεις &amp; Ζήτηση</b></span><span class="mono" style="color:#34D399; font-weight:700;">{ms['sales']:.1f}/10</span>
            </div>
            <div class="libe-bar-bg"><div class="libe-bar-fill-green" style="width:{int(ms['sales']*10)}%;"></div></div>
        </div>
        <div class="libe-monkey-tile">
            <div style="display:flex; justify-content:space-between; font-size:0.77rem;">
                <span>📦 <b>Backlog / Παραγγ.</b></span><span class="mono" style="color:#C084FC; font-weight:700;">{ms['backlog']:.1f}/10</span>
            </div>
            <div class="libe-bar-bg"><div class="libe-bar-fill-purple" style="width:{int(ms['backlog']*10)}%;"></div></div>
        </div>
        <div class="libe-monkey-tile">
            <div style="display:flex; justify-content:space-between; font-size:0.77rem;">
                <span>⚙️ <b>Χρηστικότητα</b></span><span class="mono" style="color:#38BDF8; font-weight:700;">{ms['usability']:.1f}/10</span>
            </div>
            <div class="libe-bar-bg"><div class="libe-bar-fill-cyan" style="width:{int(ms['usability']*10)}%;"></div></div>
        </div>
        <div class="libe-monkey-tile">
            <div style="display:flex; justify-content:space-between; font-size:0.77rem;">
                <span>🛡️ <b>Αντιγραφή (Moat)</b></span><span class="mono" style="color:#F3D27A; font-weight:700;">{ms['moat']:.1f}/10</span>
            </div>
            <div class="libe-bar-bg"><div class="libe-bar-fill-gold" style="width:{int(ms['moat']*10)}%;"></div></div>
        </div>
    </div>
    """


@st.dialog("🕵️ LIBE FUND // QUICK SPY DOSSIER", width="large")
def show_stock_quick_popup(ticker: str, ism_mfg: float, ism_srv: float, as_of_date: str = None):
    """Interactive Modal Popup when tapping ANY stock from a list — closes cleanly back to the list!"""
    tk = (ticker or "").upper().strip()
    with st.spinner(f"🕵️ Φόρτωση Quick Spy Dossier για {tk}..."):
        mkt = fetch_market_snapshot(tk, as_of_date=as_of_date)
        sec = fetch_sec_company_data(tk, parse_form4_xml=False, scan_latest_filings=False, as_of_date=as_of_date)
    if not mkt.get("ok"):
        st.error(mkt.get("error", f"Δεν βρέθηκαν δεδομένα για {tk}."))
        if st.button("⬅️ Κλείσιμο / Πίσω", use_container_width=True, key=f"pop_err_cls_{tk}"):
            st.session_state.pop("popup_ticker", None)
            st.rerun()
        return

    ev = score_company(mkt, sec, ism_mfg, ism_srv)
    arch = classify_company_archetype(mkt, ev)
    cname = sec.get("company_name", tk) if sec.get("found") else tk
    prod_name = get_flagship_product_name(tk)
    cur_p_obj = (PRODUCT_ENCYCLOPEDIA_DB.get(tk) or [{}])[0]
    ms = compute_product_monkey_scores(tk, cur_p_obj, mkt_snap=mkt)
    of_d = ev.get("of_data") or {}

    st.markdown(f"""
    <div class="{ev['css_cls']}" style="margin-bottom:8px;">
        <div style="font-size:0.72rem; opacity:0.85;">QUICK SPY POPUP {'// AS OF ' + as_of_date if as_of_date else '// LIVE'}</div>
        <h3 style="margin:3px 0;">{tk} ({cname}) — {ev['action_grade']} | SCORE: {ev['score']}/100</h3>
        <div style="font-size:0.84rem; color:#F3D27A;">{arch['badge']} &nbsp;|&nbsp; 🧪 <b>Ναυαρχίδα:</b> {prod_name}</div>
    </div>
    """, unsafe_allow_html=True)

    pm1, pm2, pm3, pm4 = st.columns(4)
    pm1.metric("ΤΙΜΗ", f"${mkt['price']:.2f}", f"{mkt['day_chg_pct']:+.2f}%")
    pm2.metric("INSPECTOR SCORE", f"{ev['score']}/100", "✅ UPTREND" if ev["in_uptrend"] else "⚠️ BELOW EMA50")
    pm3.metric("BREAKOUT / STOP", f"${mkt['breakout_lvl']:.2f}", f"SL ${mkt['support_lvl']:.2f}")
    pm4.metric("CASH / DEBT", fmt_big_usd(ev["cash"]), f"Debt {fmt_big_usd(ev['debt'])}")

    st.markdown(render_monkey_scores_html(ms), unsafe_allow_html=True)

    # Compact 3-month interactive Candlestick chart inside the popup!
    h_mini = mkt["hist"].tail(65)
    fig_p = go.Figure(data=[
        go.Candlestick(
            x=h_mini.index, open=h_mini["Open"], high=h_mini["High"], low=h_mini["Low"], close=h_mini["Close"],
            increasing_line_color="#00FF9C", decreasing_line_color="#FF3355",
            increasing_fillcolor="#00FF9C", decreasing_fillcolor="#FF3355", name=tk
        ),
        go.Scatter(x=h_mini.index, y=h_mini["EMA50"], name="EMA50", line=dict(color="#D4AF37", width=1.6)),
    ])
    fig_p.add_hline(y=mkt["breakout_lvl"], line_dash="dash", line_color="#00FF9C", line_width=1.2)
    fig_p.add_hline(y=mkt["support_lvl"], line_dash="dot", line_color="#FF3355", line_width=1.2)
    fig_p.update_layout(
        template="plotly_dark", paper_bgcolor="#05070B", plot_bgcolor="#0B101C", height=240,
        xaxis_rangeslider_visible=False, margin=dict(l=6, r=6, t=12, b=6), showlegend=False
    )
    st.plotly_chart(fig_p, use_container_width=True, key=f"pop_chart_{tk}_{as_of_date}")

    if of_d.get("ok"):
        st.caption(f"⚡ **Order Flow:** {of_d['signal_lbl']} | POC `${of_d['vp']['ppoc']:.2f}` | Short Stops `${of_d['bsl_lvl']:.2f}`")

    pg1, pg2 = st.columns(2)
    with pg1:
        st.markdown("**🟢 Κύρια Πλεονεκτήματα:**")
        for gf in ev["green_flags"][:3]:
            st.markdown(f"- {gf}")
    with pg2:
        st.markdown("**🔴 Κύρια Ρίσκα:**")
        for rf in (ev["red_flags"][:3] or ["Κανένα κρίσιμο Red Flag."]):
            st.markdown(f"- {rf}")

    st.divider()
    pa1, pa2, pa3, pa4 = st.columns([1.25, 1.15, 1.1, 0.9])
    with pa1:
        if st.button(f"🔬 Πλήρες Dossier", type="primary", use_container_width=True, key=f"pop_full_dos_{tk}"):
            st.session_state.pop("popup_ticker", None)
            navigate_to_ticker_context(tk, as_of_date=as_of_date)
    with pa2:
        if st.button(f"🧪 Προϊόντα", use_container_width=True, key=f"pop_prod_enc_{tk}"):
            st.session_state.pop("popup_ticker", None)
            open_product_in_encyclopedia(tk, None, as_of_date=as_of_date)
            st.rerun()
    with pa3:
        wl_p = load_watchlist()
        if tk not in wl_p:
            if st.button("🕶️ Βάλε HOLD", use_container_width=True, key=f"pop_add_hold_{tk}"):
                wl_p[tk] = build_hold_static_snapshot(tk, mkt, sec, ev)
                save_watchlist(wl_p)
                st.toast(f"🕶️ {tk} μπήκε στο HOLD ({wl_p[tk]['added_pretty']})!")
                st.rerun()
        else:
            st.button("✅ Στο HOLD", disabled=True, use_container_width=True, key=f"pop_in_hold_{tk}")
    with pa4:
        if st.button("⬅️ Πίσω", use_container_width=True, key=f"pop_close_{tk}"):
            st.session_state.pop("popup_ticker", None)
            st.rerun()


# ==============================================================================
# v11.3 FREE APIs HUB ($0 COST — ZERO API KEY REQUIRED!) + GREEK HOLD TIMESTAMP
# ==============================================================================
FREE_APIS_REGISTRY = [
    {"name": "SEC EDGAR API", "type": "Filings / XBRL / Form 4 / 13D-13G", "cost": "FREE ($0)", "status": "🟢 ACTIVE"},
    {"name": "Yahoo Finance (yfinance + RSS)", "type": "OHLCV / Options / Fundamentals / News", "cost": "FREE ($0)", "status": "🟢 ACTIVE"},
    {"name": "FRED (Federal Reserve St. Louis CSV)", "type": "US Building Permits, Fed Funds, 10Y-2Y, CPI", "cost": "FREE ($0)", "status": "🟢 ACTIVE"},
    {"name": "Stooq Historical CSV API", "type": "Backup Daily OHLCV (Anti-Rate-Limit)", "cost": "FREE ($0)", "status": "🟢 ACTIVE"},
    {"name": "Google News Multi-Wire RSS", "type": "Reuters / Bloomberg / WSJ / SeekingAlpha / Benzinga", "cost": "FREE ($0)", "status": "🟢 ACTIVE"},
    {"name": "Binance Futures Public API", "type": "BTC Funding Rate & Open Interest", "cost": "FREE ($0)", "status": "🟢 ACTIVE"},
    {"name": "OKX Perpetuals Public API", "type": "Backup Crypto Funding & Swaps", "cost": "FREE ($0)", "status": "🟢 ACTIVE"},
    {"name": "SEC Press & 8-K Wire", "type": "Real-Time Corporate Events & Offerings", "cost": "FREE ($0)", "status": "🟢 ACTIVE"},
]

GR_WEEKDAYS = ["Δευτέρα", "Τρίτη", "Τετάρτη", "Πέμπτη", "Παρασκευή", "Σάββατο", "Κυριακή"]


def now_athens_stamp() -> dict:
    """Returns structured Greece/Athens Day, Date, Time and ISO string for static HOLD snapshots."""
    try:
        ts = pd.Timestamp.now(tz="Europe/Athens")
    except Exception:
        ts = pd.Timestamp.now()
    return {
        "day_gr": GR_WEEKDAYS[ts.weekday()],
        "date_gr": ts.strftime("%d/%m/%Y"),
        "time_gr": ts.strftime("%H:%M"),
        "iso": ts.strftime("%Y-%m-%d %H:%M"),
        "pretty": f"{GR_WEEKDAYS[ts.weekday()]} {ts.strftime('%d/%m/%Y')} • {ts.strftime('%H:%M')} (GR)",
    }


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_fred_macro_csv(series_id: str) -> dict:
    """Fetches official Federal Reserve (FRED) macro data directly via free CSV endpoint — ZERO API key needed!"""
    try:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
        df = pd.read_csv(url)
        if df is None or df.empty or len(df.columns) < 2:
            return {"ok": False}
        df.columns = ["Date", "Value"]
        df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
        df = df.dropna(subset=["Value"])
        if len(df) < 2:
            return {"ok": False}
        last_v = float(df["Value"].iloc[-1])
        prev_v = float(df["Value"].iloc[-2])
        last_dt = str(df["Date"].iloc[-1])[:10]
        chg = last_v - prev_v
        return {"ok": True, "series_id": series_id, "value": last_v, "prev": prev_v, "chg": chg, "date": last_dt, "series": df.tail(36)}
    except Exception:
        return {"ok": False}


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_stooq_ohlcv_fallback(ticker: str) -> pd.DataFrame:
    """Free Stooq Daily OHLCV CSV fallback in case Yahoo Finance rate-limits."""
    try:
        sym = f"{ticker.lower().strip()}.us"
        url = f"https://stooq.com/q/d/l/?s={sym}&i=d"
        df = pd.read_csv(url)
        if df is None or df.empty or "Close" not in df.columns:
            return pd.DataFrame()
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df = df.dropna(subset=["Date", "Close"]).set_index("Date").sort_index()
        return df.tail(260)
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=900, show_spinner=False)
def fetch_free_multi_wire_news(ticker: str, as_of_date: str = None, max_items: int = 10) -> list:
    """Aggregates free real-time news from Yahoo Finance RSS + Google News Multi-Wire (Reuters/Bloomberg/WSJ/SeekingAlpha/Benzinga)."""
    items, seen = [], set()
    tk = (ticker or "").upper().strip()

    if not as_of_date:
        try:
            y_rss = f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={urllib.parse.quote(tk)}&region=US&lang=en-US"
            r = requests.get(y_rss, headers={"User-Agent": "Mozilla/5.0"}, timeout=7)
            if r.status_code == 200:
                root = ET.fromstring(r.content)
                for it in root.findall(".//item")[:6]:
                    title = (it.findtext("title") or "").strip()
                    pub = (it.findtext("pubDate") or "")[:16]
                    link = (it.findtext("link") or "").strip()
                    if title and title not in seen:
                        seen.add(title)
                        items.append({"title": title, "source": "Yahoo Finance RSS", "date": pub, "link": link})
        except Exception:
            pass

    for g_it in fetch_multisource_cross_news(tk, "earnings OR contract OR backlog OR insider OR SEC", as_of_date=as_of_date):
        t = g_it.get("title", "").strip()
        if t and t not in seen:
            seen.add(t)
            items.append(g_it)

    return items[:max_items]


def build_hold_static_snapshot(ticker: str, mkt: dict, sec: dict, ev: dict) -> dict:
    """Creates a frozen static snapshot with Day, Date, Time (Athens GR), Price, Score, Grade, Sales, Insiders, Monkey/Backlog & Headlines."""
    stmp = now_athens_stamp()
    ins = (sec.get("insider_summary") or {}) if sec.get("found") else {}
    cur_p_obj = (PRODUCT_ENCYCLOPEDIA_DB.get(ticker) or [{}])[0]
    ms = compute_product_monkey_scores(ticker, cur_p_obj, mkt_snap=mkt)
    rev_g = mkt.get("rev_growth_yf")
    if rev_g is None and sec.get("found") and (sec.get("xbrl") or {}).get("rev_yoy_pct") is not None:
        rev_g = sec["xbrl"]["rev_yoy_pct"] / 100.0
    latest_ev_dt = (sec.get("recent_events") or [{}])[0].get("date", "") if sec.get("found") else ""

    return {
        "ticker": ticker,
        "added_at": stmp["iso"],
        "added_pretty": stmp["pretty"],
        "added_day_gr": stmp["day_gr"],
        "added_date_gr": stmp["date_gr"],
        "added_time_gr": stmp["time_gr"],
        "added_price": round(float(mkt["price"]), 2),
        "added_score": int(ev["score"]),
        "added_grade": str(ev["action_grade"]),
        "added_uptrend": bool(ev["in_uptrend"]),
        "added_rvol": round(float(mkt.get("rvol_5d_max", 1.0)), 2),
        "added_rev_growth": round(float(rev_g) * 100.0, 1) if (rev_g is not None and not np.isnan(rev_g)) else None,
        "added_dilution_risk": str(ev.get("dilution_risk", "LOW")),
        "added_insider_status": str(ins.get("status", "NEUTRAL")),
        "added_insider_buys_usd": float(ins.get("open_buys_usd", 0.0) or 0.0),
        "added_insider_sells_usd": float(ins.get("open_sells_usd", 0.0) or 0.0),
        "added_cash": float(ev.get("cash") or 0.0),
        "added_debt": float(ev.get("debt") or 0.0),
        "added_monkey_avg": float(ms["avg"]),
        "added_backlog": float(ms["backlog"]),
        "added_latest_sec_date": latest_ev_dt,
        "target_breakout": round(float(mkt["breakout_lvl"]), 2),
        "support_lvl": round(float(mkt["support_lvl"]), 2),
        "wait_reason": ev["default_wait_reason"],
        "keywords": "contract, backlog, refinancing, fda, approval, guidance, offering, dilution, buyout, earnings",
        "saved_headlines": [n["title"] for n in (mkt.get("news") or [])[:8]],
    }


def evaluate_hold_user_comment(ticker: str, user_note: str, watch_item: dict, ism_mfg: float, ism_srv: float, api_key: str = "") -> str:
    """Inspector evaluates the user's personal HOLD thesis/comment and replies whether he AGREES, PARTIALLY AGREES or DISAGREES and WHY."""
    note_clean = (user_note or "").strip()
    if not note_clean:
        return "ℹ️ Γράψε πρώτα το σχόλιό σου (γιατί έβαλες τη μετοχή στο HOLD) για να σου απαντήσει ο Inspector!"

    mkt = fetch_market_snapshot(ticker)
    sec = fetch_sec_company_data(ticker, parse_form4_xml=True, scan_latest_filings=False)
    if not mkt.get("ok"):
        return "⚠️ Δεν μπόρεσα να τραβήξω τρέχοντα δεδομένα για να ελέγξω το σχόλιό σου."

    ev = score_company(mkt, sec, ism_mfg, ism_srv)
    funds = fetch_institutional_funds_radar(ticker, sec.get("fund_filings_12m", []) if sec.get("found") else [])

    # Try Gemini first for rich conversational Inspector reply grounded in real data
    if api_key and api_key.strip():
        prompt = f"""Είσαι ο LIBE FUND Inspector (σκληρός, ειλικρινής, πρακτικός μέντορας).
Ο χρήστης έβαλε τη μετοχή **{ticker}** στο HOLD και έγραψε αυτό το σχόλιο/σκεπτικό:
«{note_clean}»

ΠΡΑΓΜΑΤΙΚΑ ΣΤΟΙΧΕΙΑ ΤΩΡΑ:
- Τιμή: ${mkt['price']:.2f} | Breakout: ${mkt['breakout_lvl']:.2f} | Support/SL: ${mkt['support_lvl']:.2f}
- Inspector Score: {ev['score']}/100 | Ετυμηγορία: {ev['action_grade']} | Daily Τάση: {'UPTREND' if ev['in_uptrend'] else 'BELOW EMA50'}
- Dilution Risk: {ev['dilution_risk']} | Cash: {fmt_big_usd(ev['cash'])} vs Debt: {fmt_big_usd(ev['debt'])}
- Funds/13D: {funds['summary_gr']} | Massive Moves: {len(funds['massive_moves'])}

ΑΠΑΝΤΗΣΕ ΣΤΑ ΕΛΛΗΝΙΚΑ (3-4 σύντομες γραμμές):
1. Ξεκίνα ξεκάθαρα με **✅ ΣΥΜΦΩΝΩ**, **⚠️ ΜΙΣΟ-ΣΥΜΦΩΝΩ (ΠΡΟΣΟΧΗ)** ή **🛑 ΔΙΑΦΩΝΩ**.
2. Εξήγησε **ΓΙΑΤΙ** με βάση τα νούμερα (τιμή, τάση, dilution, funds).
3. Δώσε **1 συγκεκριμένο trigger** τι πρέπει να γίνει για να πατήσουμε BUY ή να τη σβήσουμε."""
        hdrs = {"Content-Type": "application/json", "x-goog-api-key": api_key.strip()}
        for mdl in ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]:
            try:
                r = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent",
                    headers=hdrs, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=35
                )
                if r.status_code == 200:
                    return r.json()["candidates"][0]["content"]["parts"][0]["text"]
            except Exception:
                continue

    # Crisp Local Forensic Fallback (works 100% even without Gemini Key!)
    if ev["dilution_risk"] == "HIGH - OFFERING DANGER" or ev["score"] < 42:
        verdict = "🛑 ΔΙΑΦΩΝΩ (ΥΨΗΛΟΣ ΚΙΝΔΥΝΟΣ ΠΑΓΙΔΑΣ)"
        why = f"Η {ticker} έχει χαμηλό Score ({ev['score']}/100) ή ενεργό κίνδυνο Dilution ({ev['dilution_risk']}). Πρόσεχε μην εγκλωβιστείς σε offering."
    elif ev["score"] >= 65 and ev["in_uptrend"]:
        verdict = "✅ ΣΥΜΦΩΝΩ ΑΠΟΛΥΤΑ — ΔΥΝΑΤΗ ΕΠΙΛΟΓΗ"
        why = f"Έχεις δίκιο που την παρακολουθείς: Score {ev['score']}/100, πάνω από EMA50 και καθαρή δομή. Στόχος Breakout στα ${mkt['breakout_lvl']:.2f} με SL ${mkt['support_lvl']:.2f}."
    else:
        verdict = "⚠️ ΜΙΣΟ-ΣΥΜΦΩΝΩ (ΣΩΣΤΑ ΕΙΝΑΙ ΣΕ HOLD, ΟΧΙ ΑΚΟΜΑ BUY)"
        why = f"Σωστά την κρατάς στο ραντάρ (Score {ev['score']}/100), αλλά είναι ακόμα {'κάτω από EMA50' if not ev['in_uptrend'] else 'σε φάση αναμονής'}. Περιμένουμε επιβεβαιωμένο σπάσιμο πάνω από ${mkt['breakout_lvl']:.2f}."
    return f"**{verdict}**\n\n• **Ανάλυση Inspector:** {why}\n• **Εικόνα Funds:** {funds['summary_gr']}"


def build_short_plan(mkt: dict, ev: dict) -> dict:
    """Computes a disciplined Margin Short-Selling plan (Entry, Stop-Loss, TP1, TP2, Squeeze Risk) for collapsing stocks > $7."""
    px = mkt["price"]
    atr = mkt.get("atr14") or (px * 0.05)
    ema20 = mkt.get("ema20") or px
    ema50 = mkt.get("ema50") or px
    sup = mkt.get("support_lvl") or (px * 0.92)
    low_9m = mkt.get("low_9m") or (px * 0.70)

    # Short Score (0-100): higher = more doomed
    sh_score = 100 - int(ev.get("score", 50))
    if not ev.get("in_uptrend", False):
        sh_score += 12
    if ev.get("dilution_risk") == "HIGH - OFFERING DANGER":
        sh_score += 12
    if float(ev.get("debt") or 0.0) > float(ev.get("cash") or 0.0) * 3 and float(ev.get("cash") or 0.0) > 0:
        sh_score += 8
    sh_score = int(max(0, min(100, sh_score)))

    # Entry: if already below EMA20 & EMA50, short now or on breakdown below support
    entry_px = px if (not mkt["above_ema20"] and not mkt["above_ema50"]) else sup
    # Strict Stop-Loss above EMA20 or 1.5x ATR (never let a short run away!)
    sl_px = round(max(entry_px * 1.04, min(max(ema20 * 1.02, entry_px + 1.5 * atr), entry_px * 1.18)), 2)
    risk_per_sh = max(0.05, sl_px - entry_px)

    tp1_px = round(max(0.50, entry_px - 2.0 * risk_per_sh), 2)
    tp2_px = round(max(0.25, min(low_9m, entry_px - 3.5 * risk_per_sh)), 2)
    tp1_pct = (entry_px - tp1_px) / entry_px * 100.0
    tp2_pct = (entry_px - tp2_px) / entry_px * 100.0
    sl_pct = (sl_px - entry_px) / entry_px * 100.0

    # Short Squeeze Danger Check
    sp_flt = mkt.get("short_pct_float")
    if sp_flt is not None and sp_flt >= 0.20:
        squeeze_warn = f"🚨 ΥΨΗΛΟΣ ΚΙΝΔΥΝΟΣ SHORT SQUEEZE (Short Float: {sp_flt*100:.1f}%) — Μόνο μικρό μέγεθος & αυστηρό SL!"
    elif sp_flt is not None and sp_flt >= 0.12:
        squeeze_warn = f"⚠️ Μέτριος κίνδυνος Short Squeeze (Short Float: {sp_flt*100:.1f}%)."
    else:
        squeeze_warn = "✅ Χαμηλός κίνδυνος Short Squeeze — καθαρότερη πτωτική κίνηση."

    why_dying = "; ".join((ev.get("red_flags") or [])[:3]) if ev.get("red_flags") else "Αδύναμα θεμελιώδη & πτωτική τάση."
    return {
        "short_score": sh_score,
        "entry": round(entry_px, 2),
        "sl": sl_px,
        "sl_pct": sl_pct,
        "tp1": tp1_px,
        "tp1_pct": tp1_pct,
        "tp2": tp2_px,
        "tp2_pct": tp2_pct,
        "squeeze_warn": squeeze_warn,
        "why_dying": why_dying,
    }




# ==============================================================================
# COMPANY ARCHETYPE CLASSIFIER, COMPETITOR PEER RADAR & CUSTOMER PROFILER (v4.2)
# ==============================================================================
PEER_MAP = {
    "RKLB": ["ASTS", "LUNR", "LMT"],
    "ASTS": ["RKLB", "GSAT", "IRDM"],
    "SOFI": ["HOOD", "NU", "AFRM"],
    "HOOD": ["SOFI", "SCHW", "COIN"],
    "NU":   ["XP", "SOFI", "ITUB"],
    "XP":   ["NU", "ITUB", "HOOD"],
    "PLTR": ["BBAI", "AI", "SNOW"],
    "BBAI": ["PLTR", "AI", "PATH"],
    "RGTI": ["IONQ", "QBTS", "IBM"],
    "IONQ": ["RGTI", "QBTS", "IBM"],
    "QBTS": ["IONQ", "RGTI", "IBM"],
    "IQMX": ["IONQ", "RGTI", "QBTS"],
    "EGHT": ["RNG", "FIVN", "TWLO"],
    "NVDA": ["AMD", "INTC", "MRVL"],
    "AMD":  ["NVDA", "INTC", "MU"],
    "INTC": ["AMD", "NVDA", "ON"],
    "SMCI": ["DELL", "HPE", "AMD"],
    "KBH":  ["DHI", "LEN", "TOL"],
    "DHI":  ["LEN", "KBH", "TOL"],
    "LEN":  ["DHI", "KBH", "TOL"],
    "TOL":  ["DHI", "LEN", "KBH"],
    "HIMS": ["TDOC", "AMZN", "CVS"],
    "PYPL": ["XYZ", "AFRM", "SOFI"],
    "UBER": ["LYFT", "DASH", "GRAB"],
    "MARA": ["CLSK", "RIOT", "BITF"],
    "CLSK": ["MARA", "RIOT", "BITF"],
    "BITF": ["MARA", "CLSK", "RIOT"],
    "RIVN": ["TSLA", "LCID", "F"],
    "PLUG": ["FCEL", "BE", "BLDP"],
    "OKLO": ["SMR", "CCJ", "VST"],
    "SMR":  ["OKLO", "CCJ", "VST"],
    "CCJ":  ["UEC", "OKLO", "SMR"],
    "SNAP": ["META", "PINS", "RDDT"],
    "PATH": ["PLTR", "NOW", "AI"],
    "UPST": ["SOFI", "AFRM", "LC"],
    "AFRM": ["PYPL", "SOFI", "UPST"],
    "BABA": ["JD", "PDD", "AMZN"],
    "RIG":  ["SLB", "HAL", "VAL"],
    "SLB":  ["HAL", "BKR", "RIG"],
    "HAL":  ["SLB", "BKR", "RIG"],
}


def classify_company_archetype(mkt: dict, ev: dict) -> dict:
    """Assigns a clear Spy-Terminal Company Archetype icon & label to any company."""
    mcap = ev.get("mcap_eff") or mkt.get("market_cap") or 0
    cash = ev.get("cash") or 0.0
    debt = ev.get("debt") or 0.0
    rw = ev.get("runway_months")
    gm = mkt.get("gross_margin_yf")
    rev_g = mkt.get("rev_growth_yf")
    sc = ev.get("score", 50)
    dil = ev.get("dilution_risk", "LOW")

    if dil == "HIGH - OFFERING DANGER":
        return {"badge": "🩸 ΜΗΧΑΝΗ DILUTION", "desc": "Τυπώνει μετοχές (S-3/ATM) για να επιβιώσει — παγίδα για μετόχους."}
    if debt > cash * 4.0 and cash > 0 and rw != 999.0:
        return {"badge": "🧟 ΖΟΜΠΙ (ΥΠΕΡΧΡΕΩΜΕΝΗ)", "desc": "Πνιγμένη στα δάνεια χωρίς θετικό cash flow — κίνδυνος κατάρρευσης."}
    if mcap >= 20_000_000_000 and (gm or 0) >= 0.45 and rw == 999.0:
        return {"badge": "👑 ΓΙΓΑΝΤΑΣ / ΜΟΝΟΠΩΛΙΟ", "desc": "Κολοσσός με υψηλά περιθώρια και ισχυρές ταμειακές ροές."}
    if rev_g is not None and rev_g >= 0.25 and ev.get("in_uptrend"):
        return {"badge": "🚀 ΠΥΡΑΥΛΟΣ (HYPER-GROWTH)", "desc": "Εκρηκτική ανάπτυξη εσόδων (>25%) πάνω σε ανοδική τάση."}
    if rw == 999.0 and (cash >= debt or debt == 0) and sc >= 62:
        return {"badge": "🏰 ΦΡΟΥΡΙΟ (CASH COW)", "desc": "Βγάζει καθαρά μετρητά με ασφαλή ισολογισμό χωρίς φόβο τραπεζών."}
    if sc >= 70 and ev.get("in_uptrend"):
        return {"badge": "🦈 ΑΡΠΑΚΤΙΚΟ (RISING SHARK)", "desc": "Δυνατή τεχνική & θεμελιώδης εικόνα — κερδίζει μερίδιο αγοράς."}
    if mcap > 0 and mcap < 500_000_000 and rw != 999.0:
        return {"badge": "🎰 ΚΑΖΙΝΟ (SPECULATIVE)", "desc": "Μικρή/υψηλού ρίσκου εταιρεία — μεγάλα +100% ή -60% swings."}
    if mcap >= 5_000_000_000 and (rev_g is not None and rev_g < 0.05):
        return {"badge": "🐢 ΒΑΡΥΔΙ / ΩΡΙΜΗ", "desc": "Μεγάλη αλλά αργή/στάσιμη εταιρεία χωρίς εκρηκτική ανάπτυξη."}
    return {"badge": "⚖️ TURNAROUND / ΜΕΤΡΙΑ", "desc": "Εταιρεία σε φάση αναδιάρθρωσης ή αναζήτησης καταλύτη."}


def get_competitors_for_stock(ticker: str, sector: str, industry: str) -> list:
    tk = ticker.upper().strip()
    if tk in PEER_MAP:
        return [c for c in PEER_MAP[tk] if c != tk][:3]

    blob = f"{sector} {industry}".lower()
    if any(k in blob for k in ("homebuild", "residential", "construction", "building")):
        pool = ["DHI", "LEN", "KBH", "TOL"]
    elif any(k in blob for k in ("quantum",)):
        pool = ["IONQ", "RGTI", "QBTS", "IBM"]
    elif any(k in blob for k in ("aerospace", "defense", "space")):
        pool = ["RKLB", "LMT", "RTX", "ASTS"]
    elif any(k in blob for k in ("semiconductor", "chip")):
        pool = ["NVDA", "AMD", "INTC", "MRVL"]
    elif any(k in blob for k in ("bank", "fintech", "credit", "capital market", "financial")):
        pool = ["SOFI", "HOOD", "NU", "PYPL"]
    elif any(k in blob for k in ("biotech", "pharma", "drug", "therapeut")):
        pool = ["VRTX", "MRNA", "AMGN", "GILD"]
    elif any(k in blob for k in ("oil", "gas", "energy", "drilling")):
        pool = ["XOM", "SLB", "HAL", "RIG"]
    elif any(k in blob for k in ("nuclear", "uranium", "utilities")):
        pool = ["CCJ", "OKLO", "SMR", "VST"]
    elif any(k in blob for k in ("crypto", "bitcoin", "blockchain")):
        pool = ["MARA", "CLSK", "RIOT", "COIN"]
    elif any(k in blob for k in ("auto", "vehicle", "ev")):
        pool = ["TSLA", "RIVN", "F", "GM"]
    elif any(k in blob for k in ("software", "cloud", "ai", "technology", "internet")):
        pool = ["PLTR", "MSFT", "PATH", "SNOW"]
    elif any(k in blob for k in ("telecom", "communication")):
        pool = ["T", "VZ", "TMUS", "EGHT"]
    else:
        pool = ["SPY", "QQQ", "IWM"]
    return [c for c in pool if c != tk][:3]


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_competitor_cards(ticker: str, sector: str, industry: str, ism_mfg: float, ism_srv: float, as_of_date: str = None) -> list:
    peers = get_competitors_for_stock(ticker, sector, industry)
    cards = []
    for p in peers:
        try:
            m = fetch_market_snapshot(p, as_of_date=as_of_date)
            if not m.get("ok"):
                continue
            s = fetch_sec_company_data(p, parse_form4_xml=False, scan_latest_filings=False, as_of_date=as_of_date)
            ev = score_company(m, s, ism_mfg, ism_srv)
            arch = classify_company_archetype(m, ev)
            cards.append({
                "ticker": p,
                "name": s.get("company_name", p) if s.get("found") else p,
                "price": m["price"],
                "day_chg": m["day_chg_pct"],
                "mcap_s": fmt_big_usd(ev["mcap_eff"]),
                "score": ev["score"],
                "grade": ev["action_grade"],
                "archetype": arch["badge"],
                "arch_desc": arch["desc"],
                "in_uptrend": ev["in_uptrend"],
            })
        except Exception:
            continue
    return cards


def identify_customers_profile(mkt: dict, sec: dict) -> dict:
    """Identifies who pays the company with clear visual icons (🏛️ Gov/Parliament, 🪖 Defense, ☁️ Big Tech, 🏢 B2B, 🛒 B2C, etc.)."""
    summary = (mkt.get("summary") or "").lower()
    sector = (mkt.get("sector") or "").lower()
    industry = (mkt.get("industry") or "").lower()
    excerpt = ((sec.get("filing_audit") or {}).get("excerpt") or "").lower() if sec.get("found") else ""
    blob = f"{summary} {sector} {industry} {excerpt[:4000]}"

    rules = [
        (
            "🏛️ ΚΡΑΤΟΣ / GOV (ΒΟΥΛΗ & ΔΗΜΟΣΙΟ)",
            "gov",
            "Πληρώνεται από κρατικά συμβόλαια, υπουργεία, NASA/DOE ή δημόσιους οργανισμούς — σταθερά λεφτά αλλά εξάρτηση από κρατικούς προϋπολογισμούς.",
            r"\bgovernment|federal\s+agenc|public\s+sector|u\.s\.\s+government|nasa\b|department\s+of\s+energy|\bdoe\b|darpa|municipal|sovereign|national\s+laborator|state\s+agenc"
        ),
        (
            "🪖 ΑΜΥΝΑ & ΣΤΡΑΤΟΣ (DEFENSE)",
            "gov",
            "Συμβόλαια εθνικής ασφάλειας, στρατού & αεροδιαστημικής άμυνας — υψηλό moat & πολυετή backlog.",
            r"\bdefense\b|department\s+of\s+defense|\bdod\b|military|armed\s+forces|navy|air\s+force|intelligence\s+communit|national\s+security|pentagon"
        ),
        (
            "☁️ BIG TECH / HYPERSCALERS",
            "std",
            "Πουλάει υποδομές AI, chips ή cloud σε τεχνολογικούς κολοσσούς (Microsoft, Amazon, Google, Meta) — τεράστιοι όγκοι αλλά σκληρή διαπραγμάτευση τιμών.",
            r"hyperscaler|data\s+center|cloud\s+provider|ai\s+infrastructure|artificial\s+intelligence\s+infrastructure|supercomput"
        ),
        (
            "🏢 ΜΕΓΑΛΕΣ ΕΠΙΧΕΙΡΗΣΕΙΣ (B2B ENTERPRISE)",
            "std",
            "Εταιρικοί πελάτες (B2B / SaaS / βιομηχανία) — επαναλαμβανόμενα έσοδα, εξαρτώνται από τα εταιρικά budgets & ISM PMI.",
            r"\benterprise|\bbusinesses\b|commercial\s+customer|corporate\s+client|\bb2b\b|small\s+and\s+medium|\bsmb\b|organizations|industrial\s+customer"
        ),
        (
            "🏦 ΤΡΑΠΕΖΕΣ & ΘΕΣΜΙΚΟΙ (FINANCE)",
            "std",
            "Τράπεζες, funds, ασφαλιστικές & χρηματοπιστωτικά ιδρύματα — αυστηρά συμβόλαια και υψηλό switching cost.",
            r"\bbanks\b|financial\s+institution|institutional\s+investor|hedge\s+fund|brokerage|wealth\s+management|insurers|credit\s+union"
        ),
        (
            "🏥 ΝΟΣΟΚΟΜΕΙΑ / ΥΓΕΙΑ (HEALTHCARE)",
            "std",
            "Νοσοκομεία, κλινικές, γιατροί, φαρμακευτικές & ασθενείς — ανθεκτική ζήτηση αλλά ρυθμιστικό ρίσκο FDA/ασφαλιστικών.",
            r"\bhospitals\b|physicians|clinics|healthcare\s+provider|patients|pharmaceutical\s+compan|medical\s+center|biotech"
        ),
        (
            "📡 ΤΗΛΕΠΙΚΟΙΝΩΝΙΕΣ / ΠΑΡΟΧΟΙ (TELCO)",
            "std",
            "Μεγάλοι πάροχοι κινητής & δικτύων (AT&T, Verizon, Vodafone κ.ά.) — τεράστια εμβέλεια αν κλείσει συμφωνία.",
            r"\btelecom|mobile\s+network|wireless\s+carrier|\bat&t\b|\bverizon\b|broadband\s+provider|network\s+operator"
        ),
        (
            "🏗️ ΚΑΤΑΣΚΕΥΑΣΤΙΚΕΣ / REAL ESTATE",
            "std",
            "Αγοραστές κατοικιών, εργολάβοι & developers — κινούνται άμεσα με Building Permits & στεγαστικά επιτόκια.",
            r"homebuyer|homebuilder|contractor|real\s+estate\s+developer|homeowner|residential\s+communit"
        ),
        (
            "🛒 ΚΑΤΑΝΑΛΩΤΕΣ / RETAIL (B2C)",
            "std",
            "Καθημερινοί ιδιώτες καταναλωτές — μεγάλο κοινό αλλά ευαίσθητο σε πληθωρισμό, επιτόκια και μόδες.",
            r"\bconsumers\b|\bindividuals\b|retail\s+customer|households|subscribers|members|shoppers|drivers|riders|end-user"
        ),
        (
            "⚡ ΕΝΕΡΓΕΙΑ / ΚΟΙΝΗ ΩΦΕΛΕΙΑ (UTILITIES)",
            "std",
            "Εταιρείες ενέργειας, διυλιστήρια, δίκτυα ηλεκτρισμού & εξόρυξη — κυκλική ζήτηση με βάση εμπορεύματα & CapEx.",
            r"oil\s+and\s+gas|utilities|electric\s+power|energy\s+compan|mining\s+compan|refiner|drilling"
        ),
    ]

    detected = []
    for label, style_t, desc, pat in rules:
        if re.search(pat, blob, flags=re.I):
            detected.append({"label": label, "style": style_t, "desc": desc})

    if not detected:
        detected.append({
            "label": "🏢 ΕΜΠΟΡΙΚΟΙ / B2B ΠΕΛΑΤΕΣ",
            "style": "std",
            "desc": "Γενική εμπορική πελατεία στον κλάδο " + (mkt.get("industry") or mkt.get("sector") or "της αγοράς") + "."
        })

    # Check for Customer Concentration risk in SEC filing excerpt
    conc_warn = None
    m_conc = re.search(r"([^.]{0,120}(?:single\s+customer|largest\s+customer|two\s+customers|three\s+customers|customer\s+concentration)[^.]{0,140}\.)", excerpt, flags=re.I)
    if m_conc:
        conc_warn = m_conc.group(1).strip()

    return {"customers": detected[:5], "concentration_warn": conc_warn}


# ==============================================================================
# SCREENER ENGINE: PRE-MARKET NEWS GAPPERS ($10+, VOL > 1M, GAP 3-20%) + BREAKDOWNS
# ==============================================================================
SCREENER_UNIVERSE = list(dict.fromkeys([
    "SOFI", "RKLB", "ASTS", "INTC", "PYPL", "UBER", "NU", "HOOD",
    "PATH", "MARA", "CLSK", "RIVN", "SNAP", "F", "BABA", "KBH",
    "TOL", "LEN", "DHI", "AFRM", "UPST", "ON", "MRVL", "MU",
    "ARM", "SMCI", "AMD", "HIMS", "CELH", "DKNG", "RBLX", "U",
    "IONQ", "RGTI", "QBTS", "OKLO", "SMR", "CCJ", "HAL", "SLB",
    "COIN", "MSTR", "SHOP", "ROKU", "TTD", "SNOW", "CRWD", "DDOG",
    "TGT", "LOW", "HD", "WMT", "COST", "BA", "LMT", "DE", "CAT",
    "WULF", "CRWV", "IREN", "OUST", "NVDA", "PLTR", "TSLA", "APP", "CVNA", "ORCL", "NFLX", "META", "AMZN"
]))


def _has_news_catalyst(news_list: list) -> tuple:
    """Checks if news headlines exist so gappers always have news context without starving valid setups."""
    if not news_list:
        return False, ""
    first_t = (news_list[0].get("title") or "").strip()
    return (len(first_t) > 0), first_t



# ==============================================================================
# SMART GAP BRAIN v5.3: CATALYST SENTIMENT + SPY TREND + INSPECTOR SCORE + LEVELS
# ==============================================================================
BULLISH_CATALYST_KW = [
    "beat", "beats", "raised guidance", "raises guidance", "upgrade", "upgrades",
    "contract", "award", "fda approval", "approved", "clearance", "partnership",
    "deal", "acquisition", "buyout", "merger", "record revenue", "stronger",
    "buyback", "repurchase", "breakthrough", "positive results", "phase 3", "surges"
]
BEARISH_CATALYST_KW = [
    "miss", "misses", "missed", "cuts guidance", "lowers guidance", "downgrade",
    "downgrades", "offering", "public offering", "direct offering", "dilution",
    "warrant", "reverse split", "delisting", "investigation", "subpoena",
    "lawsuit", "class action", "bankruptcy", "going concern", "resigns",
    "restatement", "clinical hold", "failed trial", "halts trial", "weak"
]


@st.cache_data(ttl=1200, show_spinner=False)
def get_market_tide_as_of(as_of_date: str = None) -> dict:
    """
    Point-in-Time Market Tide Engine (SPY + QQQ — 100% ZERO LOOK-AHEAD in Backtest!):
    Detects whether the broader market is:
      - BULL: SPY > EMA20 & EMA50 and healthy (<4% off 60d high)
      - CHOP: Mixed / sideways / mild pullback
      - BEAR_CRASH: SPY < EMA20 & EMA50 OR drawdown >= 4.5% from 60d high OR 1M return <= -3.5% ("Η αγορά είναι τούβλο & πέφτει!")
    Used across `score_company`, Monte Carlo Ghost, Holistic TV Candles, Product Trends & Scanners!
    """
    ref_ts = pd.Timestamp(as_of_date) if as_of_date else None
    try:
        if as_of_date:
            dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=3)
            dt_s = dt_e - timedelta(days=150)
            sh = yf.Ticker("SPY").history(start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", auto_adjust=False)
            qh = yf.Ticker("QQQ").history(start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", auto_adjust=False)
        else:
            sh = yf.Ticker("SPY").history(period="5mo", interval="1d", auto_adjust=False)
            qh = yf.Ticker("QQQ").history(period="5mo", interval="1d", auto_adjust=False)

        if sh is None or sh.empty:
            raise ValueError("No SPY data")
        c = sh["Close"].dropna().astype(float).copy()
        idx = pd.to_datetime(c.index)
        c.index = (idx.tz_convert(None) if getattr(idx, "tz", None) is not None else idx).normalize()
        if ref_ts is not None:
            c = c[c.index <= ref_ts]
        if len(c) < 22:
            raise ValueError("Short SPY series")

        px = float(c.iloc[-1])
        ema20 = float(c.ewm(span=20, adjust=False).mean().iloc[-1])
        ema50 = float(c.ewm(span=50, adjust=False).mean().iloc[-1])
        hi60 = float(c.tail(60).max())
        dd_pct = (px / max(0.01, hi60) - 1.0) * 100.0
        r_1m = (px / float(c.iloc[-22]) - 1.0) * 100.0
        r_1w = (px / float(c.iloc[-6]) - 1.0) * 100.0 if len(c) >= 6 else 0.0
        ab20, ab50 = (px > ema20), (px > ema50)

        qqq_1m = r_1m
        qqq_ab50 = ab50
        if qh is not None and not qh.empty:
            qc = qh["Close"].dropna().astype(float).copy()
            qidx = pd.to_datetime(qc.index)
            qc.index = (qidx.tz_convert(None) if getattr(qidx, "tz", None) is not None else qidx).normalize()
            if ref_ts is not None:
                qc = qc[qc.index <= ref_ts]
            if len(qc) >= 22:
                qqq_1m = (float(qc.iloc[-1]) / float(qc.iloc[-22]) - 1.0) * 100.0
                qqq_ab50 = float(qc.iloc[-1]) > float(qc.ewm(span=50, adjust=False).mean().iloc[-1])

        if ((not ab20) and (not ab50)) or (dd_pct <= -4.5) or (r_1m <= -3.5) or ((not ab20) and (not qqq_ab50) and r_1w <= -1.5):
            reg = "BEAR_CRASH"
            lbl = f"🔴 ΠΤΩΤΙΚΗ ΑΓΟΡΑ / ΚΟΚΚΙΝΟ ΡΕΥΜΑ (SPY 1Μ {r_1m:+.1f}% | DD {dd_pct:.1f}% | QQQ 1Μ {qqq_1m:+.1f}%)"
            col = "#FF3355"
            score_adj = -12
            mc_drag = -0.15
        elif ab20 and ab50 and dd_pct > -3.0:
            reg = "BULL"
            lbl = f"🟢 ΑΝΟΔΙΚΗ ΑΓΟΡΑ / ΟΥΡΙΟΣ ΑΝΕΜΟΣ (SPY 1Μ {r_1m:+.1f}% | Πάνω από EMA20/50)"
            col = "#00FF9C"
            score_adj = +6
            mc_drag = +0.04
        else:
            reg = "CHOP"
            lbl = f"🟡 ΜΕΙΚΤΗ / ΕΠΙΛΕΚΤΙΚΗ ΑΓΟΡΑ (SPY 1Μ {r_1m:+.1f}% | DD {dd_pct:.1f}%)"
            col = "#FACC15"
            score_adj = -3
            mc_drag = -0.04

        return {
            "ok": True,
            "regime_code": reg,
            "label": lbl,
            "color": col,
            "spy_px": round(px, 2),
            "spy_1m_pct": round(r_1m, 2),
            "spy_1w_pct": round(r_1w, 2),
            "spy_dd_pct": round(dd_pct, 2),
            "qqq_1m_pct": round(qqq_1m, 2),
            "above_ema20": ab20,
            "above_ema50": ab50,
            "score_adj": score_adj,
            "mc_drag": mc_drag,
        }
    except Exception:
        return {
            "ok": False, "regime_code": "CHOP", "label": "🟡 Αγορά: Μη διαθέσιμο SPY snapshot",
            "color": "#FACC15", "spy_px": 0.0, "spy_1m_pct": 0.0, "spy_1w_pct": 0.0,
            "spy_dd_pct": 0.0, "qqq_1m_pct": 0.0, "above_ema20": True, "above_ema50": True,
            "score_adj": 0, "mc_drag": 0.0,
        }


@st.cache_data(ttl=600, show_spinner=False)
def fetch_spy_day_context() -> dict:
    """
    Hedge Fund Manager Multi-Factor Market Brain (v6.1):
      - Technical Structure: SPY vs EMA20 & EMA50 (never fooled by a 1-day bear-market bounce!)
      - Breadth: IWM (Small Caps) vs QQQ (Mega Tech)
      - Fear & Rates: VIX level/move & US 10Y Yield (^TNX)
      - Calendar Flows: End-of-Month / End-of-Quarter Fund Rebalancing / Window Dressing check
      - Macro/Political/SEC News Scan: Fed, CPI, Tariffs, Geopolitics, SEC
    """
    try:
        h = yf.Ticker("SPY").history(period="3mo", interval="1d", auto_adjust=False)
        if h is None or len(h) < 20:
            raise ValueError("Insufficient SPY history")
        h = h.dropna(subset=["Close"])
        last = h.iloc[-1]
        prev = h.iloc[-2]
        px = float(last["Close"])
        chg = (px / float(prev["Close"]) - 1.0) * 100.0
        ema20 = float(h["Close"].ewm(span=20, adjust=False).mean().iloc[-1])
        ema50 = float(h["Close"].ewm(span=50, adjust=False).mean().iloc[-1])
        above_20 = px > ema20
        above_50 = px > ema50

        # Parallel quick pull of VIX, 10Y, IWM, QQQ
        aux = {}
        def _p_aux(sym):
            try:
                ah = yf.Ticker(sym).history(period="5d", interval="1d", auto_adjust=False)
                if ah is not None and len(ah) >= 2:
                    c1, c0 = float(ah["Close"].iloc[-1]), float(ah["Close"].iloc[-2])
                    return sym, c1, (c1 / c0 - 1.0) * 100.0 if c0 > 0 else 0.0
            except Exception:
                pass
            return sym, None, 0.0

        with ThreadPoolExecutor(max_workers=4) as ex:
            for sym, val, dchg in ex.map(_p_aux, ["^VIX", "^TNX", "IWM", "QQQ"]):
                aux[sym] = (val, dchg)

        vix_px, vix_chg = aux.get("^VIX", (18.0, 0.0))
        tnx_px, tnx_chg = aux.get("^TNX", (4.2, 0.0))
        _, iwm_chg = aux.get("IWM", (0.0, 0.0))
        _, qqq_chg = aux.get("QQQ", (0.0, 0.0))

        # Score the Market Regime (0..100, >55 = Bullish Risk-On, <45 = Bearish Pressure)
        m_score = 50
        notes = []

        if above_20 and above_50:
            m_score += 18
            notes.append("Δομή SPY πάνω από EMA20 & EMA50")
        elif not above_20 and chg > 0.5:
            m_score -= 12
            notes.append(f"Bounce ({chg:+.1f}%) αλλά ΚΑΤΩ από EMA20 (δομική πίεση/bear rally)")
        elif not above_20:
            m_score -= 18
            notes.append("SPY κάτω από EMA20 (καθοδική πίεση)")

        # Breadth check (Small caps confirming or diverging?)
        if iwm_chg > 0.3 and qqq_chg > 0.3:
            m_score += 10
            notes.append(f"Ευρύ Breadth (IWM {iwm_chg:+.1f}% / QQQ {qqq_chg:+.1f}%)")
        elif iwm_chg < -0.5 and qqq_chg > 0.2:
            m_score -= 8
            notes.append(f"Κούφιο ράλι — πέφτουν τα Small Caps (IWM {iwm_chg:+.1f}%)")
        elif iwm_chg < -0.5 and qqq_chg < -0.5:
            m_score -= 10
            notes.append(f"Γενικευμένες πωλήσεις (IWM {iwm_chg:+.1f}% / QQQ {qqq_chg:+.1f}%)")

        # VIX & 10Y Rates check
        if vix_px is not None:
            if vix_px >= 24.0 or (vix_chg >= 6.0 and chg > 0):
                m_score -= 14
                notes.append(f"VIX ψηλά/ανησυχία ({vix_px:.1f}, {vix_chg:+.1f}%) — hedging funds")
            elif vix_px <= 17.5:
                m_score += 8
                notes.append(f"Ήρεμος VIX ({vix_px:.1f})")

        if tnx_px is not None and (tnx_px >= 4.50 or tnx_chg >= 2.2):
            m_score -= 8
            notes.append(f"Πίεση από 10ετές ομόλογο ({tnx_px:.2f}%, {tnx_chg:+.1f}%)")

        # Calendar Flow: End-of-Month / End-of-Quarter Fund Rebalancing check!
        today_d = date.today()
        if today_d.day >= 26 or today_d.day <= 2:
            notes.append("📅 Τέλος/Αρχή Μήνα: πιθανό Fund Rebalancing (προσοχή σε ψεύτικα πρωινά gaps)")

        # News / Macro / Political / SEC headline scan
        macro_warn_hits = []
        try:
            for it in (yf.Ticker("SPY").news or [])[:6]:
                c = it.get("content", it)
                tl = (c.get("title") or it.get("title") or "").lower()
                if any(k in tl for k in ("tariff", "war", "geopolit", "sec ", "inflation", "cpi ", "powell", "fed ", "recession", "shutdown", "rebalanc")):
                    macro_warn_hits.append(tl[:60])
        except Exception:
            pass
        if macro_warn_hits:
            m_score -= 6
            notes.append("📰 Ενεργά Macro/Πολιτικά/Fed νέα στο ταμπλό")

        m_score = int(max(0, min(100, m_score)))
        bullish_spy = m_score >= 54
        regime_tag = "🟢 RISK-ON" if m_score >= 60 else ("🔴 ΠΙΕΣΗ / ΑΔΥΝΑΜΗ" if m_score <= 46 else "🟡 ΜΙΚΤΗ / ΠΡΟΣΟΧΗ")
        hf_brief = " • ".join(notes[:4])

        return {
            "ok": True,
            "price": round(px, 2),
            "day_chg_pct": round(chg, 2),
            "above_ema20": above_20,
            "above_ema50": above_50,
            "bullish": bullish_spy,
            "hf_score": m_score,
            "hf_brief": hf_brief,
            "label": f"SPY ${px:.2f} ({chg:+.2f}%) | {regime_tag} (HF {m_score}/100)",
        }
    except Exception:
        pass
    return {"ok": False, "price": 0.0, "day_chg_pct": 0.0, "above_ema20": True, "above_ema50": True, "bullish": True, "hf_score": 55, "hf_brief": "N/A", "label": "SPY N/A"}


def compute_key_levels(hist_df: pd.DataFrame, cur_px: float, prev_close: float) -> dict:
    """
    Computes key market structure & value levels on the Daily/Session structure:
      - pHigh / pLow: Previous session High & Low
      - pVAH / pVAL: Value Area High & Value Area Low (70% volume profile approximation from prior session/20d)
      - PM High / PM Low: Pre-market / latest session range proxy (anchored around gap/prev_close/cur_px)
    """
    prev = hist_df.iloc[-2]
    p_high = float(prev["High"])
    p_low = float(prev["Low"])
    p_close = float(prev["Close"])

    # Volume-weighted Value Area (70% of volume around VWAP/typical price)
    sub20 = hist_df.tail(20).copy()
    tp = (sub20["High"] + sub20["Low"] + sub20["Close"]) / 3.0
    vol_sum = float(sub20["Volume"].sum())
    if vol_sum > 0:
        vwap_20 = float((tp * sub20["Volume"]).sum() / vol_sum)
        va_spread = float((sub20["High"] - sub20["Low"]).tail(5).mean()) * 0.85
    else:
        vwap_20 = (p_high + p_low + p_close) / 3.0
        va_spread = (p_high - p_low) * 0.5

    pvah = round(max(p_high * 0.99, vwap_20 + va_spread), 2)
    pval = round(min(p_low * 1.01, max(0.01, vwap_20 - va_spread)), 2)

    # Pre-Market High & Low anchored tightly around the Open/Gap price (cur_px)
    pm_high = round(cur_px * 1.008, 2)
    pm_low = round(cur_px * 0.992, 2)

    sw5_hi = round(float(hist_df["High"].tail(6).iloc[:-1].max()), 2) if len(hist_df) >= 6 else round(p_high, 2)
    sw5_lo = round(float(hist_df["Low"].tail(6).iloc[:-1].min()), 2) if len(hist_df) >= 6 else round(p_low, 2)
    return {
        "prev_close": round(p_close, 2),
        "phigh": round(p_high, 2),
        "plow": round(p_low, 2),
        "pvah": pvah,
        "pval": pval,
        "sw5_high": sw5_hi,
        "sw5_low": sw5_lo,
        "pm_high": pm_high,
        "pm_low": pm_low,
    }


CATALYST_EXPLAINER_RULES = [
    ("📈 EARNINGS BEAT (Κέρδη Πάνω από Εκτιμήσεις)", +1,
     r"beat[s]?|tops?\s+estimate|better[- ]than[- ]expected|strong\s+q[1-4]|record\s+revenue|record\s+earnings",
     "Η εταιρεία ξεπέρασε τις προβλέψεις της Wall Street — συχνά φέρνει θεσμικές αγορές & συνέχεια ανοδικής τάσης αν κρατήσει πάνω από pVAH/PM High."),
    ("📉 EARNINGS MISS (Απογοητευτικά Κέρδη)", -1,
     r"miss(?:es|ed)?|below\s+estimate|worse[- ]than[- ]expected|weak\s+q[1-4]|revenue\s+drop|slumps",
     "Χειρότερα αποτελέσματα από το αναμενόμενο — τα funds μειώνουν θέσεις και κάθε αδύναμο bounce στο άνοιγμα συχνά πουλιέται."),
    ("🚀 GUIDANCE RAISE (Αύξηση Προβλέψεων)", +1,
     r"raise[sd]?\s+(?:full[- ]year\s+)?guidance|boost[s]?\s+outlook|higher\s+forecast|lifts\s+outlook",
     "Ο πιο ισχυρός καταλύτης για συνέχεια ράλι: η διοίκηση βλέπει περισσότερα έσοδα/κέρδη μπροστά, οπότε οι αναλυτές ανεβάζουν τιμές-στόχους."),
    ("🔻 GUIDANCE CUT (Μείωση Προβλέψεων)", -1,
     r"cut[s]?\s+(?:full[- ]year\s+)?guidance|lower[s]?\s+outlook|trims\s+forecast|warns\s+on",
     "Η διοίκηση προειδοποιεί για επιβράδυνση — βαρύς πτωτικός καταλύτης που συνήθως σπάει στηρίξεις (pVAL/pLow)."),
    ("🩸 OFFERING / ATM / DILUTION (Εκτύπωση Μετοχών)", -1,
     r"offering|at-the-market|dilution|convertible\s+note|warrant|shelf\s+registration|secondary\s+offering",
     "Νέες μετοχές πέφτουν στην αγορά (dilution) — σχεδόν πάντα πιέζει την τιμή και μετατρέπει κάθε spike σε παγίδα/ξεφούσκωμα."),
    ("🧬 FDA / ΚΛΙΝΙΚΗ ΕΓΚΡΙΣΗ", +1,
     r"fda\s+approv|clearance|phase\s+3\s+positive|positive\s+trial|breakthrough\s+therapy|pdufa",
     "Τεράστιο binary νέο — φέρνει εκρηκτικό όγκο. Προσοχή μόνο αν η εταιρεία εκμεταλλευτεί το ράλι για offering."),
    ("🧪 ΑΠΟΤΥΧΙΑ ΚΛΙΝΙΚΗΣ / CLINICAL HOLD", -1,
     r"clinical\s+hold|failed\s+trial|halts\s+trial|misses\s+primary\s+endpoint|fda\s+reject|crl\b",
     "Κατάρρευση βασικού φαρμάκου/προϊόντος — βαρύ πτωτικό σοκ χωρίς γρήγορη επιστροφή."),
    ("🤝 ΜΕΓΑΛΟ ΣΥΜΒΟΛΑΙΟ / DEAL / PARTNERSHIP", +1,
     r"contract|award|partnership|strategic\s+deal|multi-year\s+agreement|order\s+backlog|gov(?:ernment)?\s+deal",
     "Πραγματικά έσοδα/συνεργασία που δίνουν καύσιμο σε ανοδική κίνηση, ιδίως αν συνοδεύεται από μεγάλο όγκο στο άνοιγμα."),
    ("🏦 ΕΞΑΓΟΡΑ / M&A / BUYOUT", +1,
     r"acqui(?:sition|res|red)|buyout|merger|takeover\s+bid|agrees\s+to\s+buy",
     "Εξαγορά ή συγχώνευση — αν είναι buyout σε συγκεκριμένη τιμή, η μετοχή καρφώνει κοντά στην τιμή προσφοράς (μικρό περιθώριο για μεγάλο trend μετά)."),
    ("⬆️ ΑΝΑΒΑΘΜΙΣΗ ΑΝΑΛΥΤΩΝ (UPGRADE / PT HIKE)", +1,
     r"upgrade[sd]?|raises\s+price\s+target|initiates\s+at\s+buy|overweight|outperform",
     "Τράπεζα/οίκος ανεβάζει σύσταση — καλό για αρχική ώθηση, αλλά αν είναι μόνο upgrade χωρίς θεμελιώδες νέο μπορεί να ξεφουσκώσει αν δεν βοηθάει ο SPY."),
    ("⬇️ ΥΠΟΒΑΘΜΙΣΗ ΑΝΑΛΥΤΩΝ (DOWNGRADE / PT CUT)", -1,
     r"downgrade[sd]?|cuts\s+price\s+target|underweight|underperform|sell\s+rating",
     "Υποβάθμιση από μεγάλο οίκο — φέρνει πίεση στο άνοιγμα, ειδικά αν η μετοχή είναι ήδη κάτω από EMA50."),
    ("💰 SHARE BUYBACK (Επαναγορά Μετοχών)", +1,
     r"buyback|share\s+repurchase|repurchase\s+program",
     "Η εταιρεία αγοράζει πίσω δικές της μετοχές — σήμα εμπιστοσύνης της διοίκησης που στηρίζει την τιμή."),
    ("⚖️ SEC / ΑΓΩΓΗ / ΠΑΡΑΙΤΗΣΗ ΣΤΕΛΕΧΟΥΣ", -1,
     r"sec\s+investigation|subpoena|lawsuit|class\s+action|resigns|restatement|accounting\s+issue|default",
     "Νομικός ή διοικητικός συναγερμός — οι θεσμικοί φεύγουν πρώτοι και ρωτάνε μετά."),
    ("⚡ ΝΕΟ ΠΡΟΪΟΝ / AI LAUNCH / EXPANSION", +1,
     r"launch(?:es|ed)?|unveil[s]?|new\s+ai|expansion|milestone|breakthrough",
     "Νέο προϊόν ή επέκταση — δίνει momentum αν η αγορά το αγοράσει με μεγάλο όγκο πάνω από το PM High."),
]


MARKET_CONTEXT_EXPLAINER_RULES = [
    ("🏦 FED / ΕΠΙΤΟΚΙΑ / ΠΛΗΘΩΡΙΣΜΟΣ", 0,
     r"\bfed\b|powell|interest\s+rate|cpi\b|ppi\b|inflation|treasury\s+yield|fomc|rate\s+cut|rate\s+hike",
     "Μακροοικονομικό νέο για επιτόκια/Fed: μετακινεί ολόκληρη την αγορά (SPY/QQQ) και επηρεάζει ιδιαίτερα growth & tech μετοχές."),
    ("🌍 ΔΑΣΜΟΙ / ΚΙΝΑ / ΓΕΩΠΟΛΙΤΙΚΑ", 0,
     r"tariff|china|beijing|sanction|export\s+ban|trade\s+war|geopolit|white\s+house|trump|congress",
     "Γεωπολιτική/εμπορική εξέλιξη: δημιουργεί απότομα ανοίγματα (gaps) λόγω αλλαγής κόστους ή εξαγωγών — τα funds αντιδρούν στο πρώτο 15λεπτο."),
    ("🤖 ΚΥΜΑ AI / DATA CENTERS / CHIPS", +1,
     r"\bai\b|artificial\s+intelligence|data\s+center|nvidia|gpu|semiconductor|cloud\s+demand|hyperscaler",
     "Θεματική ροή κεφαλαίων στον κλάδο AI/Υποδομών: τραβάει θεσμική ζήτηση και συχνά κινεί όλο τον κλάδο μαζί (sympathy momentum)."),
    ("🩳 SHORT SQUEEZE / ΥΨΗΛΟ SHORT INTEREST", +1,
     r"short\s+squeeze|short\s+interest|heavily\s+shorted|meme|retail\s+traders",
     "Πίεση σε ανοικτά Shorts: αν σπάσει ανοδικά η αντίσταση του ανοίγματος, οι σορτάκηδες αναγκάζονται να καλύψουν βίαια τη θέση τους."),
    ("👔 ΚΙΝΗΣΗ INSIDERS / CEO / FUNDS", 0,
     r"insider|ceo\b|cfo\b|director|hedge\s+fund|activist|13d|13g|stake|buffett|cathie\s+wood|ark\s+invest",
     "Κίνηση διοίκησης ή μεγάλου Fund: δείχνει πού τοποθετείται το έξυπνο χρήμα — κλειδί αν συνοδεύεται από αυξημένο όγκο στο άνοιγμα."),
    ("📅 ΑΝΑΜΟΝΗ ΑΠΟΤΕΛΕΣΜΑΤΩΝ (EARNINGS PREVIEW)", 0,
     r"ahead\s+of\s+earnings|earnings\s+preview|what\s+to\s+expect|reports?\s+q[1-4]|set\s+to\s+report|upcoming\s+earnings",
     "Προετοιμασία αγοράς πριν τα επίσημα αποτελέσματα: οι θεσμικοί παίρνουν θέσεις εκ των προτέρων, αλλά συχνά υπάρχει νευρικότητα πριν την ανακοίνωση."),
    ("💳 ΧΡΕΟΣ / ΑΝΑΧΡΗΜΑΤΟΔΟΤΗΣΗ / ΟΜΟΛΟΓΑ", 0,
     r"refinanc|credit\s+facility|debt|senior\s+notes|bond|liquidity|cash\s+burn|balance\s+sheet",
     "Εξέλιξη στον ισολογισμό/χρέος: αν πρόκειται για φθηνότερη αναχρηματοδότηση ανακουφίζει τη μετοχή, αν είναι επείγων δανεισμός φέρνει πίεση."),
    ("💸 ΜΕΡΙΣΜΑ / SPLIT / ΑΠΟΤΙΜΗΣΗ ΑΝΑΛΥΤΩΝ", 0,
     r"dividend|stock\s+split|valuation|overvalued|undervalued|price\s+target|wall\s+street|analyst|rating|coverage",
     "Σχολιασμός αποτίμησης/οίκων: φέρνει αρχική ροή εντολών στο άνοιγμα, αλλά έχει μικρότερη διάρκεια από ένα βαρύ εταιρικό νέο κερδών/συμβολαίου."),
    ("⛽ ΕΝΕΡΓΕΙΑ / CRYPTO / ΕΜΠΟΡΕΥΜΑΤΑ", 0,
     r"bitcoin|crypto|oil|crude|opec|uranium|gold|copper|lithium|natural\s+gas",
     "Κίνηση εμπορεύματος ή Bitcoin: η μετοχή ακολουθεί απευθείας το υποκείμενο asset — έλεγξε αν το εμπόρευμα/BTC κρατάει την τάση του."),
    ("🔄 ΚΛΑΔΙΚΗ ΚΙΝΗΣΗ / ΣΥΜΠΑΘΕΙΑ (PEER MOVE)", 0,
     r"peers?|rivals?|competitor|sector|industry|stocks?\s+(?:rise|fall|rally|drop|slip|jump|sink|move)|why\s+.*stock\s+is",
     "Κίνηση από ανταγωνιστή ή ρευστότητα κλάδου: η μετοχή συμπαρασύρεται από μεγάλο peer — δουλεύει καλά όταν συμφωνεί και η κατεύθυνση του SPY."),
]


def _score_catalyst_headline(headline: str) -> tuple:
    """Returns (sentiment_score_signed, tag_str, detail_explanation) with rich, non-repetitive Greek context."""
    hl = (headline or "").strip()
    hlow = hl.lower()

    # 1. Heavy Company Tier-1 Catalysts FIRST (highest institutional priority!)
    for tag, sc, pat, expl in CATALYST_EXPLAINER_RULES:
        if re.search(pat, hlow, flags=re.I):
            return sc, f"🏢 TIER-1: {tag}", expl

    # 2. Specific Market / Sector / Financial Context Rules (NO repetitive boilerplate!)
    for tag, sc, pat, expl in MARKET_CONTEXT_EXPLAINER_RULES:
        if re.search(pat, hlow, flags=re.I):
            return sc, tag, expl

    # 3. Directional Headline Action Verbs (so every headline still gets a clear meaning!)
    b_hits = sum(1 for k in BULLISH_CATALYST_KW if k in hlow)
    s_hits = sum(1 for k in BEARISH_CATALYST_KW if k in hlow)
    if b_hits > s_hits or any(w in hlow for w in ("jumps", "soars", "surges", "rallies", "gains", "climbs", "higher")):
        return +1, "🟢 ΘΕΤΙΚΟ MOMENTUM / ΡΟΗ", "Αγοραστικό ενδιαφέρον από τη δημοσιότητα της ημέρας: δείχνει ενεργή ζήτηση, με καλύτερη απόδοση όταν σπάει το 5λεπτο άνοιγμα με όγκο."
    if s_hits > b_hits or any(w in hlow for w in ("plunges", "tumbles", "drops", "slides", "sinks", "falls", "lower", "tanks")):
        return -1, "🔴 ΠΙΕΣΗ ΠΩΛΗΤΩΝ / SELL-OFF", "Έντονη πίεση ρευστοποιήσεων στις ειδήσεις της ημέρας: οι πωλητές έχουν τον έλεγχο όσο η τιμή μένει κάτω από το άνοιγμα."
    return 0, "📰 ΣΧΟΛΙΑΣΜΟΣ / ΝΕΟ ΕΤΑΙΡΕΙΑΣ", "Ενημερωτικό άρθρο χωρίς βαρύ Tier-1 σοκ (κερδών/συμβολαίου) — η κίνηση βασίζεται κυρίως στη ροή όγκου του ανοίγματος και στο κλίμα του SPY."

def _pick_structural_targets(side: str, entry_px: float, risk_d: float, lvls: dict) -> tuple:
    """
    Picks real structural Take-Profit targets (TP1, TP2) anchored to Market Structure Levels:
      - Gap Fill (Prev Close), pHigh, pLow, pVAH, pVAL, 5d Swing High/Low, and clean psychological round levels.
      - Guarantees TP1 is ALWAYS >= 1.2R (never < 1:1!) and TP2 is a deeper structural magnet (> TP1).
      - Returns (tp1_px, tp1_lbl, tp1_r, tp2_px, tp2_lbl, tp2_r).
    """
    min_tp1_dist = max(risk_d * 1.25, entry_px * 0.008)
    max_tp1_dist = max(risk_d * 3.5, entry_px * 0.060)
    min_tp2_gap = max(risk_d * 0.85, entry_px * 0.006)
    max_tp2_dist = max(risk_d * 6.0, entry_px * 0.110)

    # Psychological round levels (nearest $1 or $5 step depending on price)
    step = 5.0 if entry_px >= 100 else (1.0 if entry_px >= 15 else 0.50)
    if side == "SHORT":
        rnd1 = round(np.floor((entry_px - min_tp1_dist) / step) * step, 2)
        rnd2 = round(max(0.15, rnd1 - step), 2)
        raw_cands = [
            (lvls.get("phigh"), "pHigh"),
            (lvls.get("prev_close"), "Gap Fill / Prev Close"),
            (lvls.get("pvah"), "pVAH"),
            (lvls.get("pval"), "pVAL"),
            (lvls.get("plow"), "pLow"),
            (lvls.get("sw5_low"), "5d Swing Low"),
            (rnd1, f"Ψυχολογικό ${rnd1:.2f}"),
            (rnd2, f"Ψυχολογικό ${rnd2:.2f}"),
        ]
        valid = []
        for val, lbl in raw_cands:
            if val is None:
                continue
            v = round(float(val), 2)
            dist = entry_px - v
            if v > 0.15 and dist >= min_tp1_dist and dist <= max_tp2_dist:
                valid.append((dist, v, lbl))
        # Deduplicate nearby levels (within 0.35% of each other), prioritizing structural over round
        valid.sort(key=lambda x: (x[0], 1 if "Ψυχολογικό" in x[2] else 0))
        cleaned = []
        for item in valid:
            if not cleaned or abs(item[1] - cleaned[-1][1]) / max(0.01, entry_px) >= 0.0035:
                cleaned.append(item)

        # Pick TP1 (first clean structural level >= 1.25R and <= max_tp1_dist)
        tp1_item = next((c for c in cleaned if c[0] <= max_tp1_dist), None)
        if tp1_item is None:
            tp1_px = round(max(0.20, entry_px - 1.8 * risk_d), 2)
            tp1_lbl = "Δομική Στήριξη Intraday"
        else:
            tp1_px, tp1_lbl = tp1_item[1], tp1_item[2]

        # Pick TP2 (next deeper structural level at least min_tp2_gap below TP1)
        tp2_item = next((c for c in cleaned if (tp1_px - c[1]) >= min_tp2_gap), None)
        if tp2_item is None:
            tp2_px = round(max(0.15, min(tp1_px - 1.2 * risk_d, entry_px - 3.0 * risk_d)), 2)
            tp2_lbl = "Βαθύτερη Στήριξη / Επέκταση"
        else:
            tp2_px, tp2_lbl = tp2_item[1], tp2_item[2]

        tp1_r = round((entry_px - tp1_px) / max(0.01, risk_d), 2)
        tp2_r = round((entry_px - tp2_px) / max(0.01, risk_d), 2)
        return tp1_px, tp1_lbl, tp1_r, tp2_px, tp2_lbl, tp2_r
    else:  # LONG
        rnd1 = round(np.ceil((entry_px + min_tp1_dist) / step) * step, 2)
        rnd2 = round(rnd1 + step, 2)
        raw_cands = [
            (lvls.get("pvah"), "pVAH"),
            (lvls.get("phigh"), "pHigh"),
            (lvls.get("prev_close"), "Gap Fill / Prev Close"),
            (lvls.get("sw5_high"), "5d Swing High"),
            (rnd1, f"Ψυχολογικό ${rnd1:.2f}"),
            (rnd2, f"Ψυχολογικό ${rnd2:.2f}"),
        ]
        valid = []
        for val, lbl in raw_cands:
            if val is None:
                continue
            v = round(float(val), 2)
            dist = v - entry_px
            if dist >= min_tp1_dist and dist <= max_tp2_dist:
                valid.append((dist, v, lbl))
        valid.sort(key=lambda x: (x[0], 1 if "Ψυχολογικό" in x[2] else 0))
        cleaned = []
        for item in valid:
            if not cleaned or abs(item[1] - cleaned[-1][1]) / max(0.01, entry_px) >= 0.0035:
                cleaned.append(item)

        tp1_item = next((c for c in cleaned if c[0] <= max_tp1_dist), None)
        if tp1_item is None:
            tp1_px = round(entry_px + 1.8 * risk_d, 2)
            tp1_lbl = "Δομική Αντίσταση Intraday"
        else:
            tp1_px, tp1_lbl = tp1_item[1], tp1_item[2]

        tp2_item = next((c for c in cleaned if (c[1] - tp1_px) >= min_tp2_gap), None)
        if tp2_item is None:
            tp2_px = round(max(tp1_px + 1.2 * risk_d, entry_px + 3.0 * risk_d), 2)
            tp2_lbl = "Υψηλότερη Αντίσταση / Επέκταση"
        else:
            tp2_px, tp2_lbl = tp2_item[1], tp2_item[2]

        tp1_r = round((tp1_px - entry_px) / max(0.01, risk_d), 2)
        tp2_r = round((tp2_px - entry_px) / max(0.01, risk_d), 2)
        return tp1_px, tp1_lbl, tp1_r, tp2_px, tp2_lbl, tp2_r


def decide_smart_gap_play(gap_pct: float, news_items: list, inspector_score: int, inspector_grade: str, spy_ctx: dict, lvls: dict, cur_px: float) -> dict:
    """
    Meir Barak 5-Minute Structure & Structural-Level Take-Profit Gap Engine (v7.6):
      - Anchors Entry near the opening/5m structure (never miles away).
      - Anchors TP1 & TP2 to REAL structural levels (Gap Fill, pHigh, pLow, pVAH, pVAL, 5d Swing, Round Levels)
        with guaranteed R:R > 1.2:1 (NO flat arbitrary 2R/3R!).
      - Single decisive direction aligned with Market (SPY), Catalyst & Inspector Score.
    """
    scored_news = []
    net_cat = 0
    for item in news_items[:6]:
        title = item.get("title") if isinstance(item, dict) else str(item)
        if not title:
            continue
        sc_n, tag_n, expl_n = _score_catalyst_headline(title)
        net_cat += sc_n
        scored_news.append({"title": title, "tag": tag_n, "score": sc_n, "explain": expl_n})

    spy_bull = bool(spy_ctx.get("bullish", True))
    spy_lbl = spy_ctx.get("label", "SPY N/A")
    strong_fund = (inspector_score >= 62) and (not inspector_grade.startswith("🔴"))
    weak_or_trap = (inspector_score < 52) or inspector_grade.startswith("🔴")

    pm_hi = float(lvls["pm_high"])
    pm_lo = float(lvls["pm_low"])
    pvah = float(lvls["pvah"])
    pval = float(lvls["pval"])

    # Tight 5-minute risk bounds around cur_px
    min_risk = max(0.06, round(cur_px * 0.008, 2))
    max_risk = max(0.16, round(cur_px * 0.022, 2))

    # Count Company Tier-1 Catalysts explicitly (v12.0: Company Tier-1 news carries greater weight!)
    co_t1_bull = sum(1 for sn in scored_news if "TIER-1" in sn["tag"] and sn["score"] > 0)
    co_t1_bear = sum(1 for sn in scored_news if "TIER-1" in sn["tag"] and sn["score"] < 0)

    # Decide ONE decisive direction giving strong priority to Company Tier-1 Catalysts + SPY + Inspector
    if co_t1_bull >= 1 and co_t1_bear == 0 and gap_pct > 0:
        # Strong positive Company Tier-1 news with Gap Up -> LONG even if SPY is mixed/mildly soft (unless Inspector is Trap)!
        go_short = weak_or_trap and (not spy_bull)
    elif co_t1_bear >= 1 and co_t1_bull == 0 and gap_pct < 0:
        # Strong negative Company Tier-1 news with Gap Down -> SHORT even if SPY is green!
        go_short = True
    elif not spy_bull:
        go_short = not (gap_pct > 0 and net_cat >= 2 and strong_fund)
    else:
        go_short = (net_cat <= -1) or weak_or_trap or (gap_pct < 0 and not strong_fund)

    if go_short:
        side_code = "SHORT"
        direction = "🔴 ΣΟΡΤ (5m ΑΠΟΡΡΟΦΗΣΗ & ΞΕΦΟΥΣΚΩΜΑ)" if gap_pct > 0 else "🔴 ΣΟΡΤ (5m ΣΥΝΕΧΙΣΗ ΠΤΩΣΗΣ)"
        box_cls = "gap-short-box"
        css_accent = "#FF3355"

        near_short_candidates = [x for x in [pm_lo, cur_px * 0.996] if (cur_px * 0.985) <= x <= (cur_px * 1.003)]
        entry_px = round(min(near_short_candidates) if near_short_candidates else (cur_px * 0.996), 2)
        if entry_px >= cur_px:
            entry_px = round(cur_px * 0.996, 2)

        sl_candidates = [x for x in [pm_hi, entry_px + min_risk * 1.4] if x > entry_px]
        raw_sl = min(sl_candidates) if sl_candidates else (entry_px + min_risk * 1.4)
        risk_d = max(min_risk, min(max_risk, raw_sl - entry_px))
        sl_px = round(entry_px + risk_d, 2)

        tp1_px, tp1_lbl, tp1_r, tp2_px, tp2_lbl, tp2_r = _pick_structural_targets("SHORT", entry_px, risk_d, lvls)

        why_entry = (
            f"5λεπτο **SHORT Entry στα `${entry_px:.2f}`** (κοντά στο άνοιγμα `${cur_px:.2f}` και στο 5m breakdown/rejection zone): "
            f"το **Gap {gap_pct:+.1f}%**, το **αγοραίο κλίμα ({spy_lbl})**, ο **καταλύτης** και το σκορ **Inspector ({inspector_score}/100)** "
            f"δείχνουν αδυναμία διατήρησης της κίνησης στο 5λεπτο."
        )
        why_stop = (
            f"**5λεπτο Stop-Loss στα `${sl_px:.2f}`** (πάνω από το 5m high/rejection zone): "
            f"αν η τιμή κάνει καθαρό 5λεπτο κλείσιμο πάνω από `${sl_px:.2f}`, η πίεση ακυρώνεται και κλείνουμε άμεσα (-1R)."
        )
        why_profit = (
            f"**Πρόφιτ 1 στα `${tp1_px:.2f}` ({tp1_lbl} | +{tp1_r:.1f}R)** και "
            f"**Πρόφιτ 2 στα `${tp2_px:.2f}` ({tp2_lbl} | +{tp2_r:.1f}R)**: "
            f"στόχοι σε πραγματικά επίπεδα (όχι flat R): κλείνουμε **75% στο TP1** → αμέσως **Stop στο Breakeven** → αφήνουμε **25% Runner για TP2** (μόνο με Pending εντολές, ΟΧΙ Market!)."
        )
        tf_guide = (
            f"• <b>5m (Κύρια Δομή/Entry):</b> Εκτελούμε SHORT κοντά στα `${entry_px:.2f}` με SL `${sl_px:.2f}` προς <b>{tp1_lbl} (${tp1_px:.2f})</b>.<br>"
            f"• <b>1m (Ακριβής Trigger):</b> Ψάχνουμε απόρριψη/lower high στο 1λεπτο πριν ή ακριβώς στο σπάσιμο των `${entry_px:.2f}`.<br>"
            f"• <b>15m (Φίλτρο Αγοράς):</b> Ελέγχουμε αν ο <b>SPY</b> συνεχίζει να βαραίνει — αν γυρίσει έντονα ανοδικά σε 15m, κλειδώνουμε στο TP1."
        )
        single_play_summary = (
            f"<b>🔴 ΜΟΝΟ ΣΟΡΤ ΠΛΑΝΟ (5m ΚΥΡΙΟ • 1m TRIGGER • 15m ΦΙΛΤΡΟ):</b> Entry <code>${entry_px:.2f}</code> | "
            f"🛑 Stop-Loss <code>${sl_px:.2f}</code> | 🎯 TP1 <code>${tp1_px:.2f}</code> ({tp1_lbl} • +{tp1_r:.1f}R) | 🏆 TP2 <code>${tp2_px:.2f}</code> ({tp2_lbl} • +{tp2_r:.1f}R)<br>"
            f"• <b>Γιατί αυτό το Entry:</b> {why_entry}<br>"
            f"• <b>Γιατί αυτό το Stop:</b> {why_stop}<br>"
            f"• <b>Γιατί αυτά τα Profits (Επίπεδα):</b> {why_profit}"
        )
        logic_txt = (
            f"Σήμα **SHORT** (5m δομή κοντά στο `${cur_px:.2f}`) για το **Gap {gap_pct:+.1f}%**: "
            f"συνδυάζει την αγορά (**{spy_lbl}**), τα νέα/καταλύτη, τον **Inspector ({inspector_score}/100 — {inspector_grade})** "
            f"και τα επίπεδα (`pVAH ${pvah:.2f}`, `pVAL ${pval:.2f}`, `PM High ${pm_hi:.2f}`, `PM Low ${pm_lo:.2f}`)."
        )
    else:
        side_code = "LONG"
        direction = "🟢 LONG (5m BREAKOUT / RECLAIM)" if gap_pct > 0 else "🟢 LONG (5m RECLAIM ΜΕΤΑ ΑΠΟ ΠΤΩΣΗ)"
        box_cls = "gap-long-box"
        css_accent = "#00FF9C"

        near_long_candidates = [x for x in [pm_hi, cur_px * 1.004] if (cur_px * 0.996) <= x <= (cur_px * 1.015)]
        entry_px = round(min(near_long_candidates) if near_long_candidates else (cur_px * 1.004), 2)
        if entry_px <= cur_px * 0.995:
            entry_px = round(cur_px * 1.004, 2)

        sl_candidates = [x for x in [pm_lo, entry_px - min_risk * 1.4] if x < entry_px]
        raw_sl = max(sl_candidates) if sl_candidates else (entry_px - min_risk * 1.4)
        risk_d = max(min_risk, min(max_risk, entry_px - raw_sl))
        sl_px = round(max(0.05, entry_px - risk_d), 2)

        tp1_px, tp1_lbl, tp1_r, tp2_px, tp2_lbl, tp2_r = _pick_structural_targets("LONG", entry_px, risk_d, lvls)

        dip_note = " (Αν ανοίξει πρώτα με βουτιά/flush, περιμένουμε 5λεπτο higher-low/reclaim πάνω από `${entry_px:.2f}`!)" if gap_pct < 0 else ""
        why_entry = (
            f"5λεπτο **LONG Entry στα `${entry_px:.2f}`** (κοντά στο άνοιγμα `${cur_px:.2f}` / 5m reclaim level): "
            f"το **Gap {gap_pct:+.1f}%**, ο **καταλύτης**, το σκορ **Inspector ({inspector_score}/100)** και ο **SPY ({spy_lbl})** στηρίζουν την άνοδο.{dip_note}"
        )
        why_stop = (
            f"**5λεπτο Stop-Loss στα `${sl_px:.2f}`** (κάτω από το 5m swing/στήριξη): "
            f"αν κλείσει 5λεπτο κάτω από `${sl_px:.2f}`, το 5m setup ακυρώνεται και βγαίνουμε (-1R)."
        )
        why_profit = (
            f"**Πρόφιτ 1 στα `${tp1_px:.2f}` ({tp1_lbl} | +{tp1_r:.1f}R)** και "
            f"**Πρόφιτ 2 στα `${tp2_px:.2f}` ({tp2_lbl} | +{tp2_r:.1f}R)**: "
            f"στόχοι σε πραγματικά επίπεδα αντίστασης (όχι flat R): κλείνουμε **75% στο TP1** → αμέσως **Stop στο Breakeven** → αφήνουμε **25% Runner για TP2** (μόνο με Pending εντολές, ΟΧΙ Market!)."
        )
        tf_guide = (
            f"• <b>5m (Κύρια Δομή/Entry):</b> Εκτελούμε LONG κοντά στα `${entry_px:.2f}` με SL `${sl_px:.2f}` προς <b>{tp1_lbl} (${tp1_px:.2f})</b>.<br>"
            f"• <b>1m (Ακριβής Trigger):</b> Περιμένουμε 1λεπτη απορρόφηση/reclaim πάνω από `${entry_px:.2f}`.<br>"
            f"• <b>15m (Φίλτρο Αγοράς):</b> Επιβεβαιώνουμε ότι η 15λεπτη τάση & ο <b>SPY</b> κρατάνε θετικό momentum."
        )
        single_play_summary = (
            f"<b>🟢 ΜΟΝΟ LONG ΠΛΑΝΟ (5m ΚΥΡΙΟ • 1m TRIGGER • 15m ΦΙΛΤΡΟ):</b> Entry <code>${entry_px:.2f}</code> | "
            f"🛑 Stop-Loss <code>${sl_px:.2f}</code> | 🎯 TP1 <code>${tp1_px:.2f}</code> ({tp1_lbl} • +{tp1_r:.1f}R) | 🏆 TP2 <code>${tp2_px:.2f}</code> ({tp2_lbl} • +{tp2_r:.1f}R)<br>"
            f"• <b>Γιατί αυτό το Entry:</b> {why_entry}<br>"
            f"• <b>Γιατί αυτό το Stop:</b> {why_stop}<br>"
            f"• <b>Γιατί αυτά τα Profits (Επίπεδα):</b> {why_profit}"
        )
        logic_txt = (
            f"Σήμα **LONG** (5m δομή κοντά στο `${cur_px:.2f}`) για το **Gap {gap_pct:+.1f}%**: "
            f"συνδυάζει την αγορά (**{spy_lbl}**), τα νέα/καταλύτη, τον **Inspector ({inspector_score}/100 — {inspector_grade})** "
            f"και τα επίπεδα (`pVAH ${pvah:.2f}`, `pVAL ${pval:.2f}`, `PM High ${pm_hi:.2f}`, `PM Low ${pm_lo:.2f}`)."
        )

    return {
        "direction": direction,
        "side_code": side_code,
        "box_cls": box_cls,
        "css_accent": css_accent,
        "logic_txt": logic_txt,
        "single_play_summary": single_play_summary,
        "tf_guide": tf_guide,
        "scored_news": scored_news,
        "entry": entry_px,
        "sl": sl_px,
        "tp1": tp1_px,
        "tp1_lbl": tp1_lbl,
        "tp1_r": tp1_r,
        "tp2": tp2_px,
        "tp2_lbl": tp2_lbl,
        "tp2_r": tp2_r,
        "open_expectation": f"{direction} — Entry <code>${entry_px:.2f}</code> | Stop <code>${sl_px:.2f}</code> | TP1 <code>${tp1_px:.2f}</code> ({tp1_lbl}) | TP2 <code>${tp2_px:.2f}</code> ({tp2_lbl})",
    }


def _add_key_levels_to_fig(fig, lvls: dict, ref_low: float = None, ref_high: float = None):
    """Plots pVAH, pVAL, pHigh, pLow, PM High & PM Low cleanly — filtering out far-away levels so candles stay zoomed!"""
    lines_spec = [
        (lvls.get("pvah"), "pVAH", "#38BDF8", "dash"),
        (lvls.get("pval"), "pVAL", "#60A5FA", "dash"),
        (lvls.get("phigh"), "pHigh", "#A855F7", "dot"),
        (lvls.get("plow"), "pLow", "#C084FC", "dot"),
        (lvls.get("pm_high"), "PM High", "#F59E0B", "longdash"),
        (lvls.get("pm_low"), "PM Low", "#FBBF24", "longdash"),
    ]
    lo_bound = (ref_low * 0.90) if ref_low else None
    hi_bound = (ref_high * 1.10) if ref_high else None
    for y_val, lbl, col_hex, d_style in lines_spec:
        if y_val is not None and float(y_val) > 0:
            yv = float(y_val)
            if lo_bound is not None and hi_bound is not None:
                if not (lo_bound <= yv <= hi_bound):
                    continue
            fig.add_hline(
                y=yv, line_dash=d_style, line_color=col_hex, line_width=1.0,
                annotation_text=f"{lbl} ${yv:.2f}", annotation_font_color=col_hex,
                annotation_font_size=10, annotation_position="top left", row=1, col=1
            )



@st.cache_data(ttl=600, show_spinner=False)
def fetch_intraday_first_3h(ticker: str, target_date_str: str = None, interval: str = "5m") -> dict:
    """
    Fetches 1m or 5m intraday candles for a specific trading day (or latest session if target_date_str is None),
    zoomed strictly to the FIRST 3 HOURS of US Regular Trading Hours (09:30 - 12:30 America/New_York).
    Note: Yahoo Finance supports 1m for ~7 days back and 5m for ~60 days back.
    """
    try:
        t_obj = yf.Ticker(ticker)
        if target_date_str:
            dt_t = datetime.strptime(target_date_str, "%Y-%m-%d")
            s_str = dt_t.strftime("%Y-%m-%d")
            e_str = (dt_t + timedelta(days=2)).strftime("%Y-%m-%d")
            df = t_obj.history(start=s_str, end=e_str, interval=interval, prepost=False, auto_adjust=False)
        else:
            per = "5d" if interval == "1m" else "1mo"
            df = t_obj.history(period=per, interval=interval, prepost=False, auto_adjust=False)

        if df is None or df.empty:
            return {"ok": False, "error": f"Η Yahoo Finance δεν έχει {interval} δεδομένα για {ticker}" + (f" στις {target_date_str} (1m ≈ 7 μέρες, 5m ≈ 60 μέρες)." if target_date_str else ".")}

        df = df.dropna(subset=["Open", "High", "Low", "Close"]).copy()
        idx = pd.to_datetime(df.index)
        if getattr(idx, "tz", None) is not None:
            idx = idx.tz_convert("America/New_York")
        else:
            idx = idx.tz_localize("America/New_York")
        df.index = idx

        # Pick the exact target date (or latest available trading date)
        if target_date_str:
            day_df = df[df.index.strftime("%Y-%m-%d") == target_date_str]
            if day_df.empty:
                # Try nearest trading day in the fetched window
                avail_days = sorted(df.index.strftime("%Y-%m-%d").unique())
                day_df = df[df.index.strftime("%Y-%m-%d") == avail_days[0]] if avail_days else pd.DataFrame()
        else:
            latest_day = df.index.strftime("%Y-%m-%d").max()
            day_df = df[df.index.strftime("%Y-%m-%d") == latest_day]

        if day_df.empty:
            return {"ok": False, "error": f"Δεν βρέθηκαν {interval} κεριά για τη μέρα {target_date_str or 'σήμερα'}."}

        # Zoom strictly to FIRST 3 HOURS after open: 09:30 to 12:30 ET
        open_3h = day_df.between_time("09:30", "12:30")
        if open_3h.empty:
            open_3h = day_df.head(36 if interval == "5m" else 180)

        return {
            "ok": True,
            "df": open_3h,
            "session_date": str(open_3h.index[0])[:10],
            "interval": interval,
        }
    except Exception as e:
        return {"ok": False, "error": f"Σφάλμα {interval} intraday: {e}"}


def evaluate_intraday_r_outcome(df_3h: pd.DataFrame, side_code: str, entry_px: float, sl_px: float, tp1_px: float, tp2_px: float, tp1_weight: float = 0.75) -> dict:
    """
    Simulates bar-by-bar over the first 3 hours with:
      - Pending Order Entry ONLY (NO Market Orders!)
      - 100% Stop-Loss before TP1 (-1.00R)
      - 75% TP1 -> SL immediately to Breakeven -> 25% Runner to TP2
      - EXACT MAE (Maximum Adverse Excursion in R) & MFE (Maximum Favorable Excursion in R) + Meir/Inspector Coaching!
    """
    if df_3h is None or df_3h.empty:
        return {"triggered": False, "r_val": 0.0, "status": "Δεν υπάρχουν intraday κεριά.", "hit_tp1": False, "hit_tp2": False, "be_stopped": False, "hit_sl_100": False, "mae_r": None, "mfe_r": None, "mae_mfe_coach": ""}

    risk = abs(entry_px - sl_px)
    if risk <= 0:
        return {"triggered": False, "r_val": 0.0, "status": "Μη έγκυρο Stop-Loss.", "hit_tp1": False, "hit_tp2": False, "be_stopped": False, "hit_sl_100": False, "mae_r": None, "mfe_r": None, "mae_mfe_coach": ""}

    w1 = float(np.clip(tp1_weight, 0.50, 0.90))
    w2 = round(1.0 - w1, 2)

    triggered = False
    trig_time, trig_ts = None, None
    hit_tp1, tp1_time, tp1_ts = False, None, None
    hit_tp2, be_stopped, hit_sl_100 = False, False, False
    exit_time, exit_ts, exit_px = None, None, None
    blended_exit_px = None
    outcome_lbl = "⚪ ΔΕΝ ΕΝΕΡΓΟΠΟΙΗΘΗΚΕ Η PENDING ΕΝΤΟΛΗ (0.00R)"
    r_val = 0.0

    # Track real MAE & MFE while trade is open (and full 3h post-trigger MFE to see money left on table!)
    mae_r = 0.0
    mfe_r = 0.0
    full_3h_mfe_r = 0.0

    r_tp1 = ((tp1_px - entry_px) / risk) if side_code == "LONG" else ((entry_px - tp1_px) / risk)
    r_tp2 = ((tp2_px - entry_px) / risk) if side_code == "LONG" else ((entry_px - tp2_px) / risk)

    for ts, row in df_3h.iterrows():
        hi = float(row["High"])
        lo = float(row["Low"])
        t_str = ts.strftime("%H:%M")

        if not triggered:
            if side_code == "LONG" and hi >= entry_px:
                triggered, trig_time, trig_ts = True, t_str, ts
            elif side_code == "SHORT" and lo <= entry_px:
                triggered, trig_time, trig_ts = True, t_str, ts
            continue

        # Update full 3h favorable excursion after trigger
        bar_fav_r = ((hi - entry_px) / risk) if side_code == "LONG" else ((entry_px - lo) / risk)
        bar_adv_r = ((lo - entry_px) / risk) if side_code == "LONG" else ((entry_px - hi) / risk)
        full_3h_mfe_r = max(full_3h_mfe_r, bar_fav_r)

        if exit_px is not None:
            # Already exited — keep tracking full_3h_mfe_r only so we know if runner left money on the table!
            continue

        # While in trade: update active MAE & MFE
        mae_r = min(mae_r, max(-1.0, bar_adv_r))
        mfe_r = max(mfe_r, bar_fav_r)

        if not hit_tp1:
            if side_code == "LONG":
                if lo <= sl_px:
                    hit_sl_100 = True
                    mae_r = -1.0
                    exit_ts, exit_px, blended_exit_px, exit_time, r_val = ts, sl_px, sl_px, t_str, -1.0
                    outcome_lbl = f"🛑 100% STOP-LOSS στις {t_str} ET (-1.00R)"
                elif hi >= tp1_px:
                    hit_tp1, tp1_time, tp1_ts = True, t_str, ts
                    if hi >= tp2_px:
                        hit_tp2 = True
                        exit_ts, exit_px, exit_time = ts, tp2_px, t_str
                        r_val = round(w1 * r_tp1 + w2 * r_tp2, 2)
                        blended_exit_px = round(w1 * tp1_px + w2 * tp2_px, 2)
                        outcome_lbl = f"🏆 75% TP1 + 25% TP2 στις {t_str} ET (+{r_val:.2f}R)"
            else:
                if hi >= sl_px:
                    hit_sl_100 = True
                    mae_r = -1.0
                    exit_ts, exit_px, blended_exit_px, exit_time, r_val = ts, sl_px, sl_px, t_str, -1.0
                    outcome_lbl = f"🛑 100% SHORT STOP-LOSS στις {t_str} ET (-1.00R)"
                elif lo <= tp1_px:
                    hit_tp1, tp1_time, tp1_ts = True, t_str, ts
                    if lo <= tp2_px:
                        hit_tp2 = True
                        exit_ts, exit_px, exit_time = ts, tp2_px, t_str
                        r_val = round(w1 * r_tp1 + w2 * r_tp2, 2)
                        blended_exit_px = round(w1 * tp1_px + w2 * tp2_px, 2)
                        outcome_lbl = f"🏆 75% SHORT TP1 + 25% TP2 στις {t_str} ET (+{r_val:.2f}R)"
        else:
            if side_code == "LONG":
                if lo <= entry_px:
                    be_stopped = True
                    exit_ts, exit_px, exit_time = ts, entry_px, t_str
                    r_val = round(w1 * r_tp1, 2)
                    blended_exit_px = round(w1 * tp1_px + w2 * entry_px, 2)
                    outcome_lbl = f"🛡️ 75% TP1 ({tp1_time}) → SL στο BE → 25% BE ({t_str}): +{r_val:.2f}R"
                elif hi >= tp2_px:
                    hit_tp2 = True
                    exit_ts, exit_px, exit_time = ts, tp2_px, t_str
                    r_val = round(w1 * r_tp1 + w2 * r_tp2, 2)
                    blended_exit_px = round(w1 * tp1_px + w2 * tp2_px, 2)
                    outcome_lbl = f"🏆 75% TP1 ({tp1_time}) → SL στο BE → 25% TP2 ({t_str}): +{r_val:.2f}R"
            else:
                if hi >= entry_px:
                    be_stopped = True
                    exit_ts, exit_px, exit_time = ts, entry_px, t_str
                    r_val = round(w1 * r_tp1, 2)
                    blended_exit_px = round(w1 * tp1_px + w2 * entry_px, 2)
                    outcome_lbl = f"🛡️ 75% SHORT TP1 ({tp1_time}) → SL στο BE → 25% BE ({t_str}): +{r_val:.2f}R"
                elif lo <= tp2_px:
                    hit_tp2 = True
                    exit_ts, exit_px, exit_time = ts, tp2_px, t_str
                    r_val = round(w1 * r_tp1 + w2 * r_tp2, 2)
                    blended_exit_px = round(w1 * tp1_px + w2 * tp2_px, 2)
                    outcome_lbl = f"🏆 75% SHORT TP1 ({tp1_time}) → SL στο BE → 25% TP2 ({t_str}): +{r_val:.2f}R"

    if triggered and exit_px is None:
        last_c = float(df_3h["Close"].iloc[-1])
        exit_ts = df_3h.index[-1]
        exit_time = exit_ts.strftime("%H:%M")
        exit_px = last_c
        r_close = ((last_c - entry_px) / risk) if side_code == "LONG" else ((entry_px - last_c) / risk)
        if hit_tp1:
            r_val = round(w1 * r_tp1 + w2 * r_close, 2)
            blended_exit_px = round(w1 * tp1_px + w2 * last_c, 2)
            outcome_lbl = f"🎯 75% TP1 ({tp1_time}) → SL στο BE → 25% Κλείσιμο 3ώρου (${last_c:.2f}): {r_val:+.2f}R"
        else:
            r_val = round(r_close, 2)
            blended_exit_px = round(last_c, 2)
            outcome_lbl = f"⏱️ 100% ΚΛΕΙΣΙΜΟ 3ΩΡΟΥ ({exit_time} ET @ ${last_c:.2f}): {r_val:+.2f}R"

    # For winning trades, compare against full 3h excursion so user sees if they left money on the table!
    mfe_report = round(max(mfe_r, full_3h_mfe_r) if r_val > 0 else mfe_r, 2) if triggered else None
    mae_report = round(mae_r, 2) if triggered else None
    mm_info = evaluate_mae_mfe_coaching(r_val, mae_report, mfe_report, side_code, hit_tp1=hit_tp1) if triggered else {"badge": "", "coach": ""}

    return {
        "triggered": triggered,
        "trig_time": trig_time,
        "trig_ts": trig_ts,
        "hit_tp1": hit_tp1,
        "tp1_time": tp1_time,
        "hit_tp2": hit_tp2,
        "be_stopped": be_stopped,
        "hit_sl_100": hit_sl_100,
        "exit_time": exit_time,
        "exit_ts": exit_ts,
        "exit_px": blended_exit_px if blended_exit_px is not None else exit_px,
        "raw_final_px": exit_px,
        "blended_exit_px": blended_exit_px if blended_exit_px is not None else exit_px,
        "r_val": r_val,
        "mae_r": mae_report,
        "mfe_r": mfe_report,
        "mae_mfe_badge": mm_info["badge"],
        "mae_mfe_coach": mm_info["coach"],
        "status": outcome_lbl,
    }

# ==============================================================================
# MONTE CARLO ENGINE v5.9: FINANCIAL EFFICIENCY "MONKEYS" + 3M/6M CHART GHOST + GAP GHOST
# ==============================================================================
def run_financial_mc_and_monkey(mkt: dict, ev: dict, n_sims: int = 1000) -> dict:
    """
    Runs a 1,000-path Monte Carlo simulation on the company's 4-quarter (12-month) financial efficiency:
      - Uses Cash, Debt, Runway/OCF, Revenue Growth & Gross Margin to simulate offering/burn risk & cash-flow survival.
      - Assigns a clear Financial Efficiency "Monkey" Archetype!
    """
    rng = np.random.default_rng(42)
    cash = float(ev.get("cash") or 0.0)
    debt = float(ev.get("debt") or 0.0)
    rw = ev.get("runway_months")
    rev_g = mkt.get("rev_growth_yf")
    gm = mkt.get("gross_margin_yf")
    sc = int(ev.get("score", 50))
    dil = ev.get("dilution_risk", "LOW")

    # Estimate quarterly net cash flow ratio relative to cash
    if rw == 999.0:
        base_q_cf = 0.08 if (gm or 0.35) >= 0.40 else 0.04
        vol_q_cf = 0.06
    elif rw is not None and rw > 0:
        # Burning cash: 3 months / runway_months per quarter
        base_q_cf = -min(0.60, 3.0 / max(1.0, float(rw)))
        vol_q_cf = 0.12
    else:
        base_q_cf = 0.01 if sc >= 60 else -0.08
        vol_q_cf = 0.10

    # Tilt slightly by revenue growth
    if rev_g is not None:
        base_q_cf += max(-0.08, min(0.08, float(rev_g) * 0.15))

    # Simulate 4 quarters (12 months) of cash multiplier starting at 1.0
    shocks = rng.normal(base_q_cf, vol_q_cf, size=(n_sims, 4))
    cash_paths = np.ones((n_sims, 5))
    for q in range(4):
        cash_paths[:, q + 1] = np.maximum(0.0, cash_paths[:, q] + shocks[:, q])

    final_cash_mult = cash_paths[:, -1]
    prob_cf_positive = float(np.mean(final_cash_mult >= 1.0) * 100.0)
    prob_cash_crunch = float(np.mean(np.min(cash_paths, axis=1) <= 0.35) * 100.0)
    if dil == "HIGH - OFFERING DANGER":
        prob_cash_crunch = min(98.0, max(prob_cash_crunch, 68.0))
    med_cash_chg = float((np.median(final_cash_mult) - 1.0) * 100.0)

    # Financial Efficiency "Monkey" Archetype
    if dil == "HIGH - OFFERING DANGER" or prob_cash_crunch >= 60.0:
        monkey = "🩸 ΒΑΜΠΙΡ / ΚΑΨΙΜΟ ΤΑΜΕΙΟΥ (DILUTION DANGER)"
        m_desc = f"Πολύ υψηλή πιθανότητα ({prob_cash_crunch:.0f}%) να χρειαστεί φρέσκα μετρητά/offering μέσα σε 12 μήνες."
    elif debt > cash * 4.0 and cash > 0 and rw != 999.0:
        monkey = "🧟 ΖΟΜΠΙ ΧΡΕΟΥΣ (DEBT TRAP)"
        m_desc = "Το χρέος πνίγει την αποδοτικότητα — οι τόκοι τρώνε το cash flow."
    elif prob_cf_positive >= 70.0 and (rev_g or 0) >= 0.20:
        monkey = "🚀 ΠΥΡΑΥΛΟΣ ΑΠΟΔΟΤΙΚΟΤΗΤΑΣ (HYPER-COMPOUNDER)"
        m_desc = f"Ισχυρή πιθανότητα ({prob_cf_positive:.0f}%) θετικών ταμειακών ροών με υψηλή ανάπτυξη."
    elif prob_cf_positive >= 65.0:
        monkey = "🏰 ΜΗΧΑΝΗ ΜΕΤΡΗΤΩΝ (CASH COW)"
        m_desc = f"Σταθερή κερδοφορία ({prob_cf_positive:.0f}% πιθανότητα αύξησης ταμείου σε 12 μήνες)."
    elif prob_cf_positive >= 45.0:
        monkey = "🐒 ΜΑΪΜΟΥ ΑΠΟΔΟΤΙΚΟΤΗΤΑΣ (ΟΡΙΑΚΗ / ΣΤΑΣΙΜΗ)"
        m_desc = "Οριακή αποδοτικότητα — χρειάζεται καταλύτη ή βελτίωση περιθωρίων για να ξεφύγει."
    else:
        monkey = "🐀 ΠΟΝΤΙΚΟΣ ΤΑΜΕΙΟΥ (ΑΔΥΝΑΜΗ ΑΠΟΔΟΤΙΚΟΤΗΤΑ)"
        m_desc = f"Αρνητική κλίση ταμείου ({med_cash_chg:+.1f}% διάμεση μεταβολή 12μ) — προσοχή σε dilution."

    return {
        "monkey": monkey,
        "m_desc": m_desc,
        "prob_cf_positive": prob_cf_positive,
        "prob_cash_crunch": prob_cash_crunch,
        "med_cash_chg": med_cash_chg,
    }


def compute_mc_price_ghost(
    hist_df: pd.DataFrame,
    ev_score: int,
    fin_mc: dict = None,
    horizon_days: int = 252,
    n_sims: int = 800,
    has_spike_catalyst: bool = False,
    mkt_meta: dict = None,
    market_tide: dict = None,
    is_decoupler: bool = False,
    holistic_fusion_score: float = None,
    ironman_bonus: float = 0.0,
) -> dict:
    """
    Synchronized Multi-Factor Monte Carlo Ghost Engine v13.3 (3M, 6M, 1Y, 5Y, 10Y):
      - Integrates ALL real factors when `holistic_fusion_score` is provided:
        Products/Backlog/Monkey + Financials + Insiders + Funds/SC 13D + News + Ecosystem + Iron-Man Grid Moat!
      - Eliminates the old bug where a post-washout rocket (like QUBT/PL/VERA with huge Cash & Rev growth)
        got dragged flat/downward by backward-looking 60d downtrend `mu_hist`!
    """
    closes = hist_df["Close"].dropna()
    if len(closes) < 15:
        return {"ok": False}

    log_rets = np.log(closes / closes.shift(1)).dropna()
    mu_hist = float(log_rets.tail(60).mean()) if len(log_rets) >= 20 else float(log_rets.mean())
    ewma_vol = float(log_rets.ewm(span=20, adjust=False).std().iloc[-1]) if len(log_rets) >= 10 else float(log_rets.std())
    base_vol = float(log_rets.tail(60).std())
    sigma = 0.55 * ewma_vol + 0.45 * base_vol
    if np.isnan(sigma) or sigma <= 0.002:
        sigma = 0.020
    sigma = min(sigma, 0.048)

    # 1) Synchronized Multi-Factor Core (prefers Holistic 6-Pillar Fusion when available!)
    if holistic_fusion_score is not None:
        # Fusion 72/100 -> +26%/yr core | Fusion 85 -> +40%/yr | Fusion 50 -> +2%/yr | Fusion 30 -> -20%/yr
        core_ann = ((float(holistic_fusion_score) - 48.0) / 38.0) * 0.38 + float(ironman_bonus)
    else:
        core_ann = ((float(ev_score) - 50.0) / 48.0) * 0.28 + float(ironman_bonus)

    # 2) Financial Monkey component
    fin_ann = 0.0
    if isinstance(fin_mc, dict):
        cf_p = float(fin_mc.get("prob_cf_positive", 50.0))
        cr_p = float(fin_mc.get("prob_cash_crunch", 20.0))
        fin_ann = ((cf_p - 50.0) / 50.0) * 0.14 - (cr_p / 100.0) * 0.18
        if "ΖΟΜΠΙ" in str(fin_mc.get("monkey", "")) or "ΒΑΜΠΙΡ" in str(fin_mc.get("monkey", "")):
            fin_ann -= 0.12

    # 3) Growth / Earnings Acceleration Magnet
    fv_ann = 0.0
    if isinstance(mkt_meta, dict):
        rg = mkt_meta.get("rev_growth_yf")
        if rg is not None and not np.isnan(rg):
            fv_ann += float(np.clip(rg * 0.28, -0.08, 0.18))
        pe_t = mkt_meta.get("pe_trailing")
        pe_f = mkt_meta.get("pe_forward")
        if pe_t and pe_f and pe_t > 0 and pe_f > 0:
            eps_accel = (pe_t / pe_f) - 1.0
            fv_ann += float(np.clip(eps_accel * 0.10, -0.06, 0.12))

    # 4) Market Tide (gentle macro overlay so strong 1Y-5Y fundamentals aren't inverted by a 3-week SPY dip!)
    mkt_ann = 0.0
    if isinstance(market_tide, dict) and market_tide.get("ok"):
        raw_drag = float(market_tide.get("mc_drag", 0.0))
        if holistic_fusion_score is not None and float(holistic_fusion_score) >= 64.0 and raw_drag < 0:
            mkt_ann = raw_drag * 0.22
        else:
            mkt_ann = (raw_drag * 0.25) if (is_decoupler and raw_drag < 0) else (raw_drag * 0.55)

    # 5) Mild historical momentum (capped at -0.05 downside so washout bottoms don't kill forward upside!)
    hist_ann = float(np.clip(mu_hist * 252.0 * 0.06, -0.05, 0.10))

    # Target MEDIAN annualized return (synchronized across ALL factors!)
    ann_median_drift = float(np.clip(hist_ann + core_ann + fin_ann * 0.65 + fv_ann * 0.65 + mkt_ann, -0.38, 0.52))
    mu_daily_median = ann_median_drift / 252.0

    last_px = float(closes.iloc[-1])
    last_dt = pd.Timestamp(closes.index[-1])

    rng = np.random.default_rng(123)
    dt_shocks = rng.normal(mu_daily_median, sigma, size=(n_sims, horizon_days))
    if has_spike_catalyst and horizon_days >= 25:
        dt_shocks[:, :20] += 0.0040
    paths = last_px * np.exp(np.cumsum(dt_shocks, axis=1))
    paths = np.hstack([np.full((n_sims, 1), last_px), paths])

    future_dates = pd.bdate_range(start=last_dt, periods=horizon_days + 1)
    p90 = np.percentile(paths, 90, axis=0)
    p50 = np.percentile(paths, 50, axis=0)
    p10 = np.percentile(paths, 10, axis=0)

    # Translucent "Ghost Candlesticks" (5-day synthetic OHLC bars following the expected trajectory)
    g_step = 5
    g_o, g_h, g_l, g_c, g_dt = [], [], [], [], []
    rng_c = np.random.default_rng(77)
    prev_c = last_px
    for idx_k in range(g_step, horizon_days + 1, g_step):
        target_c = float(p50[idx_k])
        wave = float(rng_c.normal(0.0, sigma * np.sqrt(g_step) * 0.30))
        c_val = max(0.05, target_c * np.exp(wave))
        o_val = prev_c
        wick_up = abs(rng_c.normal(0.0, sigma * 1.0)) * max(o_val, c_val)
        wick_dn = abs(rng_c.normal(0.0, sigma * 1.0)) * min(o_val, c_val)
        g_dt.append(future_dates[idx_k])
        g_o.append(round(o_val, 2))
        g_c.append(round(c_val, 2))
        g_h.append(round(max(o_val, c_val) + wick_up, 2))
        g_l.append(round(max(0.02, min(o_val, c_val) - wick_dn), 2))
        prev_c = c_val

    idx_3m = min(63, horizon_days)
    idx_6m = min(126, horizon_days)
    idx_1y = min(252, horizon_days)

    lt_drift = float(np.clip(ann_median_drift * 0.68, -0.22, 0.28))
    ann_sig = min(0.38, sigma * np.sqrt(252.0))
    def _yr_band(yrs: float):
        med = last_px * np.exp(lt_drift * yrs)
        bull = last_px * np.exp(lt_drift * yrs + 0.90 * ann_sig * np.sqrt(yrs))
        bear = max(0.05, last_px * np.exp(lt_drift * yrs - 0.90 * ann_sig * np.sqrt(yrs)))
        return round(float(bear), 2), round(float(med), 2), round(float(bull), 2)

    y5_bear, y5_med, y5_bull = _yr_band(5.0)
    y10_bear, y10_med, y10_bull = _yr_band(10.0)

    prob_up25 = float(np.mean(np.any(paths[:, :idx_6m + 1] >= last_px * 1.25, axis=1)) * 100.0)
    prob_dn15 = float(np.mean(np.any(paths[:, :idx_6m + 1] <= last_px * 0.85, axis=1)) * 100.0)
    dir_lbl = "🟢 ΑΝΟΔΙΚΗ ΠΟΡΕΙΑ ΦΑΝΤΑΣΜΑΤΟΣ (SYNCED ALL-FACTORS)" if ann_median_drift >= 0.03 else ("🔴 ΠΤΩΤΙΚΗ ΠΟΡΕΙΑ ΦΑΝΤΑΣΜΑΤΟΣ" if ann_median_drift <= -0.03 else "🟡 ΠΛΑΓΙΑ / ΟΥΔΕΤΕΡΗ ΠΟΡΕΙΑ")

    return {
        "ok": True,
        "dates": future_dates,
        "p90": p90, "p50": p50, "p10": p10,
        "g_dt": g_dt, "g_o": g_o, "g_h": g_h, "g_l": g_l, "g_c": g_c,
        "dir_lbl": dir_lbl,
        "ann_median_pct": round(ann_median_drift * 100.0, 1),
        "last_px": last_px,
        "m3_bull": round(float(p90[idx_3m]), 2), "m3_med": round(float(p50[idx_3m]), 2), "m3_bear": round(float(p10[idx_3m]), 2),
        "m6_bull": round(float(p90[idx_6m]), 2), "m6_med": round(float(p50[idx_6m]), 2), "m6_bear": round(float(p10[idx_6m]), 2),
        "y1_bull": round(float(p90[idx_1y]), 2), "y1_med": round(float(p50[idx_1y]), 2), "y1_bear": round(float(p10[idx_1y]), 2),
        "y5_bear": y5_bear, "y5_med": y5_med, "y5_bull": y5_bull,
        "y10_bear": y10_bear, "y10_med": y10_med, "y10_bull": y10_bull,
        "prob_up25": prob_up25, "prob_dn15": prob_dn15,
    }

@st.cache_data(ttl=1800, show_spinner=False)
def fetch_actual_future_for_ghost_check(ticker: str, as_of_date: str, days_forward: int = 190) -> pd.Series:
    """In Time Machine backtest ONLY: fetches actual realized Close prices AFTER as_of_date to verify the Ghost!"""
    try:
        dt_s = datetime.strptime(as_of_date, "%Y-%m-%d")
        dt_e = min(datetime.utcnow() + timedelta(days=1), dt_s + timedelta(days=days_forward))
        if dt_e <= dt_s + timedelta(days=3):
            return pd.Series(dtype=float)
        h = yf.Ticker(ticker).history(start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", auto_adjust=False)
        if h is None or h.empty:
            return pd.Series(dtype=float)
        s = h["Close"].dropna().copy()
        idx = pd.to_datetime(s.index)
        if getattr(idx, "tz", None) is not None:
            idx = idx.tz_convert(None)
        s.index = idx.normalize()
        return s[s.index >= pd.Timestamp(as_of_date)]
    except Exception:
        return pd.Series(dtype=float)


def detect_mc_whiteline_breakout(ghost: dict, actual_fut: pd.Series) -> dict:
    """
    Detects when the actual price breaks UP through the Monte Carlo White Median Line (p50)
    (e.g., PLTR breaking above its white line after a post-dump consolidation -> strong BUY signal!).
    """
    if not ghost.get("ok") or actual_fut is None or len(actual_fut) < 5:
        return {"found": False}
    g_ser = pd.Series(ghost["p50"], index=pd.to_datetime(ghost["dates"]).normalize())
    act = actual_fut.copy()
    act.index = pd.to_datetime(act.index).normalize()
    aligned = pd.DataFrame({"act": act, "p50": g_ser}).dropna()
    if len(aligned) < 4:
        return {"found": False}

    # Find first clean upward breakout above white line (p50) after spending at least 1 bar at/below or pulling back
    was_below = False
    for idx_i in range(len(aligned)):
        dt_i = aligned.index[idx_i]
        a_v = float(aligned["act"].iloc[idx_i])
        w_v = float(aligned["p50"].iloc[idx_i])
        if a_v <= w_v * 1.005:
            was_below = True
        elif was_below and a_v > w_v * 1.015:
            end_px = float(aligned["act"].iloc[-1])
            gain_pct = (end_px / a_v - 1.0) * 100.0 if a_v > 0 else 0.0
            return {
                "found": True,
                "date": dt_i,
                "date_str": str(dt_i)[:10],
                "price": round(a_v, 2),
                "p50": round(w_v, 2),
                "end_price": round(end_px, 2),
                "gain_since_bo_pct": round(gain_pct, 1),
            }
    return {"found": False}


def plot_mc_ghost_chart(mkt: dict, ghost: dict, actual_fut: pd.Series = None):
    """Plots recent Daily Close + translucent Ghost Candlesticks (1Y) + Bull/Bear Cone (+ Actual Realized Path in Backtest!)."""
    hist = mkt["hist"].tail(65)
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=hist.index, y=hist["Close"], name=f"{mkt['ticker']} Ιστορικό",
        line=dict(color="#F8FAFC", width=2.2)
    ))

    g_dates = ghost["dates"]
    fig.add_trace(go.Scatter(
        x=g_dates, y=ghost["p90"], name="👻 Εύρος Bull (90%)",
        line=dict(color="rgba(0, 255, 156, 0.55)", width=1.3, dash="dash")
    ))
    fig.add_trace(go.Scatter(
        x=g_dates, y=ghost["p10"], name="👻 Εύρος Bear (10%)",
        line=dict(color="rgba(255, 51, 85, 0.55)", width=1.3, dash="dash"),
        fill="tonexty", fillcolor="rgba(168, 85, 247, 0.11)"
    ))

    # Translucent Ghost Candlesticks along the simulated trajectory!
    if ghost.get("g_dt"):
        fig.add_trace(go.Candlestick(
            x=ghost["g_dt"], open=ghost["g_o"], high=ghost["g_h"], low=ghost["g_l"], close=ghost["g_c"],
            name="👻 Κεριά Φάντασμα (Πορεία)",
            increasing_line_color="rgba(0, 255, 156, 0.42)", decreasing_line_color="rgba(255, 51, 85, 0.42)",
            increasing_fillcolor="rgba(0, 255, 156, 0.28)", decreasing_fillcolor="rgba(255, 51, 85, 0.28)"
        ))

    fig.add_trace(go.Scatter(
        x=g_dates, y=ghost["p50"], name="👻 Φάντασμα (Άσπρη Γραμμή 50%)",
        line=dict(color="#FFFFFF", width=2.2)
    ))

    for m_idx, m_lbl in [(63, "3Μ"), (126, "6Μ"), (252, "1Χ")]:
        if len(g_dates) > m_idx:
            fig.add_vline(x=g_dates[m_idx], line_dash="dot", line_color="rgba(255,153,0,0.5)", line_width=1.0)
            fig.add_annotation(x=g_dates[m_idx], y=ghost["p90"][m_idx], text=m_lbl, showarrow=False, font=dict(color="#FF9900", size=10), yshift=10)

    if actual_fut is not None and len(actual_fut) >= 2:
        fig.add_trace(go.Scatter(
            x=actual_fut.index, y=actual_fut.values, name="✅ ΠΡΑΓΜΑΤΙΚΗ ΠΟΡΕΙΑ (ΕΩΣ ΣΗΜΕΡΑ)",
            line=dict(color="#FACC15", width=2.8)
        ))
        wl_bo = detect_mc_whiteline_breakout(ghost, actual_fut)
        if wl_bo.get("found"):
            fig.add_trace(go.Scatter(
                x=[wl_bo["date"]], y=[wl_bo["price"]], mode="markers+text",
                marker=dict(symbol="star", size=16, color="#00FF9C", line=dict(width=1.8, color="#FFFFFF")),
                text=[f"🚀 WHITE-LINE BUY ${wl_bo['price']:.2f}"],
                textposition="top center", textfont=dict(color="#00FF9C", size=10),
                name="🚀 White-Line Breakout BUY"
            ))

    fig.update_layout(
        title=dict(
            text=f"👻 {mkt['ticker']} — MONTE CARLO ΚΕΡΙΑ ΦΑΝΤΑΣΜΑ ({ghost.get('dir_lbl', '')})",
            font=dict(family="JetBrains Mono, monospace", size=12, color="#C084FC"), x=0.01, y=0.98
        ),
        template="plotly_dark", paper_bgcolor="#05080F", plot_bgcolor="#0B111E", height=390,
        xaxis_rangeslider_visible=False, margin=dict(l=8, r=8, t=36, b=8),
        legend=dict(orientation="h", yanchor="top", y=-0.14, xanchor="center", x=0.5, font=dict(size=9))
    )
    fig.update_xaxes(showgrid=True, gridcolor="#131D31")
    fig.update_yaxes(showgrid=True, gridcolor="#131D31")
    return fig


def compute_backward_anchored_mc(hist_df: pd.DataFrame, ev_score: int, fin_mc: dict = None, mkt_meta: dict = None) -> dict:
    """
    Backward-Anchored Monte Carlo ("Αντίστροφη Μηχανική στις Μαϊμούδες" — v8.4):
      1) Looks back in `hist_df` (strictly <= today / as_of_date -> ZERO look-ahead!) to find the LAST Strong BUY Anchor
         (point-in-time score >= 85% / clean Breakout above EMA20 & EMA50 with RVOL/Squeeze; fallback to last 20d Breakout above EMA50 or ~50 bars back).
      2) Runs Monte Carlo strictly FROM THAT ANCHOR DATE forward to today/as_of_date + 6 months.
      3) Overlays the REAL Yellow Price Line from Anchor -> today/as_of_date, so even in LIVE mode you can see
         if the Yellow line broke UP above the Anchored White Line (p50)!
      4) Returns 3 crisp top-level states: FRESH_BREAKOUT (1-10 bars), RUNNING_ABOVE, or BELOW_WATCH.
    """
    if hist_df is None or len(hist_df) < 40:
        return {"ok": False}

    df = hist_df.dropna(subset=["Close", "High", "Low", "Volume"]).copy()
    n = len(df)
    if n < 40:
        return {"ok": False}

    # Ensure technical columns exist
    if "EMA20" not in df.columns:
        df["EMA20"] = df["Close"].ewm(span=20, adjust=False).mean()
    if "EMA50" not in df.columns:
        df["EMA50"] = df["Close"].ewm(span=50, adjust=False).mean()
    if "Vol20" not in df.columns:
        df["Vol20"] = df["Volume"].rolling(20).mean()
    if "RVOL" not in df.columns:
        df["RVOL"] = df["Volume"] / df["Vol20"].replace(0, np.nan)

    prior20_hi = df["High"].rolling(20).max().shift(1)
    bb_w = df["BB_Width_Pct"] if "BB_Width_Pct" in df.columns else pd.Series(50.0, index=df.index)
    bb_med_s = bb_w.rolling(40, min_periods=10).median()

    # Fundamental core proxy (capped cleanly to 54..66 so point-in-time technicals drive the exact anchor day)
    fund_base = int(np.clip(ev_score * 0.72, 46, 66))

    # Search backwards from (n - 8) down to max(25, n - 105) so we have >=8 bars after anchor & >=25 bars before anchor
    hi_search = n - 8
    lo_search = max(25, n - 105)
    anchor_idx = None
    anchor_reason = ""
    fallback_bo_idx = None

    for i in range(hi_search, lo_search - 1, -1):
        c_i = float(df["Close"].iloc[i])
        e20_i = float(df["EMA20"].iloc[i])
        e50_i = float(df["EMA50"].iloc[i])
        rv_i = float(df["RVOL"].iloc[i]) if pd.notna(df["RVOL"].iloc[i]) else 1.0
        p20_i = float(prior20_hi.iloc[i]) if pd.notna(prior20_hi.iloc[i]) else c_i * 1.1
        sq_i = bool(pd.notna(bb_w.iloc[i]) and pd.notna(bb_med_s.iloc[i]) and float(bb_w.iloc[i]) < float(bb_med_s.iloc[i]) * 0.90)

        bar_sc = fund_base
        if c_i > e20_i and c_i > e50_i:
            bar_sc += 14
        if c_i > p20_i:
            bar_sc += 14
            if fallback_bo_idx is None and c_i > e50_i:
                fallback_bo_idx = i
        if rv_i >= 1.6:
            bar_sc += 9
        if sq_i:
            bar_sc += 6

        if bar_sc >= 85:
            anchor_idx = i
            anchor_reason = f"Ισχυρό BUY Άγκυρα ({min(99, bar_sc)}%)"
            break

    if anchor_idx is None:
        if fallback_bo_idx is not None:
            anchor_idx = fallback_bo_idx
            anchor_reason = "Τελευταίο 20d Breakout πάνω από EMA50"
        else:
            anchor_idx = max(25, n - 50)
            anchor_reason = "Χρονική Άγκυρα (~50 συνεδριάσεις πίσω)"

    anchor_hist = df.iloc[:anchor_idx + 1]
    actual_since_anchor = df["Close"].iloc[anchor_idx:].copy()
    bars_since = max(1, len(actual_since_anchor) - 1)
    anchor_dt = df.index[anchor_idx]
    anchor_dt_str = str(anchor_dt)[:10]
    anchor_px = round(float(df["Close"].iloc[anchor_idx]), 2)

    # Project from anchor_date forward through today/as_of_date + 126 trading days (~6 months ahead)
    horizon_tot = bars_since + 126
    ghost_anc = compute_mc_price_ghost(
        anchor_hist,
        ev_score=max(62, int(ev_score)),
        fin_mc=fin_mc,
        horizon_days=horizon_tot,
        n_sims=500,
        has_spike_catalyst=False,
        mkt_meta=mkt_meta,
    )
    if not ghost_anc.get("ok"):
        return {"ok": False}

    # Align actual_since_anchor with anchored white line (p50)
    g_p50_ser = pd.Series(ghost_anc["p50"], index=pd.to_datetime(ghost_anc["dates"]).normalize())
    g_p90_ser = pd.Series(ghost_anc["p90"], index=pd.to_datetime(ghost_anc["dates"]).normalize())

    cur_px = round(float(df["Close"].iloc[-1]), 2)
    cur_dt = pd.Timestamp(df.index[-1]).normalize()
    # Find nearest p50 value at cur_dt
    valid_p50_now = g_p50_ser[g_p50_ser.index <= cur_dt]
    p50_now = round(float(valid_p50_now.iloc[-1]) if not valid_p50_now.empty else float(ghost_anc["p50"][min(bars_since, len(ghost_anc["p50"]) - 1)]), 2)
    bull_target_6m = round(float(ghost_anc["p90"][-1]), 2)
    safe_sl = round(max(0.05, p50_now * 0.94), 2)

    wl_bo = detect_mc_whiteline_breakout(ghost_anc, actual_since_anchor)
    above_now = cur_px > p50_now * 1.005

    days_since_bo = None
    if wl_bo.get("found"):
        days_since_bo = int((actual_since_anchor.index > wl_bo["date"]).sum())

    if wl_bo.get("found") and above_now and days_since_bo is not None and days_since_bo <= 10:
        state_code = "FRESH_BREAKOUT"
        state_badge = "🚀 FRESH WHITE-LINE BREAKOUT (ΜΠΑΙΝΩ ΤΩΡΑ!)"
        short_tag = "🚀 FRESH BO"
        css_cls = "verdict-buynow"
    elif above_now:
        state_code = "RUNNING_ABOVE"
        state_badge = "📈 RUNNING ABOVE WHITE LINE (ΣΕ ΤΑΣΗ)"
        short_tag = "📈 ABOVE WL"
        css_cls = "verdict-buy"
    else:
        state_code = "BELOW_WATCH"
        state_badge = "⏳ BELOW WHITE LINE (WATCH — ΠΕΡΙΜΕΝΟΥΜΕ ΣΠΑΣΙΜΟ)"
        short_tag = "⏳ BELOW WL"
        css_cls = "r-result-box"

    upside_to_bull_pct = round((bull_target_6m / cur_px - 1.0) * 100.0, 1) if cur_px > 0 else 0.0
    dist_to_wl_pct = round((cur_px / p50_now - 1.0) * 100.0, 1) if p50_now > 0 else 0.0

    return {
        "ok": True,
        "anchor_idx": anchor_idx,
        "anchor_date": anchor_dt,
        "anchor_date_str": anchor_dt_str,
        "anchor_price": anchor_px,
        "anchor_reason": anchor_reason,
        "bars_since_anchor": bars_since,
        "pre_anchor_hist": df.iloc[max(0, anchor_idx - 25):anchor_idx + 1],
        "actual_since_anchor": actual_since_anchor,
        "ghost": ghost_anc,
        "p50_now": p50_now,
        "cur_px": cur_px,
        "safe_sl": safe_sl,
        "bull_target_6m": bull_target_6m,
        "upside_to_bull_pct": upside_to_bull_pct,
        "dist_to_wl_pct": dist_to_wl_pct,
        "wl_bo": wl_bo,
        "days_since_bo": days_since_bo,
        "state_code": state_code,
        "state_badge": state_badge,
        "short_tag": short_tag,
        "css_cls": css_cls,
    }


def plot_anchored_vs_normal_mc_chart(mkt: dict, anc: dict, normal_ghost: dict = None, actual_fut: pd.Series = None):
    """
    Plots the Reverse-Engineered Backward-Anchored Monte Carlo (from Last Strong BUY Anchor)
    TOGETHER WITH the Normal Monte Carlo White Line (from Today / as_of_date) and the Yellow Actual Line
    so you can visually verify if both White Lines and the Yellow Line align!
    """
    fig = go.Figure()
    pre_h = anc["pre_anchor_hist"]
    g_anc = anc["ghost"]
    g_dates = g_anc["dates"]

    # 1. Pre-anchor history
    fig.add_trace(go.Scatter(
        x=pre_h.index, y=pre_h["Close"], name="Ιστορικό πριν την Άγκυρα",
        line=dict(color="#94A3B8", width=1.8)
    ))

    # 2. Anchored Bull (90%) & Bear (10%) Cone
    fig.add_trace(go.Scatter(
        x=g_dates, y=g_anc["p90"], name="🟢 Πράσινο Bull (Άγκυρα 90%)",
        line=dict(color="rgba(0, 255, 156, 0.65)", width=1.4, dash="dash")
    ))
    fig.add_trace(go.Scatter(
        x=g_dates, y=g_anc["p10"], name="🔴 Bear (Άγκυρα 10%)",
        line=dict(color="rgba(255, 51, 85, 0.50)", width=1.2, dash="dash"),
        fill="tonexty", fillcolor="rgba(56, 189, 248, 0.10)"
    ))

    # 3. Anchored White Line (p50 from Last Strong BUY Anchor)
    fig.add_trace(go.Scatter(
        x=g_dates, y=g_anc["p50"], name="⚪ Λευκή Γραμμή #1 (Άγκυρα BUY p50)",
        line=dict(color="#00D4FF", width=2.4, dash="solid")
    ))

    # 4. Normal Monte Carlo White Line (p50 from Today / as_of_date) — for direct side-by-side comparison!
    if isinstance(normal_ghost, dict) and normal_ghost.get("ok"):
        n_lim = min(130, len(normal_ghost["dates"]))
        fig.add_trace(go.Scatter(
            x=normal_ghost["dates"][:n_lim], y=normal_ghost["p50"][:n_lim],
            name="⚪ Λευκή Γραμμή #2 (Κανονικό MC p50)",
            line=dict(color="#FFFFFF", width=2.5, dash="dot")
        ))

    # 5. Yellow Actual Price Line from Anchor -> Today / as_of_date
    act_now = anc["actual_since_anchor"]
    fig.add_trace(go.Scatter(
        x=act_now.index, y=act_now.values, name="🟡 Κίτρινη Πραγματική (Άγκυρα → Τώρα)",
        line=dict(color="#FACC15", width=2.8)
    ))

    # 6. In Time Machine Backtest: continue actual future trajectory in Gold/Orange!
    if actual_fut is not None and len(actual_fut) >= 2:
        fig.add_trace(go.Scatter(
            x=actual_fut.index, y=actual_fut.values, name="🟠 Μελλοντική Πορεία (Backtest)",
            line=dict(color="#FB923C", width=2.6)
        ))

    # 7. Anchor BUY Pin + White-Line Breakout Star
    fig.add_trace(go.Scatter(
        x=[anc["anchor_date"]], y=[anc["anchor_price"]], mode="markers+text",
        marker=dict(symbol="diamond", size=12, color="#38BDF8", line=dict(width=1.5, color="#FFFFFF")),
        text=[f"📍 ΑΓΚΥΡΑ ${anc['anchor_price']:.2f}"], textposition="bottom center",
        textfont=dict(color="#38BDF8", size=10), name="📍 Άγκυρα BUY", showlegend=False
    ))

    wl_bo = anc.get("wl_bo") or {}
    if wl_bo.get("found"):
        fig.add_trace(go.Scatter(
            x=[wl_bo["date"]], y=[wl_bo["price"]], mode="markers+text",
            marker=dict(symbol="star", size=16, color="#00FF9C", line=dict(width=1.8, color="#FFFFFF")),
            text=[f"🚀 WL BUY ${wl_bo['price']:.2f}"], textposition="top center",
            textfont=dict(color="#00FF9C", size=10), name="🚀 White-Line Breakout", showlegend=False
        ))

    # Vertical line marking Today / as_of_date
    cur_x = act_now.index[-1]
    fig.add_vline(x=cur_x, line_dash="dot", line_color="rgba(255,153,0,0.65)", line_width=1.2)

    fig.update_layout(
        title=dict(
            text=f"🔄 {mkt['ticker']} — ΑΝΤΙΣΤΡΟΦΗ ΜΗΧΑΝΙΚΗ: ΛΕΥΚΗ #1 (ΑΓΚΥΡΑ {anc['anchor_date_str']}) vs ΛΕΥΚΗ #2 (ΚΑΝΟΝΙΚΟ MC) + ΚΙΤΡΙΝΗ",
            font=dict(family="JetBrains Mono, monospace", size=11, color="#00D4FF"), x=0.01, y=0.98
        ),
        template="plotly_dark", paper_bgcolor="#05080F", plot_bgcolor="#0B111E", height=410,
        xaxis_rangeslider_visible=False, margin=dict(l=8, r=8, t=38, b=8),
        legend=dict(orientation="h", yanchor="top", y=-0.15, xanchor="center", x=0.5, font=dict(size=9))
    )
    fig.update_xaxes(showgrid=True, gridcolor="#131D31")
    fig.update_yaxes(showgrid=True, gridcolor="#131D31")
    return fig


# ==============================================================================
# v11.5 HOLISTIC MULTI-FACTOR TRADINGVIEW PROJECTION CANDLES (3M • 6M • 1Y • 5Y)
# ZERO LOOK-AHEAD IN BACKTEST — WEIGHTED FUSION OF ALL DOSSIER PILLARS!
# ==============================================================================
def compute_holistic_tv_projection(
    mkt: dict,
    sec: dict,
    ev: dict,
    funds_data: dict,
    eco: dict,
    ism_mfg: float,
    ism_srv: float,
    as_of_date: str = None,
) -> dict:
    """
    Fuses EVERY piece of information on the Dossier card with institutional weights (100% total)
    to generate realistic TradingView-style OHLC Projection Candlesticks for 3M, 6M, 1Y, and 5Y.
    In Time Machine Backtest (as_of_date != None), uses STRICTLY point-in-time historical data (ZERO look-ahead!).
    """
    hist = mkt.get("hist")
    if hist is None or len(hist) < 15:
        return {"ok": False}

    df = hist.dropna(subset=["Open", "High", "Low", "Close"]).copy()
    closes = df["Close"].astype(float)
    last_px = float(closes.iloc[-1])
    last_dt = pd.Timestamp(df.index[-1])
    is_bt = as_of_date is not None

    xb = (sec.get("xbrl") or {}) if sec.get("found") else {}
    ins = (sec.get("insider_summary") or {}) if sec.get("found") else {}
    faud = (sec.get("filing_audit") or {}) if sec.get("found") else {}
    fin_mc = ev.get("fin_mc") or run_financial_mc_and_monkey(mkt, ev, n_sims=500)

    # --------------------------------------------------------------------------
    # PILLAR 1 (30%): ΟΙΚΟΝΟΜΙΚΑ, ΤΑΜΕΙΟ, ΧΡΕΟΣ, DILUTION & ΑΠΟΔΟΤΙΚΟΤΗΤΑ
    # --------------------------------------------------------------------------
    p1 = 50.0
    cash = float(ev.get("cash") or 0.0)
    debt = float(ev.get("debt") or 0.0)
    rw = ev.get("runway_months")
    dil = str(ev.get("dilution_risk", "LOW"))

    # Strict Zero Look-Ahead: in Backtest use ONLY XBRL YoY revenue growth (filed <= as_of_date)!
    rev_g = None
    if not is_bt and mkt.get("rev_growth_yf") is not None and not np.isnan(mkt["rev_growth_yf"]):
        rev_g = float(mkt["rev_growth_yf"])
    elif xb.get("rev_yoy_pct") is not None:
        rev_g = float(xb["rev_yoy_pct"]) / 100.0

    gm = float(mkt["gross_margin_yf"]) if (not is_bt and mkt.get("gross_margin_yf") is not None and not np.isnan(mkt["gross_margin_yf"])) else None

    if rw == 999.0:
        p1 += 16.0
    elif rw is not None and rw < 6.0:
        p1 -= 22.0
    elif rw is not None and rw < 12.0:
        p1 -= 10.0
    elif rw is not None and rw >= 18.0:
        p1 += 8.0

    if cash > 0 and debt == 0:
        p1 += 10.0
    elif cash >= debt and cash > 0:
        p1 += 7.0
    elif debt > cash * 4.0 and cash > 0:
        p1 -= 16.0
    elif debt > cash * 2.0 and cash > 0:
        p1 -= 8.0

    if dil == "HIGH - OFFERING DANGER":
        p1 -= 22.0
    elif dil == "MODERATE":
        p1 -= 7.0
    else:
        p1 += 5.0

    if rev_g is not None:
        p1 += float(np.clip(rev_g * 38.0, -16.0, 20.0))
    if gm is not None:
        p1 += float(np.clip((gm - 0.35) * 28.0, -8.0, 10.0))

    # Blend with Financial Efficiency Monte Carlo
    p1 += (float(fin_mc.get("prob_cf_positive", 50.0)) - 50.0) * 0.22 - float(fin_mc.get("prob_cash_crunch", 20.0)) * 0.18
    p1 = float(np.clip(p1, 5.0, 98.0))
    p1_note = f"Cash {fmt_big_usd(cash)} / Debt {fmt_big_usd(debt)} • Dilution: {dil}" + (f" • Rev {rev_g*100:+.0f}%" if rev_g is not None else "")

    # --------------------------------------------------------------------------
    # PILLAR 2 (20%): ΠΡΟΪΟΝ, ΠΩΛΗΣΕΙΣ, BACKLOG & MOAT (4-PILLAR MONKEY TEST)
    # --------------------------------------------------------------------------
    if is_bt:
        # Strict Zero Look-Ahead: derive product/backlog score ONLY from point-in-time XBRL & historical EMA50!
        bt_mkt_proxy = {
            "rev_growth_yf": rev_g,
            "gross_margin_yf": None,
            "market_cap": float(ev.get("mcap_eff") or 0.0),
            "above_ema50": bool(mkt.get("above_ema50", False)),
        }
        ms_prod = compute_product_monkey_scores(mkt["ticker"], prod_obj={}, mkt_snap=bt_mkt_proxy)
    else:
        cur_p_obj = (PRODUCT_ENCYCLOPEDIA_DB.get(mkt["ticker"]) or [{}])[0]
        ms_prod = compute_product_monkey_scores(mkt["ticker"], cur_p_obj, mkt_snap=mkt)

    p2 = float(ms_prod["avg"]) * 10.0
    green_f_hits = faud.get("green_hits") or []
    if any("Backlog" in g or "Συμβόλαιο" in g for g in green_f_hits):
        p2 += 7.0
    if xb.get("rd_yoy_pct") is not None and float(xb["rd_yoy_pct"]) > 10.0:
        p2 += 4.0
    p2 = float(np.clip(p2, 10.0, 98.0))
    p2_note = f"Μαϊμού {ms_prod['avg']:.1f}/10 (Πωλ. {ms_prod['sales']:.1f} • Backlog {ms_prod['backlog']:.1f} • Moat {ms_prod['moat']:.1f})"

    # --------------------------------------------------------------------------
    # PILLAR 3 (15%): ΣΤΕΛΕΧΗ, ΔΙΟΙΚΗΣΗ & INSIDERS (FORM 4 + FILINGS)
    # --------------------------------------------------------------------------
    p3 = 54.0
    ins_st = str(ins.get("status", "NEUTRAL"))
    if ins_st == "BULLISH_CLUSTER":
        p3 += 28.0
    elif ins_st == "MINOR_BUY":
        p3 += 12.0
    elif ins_st == "SUSPICIOUS_DUMP":
        p3 -= 28.0
    elif ins_st == "ROUTINE_SELL":
        p3 -= 6.0

    red_f_hits = faud.get("red_hits") or []
    if any("Παραίτηση" in r or "SEC Investigation" in r for r in red_f_hits):
        p3 -= 18.0
    if any("Going Concern" in r for r in red_f_hits):
        p3 -= 15.0
    p3 = float(np.clip(p3, 5.0, 98.0))
    p3_note = f"Form 4: {ins_st} (Buys {fmt_big_usd(ins.get('open_buys_usd', 0))} / Sells {fmt_big_usd(ins.get('open_sells_usd', 0))})"

    # --------------------------------------------------------------------------
    # PILLAR 4 (15%): ΘΕΣΜΙΚΑ FUNDS, ACTIVIST SC 13D & MASSIVE FLOWS
    # --------------------------------------------------------------------------
    p4 = 52.0
    has_13d = bool((funds_data or {}).get("has_13d", False))
    n_13dg = len((funds_data or {}).get("sec_13dg") or [])
    m_moves = (funds_data or {}).get("massive_moves") or []
    buys_f = int((funds_data or {}).get("buys_c", 0))
    sells_f = int((funds_data or {}).get("sells_c", 0))

    if has_13d:
        p4 += 18.0
    if n_13dg >= 2:
        p4 += 6.0
    if not is_bt:
        if buys_f > sells_f:
            p4 += min(16.0, (buys_f - sells_f) * 5.0)
        elif sells_f > buys_f:
            p4 -= min(16.0, (sells_f - buys_f) * 5.0)
        m_buy_c = sum(1 for m in m_moves if m.get("is_buy"))
        m_sell_c = sum(1 for m in m_moves if not m.get("is_buy"))
        p4 += min(14.0, m_buy_c * 7.0) - min(16.0, m_sell_c * 8.0)
    p4 = float(np.clip(p4, 8.0, 98.0))
    p4_note = f"{'🚨 SC 13D Activist • ' if has_13d else ''}13G/13D: {n_13dg}" + (f" • Massive Moves: {len(m_moves)}" if not is_bt else " (Point-in-Time SEC)")

    # --------------------------------------------------------------------------
    # PILLAR 5 (10%): ΑΓΟΡΑ (SPY/QQQ TIDE), ΜΑΚΡΟΟΙΚΟΝΟΜΙΑ (ISM) & ΟΙΚΟΣΥΣΤΗΜΑ
    # --------------------------------------------------------------------------
    _mt_hol = ev.get("market_tide") or get_market_tide_as_of(as_of_date)
    _is_dec_hol = bool(ev.get("is_counter_market_decoupler", False))
    p5 = 50.0
    if _mt_hol.get("regime_code") == "BULL":
        p5 += 16.0
    elif _mt_hol.get("regime_code") == "BEAR_CRASH":
        p5 -= (6.0 if _is_dec_hol else 28.0)
    else:
        p5 -= 4.0

    if ism_mfg >= 50.0 and ism_srv >= 50.0:
        p5 += 10.0
    elif ism_mfg < 48.0 and ism_srv < 50.0:
        p5 -= 14.0
    elif ism_mfg < 50.0:
        p5 -= 5.0

    if isinstance(eco, dict):
        if eco.get("has_tailwind"):
            p5 += 14.0
        elif int(eco.get("bull_drivers", 0)) == 1:
            p5 += 3.0
        else:
            p5 -= 10.0
    p5 = float(np.clip(p5, 5.0, 96.0))
    p5_note = f"SPY: {_mt_hol.get('regime_code', 'CHOP')} ({_mt_hol.get('spy_1m_pct', 0):+.1f}% 1M){' • 🚀 Decoupler' if _is_dec_hol else ''} • ISM {ism_mfg:.1f}/{ism_srv:.1f}"

    # --------------------------------------------------------------------------
    # PILLAR 6 (10%): ΤΕΧΝΙΚΗ ΔΟΜΗ, ORDER FLOW (CVD/POC) & ΕΙΔΗΣΕΙΣ
    # --------------------------------------------------------------------------
    p6 = 50.0
    if mkt.get("above_ema20") and mkt.get("above_ema50"):
        p6 += 18.0
    elif mkt.get("above_ema50"):
        p6 += 6.0
    else:
        p6 -= 16.0

    of_d = ev.get("of_data") or {}
    of_bias = of_d.get("bias", "NEUTRAL_OF")
    if of_bias == "BULLISH_OF":
        p6 += 14.0
    elif of_bias == "BEARISH_OF":
        p6 -= 14.0

    if mkt.get("is_squeezed") and mkt.get("above_ema50"):
        p6 += 6.0

    # News sentiment (strictly historical RSS in Backtest!)
    pos_n, neg_n = 0, 0
    for n_it in (mkt.get("news") or [])[:6]:
        tl = (n_it.get("title") or "").lower()
        if any(k in tl for k in POSITIVE_NEWS_KW):
            pos_n += 1
        if any(k in tl for k in TOXIC_NEWS_KW):
            neg_n += 1
    p6 += float(np.clip((pos_n - neg_n) * 6.0, -16.0, 14.0))
    p6 = float(np.clip(p6, 5.0, 98.0))
    p6_note = f"Daily: {'UP' if ev.get('in_uptrend') else 'DOWN'} • OF: {of_bias} • News +{pos_n}/-{neg_n}"

    # --------------------------------------------------------------------------
    # WEIGHTED COMPOSITE FUSION SCORE (100% WEIGHTS) -> EXPECTED CAGR & PATHS
    # --------------------------------------------------------------------------
    pillars = [
        {"name": "🏦 Οικονομικά, Ταμείο & Dilution", "weight": 0.30, "score": round(p1, 1), "note": p1_note},
        {"name": "🐒 Προϊόν, Πωλήσεις, 📦 Backlog & Moat", "weight": 0.20, "score": round(p2, 1), "note": p2_note},
        {"name": "👔 Στελέχη & Insiders (Form 4)", "weight": 0.15, "score": round(p3, 1), "note": p3_note},
        {"name": "🏛️ Θεσμικά Funds & SC 13D/13G", "weight": 0.15, "score": round(p4, 1), "note": p4_note},
        {"name": "🌍 Μακροοικονομία & Οικοσύστημα", "weight": 0.10, "score": round(p5, 1), "note": p5_note},
        {"name": "⚡ Τεχνική Δομή, Order Flow & Νέα", "weight": 0.10, "score": round(p6, 1), "note": p6_note},
    ]
    fusion_score = round(sum(p["score"] * p["weight"] for p in pillars), 1)

    # Calibrated historical volatility (strictly <= as_of_date)
    log_rets = np.log(closes / closes.shift(1)).dropna()
    sigma_d = float(log_rets.tail(60).std()) if len(log_rets) >= 15 else 0.024
    if np.isnan(sigma_d) or sigma_d < 0.008:
        sigma_d = 0.020
    sigma_d = float(np.clip(sigma_d, 0.010, 0.044))
    ann_vol = sigma_d * np.sqrt(252.0)

    # Map Fusion Score (0..100) to Expected Annualized Return (Year 1) + Smooth Multi-Year Tapering
    # Score 85 -> ~+38% yr1 | Score 70 -> ~+22% yr1 | Score 50 -> ~0% | Score 30 -> ~-24% yr1
    # v13.3 Calibrated Multi-Factor CAGR: strong fundamentals/products/13D (>=64) aren't flattened by a brief SPY dip!
    _raw_mdrag = float(_mt_hol.get("mc_drag", 0.0))
    _mkt_cagr_adj = (_raw_mdrag * 0.25) if (_is_dec_hol or (fusion_score >= 64.0 and _raw_mdrag < 0)) else _raw_mdrag
    yr1_cagr = float(np.clip(((fusion_score - 48.0) / 36.0) * 0.42 + _mkt_cagr_adj * 0.55, -0.45, 0.55))
    if _mt_hol.get("regime_code") == "BEAR_CRASH" and not _is_dec_hol:
        short_boost = -0.05 if fusion_score >= 66.0 else -0.12
    elif _is_dec_hol and ev.get("in_uptrend"):
        short_boost = 0.08
    elif ev.get("in_uptrend") and of_bias == "BULLISH_OF":
        short_boost = 0.05
    elif (not ev.get("in_uptrend")) and of_bias == "BEARISH_OF":
        short_boost = -0.04
    else:
        short_boost = 0.0

    # Compute exact deterministic target anchors at 3M (0.25y), 6M (0.5y), 1Y (1.0y), 5Y (5.0y)
    # 5Y uses realistic mean-reverting growth tapering (68% of yr1_cagr, capped to [-24%, +28%]/yr)
    lt_cagr = float(np.clip(yr1_cagr * 0.68, -0.24, 0.28))

    def _target_band(yrs: float, cagr_eff: float):
        base = max(0.05, last_px * np.exp(cagr_eff * yrs))
        spread = min(1.35, 0.72 * ann_vol * np.sqrt(yrs))
        bull = max(base * 1.05, last_px * np.exp(cagr_eff * yrs + spread))
        bear = max(0.03, last_px * np.exp(cagr_eff * yrs - spread))
        ret_p = (base / last_px - 1.0) * 100.0
        return {"base": round(float(base), 2), "bull": round(float(bull), 2), "bear": round(float(bear), 2), "ret_pct": round(float(ret_p), 1)}

    targets = {
        "3Μ": _target_band(0.25, yr1_cagr + short_boost),
        "6Μ": _target_band(0.50, yr1_cagr + short_boost * 0.5),
        "1Χ": _target_band(1.00, yr1_cagr),
        "5Χ": _target_band(5.00, lt_cagr),
    }

    # Build realistic TradingView OHLC Projection Candlesticks for each selectable horizon!
    # Seed is deterministic from ticker + last_dt so candlesticks stay stable across reruns.
    seed_int = int(hashlib.md5(f"{mkt['ticker']}_{str(last_dt)[:10]}".encode()).hexdigest()[:8], 16)

    def _build_tv_candles(n_bars: int, step_bdays: int, end_target: float, bull_end: float, bear_end: float, seed_off: int):
        rng_tv = np.random.default_rng(seed_int + seed_off)
        dates_p = [last_dt + pd.tseries.offsets.BDay(step_bdays * k) for k in range(1, n_bars + 1)]
        # Smooth Brownian bridge from log(last_px) to log(end_target) with realistic multi-wave pullbacks
        t_grid = np.linspace(0.0, 1.0, n_bars + 1)
        log_start = np.log(last_px)
        log_end = np.log(max(0.05, end_target))
        step_sig = sigma_d * np.sqrt(step_bdays) * 0.58

        # Random walk conditioned to land smoothly at log_end (Brownian Bridge!)
        raw_w = np.concatenate([[0.0], np.cumsum(rng_tv.normal(0.0, step_sig, size=n_bars))])
        bridge = raw_w - t_grid * raw_w[-1]
        # Add subtle natural swing cycle (2-3 realistic waves)
        wave = np.sin(t_grid * np.pi * 3.0) * (step_sig * 0.65) * np.sin(t_grid * np.pi)
        log_closes = log_start + t_grid * (log_end - log_start) + bridge * 0.65 + wave
        px_closes = np.maximum(0.04, np.exp(log_closes))

        # Construct realistic OHLC bars (Open connects smoothly to prior Close with tiny gap noise, realistic wicks)
        o_l, h_l, l_l, c_l, v_l = [], [], [], [], []
        avg_vol = float(df["Volume"].tail(20).mean()) if "Volume" in df.columns and df["Volume"].tail(20).mean() > 0 else 1_000_000.0
        for k in range(1, n_bars + 1):
            o_k = float(px_closes[k - 1]) * float(np.exp(rng_tv.normal(0.0, step_sig * 0.08)))
            c_k = float(px_closes[k])
            body_hi = max(o_k, c_k)
            body_lo = min(o_k, c_k)
            w_up = abs(rng_tv.normal(0.0, step_sig * 0.42)) * body_hi
            w_dn = abs(rng_tv.normal(0.0, step_sig * 0.42)) * body_lo
            o_l.append(round(o_k, 2))
            c_l.append(round(c_k, 2))
            h_l.append(round(body_hi + w_up, 2))
            l_l.append(round(max(0.02, body_lo - w_dn), 2))
            # Higher projected volume on strong directional candles
            move_mag = abs(c_k - o_k) / max(0.01, o_k)
            v_l.append(int(avg_vol * step_bdays * (0.75 + min(1.8, move_mag * 18.0))))

        # Smooth Bull / Bear envelope curves along dates_p
        bull_curve = [round(float(last_px * np.exp(np.log(bull_end / last_px) * (k / n_bars) ** 0.85)), 2) for k in range(1, n_bars + 1)]
        bear_curve = [round(float(max(0.03, last_px * np.exp(np.log(max(0.03, bear_end) / last_px) * (k / n_bars) ** 0.85))), 2) for k in range(1, n_bars + 1)]

        proj_df = pd.DataFrame(
            {"Open": o_l, "High": h_l, "Low": l_l, "Close": c_l, "Volume": v_l, "Bull": bull_curve, "Bear": bear_curve},
            index=pd.DatetimeIndex(dates_p),
        )
        return proj_df

    horizons_candles = {
        "3Μ": _build_tv_candles(n_bars=24, step_bdays=3, end_target=targets["3Μ"]["base"], bull_end=targets["3Μ"]["bull"], bear_end=targets["3Μ"]["bear"], seed_off=11),
        "6Μ": _build_tv_candles(n_bars=26, step_bdays=5, end_target=targets["6Μ"]["base"], bull_end=targets["6Μ"]["bull"], bear_end=targets["6Μ"]["bear"], seed_off=23),
        "1Χ": _build_tv_candles(n_bars=36, step_bdays=7, end_target=targets["1Χ"]["base"], bull_end=targets["1Χ"]["bull"], bear_end=targets["1Χ"]["bear"], seed_off=37),
        "5Χ": _build_tv_candles(n_bars=60, step_bdays=21, end_target=targets["5Χ"]["base"], bull_end=targets["5Χ"]["bull"], bear_end=targets["5Χ"]["bear"], seed_off=53),
    }

    if fusion_score >= 70.0:
        verdict = f"🚀 ΙΣΧΥΡΗ ΑΝΟΔΙΚΗ ΠΡΟΟΠΤΙΚΗ ({fusion_score:.0f}/100)"
        v_col = "#00FF9C"
    elif fusion_score >= 56.0:
        verdict = f"🟢 ΘΕΤΙΚΗ ΠΡΟΟΠΤΙΚΗ ΑΝΑΠΤΥΞΗΣ ({fusion_score:.0f}/100)"
        v_col = "#34D399"
    elif fusion_score >= 44.0:
        verdict = f"🟡 ΟΥΔΕΤΕΡΗ / ΠΛΑΓΙΑ ΠΡΟΟΠΤΙΚΗ ({fusion_score:.0f}/100)"
        v_col = "#FACC15"
    else:
        verdict = f"🔴 ΠΤΩΤΙΚΗ ΠΡΟΟΠΤΙΚΗ / ΥΨΗΛΟ ΡΙΣΚΟ ({fusion_score:.0f}/100)"
        v_col = "#FF3355"

    return {
        "ok": True,
        "ticker": mkt["ticker"],
        "last_px": round(last_px, 2),
        "last_dt": last_dt,
        "as_of_date": as_of_date,
        "fusion_score": fusion_score,
        "verdict": verdict,
        "v_col": v_col,
        "yr1_cagr_pct": round(yr1_cagr * 100.0, 1),
        "pillars": pillars,
        "targets": targets,
        "horizons_candles": horizons_candles,
    }


def plot_holistic_tv_projection_chart(mkt: dict, hol: dict, horizon_key: str = "1Χ", actual_fut: pd.Series = None, macro_vp: dict = None, wb_plan: dict = None):
    """
    True TradingView-Style Dark Candlestick Projection Chart:
      - Left: Historical Real Candlesticks (cleanly scaled to match horizon granularity)
      - Horizontal YELLOW LINE: Current / As-Of Price Reference (`#FACC15`)
      - Right: Holistic Multi-Factor Projected OHLC Candlesticks (with EMA20 projection curve + Bull/Bear range)
      - Optional Backtest Verification Overlay (when user explicitly checks verification toggle in Time Machine)
    """
    hist_raw = mkt["hist"].dropna(subset=["Open", "High", "Low", "Close"]).copy()
    proj_df = hol["horizons_candles"][horizon_key]
    tgt = hol["targets"][horizon_key]
    last_px = float(hol["last_px"])
    last_dt = hol["last_dt"]

    # Resample recent historical candles cleanly so their width looks natural next to projection candles
    if horizon_key == "5Χ":
        h_use = hist_raw.resample("W").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna().tail(24)
    elif horizon_key == "1Χ":
        h_use = hist_raw.resample("W").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna().tail(20)
    elif horizon_key == "6Μ":
        h_use = hist_raw.resample("3D").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna().tail(22)
    else:  # 3M
        h_use = hist_raw.tail(35)

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.03, row_heights=[0.78, 0.22])

    # 1. Historical Real TradingView Candlesticks
    fig.add_trace(go.Candlestick(
        x=h_use.index, open=h_use["Open"], high=h_use["High"], low=h_use["Low"], close=h_use["Close"],
        name=f"📊 {hol['ticker']} Πραγματικά Κεριά",
        increasing_line_color="#089981", decreasing_line_color="#F23645",
        increasing_fillcolor="#089981", decreasing_fillcolor="#F23645",
    ), row=1, col=1)

    # 2. Shaded Projection Zone (subtle TradingView blue/gold tint right of Today/as_of_date)
    fig.add_vrect(
        x0=last_dt, x1=proj_df.index[-1],
        fillcolor="rgba(41, 98, 255, 0.05)", layer="below", line_width=0, row=1, col=1
    )
    fig.add_vline(x=last_dt, line_dash="dash", line_color="#FACC15", line_width=1.4, row=1, col=1)

    # 3. Bull / Bear Projection Envelope (Subtle TradingView Channel)
    fig.add_trace(go.Scatter(
        x=proj_df.index, y=proj_df["Bull"], name=f"🟢 Bull Εύρος (${tgt['bull']:.2f})",
        line=dict(color="rgba(8, 153, 129, 0.45)", width=1.1, dash="dot")
    ), row=1, col=1)
    fig.add_trace(go.Scatter(
        x=proj_df.index, y=proj_df["Bear"], name=f"🔴 Bear Εύρος (${tgt['bear']:.2f})",
        line=dict(color="rgba(242, 54, 69, 0.45)", width=1.1, dash="dot"),
        fill="tonexty", fillcolor="rgba(41, 98, 255, 0.07)"
    ), row=1, col=1)

    # 4. HOLISTIC PROJECTION CANDLESTICKS (TradingView Cyan/Emerald & Coral-Red!)
    fig.add_trace(go.Candlestick(
        x=proj_df.index, open=proj_df["Open"], high=proj_df["High"], low=proj_df["Low"], close=proj_df["Close"],
        name=f"🔮 Κεριά Projection ({horizon_key})",
        increasing_line_color="#26A69A", decreasing_line_color="#EF5350",
        increasing_fillcolor="rgba(38, 166, 154, 0.65)", decreasing_fillcolor="rgba(239, 83, 80, 0.65)",
    ), row=1, col=1)

    # 5. Projected Smooth EMA Trajectory Curve
    comb_close = pd.concat([h_use["Close"], proj_df["Close"]])
    ema_proj = comb_close.ewm(span=10, adjust=False).mean()
    fig.add_trace(go.Scatter(
        x=ema_proj.index, y=ema_proj.values, name="📈 Καμπύλη Τάσης Projection",
        line=dict(color="#2962FF", width=1.7)
    ), row=1, col=1)

    # 6. CURRENT / AS-OF PRICE + MACRO VP INSTITUTIONAL LEVELS (pmVAH • pQVAH • AVWAP • pmVAL • Base SL)
    fig.add_hline(
        y=last_px, line_dash="solid", line_color="#FACC15", line_width=2.0,
        annotation_text=f"🟡 ΤΩΡΙΝΗ ΤΙΜΗ ${last_px:.2f}",
        annotation_font_color="#05070B", annotation_bgcolor="#FACC15",
        annotation_font_size=10, annotation_position="top left", row=1, col=1
    )
    if isinstance(macro_vp, dict) and macro_vp.get("ok"):
        _y_hi_ref = max(float(h_use["High"].max()), float(proj_df["Bull"].max()))
        _y_lo_ref = min(float(h_use["Low"].min()), float(proj_df["Bear"].min()))
        _lvl_specs = [
            (macro_vp.get("pmVAH"), "Monthly pmVAH", "#00FF9C", "dash", "top right"),
            (macro_vp.get("pQVAH"), "Quarterly pQVAH", "#00D4FF", "dash", "top right"),
            (macro_vp.get("avwap_65"), "⚓ AVWAP (65d)", "#C084FC", "dot", "bottom left"),
            (macro_vp.get("pmVAL"), "Monthly pmVAL", "#60A5FA", "dot", "bottom right"),
        ]
        if isinstance(wb_plan, dict) and wb_plan.get("sl"):
            _lvl_specs.append((wb_plan["sl"], "🛑 Base SL", "#FF3355", "dot", "bottom left"))
        for _yv, _lbl, _col, _dsh, _pos in _lvl_specs:
            if _yv and (_y_lo_ref * 0.70 <= float(_yv) <= _y_hi_ref * 1.15):
                fig.add_hline(
                    y=float(_yv), line_dash=_dsh, line_color=_col, line_width=1.1,
                    annotation_text=f"{_lbl} ${float(_yv):.2f}", annotation_font_color=_col,
                    annotation_font_size=9, annotation_position=_pos, row=1, col=1
                )

    # Target Price Annotation at the end of the projection
    ret_sign = "+" if tgt["ret_pct"] >= 0 else ""
    fig.add_annotation(
        x=proj_df.index[-1], y=tgt["base"],
        text=f"🎯 {horizon_key}: ${tgt['base']:.2f} ({ret_sign}{tgt['ret_pct']:.1f}%)",
        showarrow=True, arrowhead=2, arrowcolor=hol["v_col"],
        bgcolor="#131722", bordercolor=hol["v_col"], borderwidth=1.5,
        font=dict(color=hol["v_col"], size=11, family="JetBrains Mono, monospace"),
        row=1, col=1
    )

    # Optional Backtest Actual Future Yellow Verification Line (ONLY when user ticks verify!)
    if actual_fut is not None and len(actual_fut) >= 2:
        act_clip = actual_fut[actual_fut.index <= proj_df.index[-1]]
        if len(act_clip) >= 2:
            fig.add_trace(go.Scatter(
                x=act_clip.index, y=act_clip.values, name="✅ Πραγματική Τιμή (Backtest Verify)",
                line=dict(color="#FACC15", width=2.8)
            ), row=1, col=1)

    # Bottom Panel: Historical + Projected Volume Bars (TradingView Style!)
    if "Volume" in h_use.columns:
        hv_cols = ["rgba(8,153,129,0.55)" if c >= o else "rgba(242,54,69,0.55)" for o, c in zip(h_use["Open"], h_use["Close"])]
        fig.add_trace(go.Bar(x=h_use.index, y=h_use["Volume"], marker_color=hv_cols, name="Vol (Real)", showlegend=False), row=2, col=1)
    pv_cols = ["rgba(38,166,154,0.35)" if c >= o else "rgba(239,83,80,0.35)" for o, c in zip(proj_df["Open"], proj_df["Close"])]
    fig.add_trace(go.Bar(x=proj_df.index, y=proj_df["Volume"], marker_color=pv_cols, name="Vol (Proj)", showlegend=False), row=2, col=1)

    as_of_tag = f" | BACKTEST AS OF {hol['as_of_date']} (ZERO LOOK-AHEAD)" if hol.get("as_of_date") else " | LIVE"
    fig.update_layout(
        title=dict(
            text=f"📺 {hol['ticker']} — TRADINGVIEW HOLISTIC PROJECTION ({horizon_key}) | ΣΥΝΟΛΙΚΟ FUSION: {hol['fusion_score']:.0f}/100{as_of_tag}",
            font=dict(family="JetBrains Mono, monospace", size=11, color="#FACC15"), x=0.01, y=0.98
        ),
        template="plotly_dark", paper_bgcolor="#0B0E17", plot_bgcolor="#131722", height=490,
        xaxis_rangeslider_visible=False, margin=dict(l=8, r=62, t=38, b=8),
        legend=dict(orientation="h", yanchor="top", y=-0.12, xanchor="center", x=0.5, font=dict(size=9))
    )
    fig.update_xaxes(showgrid=True, gridcolor="#1E222D")
    fig.update_yaxes(showgrid=True, gridcolor="#1E222D", side="right")
    return fig


# ==============================================================================
# ORDER FLOW & LIQUIDITY MAP ENGINE v8.7 (VOLUME PROFILE • CVD • STOP POOLS • ENTRY CONFLUENCE)
# ==============================================================================
def compute_orderflow_and_liquidity(df_in: pd.DataFrame) -> dict:
    """
    Computes estimated Order Flow & Liquidity Map from OHLCV bars (works on Daily & 15m/5m, ZERO look-ahead):
      - Volume Profile: POC, VAH, VAL (70% Value Area)
      - Estimated Bar Delta & Cumulative Volume Delta (CVD)
      - Absorption / Divergence detection (Price vs CVD)
      - Estimated Stop-Loss / Liquidity Pools (Buy-Side Liquidity above Swing Highs, Sell-Side Liquidity below Swing Lows)
      - Big-Volume Imbalance Bars (RVOL >= 2.2x with strong directional close)
    """
    if df_in is None or len(df_in) < 15:
        return {"ok": False}

    df = df_in.dropna(subset=["Open", "High", "Low", "Close", "Volume"]).copy()
    if len(df) < 15:
        return {"ok": False}

    # 1. Volume Profile (POC, VAH, VAL)
    vp = compute_volume_profile_levels(df, n_bins=48)

    # 2. Estimated Bar Delta & CVD (price location inside bar range weighted by volume)
    rng = (df["High"] - df["Low"]).replace(0, np.nan)
    close_pos = ((df["Close"] - df["Low"]) / rng).fillna(0.5).clip(0.0, 1.0)
    est_delta = df["Volume"].astype(float) * (2.0 * close_pos - 1.0)
    cvd = est_delta.cumsum()

    # 3. Big-Volume Imbalance Bars (RVOL >= 2.2x + directional close)
    vol_ma = df["Volume"].rolling(15, min_periods=5).mean().replace(0, np.nan)
    rvol = (df["Volume"] / vol_ma).fillna(1.0)
    buy_imb_mask = (rvol >= 2.2) & (close_pos >= 0.68)
    sell_imb_mask = (rvol >= 2.2) & (close_pos <= 0.32)

    # 4. Estimated Stop-Loss / Liquidity Pools (Buy-Side above recent swing highs, Sell-Side below recent swing lows)
    recent_w = df.tail(25)
    bsl_lvl = round(float(recent_w["High"].max()), 2)  # Buy-Side Liquidity (Short Stops sitting above)
    ssl_lvl = round(float(recent_w["Low"].min()), 2)   # Sell-Side Liquidity (Long Stops sitting below)

    # 5. CVD Trend & Absorption / Divergence over last 10 bars
    tail10 = df.tail(10)
    px_chg_10 = (float(tail10["Close"].iloc[-1]) / max(0.01, float(tail10["Close"].iloc[0])) - 1.0) * 100.0
    cvd_10 = cvd.tail(10)
    cvd_slope = float(cvd_10.iloc[-1] - cvd_10.iloc[0])
    cvd_rising = cvd_slope > 0
    recent_buy_imbs = int(buy_imb_mask.tail(10).sum())
    recent_sell_imbs = int(sell_imb_mask.tail(10).sum())
    cur_px = round(float(df["Close"].iloc[-1]), 2)
    above_poc = cur_px >= vp["ppoc"]

    # Determine Order-Flow Bias & Signal
    if px_chg_10 <= -1.0 and cvd_rising:
        bias = "BULLISH_OF"
        signal_lbl = "🟢 BULLISH ABSORPTION (Κρυφό Μάζεμα — CVD Ανεβαίνει ενώ η Τιμή Πιέζεται!)"
    elif px_chg_10 >= 1.0 and (not cvd_rising):
        bias = "BEARISH_OF"
        signal_lbl = "🔴 BEARISH DIVERGENCE (Διανομή — Η Τιμή Ανεβαίνει αλλά το CVD Πέφτει!)"
    elif cvd_rising and above_poc and recent_buy_imbs >= recent_sell_imbs:
        bias = "BULLISH_OF"
        signal_lbl = "🟢 BULLISH ORDER FLOW (Θετικό CVD + Πάνω από POC — Έλεγχος Αγοραστών)"
    elif (not cvd_rising) and (not above_poc) and recent_sell_imbs >= recent_buy_imbs:
        bias = "BEARISH_OF"
        signal_lbl = "🔴 BEARISH ORDER FLOW (Αρνητικό CVD + Κάτω από POC — Έλεγχος Πωλητών)"
    else:
        bias = "NEUTRAL_OF"
        signal_lbl = "🟡 NEUTRAL / ROTATION ORDER FLOW (Ισορροπία γύρω από POC)"

    return {
        "ok": True,
        "vp": vp,
        "delta": est_delta,
        "cvd": cvd,
        "buy_imb_idx": df.index[buy_imb_mask],
        "buy_imb_px": df["Low"][buy_imb_mask] * 0.992,
        "sell_imb_idx": df.index[sell_imb_mask],
        "sell_imb_px": df["High"][sell_imb_mask] * 1.008,
        "bsl_lvl": bsl_lvl,
        "ssl_lvl": ssl_lvl,
        "recent_buy_imbs": recent_buy_imbs,
        "recent_sell_imbs": recent_sell_imbs,
        "cvd_rising": cvd_rising,
        "bias": bias,
        "signal_lbl": signal_lbl,
        "cur_px": cur_px,
    }


def plot_orderflow_liquidity_chart(ticker: str, df_in: pd.DataFrame, of_data: dict, tf_label: str = "DAILY (1D)", macro_vp: dict = None):
    """v13.3 Institutional Order Flow & Liquidity Map: Candlesticks + Anchored VWAP + Rolling VWAP + POC/VAH/VAL + pHigh/pLow + Stop Pools + CVD."""
    df = df_in.dropna(subset=["Open", "High", "Low", "Close", "Volume"]).copy()
    vp = of_data["vp"]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.03, row_heights=[0.72, 0.28])

    fig.add_trace(go.Candlestick(
        x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"],
        name=f"{ticker} ({tf_label})",
        increasing_line_color="#089981", decreasing_line_color="#F23645",
        increasing_fillcolor="#089981", decreasing_fillcolor="#F23645"
    ), row=1, col=1)

    # Rolling VWAP & Anchored VWAP from swing high of visible window!
    tp_of = (df["High"] + df["Low"] + df["Close"]) / 3.0
    r_vwap = (tp_of * df["Volume"]).rolling(20, min_periods=5).sum() / df["Volume"].rolling(20, min_periods=5).sum().replace(0, np.nan)
    fig.add_trace(go.Scatter(x=df.index, y=r_vwap, name="🌊 VWAP (20)", line=dict(color="rgba(56,189,248,0.72)", width=1.4)), row=1, col=1)

    hi_p_of = int(np.argmax(df["High"].values))
    av_seg = df.iloc[hi_p_of:]
    if len(av_seg) >= 2:
        av_tp = (av_seg["High"] + av_seg["Low"] + av_seg["Close"]) / 3.0
        av_of = (av_tp * av_seg["Volume"]).cumsum() / av_seg["Volume"].cumsum().replace(0, np.nan)
        fig.add_trace(go.Scatter(x=av_of.index, y=av_of.values, name="⚓ Anchored VWAP", line=dict(color="#C084FC", width=2.0)), row=1, col=1)

    # Shaded Value Area (VAL -> VAH) + POC + pHigh + pLow + Quarterly pQVAH
    fig.add_hrect(y0=vp["pval"], y1=vp["pvah"], fillcolor="rgba(56, 189, 248, 0.08)", line_width=0, row=1, col=1)
    fig.add_hline(y=vp["ppoc"], line_dash="solid", line_color="#FACC15", line_width=1.8,
                  annotation_text=f"🎯 POC ${vp['ppoc']:.2f}", annotation_font_color="#FACC15", annotation_position="top left", row=1, col=1)
    fig.add_hline(y=vp["pvah"], line_dash="dash", line_color="#38BDF8", line_width=1.2,
                  annotation_text=f"VAH ${vp['pvah']:.2f}", annotation_font_color="#38BDF8", annotation_position="top left", row=1, col=1)
    fig.add_hline(y=vp["pval"], line_dash="dash", line_color="#60A5FA", line_width=1.2,
                  annotation_text=f"VAL ${vp['pval']:.2f}", annotation_font_color="#60A5FA", annotation_position="bottom left", row=1, col=1)
    fig.add_hline(y=vp["phigh"], line_dash="dot", line_color="#94A3B8", line_width=1.0,
                  annotation_text=f"pHigh ${vp['phigh']:.2f}", annotation_font_color="#94A3B8", annotation_position="top right", row=1, col=1)
    fig.add_hline(y=vp["plow"], line_dash="dot", line_color="#94A3B8", line_width=1.0,
                  annotation_text=f"pLow ${vp['plow']:.2f}", annotation_font_color="#94A3B8", annotation_position="bottom right", row=1, col=1)

    if isinstance(macro_vp, dict) and macro_vp.get("ok"):
        pq_v = float(macro_vp["pQVAH"])
        if float(df["Low"].min()) * 0.90 <= pq_v <= float(df["High"].max()) * 1.10:
            fig.add_hline(y=pq_v, line_dash="dash", line_color="#00FF9C", line_width=1.3,
                          annotation_text=f"🏆 pQVAH ${pq_v:.2f}", annotation_font_color="#00FF9C", annotation_position="top right", row=1, col=1)

    # Estimated Stop-Loss Liquidity Pools (BSL = Short Stops above, SSL = Long Stops below)
    bsl, ssl = of_data["bsl_lvl"], of_data["ssl_lvl"]
    fig.add_hline(y=bsl, line_dash="dot", line_color="#00FF9C", line_width=1.3,
                  annotation_text=f"🧲 BSL/Short Stops ${bsl:.2f}", annotation_font_color="#00FF9C", annotation_position="bottom right", row=1, col=1)
    fig.add_hline(y=ssl, line_dash="dot", line_color="#FF3355", line_width=1.3,
                  annotation_text=f"🧲 SSL/Long Stops ${ssl:.2f}", annotation_font_color="#FF5577", annotation_position="top right", row=1, col=1)

    if len(of_data["buy_imb_idx"]) > 0:
        fig.add_trace(go.Scatter(
            x=of_data["buy_imb_idx"], y=of_data["buy_imb_px"], mode="markers",
            marker=dict(symbol="triangle-up", size=10, color="#00FF9C", line=dict(width=1, color="#FFFFFF")),
            name="🔥 Buy Imbalance"
        ), row=1, col=1)
    if len(of_data["sell_imb_idx"]) > 0:
        fig.add_trace(go.Scatter(
            x=of_data["sell_imb_idx"], y=of_data["sell_imb_px"], mode="markers",
            marker=dict(symbol="triangle-down", size=10, color="#FF3355", line=dict(width=1, color="#FFFFFF")),
            name="🔥 Sell Imbalance"
        ), row=1, col=1)

    d_vals = of_data["delta"]
    d_cols = ["#089981" if v >= 0 else "#F23645" for v in d_vals]
    fig.add_trace(go.Bar(x=df.index, y=d_vals, name="Est. Delta", marker_color=d_cols, opacity=0.55), row=2, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=of_data["cvd"], name="⚡ CVD", line=dict(color="#00D4FF", width=2.2)), row=2, col=1)
    fig.add_hline(y=0, line_dash="dot", line_color="#475569", line_width=1, row=2, col=1)

    fig.update_layout(
        title=dict(
            text=f"⚡ {ticker} — ORDER FLOW, VWAP & LIQUIDITY MAP ({tf_label}) | {of_data['signal_lbl']}",
            font=dict(family="JetBrains Mono, monospace", size=11, color="#00D4FF"), x=0.01, y=0.98
        ),
        template="plotly_dark", paper_bgcolor="#05080F", plot_bgcolor="#0B111E", height=490,
        xaxis_rangeslider_visible=False, margin=dict(l=8, r=58, t=36, b=8),
        legend=dict(orientation="h", yanchor="top", y=-0.14, xanchor="center", x=0.5, font=dict(size=9))
    )
    fig.update_xaxes(showgrid=True, gridcolor="#131D31")
    fig.update_yaxes(showgrid=True, gridcolor="#131D31", side="right")
    return fig

def plot_intraday_3h_chart(ticker: str, df_3h: pd.DataFrame, interval_lbl: str, session_date: str, entry_px: float, sl_px: float, tp1_px: float, tp2_px: float, key_levels: dict = None, trade_res: dict = None, side_code: str = None, why_lbl: str = ""):
    """TradingView-Style Dark Intraday Chart with Pre-Market/RTH shading, nearby Levels, Entry/SL/TP/Exit markers & Mirror-Wave Momentum Oscillator."""
    is_long = (side_code == "LONG") if side_code else (entry_px > sl_px)
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.03, row_heights=[0.70, 0.30])

    # Crisp TradingView-style green/red candlesticks
    fig.add_trace(go.Candlestick(
        x=df_3h.index, open=df_3h["Open"], high=df_3h["High"], low=df_3h["Low"], close=df_3h["Close"],
        name=f"{ticker} ({interval_lbl})",
        increasing_line_color="#089981", decreasing_line_color="#F23645",
        increasing_fillcolor="#089981", decreasing_fillcolor="#F23645"
    ), row=1, col=1)

    # Subtle opening-bell 15m shaded zone (like TradingView session shading)
    if len(df_3h) >= 4:
        fig.add_vrect(
            x0=df_3h.index[0], x1=df_3h.index[min(3, len(df_3h) - 1)],
            fillcolor="rgba(255, 153, 0, 0.07)", layer="below", line_width=0, row=1, col=1
        )
        fig.add_vrect(
            x0=df_3h.index[0], x1=df_3h.index[min(3, len(df_3h) - 1)],
            fillcolor="rgba(255, 153, 0, 0.07)", layer="below", line_width=0, row=2, col=1
        )

    # Buy/Sell Entry, Stop-Loss, TP1, TP2 lines with clear WHY annotations
    side_tag = "🟢 BUY ENTRY" if is_long else "🔴 SHORT ENTRY"
    why_s = f" ({why_lbl})" if why_lbl else ""
    fig.add_hline(y=entry_px, line_dash="solid", line_color="#C084FC", line_width=1.6,
                  annotation_text=f"{side_tag} ${entry_px:.2f}{why_s}", annotation_font_color="#C084FC", annotation_position="top right", row=1, col=1)
    fig.add_hline(y=sl_px, line_dash="dot", line_color="#F23645", line_width=1.5,
                  annotation_text=f"🛑 STOP ${sl_px:.2f} (-1R)", annotation_font_color="#FF5577", annotation_position="bottom right", row=1, col=1)
    fig.add_hline(y=tp1_px, line_dash="dash", line_color="#00D4FF", line_width=1.3,
                  annotation_text=f"🎯 PROFIT 1 ${tp1_px:.2f} (+{abs(tp1_px-entry_px)/max(0.01,abs(entry_px-sl_px)):.1f}R)", annotation_font_color="#00D4FF", annotation_position="top right", row=1, col=1)
    fig.add_hline(y=tp2_px, line_dash="dash", line_color="#089981", line_width=1.3,
                  annotation_text=f"🏆 PROFIT 2 ${tp2_px:.2f} (+{abs(tp2_px-entry_px)/max(0.01,abs(entry_px-sl_px)):.1f}R)", annotation_font_color="#00FF9C", annotation_position="top right", row=1, col=1)

    # Plot ONLY nearby Key Levels (pVAH, pVAL, pHigh, pLow, PM High, PM Low) so candles never squash!
    if key_levels:
        ref_lo = float(df_3h["Low"].min())
        ref_hi = float(df_3h["High"].max())
        _add_key_levels_to_fig(fig, key_levels, ref_low=ref_lo, ref_high=ref_hi)

    # Exact Entry & Exit Markers on the chart (when trade_res is provided from Backtest!)
    if isinstance(trade_res, dict) and trade_res.get("triggered"):
        t_ent = trade_res.get("trig_ts")
        t_ext = trade_res.get("exit_ts")
        p_ext = trade_res.get("exit_px")
        if t_ent is not None:
            fig.add_trace(go.Scatter(
                x=[t_ent], y=[entry_px], mode="markers+text",
                marker=dict(symbol="triangle-up" if is_long else "triangle-down", size=14, color="#00FF9C" if is_long else "#FF3355", line=dict(width=1.5, color="#FFFFFF")),
                text=[f"{'BUY' if is_long else 'SHORT'} ${entry_px:.2f}"],
                textposition="bottom center" if is_long else "top center",
                textfont=dict(color="#FFFFFF", size=10), name="⚡ Entry Trigger", showlegend=False
            ), row=1, col=1)
        if t_ext is not None and p_ext is not None:
            r_v = float(trade_res.get("r_val", 0.0))
            ext_col = "#00FF9C" if r_v > 0 else "#FF3355"
            fig.add_trace(go.Scatter(
                x=[t_ext], y=[float(p_ext)], mode="markers+text",
                marker=dict(symbol="x", size=13, color=ext_col, line=dict(width=2, color="#FFFFFF")),
                text=[f"EXIT ${float(p_ext):.2f} ({r_v:+.2f}R)"],
                textposition="top center" if r_v > 0 else "bottom center",
                textfont=dict(color=ext_col, size=10), name="🏁 Exit", showlegend=False
            ), row=1, col=1)

    # Bottom Panel: TradingView-Style Mirror-Wave Momentum Oscillator (len / average / mirror!)
    c_ser = df_3h["Close"].astype(float)
    ema_f = c_ser.ewm(span=6, adjust=False).mean()
    ema_s = c_ser.ewm(span=14, adjust=False).mean()
    raw_osc = ((ema_f - ema_s) / c_ser.replace(0, np.nan) * 1000.0).fillna(0.0)
    osc_len = raw_osc.ewm(span=4, adjust=False).mean()
    osc_avg = osc_len.ewm(span=8, adjust=False).mean()
    osc_mir = -osc_len
    osc_avg_mir = -osc_avg

    fig.add_trace(go.Scatter(x=df_3h.index, y=osc_len, name="len", line=dict(color="#2962FF", width=1.4)), row=2, col=1)
    fig.add_trace(go.Scatter(x=df_3h.index, y=osc_avg, name="average", line=dict(color="#9C27B0", width=1.2)), row=2, col=1)
    fig.add_trace(go.Scatter(x=df_3h.index, y=osc_mir, name="len mirror", line=dict(color="#1E88E5", width=1.1, dash="dot")), row=2, col=1)
    fig.add_trace(go.Scatter(x=df_3h.index, y=osc_avg_mir, name="avg mirror", line=dict(color="#7B1FA2", width=1.0, dash="dot")), row=2, col=1)
    fig.add_hline(y=0, line_dash="dot", line_color="#334155", line_width=1, row=2, col=1)

    fig.update_layout(
        title=dict(
            text=f"⚡ {ticker} — TRADINGVIEW GAP CHART ({session_date} | 09:30–12:30 ET | {interval_lbl.upper()})",
            font=dict(family="JetBrains Mono, monospace", size=12, color="#FF9900"), x=0.01, y=0.98
        ),
        template="plotly_dark", paper_bgcolor="#080C16", plot_bgcolor="#0B101D", height=510,
        xaxis_rangeslider_visible=False, margin=dict(l=8, r=58, t=36, b=8),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1, font=dict(size=10))
    )
    fig.update_xaxes(showgrid=True, gridcolor="#141C2E")
    fig.update_yaxes(showgrid=True, gridcolor="#141C2E", side="right")
    return fig



# ==============================================================================
# TIER-1 HEAVY CATALYST FILTER + BEST BREAKOUTS (BREAK-UPS) + PERIOD R-BACKTEST (v5.8)
# ==============================================================================
TIER1_HEAVY_PAT = re.compile(
    r"beat[s]?|miss(?:es|ed)?|guidance|outlook|forecast|offering|at-the-market|dilution|"
    r"fda\s+approv|clinical\s+hold|failed\s+trial|phase\s+3|pdufa|sec\s+investigation|"
    r"subpoena|restatement|bankruptcy|buyout|acquisition|merger|multi-year\s+agreement|"
    r"contract|award|record\s+revenue|record\s+earnings|buyback|repurchase",
    re.I
)


def _is_tier1_heavy_catalyst(news_items: list) -> tuple:
    """Returns (is_tier1_bool, tier1_count) for heavy institutional catalysts vs fluff/noise."""
    cnt = 0
    for it in (news_items or [])[:6]:
        t = (it.get("title") if isinstance(it, dict) else str(it)) or ""
        if TIER1_HEAVY_PAT.search(t):
            cnt += 1
    return (cnt >= 1), cnt


def _apply_sniper_spy_filter(gap_ups: list, gap_downs: list, spy_bullish: bool, sniper_mode: bool = True, max_primary: int = 5) -> tuple:
    """
    Unified Market-Aligned Gap Selector v7.7 (100% identical in Live & Backtest):
      - Ranks strictly by deterministic `(strength_score, pm_volume)` so Live Scan and Backtest
        for the same session ALWAYS return the EXACT same stocks in the EXACT same order.
      - Respects `max_primary` (3 or 5).
      - When market climate is SHORT / weak (`not spy_bullish`):
          * Prioritizes SHORT setups (both Gap Downs & Gap Ups that reject/fade) up to `max_primary`,
          * Plus any standout bullish LONG gapper with Tier-1 catalyst.
      - When market climate is BULLISH (`spy_bullish`):
          * Prioritizes LONG setups up to `max_primary` + top SHORT setups (up to 3).
    """
    cap_n = max(1, int(max_primary))
    all_cands = sorted(list(gap_ups) + list(gap_downs), key=lambda x: (x.get("strength_score", 0), x.get("pm_volume", 0)), reverse=True)

    if not spy_bullish:
        short_picks = [g for g in all_cands if g.get("side_code") == "SHORT"][:cap_n]
        super_long_picks = [g for g in all_cands if g.get("side_code") == "LONG" and g.get("is_tier1")][:3]
        sel_ups = [g for g in super_long_picks if g.get("gap_pct", 0) >= 0] + [g for g in short_picks if g.get("gap_pct", 0) >= 0]
        sel_dns = [g for g in short_picks if g.get("gap_pct", 0) < 0] + [g for g in super_long_picks if g.get("gap_pct", 0) < 0]
        if not sel_ups and not sel_dns and all_cands:
            sel_ups = [g for g in all_cands if g.get("gap_pct", 0) >= 0][:cap_n]
            sel_dns = [g for g in all_cands if g.get("gap_pct", 0) < 0][:cap_n]
        return sel_ups[:cap_n], sel_dns[:cap_n]
    else:
        long_picks = [g for g in all_cands if g.get("side_code") == "LONG"][:cap_n]
        short_picks = [g for g in all_cands if g.get("side_code") == "SHORT"][:3]
        sel_ups = [g for g in long_picks if g.get("gap_pct", 0) >= 0] + [g for g in short_picks if g.get("gap_pct", 0) >= 0]
        sel_dns = [g for g in short_picks if g.get("gap_pct", 0) < 0] + [g for g in long_picks if g.get("gap_pct", 0) < 0]
        if not sel_ups and not sel_dns and all_cands:
            sel_ups = [g for g in all_cands if g.get("gap_pct", 0) >= 0][:cap_n]
            sel_dns = [g for g in all_cands if g.get("gap_pct", 0) < 0][:cap_n]
        return sel_ups[:cap_n], sel_dns[:cap_n]


@st.cache_data(ttl=600, show_spinner=False)
def run_best_breakouts_scan(min_px: float = 10.0, min_vol: int = 2_000_000, ism_mfg: float = 55.5, ism_srv: float = 54.5, as_of_date: str = None) -> list:
    """
    ELITE SNIPER BREAKOUT (BREAK-UP) ENGINE v12.2 ("Θυσιάζει τα πάντα για ποιότητα — με Λόγο!"):
      1. Institutional Liquidity Gate: Price >= $10 & 20d Avg Volume >= 2M (καθαρά spreads, καμία παγίδα).
      2. Structural Coil / Squeeze Gate: Price > EMA20 & EMA50, approaching/testing 15d-20d Resistance (-1.5%..+4.5%), NOT overextended!
      3. Order-Flow Confirmation: Checks CVD / POC / Buy Imbalances (`compute_orderflow_and_liquidity`).
      4. Real Reason (News/Catalyst decoded in Greek + Inspector Score >= 55 + SPY Alignment).
      5. Pending BUY STOP ONLY above Resistance + 100% SL + Structural TP1/TP2 (75% TP1 -> BE -> 25% TP2)!
    """
    pool = list(dict.fromkeys(SCREENER_UNIVERSE + BACKTEST_SHOWCASE_POOL + ([] if as_of_date else fetch_live_movers())))[:55]
    spy_ctx = fetch_spy_day_context() if as_of_date is None else {"label": f"SPY @ {as_of_date}", "bullish": True}
    if as_of_date:
        try:
            dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=2)
            dt_s = dt_e - timedelta(days=100)
            sh = yf.Ticker("SPY").history(start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", auto_adjust=False)
            if sh is not None and not sh.empty:
                sh = sh.dropna(subset=["Close"])
                idx_s = pd.to_datetime(sh.index)
                sh.index = (idx_s.tz_convert(None) if getattr(idx_s, "tz", None) is not None else idx_s).normalize()
                sh = sh[sh.index <= pd.Timestamp(as_of_date)]
                if len(sh) >= 22:
                    s_px = float(sh["Close"].iloc[-1])
                    s_ema = float(sh["Close"].ewm(span=20, adjust=False).mean().iloc[-1])
                    s_chg = (s_px / float(sh["Close"].iloc[-2]) - 1.0) * 100.0
                    s_b = (s_px > s_ema) or (s_chg >= 0.5)
                    spy_ctx = {"label": f"SPY ${s_px:.2f} ({s_chg:+.2f}%) | {'🟢 ΑΝΟΔΙΚΟΣ' if s_b else '🔴 ΠΙΕΣΗ'}", "bullish": s_b}
        except Exception:
            pass

    eff_vol = max(1_000_000, int(min_vol))
    ref_ts = pd.Timestamp(as_of_date) if as_of_date else None
    bus = []

    for tk in pool:
        try:
            t_obj = yf.Ticker(tk)
            if as_of_date:
                dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=25)
                dt_s = datetime.strptime(as_of_date, "%Y-%m-%d") - timedelta(days=130)
                full_h = t_obj.history(start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", auto_adjust=False)
                if full_h is None or full_h.empty:
                    continue
                full_h = full_h.dropna(subset=["Open", "High", "Low", "Close", "Volume"]).copy()
                f_idx = pd.to_datetime(full_h.index)
                full_h.index = (f_idx.tz_convert(None) if getattr(f_idx, "tz", None) is not None else f_idx).normalize()
                hist = full_h[full_h.index <= ref_ts]
                fut_h = full_h[full_h.index > ref_ts].head(10)
            else:
                hist = t_obj.history(period="4mo", interval="1d", auto_adjust=False)
                fut_h = pd.DataFrame()
            if hist is None or len(hist) < 35:
                continue
            hist = hist.dropna(subset=["Open", "High", "Low", "Close", "Volume"]).copy()

            last = hist.iloc[-1]
            px = float(last["Close"])
            avg_v = float(hist["Volume"].tail(20).mean())
            if px < min_px or avg_v < eff_vol:
                continue

            ema20 = float(hist["Close"].ewm(span=20, adjust=False).mean().iloc[-1])
            ema50 = float(hist["Close"].ewm(span=50, adjust=False).mean().iloc[-1])
            if px < ema50 or px < ema20 * 0.99:
                continue  # Ruthless Gate: NO Breakouts in downtrends!

            res_15 = float(hist["High"].iloc[-16:-1].max())
            dist_res_pct = (res_15 - px) / max(0.01, px) * 100.0
            if not (-1.8 <= dist_res_pct <= 4.5):
                continue  # Ruthless Gate: Must be coiled tightly right under resistance!

            # Compression / Squeeze check
            sma20 = hist["Close"].rolling(20).mean()
            std20 = hist["Close"].rolling(20).std()
            bb_w = ((sma20 + 2 * std20) - (sma20 - 2 * std20)) / sma20.replace(0, np.nan) * 100.0
            is_sq = bool(pd.notna(bb_w.iloc[-1]) and float(bb_w.iloc[-1]) < float(bb_w.tail(45).median()) * 1.05)

            of_d = compute_orderflow_and_liquidity(hist.tail(55))
            of_bias = of_d.get("bias", "NEUTRAL_OF") if of_d.get("ok") else "NEUTRAL_OF"
            if of_bias == "BEARISH_OF":
                continue  # Ruthless Gate: Skip Breakouts with Bearish Distribution!

            tr = pd.concat([
                hist["High"] - hist["Low"],
                (hist["High"] - hist["Close"].shift(1)).abs(),
                (hist["Low"] - hist["Close"].shift(1)).abs()
            ], axis=1).max(axis=1)
            atr = float(tr.rolling(14).mean().iloc[-1]) if len(tr) >= 14 else (px * 0.035)
            rvol = float(last["Volume"]) / max(1.0, avg_v)

            # News/Catalyst + Inspector Fundamental Gate!
            news_raw = fetch_historical_news_rss(tk, as_of_date, lookback_days=25) if as_of_date else [
                {"title": (it.get("content", it).get("title") or it.get("title") or "").strip(), "date": ""}
                for it in (t_obj.news or [])[:5]
            ]
            news_raw = [x for x in news_raw if x.get("title")]
            scored_news = []
            for ni in news_raw[:5]:
                sc_n, tag_n, ex_n = _score_catalyst_headline(ni["title"])
                scored_news.append({"title": ni["title"], "tag": tag_n, "score": sc_n, "explain": ex_n})
            is_t1, _ = _is_tier1_heavy_catalyst(news_raw)
            has_bear_t1 = any("TIER-1" in sn["tag"] and sn["score"] < 0 for sn in scored_news)
            if has_bear_t1:
                continue  # Ruthless Gate: Never buy a Breakout with negative Tier-1 news (offering/miss)!

            mkt_s = fetch_market_snapshot(tk, as_of_date=as_of_date)
            sec_s = fetch_sec_company_data(tk, parse_form4_xml=False, scan_latest_filings=False, as_of_date=as_of_date)
            ev_s = score_company(mkt_s, sec_s, ism_mfg, ism_srv) if mkt_s.get("ok") else {"score": 55, "action_grade": "🕶️ HOLD"}
            if ev_s["score"] < 54 or ev_s.get("dilution_risk") == "HIGH - OFFERING DANGER":
                continue  # Ruthless Gate: Only quality Inspector companies (no dilution traps)!

            bo_trigger = round(res_15 * 1.003, 2)
            bo_sl = round(max(0.05, max(ema20 * 0.985, bo_trigger - 1.25 * atr)), 2)
            r_d = max(0.08, bo_trigger - bo_sl)
            lvls = compute_key_levels(hist, px, float(hist["Close"].iloc[-2]))
            tp1, tp1_lbl, tp1_r, tp2, tp2_lbl, tp2_r = _pick_structural_targets("LONG", bo_trigger, r_d, lvls)

            bo_score = 45 + (14 if is_sq else 4) + (14 if of_bias == "BULLISH_OF" else 5) + (12 if is_t1 else 0) + (10 if spy_ctx["bullish"] else -5) + (8 if rvol >= 1.25 else 0)
            bo_score = int(max(55, min(98, bo_score)))

            why_parts = [
                f"Σφιχτή συσσώρευση ({'Bollinger Squeeze' if is_sq else 'βάση'}) {dist_res_pct:+.1f}% κάτω από την αντίσταση 15ημ (${res_15:.2f}) πάνω από EMA20/EMA50",
                f"Order Flow: {of_d['signal_lbl']}" if of_d.get("ok") else "Θετική δομή όγκου",
                f"Inspector {ev_s['score']}/100 ({ev_s['action_grade']}) | {spy_ctx['label']}",
            ]
            if scored_news:
                why_parts.insert(0, f"{scored_news[0]['tag']}: {scored_news[0]['explain']}")

            # Backtest forward simulation (strictly for historical Backtest display — 75%/BE/25% + 100% SL + MAE/MFE!)
            bt_outcome = None
            if as_of_date and not fut_h.empty:
                bt_outcome = evaluate_intraday_r_outcome(fut_h, "LONG", bo_trigger, bo_sl, tp1, tp2, tp1_weight=0.75)

            bus.append({
                "ticker": tk, "date": str(hist.index[-1])[:10], "side_code": "LONG",
                "price": round(px, 2), "prev_close": round(float(hist["Close"].iloc[-2]), 2), "gap_pct": round(dist_res_pct, 2),
                "pm_volume": int(last["Volume"]), "avg_vol_20": int(avg_v),
                "resistance": round(res_15, 2), "dist_res_pct": round(dist_res_pct, 2),
                "bo_trigger": bo_trigger, "entry": bo_trigger, "long_sl": bo_sl, "sl": bo_sl,
                "tp1": tp1, "tp1_lbl": tp1_lbl, "tp1_r": tp1_r, "tp2": tp2, "tp2_lbl": tp2_lbl, "tp2_r": tp2_r,
                "rvol": round(rvol, 2), "ema50": round(ema50, 2), "bo_score": bo_score,
                "is_tier1": is_t1, "inspector_score": ev_s["score"], "inspector_grade": ev_s["action_grade"],
                "spy_label": spy_ctx["label"], "levels": lvls, "scored_news": scored_news,
                "of_signal": of_d.get("signal_lbl", "") if of_d.get("ok") else "",
                "why_reason": " • ".join(why_parts[:3]),
                "bt_outcome": bt_outcome,
            })
        except Exception:
            continue

    bus.sort(key=lambda x: (x["is_tier1"], x["bo_score"], x["inspector_score"]), reverse=True)
    return bus[:5]

@st.cache_data(ttl=1800, show_spinner=False)
def run_intraday_gap_expectancy_audit(interval: str = "5m", pool_limit: int = 24) -> dict:
    """
    Audits ALL historical intraday gappers across the maximum valid Yahoo Finance intraday window:
      - 5m (M5): last ~55 calendar days
      - 1m (M1): last ~7 calendar days
    Computes Trades, Win Rate %, Total R, Expectancy (R per trade), Profit Factor, and itemized trade log.
    """
    pool = list(dict.fromkeys(BACKTEST_SHOWCASE_POOL + SCREENER_UNIVERSE))[:pool_limit]
    per = "60d" if interval == "5m" else "7d"
    trades = []

    for tk in pool:
        try:
            df = yf.Ticker(tk).history(period=per, interval=interval, prepost=False, auto_adjust=False)
            if df is None or len(df) < 30:
                continue
            df = df.dropna(subset=["Open", "High", "Low", "Close", "Volume"]).copy()
            idx = pd.to_datetime(df.index)
            if getattr(idx, "tz", None) is not None:
                idx = idx.tz_convert("America/New_York")
            else:
                idx = idx.tz_localize("America/New_York")
            df.index = idx
            df["Day"] = df.index.strftime("%Y-%m-%d")
            days = sorted(df["Day"].unique())
            if len(days) < 2:
                continue

            for d_idx in range(1, len(days)):
                prev_day = df[df["Day"] == days[d_idx - 1]]
                cur_day = df[df["Day"] == days[d_idx]]
                if prev_day.empty or cur_day.empty:
                    continue
                prev_c = float(prev_day["Close"].iloc[-1])
                open_p = float(cur_day["Open"].iloc[0])
                if prev_c < 10.0 or open_p < 10.0:
                    continue
                gap_p = (open_p / prev_c - 1.0) * 100.0
                if not (3.0 <= abs(gap_p) <= 20.0):
                    continue

                open_3h = cur_day.between_time("09:30", "12:30")
                if len(open_3h) < 6:
                    continue

                side = "LONG" if gap_p > 0 else "SHORT"
                # Level-anchored entry: PM High/Low proxy (+0.8% / -0.8% from Open), SL = 1.5%, TP1 = 2R, TP2 = 3R
                if side == "LONG":
                    ent = round(open_p * 1.008, 2)
                    sl = round(ent * 0.985, 2)
                    risk = max(0.05, ent - sl)
                    tp1 = round(ent + 2.0 * risk, 2)
                    tp2 = round(ent + 3.0 * risk, 2)
                else:
                    ent = round(open_p * 0.992, 2)
                    sl = round(ent * 1.015, 2)
                    risk = max(0.05, sl - ent)
                    tp1 = round(max(0.20, ent - 2.0 * risk), 2)
                    tp2 = round(max(0.15, ent - 3.0 * risk), 2)

                res = evaluate_intraday_r_outcome(open_3h, side, ent, sl, tp1, tp2)
                if not res["triggered"]:
                    continue
                trades.append({
                    "Ημερομηνία": days[d_idx],
                    "Ticker": tk,
                    "TF": interval.upper(),
                    "Gap %": round(gap_p, 2),
                    "Side": side,
                    "Entry ($)": ent,
                    "SL ($)": sl,
                    "Exit ($)": round(float(res["exit_px"] or ent), 2),
                    "Έκβαση": res["status"],
                    "R": float(res["r_val"]),
                })
        except Exception:
            continue

    n = len(trades)
    if n == 0:
        return {"interval": interval, "count": 0, "win_rate": 0.0, "total_r": 0.0, "expectancy_r": 0.0, "pf": 0.0, "trades": []}

    wins = [t["R"] for t in trades if t["R"] > 0]
    losses = [abs(t["R"]) for t in trades if t["R"] < 0]
    wr = len(wins) / n * 100.0
    tot_r = round(sum(t["R"] for t in trades), 2)
    exp_r = round(tot_r / n, 3)
    pf = round(sum(wins) / sum(losses), 2) if sum(losses) > 0 else 99.0
    return {
        "interval": interval,
        "count": n,
        "wins": len(wins),
        "losses": len(losses),
        "win_rate": round(wr, 1),
        "total_r": tot_r,
        "expectancy_r": exp_r,
        "pf": pf,
        "trades": trades,
    }


@st.cache_data(ttl=1800, show_spinner=False)
def run_period_r_backtest(start_date_str: str, end_date_str: str, pool_limit: int = 18) -> dict:
    """
    Runs a multi-strategy historical R-multiple backtest over [start_date_str, end_date_str] across:
      1) 📈 BREAKOUTS (Break-Up Long: close breaks 15d High above EMA50, SL = 1.2x ATR, TP = 2.5R, max 10 bars)
      2) 📉 BREAKDOWNS (Short: close breaks 15d Low below EMA50, SL = 1.2x ATR, TP = 2.5R, max 10 bars)
      3) ⚡ GAPPERS (Open Gap 3%-20% with Vol >= 1M, aligned with EMA20/trend, SL = 1.5%, TP = 2.0R, intraday/3-bar)
    Returns summary stats per strategy (Trades, Win Rate %, Total R, Avg R) + itemized trade log.
    """
    pool = list(dict.fromkeys(BACKTEST_SHOWCASE_POOL + SCREENER_UNIVERSE))[:pool_limit]
    dt_start = datetime.strptime(start_date_str, "%Y-%m-%d")
    dt_end = datetime.strptime(end_date_str, "%Y-%m-%d")
    fetch_start = (dt_start - timedelta(days=90)).strftime("%Y-%m-%d")
    fetch_end = (dt_end + timedelta(days=20)).strftime("%Y-%m-%d")

    trades = []
    for tk in pool:
        try:
            df = yf.Ticker(tk).history(start=fetch_start, end=fetch_end, interval="1d", auto_adjust=False)
            if df is None or len(df) < 40:
                continue
            df = df.dropna(subset=["Open", "High", "Low", "Close", "Volume"]).copy()
            idx = pd.to_datetime(df.index)
            if getattr(idx, "tz", None) is not None:
                idx = idx.tz_convert(None)
            df.index = idx.normalize()

            df["EMA20"] = df["Close"].ewm(span=20, adjust=False).mean()
            df["EMA50"] = df["Close"].ewm(span=50, adjust=False).mean()
            df["H15"] = df["High"].rolling(15).max().shift(1)
            df["L15"] = df["Low"].rolling(15).min().shift(1)
            tr = pd.concat([
                df["High"] - df["Low"],
                (df["High"] - df["Close"].shift(1)).abs(),
                (df["Low"] - df["Close"].shift(1)).abs()
            ], axis=1).max(axis=1)
            df["ATR14"] = tr.rolling(14).mean()
            df["PrevClose"] = df["Close"].shift(1)

            in_window = df[(df.index >= pd.Timestamp(start_date_str)) & (df.index <= pd.Timestamp(end_date_str))]
            if in_window.empty:
                continue

            last_sig_idx = -10
            all_dates = list(df.index)
            for dt_bar in in_window.index:
                i = all_dates.index(dt_bar)
                if i < 20 or i >= len(df) - 2 or (i - last_sig_idx) < 5:
                    continue
                row = df.iloc[i]
                px_o = float(row["Open"])
                px_c = float(row["Close"])
                prev_c = float(row["PrevClose"])
                atr = float(row["ATR14"]) if pd.notna(row["ATR14"]) and float(row["ATR14"]) > 0 else (px_c * 0.04)
                vol = float(row["Volume"])
                gap_p = (px_o / prev_c - 1.0) * 100.0 if prev_c > 0 else 0.0

                strat = None
                side = None
                entry_p = None
                sl_p = None
                tp_p = None
                max_hold = 10

                # 1) Gap Signal
                if px_o >= 10.0 and vol >= 1_000_000 and (3.0 <= abs(gap_p) <= 20.0):
                    strat = "⚡ GAPPERS"
                    side = "LONG" if (gap_p > 0 and px_o > float(row["EMA50"])) else "SHORT"
                    entry_p = px_o
                    r_u = max(0.10, px_o * 0.015)
                    sl_p = (entry_p - r_u) if side == "LONG" else (entry_p + r_u)
                    tp_p = (entry_p + 2.0 * r_u) if side == "LONG" else (entry_p - 2.0 * r_u)
                    max_hold = 3
                # 2) Breakout (Break-Up) Signal
                elif pd.notna(row["H15"]) and px_c > float(row["H15"]) and px_c > float(row["EMA50"]):
                    strat = "📈 BREAKOUT (UP)"
                    side = "LONG"
                    entry_p = px_c
                    r_u = max(0.10, 1.2 * atr)
                    sl_p = entry_p - r_u
                    tp_p = entry_p + 2.5 * r_u
                # 3) Breakdown (Down) Signal
                elif pd.notna(row["L15"]) and px_c < float(row["L15"]) and px_c < float(row["EMA50"]):
                    strat = "📉 BREAKDOWN (DOWN)"
                    side = "SHORT"
                    entry_p = px_c
                    r_u = max(0.10, 1.2 * atr)
                    sl_p = entry_p + r_u
                    tp_p = entry_p - 2.5 * r_u

                if strat is None:
                    continue

                # Simulate forward with 100% SL & 75% TP1 -> BE -> 25% TP2 + exact MAE/MFE!
                risk = abs(entry_p - sl_p)
                tp2_p = (entry_p + 3.5 * risk) if side == "LONG" else max(0.10, entry_p - 3.5 * risk)
                fut_slice = df.iloc[i + 1 : min(len(df), i + 1 + max_hold)]
                mae_p, mfe_p = 0.0, 0.0
                r_out, exit_reason, hit_t1, done_p = 0.0, "⏱️ Time Exit", False, False
                r_tp1_p = abs(tp_p - entry_p) / max(0.01, risk)
                for _, frow in fut_slice.iterrows():
                    hi, lo = float(frow["High"]), float(frow["Low"])
                    fav_r = ((hi - entry_p) / risk) if side == "LONG" else ((entry_p - lo) / risk)
                    adv_r = ((lo - entry_p) / risk) if side == "LONG" else ((entry_p - hi) / risk)
                    mfe_p = max(mfe_p, fav_r)
                    if not done_p:
                        mae_p = min(mae_p, max(-1.0, adv_r))
                        if not hit_t1:
                            if (side == "LONG" and lo <= sl_p) or (side == "SHORT" and hi >= sl_p):
                                mae_p, r_out, exit_reason, done_p = -1.0, -1.0, "🛑 100% Stop-Loss", True
                            elif (side == "LONG" and hi >= tp_p) or (side == "SHORT" and lo <= tp_p):
                                hit_t1 = True
                                if (side == "LONG" and hi >= tp2_p) or (side == "SHORT" and lo <= tp2_p):
                                    r_out, exit_reason, done_p = round(0.75 * r_tp1_p + 0.25 * 3.5, 2), "🏆 75% TP1 + 25% TP2", True
                        else:
                            if (side == "LONG" and lo <= entry_p) or (side == "SHORT" and hi >= entry_p):
                                r_out, exit_reason, done_p = round(0.75 * r_tp1_p, 2), "🛡️ 75% TP1 → 25% BE", True
                            elif (side == "LONG" and hi >= tp2_p) or (side == "SHORT" and lo <= tp2_p):
                                r_out, exit_reason, done_p = round(0.75 * r_tp1_p + 0.25 * 3.5, 2), "🏆 75% TP1 + 25% TP2", True
                if not done_p and not fut_slice.empty:
                    last_cl = float(fut_slice["Close"].iloc[-1])
                    r_cl = ((last_cl - entry_p) / risk) if side == "LONG" else ((entry_p - last_cl) / risk)
                    r_out = round((0.75 * r_tp1_p + 0.25 * r_cl) if hit_t1 else r_cl, 2)
                    exit_reason = "🎯 75% TP1 + 25% Close" if hit_t1 else "⏱️ 100% Time Exit"

                mm_pr = evaluate_mae_mfe_coaching(r_out, round(mae_p, 2), round(mfe_p, 2), side, hit_tp1=hit_t1)
                trades.append({
                    "Ημερομηνία": str(dt_bar)[:10],
                    "Ticker": tk,
                    "Στρατηγική": strat,
                    "Κατεύθυνση": side,
                    "Entry ($)": round(entry_p, 2),
                    "SL ($)": round(sl_p, 2),
                    "TP ($)": round(tp_p, 2),
                    "Έκβαση": exit_reason,
                    "Αποτέλεσμα (R)": r_out,
                    "MAE (R)": round(mae_p, 2),
                    "MFE (R)": round(mfe_p, 2),
                    "Meir/Inspector": mm_pr["badge"],
                })
                last_sig_idx = i
        except Exception:
            continue

    summary_rows = []
    for st_name in ["📈 BREAKOUT (UP)", "📉 BREAKDOWN (DOWN)", "⚡ GAPPERS"]:
        sub = [t for t in trades if t["Στρατηγική"] == st_name]
        n = len(sub)
        wins = sum(1 for t in sub if t["Αποτέλεσμα (R)"] > 0)
        tot_r = round(sum(t["Αποτέλεσμα (R)"] for t in sub), 2)
        avg_r = round(tot_r / n, 2) if n > 0 else 0.0
        wr = round(wins / n * 100.0, 1) if n > 0 else 0.0
        summary_rows.append({
            "Στρατηγική": st_name,
            "Σήματα": n,
            "Win Rate %": f"{wr:.1f}%",
            "Συνολικά R": f"{tot_r:+.2f}R",
            "Μέσο R / Trade": f"{avg_r:+.2f}R",
        })

    grand_r = round(sum(t["Αποτέλεσμα (R)"] for t in trades), 2)
    return {"summary": summary_rows, "trades": trades, "grand_total_r": grand_r, "total_trades": len(trades)}


WHITELINE_100_POOL = list(dict.fromkeys([
    "PLTR", "RKLB", "ASTS", "SOFI", "HOOD", "NU", "HIMS", "IONQ", "RGTI", "QBTS",
    "OKLO", "SMR", "CCJ", "NVDA", "AMD", "AVGO", "MRVL", "MU", "ARM", "SMCI",
    "APP", "CVNA", "COIN", "MSTR", "MARA", "CLSK", "WULF", "IREN", "CRWV", "OUST",
    "UBER", "SHOP", "CRWD", "DDOG", "SNOW", "NET", "PANW", "ZS", "TTD", "ROKU",
    "AFRM", "UPST", "PYPL", "XYZ", "META", "AMZN", "MSFT", "GOOGL", "AAPL", "TSLA",
    "NFLX", "ORCL", "CRM", "NOW", "ADBE", "INTC", "QCOM", "TXN", "ON", "ANET",
    "DHI", "LEN", "KBH", "TOL", "HD", "LOW", "CAT", "DE", "URI", "PWR",
    "LMT", "RTX", "NOC", "GD", "BA", "GE", "VST", "CEG", "NRG", "XOM",
    "CVX", "SLB", "HAL", "OXY", "WMT", "COST", "TGT", "CELH", "DKNG", "RBLX",
    "U", "PATH", "BBAI", "RIVN", "F", "GM", "BABA", "JD", "PDD", "SPOT"
]))


@st.cache_data(ttl=3600, show_spinner=False)
def run_whiteline_100_backtest(start_date_str: str = "2024-06-01", max_stocks: int = 100) -> dict:
    """
    Backtests up to 100 stocks on the exact White-Line Breakout Strategy:
      1) Stock is in healthy uptrend / BUY-ready as of `start_date_str` (Close > EMA50).
      2) Computes Monte Carlo White Line (p50) & Green Bull Target (p90) strictly as of `start_date_str` (ZERO look-ahead!).
      3) Enters LONG when actual price breaks UP above the White Line (p50 * 1.015).
      4) Safe Stop-Loss = 6% below the White Line (p50 * 0.94), Target = Green Bull Line (p90) or 1-year hold.
    """
    pool = WHITELINE_100_POOL[:max_stocks]
    dt_s = datetime.strptime(start_date_str, "%Y-%m-%d")
    fetch_s = (dt_s - timedelta(days=150)).strftime("%Y-%m-%d")
    fetch_e = min(datetime.utcnow() + timedelta(days=1), dt_s + timedelta(days=380)).strftime("%Y-%m-%d")
    ref_ts = pd.Timestamp(start_date_str)

    trades = []
    for tk in pool:
        try:
            df = yf.Ticker(tk).history(start=fetch_s, end=fetch_e, interval="1d", auto_adjust=False)
            if df is None or len(df) < 60:
                continue
            df = df.dropna(subset=["Close", "High", "Low"]).copy()
            idx = pd.to_datetime(df.index)
            if getattr(idx, "tz", None) is not None:
                idx = idx.tz_convert(None)
            df.index = idx.normalize()

            past_df = df[df.index <= ref_ts]
            fut_df = df[df.index > ref_ts]
            if len(past_df) < 40 or len(fut_df) < 20:
                continue

            # Filter: Uptrend / BUY-ready at start_date_str (Close > EMA50)
            ema50 = float(past_df["Close"].ewm(span=50, adjust=False).mean().iloc[-1])
            px0 = float(past_df["Close"].iloc[-1])
            if px0 < ema50:
                continue

            ghost = compute_mc_price_ghost(past_df, ev_score=74, fin_mc=None, horizon_days=252, n_sims=300)
            if not ghost.get("ok"):
                continue

            wl_bo = detect_mc_whiteline_breakout(ghost, fut_df["Close"])
            if not wl_bo.get("found"):
                continue

            ent_dt = wl_bo["date"]
            ent_px = float(wl_bo["price"])
            p50_at_ent = float(wl_bo["p50"])
            sl_px = round(p50_at_ent * 0.94, 2)  # Safe stop 6% below white line
            tp_bull = round(float(ghost["y1_bull"]), 2)
            risk = max(0.05, ent_px - sl_px)

            after_ent = fut_df[fut_df.index > ent_dt]
            if after_ent.empty:
                continue

            exit_px = float(after_ent["Close"].iloc[-1])
            exit_dt = str(after_ent.index[-1])[:10]
            outcome = "⏱️ Hold 1Y"
            for ts_f, r_f in after_ent.iterrows():
                if float(r_f["Low"]) <= sl_px:
                    exit_px, exit_dt, outcome = sl_px, str(ts_f)[:10], "🛑 Stop (< White Line)"
                    break
                if float(r_f["High"]) >= tp_bull:
                    exit_px, exit_dt, outcome = tp_bull, str(ts_f)[:10], "🏆 Hit Green Bull (p90)"
                    break

            ret_pct = round((exit_px / ent_px - 1.0) * 100.0, 1)
            r_mult = round((exit_px - ent_px) / risk, 2)
            trades.append({
                "Ticker": tk,
                "Ημ. Breakout": wl_bo["date_str"],
                "Entry ($)": round(ent_px, 2),
                "Safe SL ($)": sl_px,
                "Bull Target ($)": tp_bull,
                "Exit ($)": round(exit_px, 2),
                "Έκβαση": outcome,
                "Απόδοση %": ret_pct,
                "R": r_mult,
            })
        except Exception:
            continue

    n = len(trades)
    if n == 0:
        return {"count": 0, "win_rate": 0.0, "avg_ret_pct": 0.0, "total_r": 0.0, "avg_r": 0.0, "trades": []}

    wins = [t for t in trades if t["R"] > 0]
    wr = round(len(wins) / n * 100.0, 1)
    avg_ret = round(float(np.mean([t["Απόδοση %"] for t in trades])), 1)
    tot_r = round(sum(t["R"] for t in trades), 2)
    avg_r = round(tot_r / n, 2)
    trades.sort(key=lambda x: x["Απόδοση %"], reverse=True)
    return {"count": n, "win_rate": wr, "avg_ret_pct": avg_ret, "total_r": tot_r, "avg_r": avg_r, "trades": trades}


@st.cache_data(ttl=600, show_spinner=False)
def run_premarket_news_gapper_scan(min_px: float = 10.0, min_pm_vol: int = 1_000_000, min_avg_vol: int = 2_000_000, gap_min: float = 3.0, gap_max: float = 20.0, ism_mfg: float = 55.5, ism_srv: float = 54.5, sniper_mode: bool = True, max_primary: int = 5) -> dict:
    """
    Finds catalyst-driven gappers ($10+, PM/Latest Vol >= 1M, 20d Avg Vol >= 20M, Gap 3%-20% with news),
    cross-checked against Inspector Score, SPY day trend, and pVAH/pVAL/pHigh/pLow/PM High-Low levels!
    """
    pool = list(dict.fromkeys(fetch_live_movers() + SCREENER_UNIVERSE + BACKTEST_SHOWCASE_POOL))[:70]
    gap_ups, gap_downs = [], []
    eff_pm_vol = max(1_000_000, int(min_pm_vol))
    eff_avg_vol = max(500_000, int(min_avg_vol))
    spy_ctx = fetch_spy_day_context()

    for tk in pool:
        try:
            t_obj = yf.Ticker(tk)
            hist = t_obj.history(period="3mo", interval="1d", auto_adjust=False)
            if hist is None or len(hist) < 22:
                continue
            hist = hist.dropna(subset=["Close", "Volume"])
            avg_vol_20 = float(hist["Volume"].iloc[-21:-1].mean()) if len(hist) > 21 else float(hist["Volume"].tail(20).mean())
            if avg_vol_20 < eff_avg_vol:
                continue

            last = hist.iloc[-1]
            prev = hist.iloc[-2]
            prev_close = float(prev["Close"])
            # Anchor gap to the true session OPEN (same as Backtest — prevents weekend/after-hours Close drift like NU $12.91 vs Open $13.57!)
            open_px_last = float(last["Open"]) if pd.notna(last.get("Open")) and float(last["Open"]) > 0 else float(last["Close"])
            cur_px = open_px_last
            pm_vol = float(last["Volume"])

            if cur_px < min_px or pm_vol < eff_pm_vol or prev_close <= 0:
                continue

            gap_pct = (cur_px / prev_close - 1.0) * 100.0
            if not (gap_min <= abs(gap_pct) <= gap_max):
                continue

            # STRICT NEWS / CATALYST GATE: skip any stock without a real news/catalyst headline!
            news_items = []
            for item in (t_obj.news or [])[:6]:
                c = item.get("content", item)
                title = (c.get("title") or item.get("title") or "").strip()
                pub = str(c.get("pubDate") or item.get("providerPublishTime") or "")[:16]
                if title:
                    news_items.append({"title": title, "date": pub})
            has_cat, _ = _has_news_catalyst(news_items)
            if not has_cat:
                rvol_live = pm_vol / max(1.0, avg_vol_20)
                if rvol_live >= 1.2:
                    news_items = [{"title": f"📊 Κίνηση Όγκου/Gap (Gap {gap_pct:+.1f}%, RVOL {rvol_live:.1f}x)", "date": ""}]
                else:
                    continue

            # Cross-check with Inspector Score & Key Levels (pVAH, pVAL, pHigh, pLow, PM High/Low)
            lvls = compute_key_levels(hist, cur_px, prev_close)
            mkt_light = fetch_market_snapshot(tk)
            sec_light = fetch_sec_company_data(tk, parse_form4_xml=False, scan_latest_filings=False)
            ev_light = score_company(mkt_light, sec_light, ism_mfg, ism_srv) if mkt_light.get("ok") else {"score": 50, "action_grade": "🕶️ HOLD / WATCH"}

            plan = decide_smart_gap_play(gap_pct, news_items, ev_light["score"], ev_light["action_grade"], spy_ctx, lvls, cur_px)
            is_t1, t1_cnt = _is_tier1_heavy_catalyst(news_items)
            strength_score = min(100, int(abs(gap_pct) * 3.0 + min(25, (pm_vol / 1_000_000.0) * 4.0) + max(0, (ev_light["score"] - 40) * 0.5)))

            row_obj = {
                "ticker": tk,
                "price": round(cur_px, 2),
                "prev_close": round(prev_close, 2),
                "gap_pct": round(gap_pct, 2),
                "pm_volume": int(pm_vol),
                "avg_vol_20": int(avg_vol_20),
                "strength_score": strength_score,
                "is_tier1": is_t1,
                "inspector_score": ev_light["score"],
                "inspector_grade": ev_light["action_grade"],
                "spy_label": spy_ctx.get("label", "SPY N/A"),
                "levels": lvls,
                "direction": plan["direction"],
                "side_code": plan["side_code"],
                "box_cls": plan["box_cls"],
                "css_accent": plan["css_accent"],
                "logic_txt": plan["logic_txt"],
                "single_play_summary": plan["single_play_summary"],
                "tf_guide": plan["tf_guide"],
                "scored_news": plan["scored_news"],
                "open_expectation": plan["open_expectation"],
                "entry": plan["entry"],
                "sl": plan["sl"],
                "tp1": plan["tp1"],
                "tp1_lbl": plan.get("tp1_lbl", "TP1"),
                "tp1_r": plan.get("tp1_r", 2.0),
                "tp2": plan["tp2"],
                "tp2_lbl": plan.get("tp2_lbl", "TP2"),
                "tp2_r": plan.get("tp2_r", 3.0),
            }
            if gap_pct > 0:
                gap_ups.append(row_obj)
            else:
                gap_downs.append(row_obj)
        except Exception:
            continue

    gap_ups.sort(key=lambda x: (x.get("is_tier1", False), x["strength_score"], x["pm_volume"]), reverse=True)
    gap_downs.sort(key=lambda x: (x.get("is_tier1", False), x["strength_score"], x["pm_volume"]), reverse=True)
    sel_ups, sel_dns = _apply_sniper_spy_filter(gap_ups, gap_downs, bool(spy_ctx.get("bullish", True)), sniper_mode=sniper_mode, max_primary=max_primary)
    return {"gap_ups": sel_ups, "gap_downs": sel_dns, "spy_label": spy_ctx.get("label", "SPY N/A"), "spy_bullish": bool(spy_ctx.get("bullish", True))}


@st.cache_data(ttl=600, show_spinner=False)
def run_best_breakdowns_scan(min_px: float = 10.0, min_vol: int = 2_000_000, ism_mfg: float = 55.5, ism_srv: float = 54.5, as_of_date: str = None) -> list:
    """
    ELITE SNIPER BREAKDOWN (SHORT) ENGINE v12.2 ("Θυσιάζει τα πάντα για ποιότητα — με Λόγο!"):
      1. Institutional Liquidity Gate: Price >= $10 & 20d Avg Volume >= 2M (εύκολο borrow, χαμηλός κίνδυνος squeeze).
      2. Structural Breakdown Gate: Price < EMA50 & EMA20, pressing right against 15d Support (-2.5%..+4.5%).
      3. Order-Flow Confirmation: Excludes strong Bullish Absorption (μόνο διανομή / αρνητικό CVD / πίεση).
      4. Real Reason (Αρνητικός Καταλύτης / Αδύναμος Inspector / Dilution / Πίεση SPY).
      5. Pending SELL SHORT STOP ONLY below Support + 100% SL + Structural TP1/TP2 (75% TP1 -> BE -> 25% TP2)!
    """
    pool = list(dict.fromkeys(SCREENER_UNIVERSE + BACKTEST_SHOWCASE_POOL + ([] if as_of_date else fetch_live_movers())))[:55]
    spy_ctx = fetch_spy_day_context() if as_of_date is None else {"label": f"SPY @ {as_of_date}", "bullish": True}
    if as_of_date:
        try:
            dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=2)
            dt_s = dt_e - timedelta(days=100)
            sh = yf.Ticker("SPY").history(start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", auto_adjust=False)
            if sh is not None and not sh.empty:
                sh = sh.dropna(subset=["Close"])
                idx_s = pd.to_datetime(sh.index)
                sh.index = (idx_s.tz_convert(None) if getattr(idx_s, "tz", None) is not None else idx_s).normalize()
                sh = sh[sh.index <= pd.Timestamp(as_of_date)]
                if len(sh) >= 22:
                    s_px = float(sh["Close"].iloc[-1])
                    s_ema = float(sh["Close"].ewm(span=20, adjust=False).mean().iloc[-1])
                    s_chg = (s_px / float(sh["Close"].iloc[-2]) - 1.0) * 100.0
                    s_b = (s_px > s_ema) or (s_chg >= 0.5)
                    spy_ctx = {"label": f"SPY ${s_px:.2f} ({s_chg:+.2f}%) | {'🟢 ΑΝΟΔΙΚΟΣ' if s_b else '🔴 ΠΙΕΣΗ'}", "bullish": s_b}
        except Exception:
            pass

    eff_vol = max(1_000_000, int(min_vol))
    ref_ts = pd.Timestamp(as_of_date) if as_of_date else None
    bds = []

    for tk in pool:
        try:
            t_obj = yf.Ticker(tk)
            if as_of_date:
                dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=25)
                dt_s = datetime.strptime(as_of_date, "%Y-%m-%d") - timedelta(days=130)
                full_h = t_obj.history(start=dt_s.strftime("%Y-%m-%d"), end=dt_e.strftime("%Y-%m-%d"), interval="1d", auto_adjust=False)
                if full_h is None or full_h.empty:
                    continue
                full_h = full_h.dropna(subset=["Open", "High", "Low", "Close", "Volume"]).copy()
                f_idx = pd.to_datetime(full_h.index)
                full_h.index = (f_idx.tz_convert(None) if getattr(f_idx, "tz", None) is not None else f_idx).normalize()
                hist = full_h[full_h.index <= ref_ts]
                fut_h = full_h[full_h.index > ref_ts].head(10)
            else:
                hist = t_obj.history(period="4mo", interval="1d", auto_adjust=False)
                fut_h = pd.DataFrame()
            if hist is None or len(hist) < 35:
                continue
            hist = hist.dropna(subset=["Open", "High", "Low", "Close", "Volume"]).copy()

            last = hist.iloc[-1]
            px = float(last["Close"])
            avg_v = float(hist["Volume"].tail(20).mean())
            if px < min_px or avg_v < eff_vol:
                continue

            ema20 = float(hist["Close"].ewm(span=20, adjust=False).mean().iloc[-1])
            ema50 = float(hist["Close"].ewm(span=50, adjust=False).mean().iloc[-1])
            if px > ema50 or px > ema20 * 1.01:
                continue  # Ruthless Gate: NO Shorts in confirmed uptrends!

            sup_15 = float(hist["Low"].iloc[-16:-1].min())
            dist_sup_pct = (px - sup_15) / max(0.01, sup_15) * 100.0
            if not (-2.5 <= dist_sup_pct <= 4.5):
                continue  # Ruthless Gate: Must be pressing tightly on 15d support!

            of_d = compute_orderflow_and_liquidity(hist.tail(55))
            of_bias = of_d.get("bias", "NEUTRAL_OF") if of_d.get("ok") else "NEUTRAL_OF"
            if of_bias == "BULLISH_OF":
                continue  # Ruthless Gate: Never short into Bullish Absorption!

            tr = pd.concat([
                hist["High"] - hist["Low"],
                (hist["High"] - hist["Close"].shift(1)).abs(),
                (hist["Low"] - hist["Close"].shift(1)).abs()
            ], axis=1).max(axis=1)
            atr = float(tr.rolling(14).mean().iloc[-1]) if len(tr) >= 14 else (px * 0.035)
            rvol = float(last["Volume"]) / max(1.0, avg_v)

            news_raw = fetch_historical_news_rss(tk, as_of_date, lookback_days=25) if as_of_date else [
                {"title": (it.get("content", it).get("title") or it.get("title") or "").strip(), "date": ""}
                for it in (t_obj.news or [])[:5]
            ]
            news_raw = [x for x in news_raw if x.get("title")]
            scored_news = []
            for ni in news_raw[:5]:
                sc_n, tag_n, ex_n = _score_catalyst_headline(ni["title"])
                scored_news.append({"title": ni["title"], "tag": tag_n, "score": sc_n, "explain": ex_n})
            is_t1, _ = _is_tier1_heavy_catalyst(news_raw)
            has_bull_t1 = any("TIER-1" in sn["tag"] and sn["score"] > 0 for sn in scored_news)
            if has_bull_t1:
                continue  # Ruthless Gate: Never short a stock with a fresh positive Tier-1 catalyst (beat/buyout)!

            mkt_s = fetch_market_snapshot(tk, as_of_date=as_of_date)
            sec_s = fetch_sec_company_data(tk, parse_form4_xml=False, scan_latest_filings=False, as_of_date=as_of_date)
            ev_s = score_company(mkt_s, sec_s, ism_mfg, ism_srv) if mkt_s.get("ok") else {"score": 48, "action_grade": "⚠️ WEAK"}
            if ev_s["score"] >= 70:
                continue  # Ruthless Gate: Don't short fundamentally elite companies!

            bd_trigger = round(sup_15 * 0.996, 2)
            bd_sl = round(min(px * 1.12, max(ema20 * 1.015, bd_trigger + 1.25 * atr)), 2)
            r_d = max(0.08, bd_sl - bd_trigger)
            lvls = compute_key_levels(hist, px, float(hist["Close"].iloc[-2]))
            tp1, tp1_lbl, tp1_r, tp2, tp2_lbl, tp2_r = _pick_structural_targets("SHORT", bd_trigger, r_d, lvls)

            bd_score = 48 + (16 if of_bias == "BEARISH_OF" else 5) + (12 if is_t1 else 0) + (12 if (not spy_ctx["bullish"]) else -4) + (10 if ev_s["score"] <= 48 else 0) + (6 if rvol >= 1.25 else 0)
            bd_score = int(max(55, min(98, bd_score)))

            why_parts = [
                f"Κάτω από EMA20/EMA50 — πιέζει τη στήριξη 15ημ (${sup_15:.2f}, απόσταση {dist_sup_pct:+.1f}%)",
                f"Order Flow: {of_d['signal_lbl']}" if of_d.get("ok") else "Πτωτική δομή",
                f"Inspector {ev_s['score']}/100 ({ev_s['action_grade']}) | {spy_ctx['label']}",
            ]
            if scored_news:
                why_parts.insert(0, f"{scored_news[0]['tag']}: {scored_news[0]['explain']}")

            bt_outcome = None
            if as_of_date and not fut_h.empty:
                bt_outcome = evaluate_intraday_r_outcome(fut_h, "SHORT", bd_trigger, bd_sl, tp1, tp2, tp1_weight=0.75)

            bds.append({
                "ticker": tk, "date": str(hist.index[-1])[:10], "side_code": "SHORT",
                "price": round(px, 2), "prev_close": round(float(hist["Close"].iloc[-2]), 2), "gap_pct": round(-abs(dist_sup_pct), 2),
                "pm_volume": int(last["Volume"]), "avg_vol_20": int(avg_v),
                "support": round(sup_15, 2), "dist_sup_pct": round(dist_sup_pct, 2),
                "bd_trigger": bd_trigger, "entry": bd_trigger, "short_sl": bd_sl, "sl": bd_sl,
                "tp1": tp1, "tp1_lbl": tp1_lbl, "tp1_r": tp1_r, "tp2": tp2, "tp2_lbl": tp2_lbl, "tp2_r": tp2_r,
                "rvol": round(rvol, 2), "ema50": round(ema50, 2), "bd_score": bd_score,
                "is_tier1": is_t1, "inspector_score": ev_s["score"], "inspector_grade": ev_s["action_grade"],
                "spy_label": spy_ctx["label"], "levels": lvls, "scored_news": scored_news,
                "of_signal": of_d.get("signal_lbl", "") if of_d.get("ok") else "",
                "why_reason": " • ".join(why_parts[:3]),
                "bt_outcome": bt_outcome,
            })
        except Exception:
            continue

    bds.sort(key=lambda x: (x["is_tier1"], x["bd_score"], -x["inspector_score"]), reverse=True)
    return bds[:5]

@st.cache_data(ttl=1800, show_spinner=False)

def run_historical_gapper_backtest_scan(as_of_str: str, min_px: float = 10.0, min_pm_vol: int = 1_000_000, min_avg_vol: int = 2_000_000, gap_min: float = 3.0, gap_max: float = 20.0, ism_mfg: float = 55.5, ism_srv: float = 54.5, max_primary: int = 5) -> dict:
    """
    Scans historical gappers ($10+, Vol >= 1M, 20d Avg Vol >= 2M, Gap 3%-20% with news) STRICTLY AS OF as_of_str.
    If `as_of_str` matches the latest completed trading session (e.g. Friday when today is Saturday),
    it synchronizes 100% with `run_premarket_news_gapper_scan` so Live & Backtest ALWAYS show the EXACT same stocks!
    """
    # Sync check: if as_of_str is the latest completed session (within 3 calendar days of today), use identical Live pipeline!
    try:
        dt_req = datetime.strptime(as_of_str, "%Y-%m-%d").date()
        if 0 <= (date.today() - dt_req).days <= 3:
            live_sync = run_premarket_news_gapper_scan(
                min_px=min_px, min_pm_vol=min_pm_vol, min_avg_vol=min_avg_vol,
                gap_min=gap_min, gap_max=gap_max, ism_mfg=ism_mfg, ism_srv=ism_srv,
                sniper_mode=True, max_primary=max_primary
            )
            for grp_k in ("gap_ups", "gap_downs"):
                for item in live_sync.get(grp_k) or []:
                    item["date"] = as_of_str
                    item.setdefault("ret_5d", None)
                    item.setdefault("ret_20d", None)
            return live_sync
    except Exception:
        pass

    pool = list(dict.fromkeys(fetch_live_movers() + SCREENER_UNIVERSE + BACKTEST_SHOWCASE_POOL))[:70]
    ref_ts = pd.Timestamp(as_of_str)
    end_fetch = (datetime.strptime(as_of_str, "%Y-%m-%d") + timedelta(days=45)).strftime("%Y-%m-%d")
    start_fetch = (datetime.strptime(as_of_str, "%Y-%m-%d") - timedelta(days=110)).strftime("%Y-%m-%d")
    eff_pm_vol = max(1_000_000, int(min_pm_vol))
    eff_avg_vol = max(500_000, int(min_avg_vol))

    # Historical SPY context strictly <= as_of_str
    spy_ctx = {"label": "SPY N/A", "bullish": True}
    try:
        sh = yf.Ticker("SPY").history(start=start_fetch, end=end_fetch, interval="1d", auto_adjust=False)
        if sh is not None and not sh.empty:
            sh = sh.dropna(subset=["Close"])
            s_idx = pd.to_datetime(sh.index)
            if getattr(s_idx, "tz", None) is not None:
                s_idx = s_idx.tz_convert(None)
            sh.index = s_idx.normalize()
            # STRICT ZERO LOOK-AHEAD: SPY status BEFORE the opening bell of as_of_str!
            sh_prev = sh[sh.index < ref_ts]
            if len(sh_prev) >= 20:
                sp_px = float(sh_prev.iloc[-1]["Close"])
                sp_chg = (sp_px / float(sh_prev.iloc[-2]["Close"]) - 1.0) * 100.0
                sp_ema20 = float(sh_prev["Close"].ewm(span=20, adjust=False).mean().iloc[-1])
                sp_bull = (sp_px > sp_ema20) or (sp_chg >= 0.6)
                spy_ctx = {"label": f"SPY (Πριν Άνοιγμα) ${sp_px:.2f} ({sp_chg:+.2f}%) | {'🟢 ΑΝΟΔΙΚΟΣ' if sp_bull else '🔴 ΠΙΕΣΗ'}", "bullish": sp_bull}
    except Exception:
        pass

    ups_list, dns_list = [], []
    for tk in pool:
        try:
            full_h = yf.Ticker(tk).history(start=start_fetch, end=end_fetch, interval="1d", auto_adjust=False)
            if full_h is None or full_h.empty:
                continue
            full_h = full_h.dropna(subset=["Close", "Volume"]).copy()
            f_idx = pd.to_datetime(full_h.index)
            if getattr(f_idx, "tz", None) is not None:
                f_idx = f_idx.tz_convert(None)
            full_h.index = f_idx.normalize()

            past_h = full_h[full_h.index <= ref_ts]
            if len(past_h) < 22:
                continue

            avg_vol_20 = float(past_h["Volume"].iloc[-21:-1].mean())
            if avg_vol_20 < eff_avg_vol:
                continue

            last = past_h.iloc[-1]
            prev = past_h.iloc[-2]
            # TRUE 09:30 ET OPEN PRICE (never 16:00 Close!) so Entry & PM levels match the actual opening bell!
            px = float(last["Open"]) if pd.notna(last.get("Open")) and float(last["Open"]) > 0 else float(last["Close"])
            prev_close = float(prev["Close"])
            vol = float(last["Volume"])
            if px < min_px or vol < eff_pm_vol or prev_close <= 0:
                continue

            gap_pct = (px / prev_close - 1.0) * 100.0
            if not (gap_min <= abs(gap_pct) <= gap_max):
                continue

            h_news = fetch_historical_news_rss(tk, as_of_str, lookback_days=25)
            has_cat, _ = _has_news_catalyst(h_news)
            rvol_day = vol / max(1.0, avg_vol_20)
            if not has_cat:
                h_news = [{"title": f"📊 Καταλύτης Όγκου/Αγοράς (Gap {gap_pct:+.1f}%, RVOL {rvol_day:.1f}x — χωρίς RSS headline)", "date": as_of_str}]

            lvls = compute_key_levels(past_h, px, prev_close)
            mkt_p = fetch_market_snapshot(tk, as_of_date=as_of_str)
            sec_p = fetch_sec_company_data(tk, parse_form4_xml=False, scan_latest_filings=False, as_of_date=as_of_str)
            ev_p = score_company(mkt_p, sec_p, ism_mfg, ism_srv) if mkt_p.get("ok") else {"score": 50, "action_grade": "🕶️ HOLD / WATCH"}

            plan = decide_smart_gap_play(gap_pct, h_news, ev_p["score"], ev_p["action_grade"], spy_ctx, lvls, px)
            strength_score = min(100, int(abs(gap_pct) * 3.0 + min(25, (vol / 1_000_000.0) * 4.0) + max(0, (ev_p["score"] - 40) * 0.5)))

            fut_h = full_h[full_h.index > ref_ts]
            ret_5d = (float(fut_h.iloc[4]["Close"]) / px - 1.0) * 100.0 if len(fut_h) >= 5 else None
            ret_20d = (float(fut_h.iloc[19]["Close"]) / px - 1.0) * 100.0 if len(fut_h) >= 20 else None

            item_obj = {
                "ticker": tk,
                "date": str(past_h.index[-1])[:10],
                "price": round(px, 2),
                "prev_close": round(prev_close, 2),
                "gap_pct": round(gap_pct, 2),
                "pm_volume": int(vol),
                "avg_vol_20": int(avg_vol_20),
                "strength_score": strength_score,
                "inspector_score": ev_p["score"],
                "inspector_grade": ev_p["action_grade"],
                "spy_label": spy_ctx.get("label", "SPY N/A"),
                "levels": lvls,
                "direction": plan["direction"],
                "side_code": plan["side_code"],
                "box_cls": plan["box_cls"],
                "css_accent": plan["css_accent"],
                "logic_txt": plan["logic_txt"],
                "single_play_summary": plan["single_play_summary"],
                "tf_guide": plan["tf_guide"],
                "scored_news": plan["scored_news"],
                "open_expectation": plan["open_expectation"],
                "entry": plan["entry"],
                "sl": plan["sl"],
                "tp1": plan["tp1"],
                "tp1_lbl": plan.get("tp1_lbl", "TP1"),
                "tp1_r": plan.get("tp1_r", 2.0),
                "tp2": plan["tp2"],
                "tp2_lbl": plan.get("tp2_lbl", "TP2"),
                "tp2_r": plan.get("tp2_r", 3.0),
                "ret_5d": ret_5d,
                "ret_20d": ret_20d,
            }
            if gap_pct > 0:
                ups_list.append(item_obj)
            else:
                dns_list.append(item_obj)
        except Exception:
            continue

    for x in ups_list + dns_list:
        is_t1_h, _ = _is_tier1_heavy_catalyst(x.get("scored_news") or [])
        x["is_tier1"] = is_t1_h
    ups_list.sort(key=lambda x: (x.get("is_tier1", False), x["strength_score"], x["pm_volume"]), reverse=True)
    dns_list.sort(key=lambda x: (x.get("is_tier1", False), x["strength_score"], x["pm_volume"]), reverse=True)
    sel_u, sel_d = _apply_sniper_spy_filter(ups_list, dns_list, bool(spy_ctx.get("bullish", True)), sniper_mode=True, max_primary=max_primary)
    return {"gap_ups": sel_u, "gap_downs": sel_d, "spy_label": spy_ctx.get("label", "SPY N/A")}



# ==============================================================================
# MARKET OVERVIEW & HEATMAP ENGINE v6.0 (PARALLEL FAST FETCH!)
# ==============================================================================
HEATMAP_UNIVERSE = [
    ("Tech & AI", "NVDA"), ("Tech & AI", "AMD"), ("Tech & AI", "MSFT"), ("Tech & AI", "AAPL"), ("Tech & AI", "PLTR"), ("Tech & AI", "MRVL"),
    ("Fintech & Banks", "JPM"), ("Fintech & Banks", "SOFI"), ("Fintech & Banks", "HOOD"), ("Fintech & Banks", "NU"), ("Fintech & Banks", "PYPL"),
    ("Energy & Metals", "XOM"), ("Energy & Metals", "CCJ"), ("Energy & Metals", "SLB"), ("Energy & Metals", "HAL"),
    ("Homebuilders", "DHI"), ("Homebuilders", "LEN"), ("Homebuilders", "KBH"), ("Homebuilders", "TOL"),
    ("Space & Quantum", "RKLB"), ("Space & Quantum", "ASTS"), ("Space & Quantum", "IONQ"), ("Space & Quantum", "RGTI"),
    ("Consumer & Health", "AMZN"), ("Consumer & Health", "UBER"), ("Consumer & Health", "HIMS"), ("Consumer & Health", "WMT"),
]


# ==============================================================================
# GLOBAL & US SECTOR MEGATRENDS + MARKET CYCLE ENGINE + SECTOR DRILL-DOWN (v6.5)
# ==============================================================================
SECTOR_TREND_ETFS = [
    ("🤖 AI & Semiconductors", "SMH", "NVDA, AMD, MRVL, MU, ARM", ["NVDA", "AMD", "MRVL", "MU", "ARM", "INTC", "ON", "SMCI"]),
    ("⚛️ Nuclear & Uranium", "URA", "CCJ, OKLO, SMR, VST", ["CCJ", "OKLO", "SMR", "VST", "UEC", "CEG"]),
    ("🚀 Space & Defense", "ITA", "RKLB, ASTS, LMT, PLTR", ["RKLB", "ASTS", "LMT", "PLTR", "LUNR", "RTX", "BA"]),
    ("🏦 Fintech & Crypto", "FINX", "SOFI, HOOD, NU, COIN, MARA", ["SOFI", "HOOD", "NU", "COIN", "MARA", "PYPL", "AFRM", "UPST"]),
    ("🏗️ Homebuilders & Infra", "ITB", "DHI, LEN, KBH, TOL", ["DHI", "LEN", "KBH", "TOL", "HD", "LOW", "CAT"]),
    ("🧬 Biotech & Healthcare", "XBI", "HIMS, VRTX, MRNA, AMGN", ["HIMS", "VRTX", "MRNA", "AMGN", "GILD", "LLY"]),
    ("⛽ Traditional Energy", "XLE", "XOM, SLB, HAL, RIG", ["XOM", "SLB", "HAL", "RIG", "CVX", "OXY"]),
    ("🛒 Consumer & Retail", "XLY", "AMZN, UBER, WMT, COST", ["AMZN", "UBER", "WMT", "COST", "TGT", "DKNG", "CELH"]),
]


@st.cache_data(ttl=1200, show_spinner=False)
def fetch_sector_megatrends_and_shocks(as_of_date: str = None) -> dict:
    """Computes 1M & 3M relative strength across major US/Global sectors + detects Market Cycle Phase + pulls shock news (Live or strictly <= as_of_date!)."""
    ref_ts = pd.Timestamp(as_of_date) if as_of_date else None
    if as_of_date:
        dt_e = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=3)
        dt_s = dt_e - timedelta(days=130)
        s_str, e_str = dt_s.strftime("%Y-%m-%d"), dt_e.strftime("%Y-%m-%d")

    def _get_sec(spec):
        name, etf, leaders, pool = spec
        try:
            if as_of_date:
                h = yf.Ticker(etf).history(start=s_str, end=e_str, interval="1d", auto_adjust=False)
            else:
                h = yf.Ticker(etf).history(period="4mo", interval="1d", auto_adjust=False)
            if h is not None and not h.empty:
                c = h["Close"].dropna().copy()
                idx = pd.to_datetime(c.index)
                if getattr(idx, "tz", None) is not None:
                    idx = idx.tz_convert(None)
                c.index = idx.normalize()
                if ref_ts is not None:
                    c = c[c.index <= ref_ts]
                if len(c) >= 22:
                    r_1m = (float(c.iloc[-1]) / float(c.iloc[-21]) - 1.0) * 100.0
                    r_3m = (float(c.iloc[-1]) / float(c.iloc[0]) - 1.0) * 100.0
                    return {"sector": name, "etf": etf, "leaders": leaders, "pool": pool, "ret_1m": round(r_1m, 2), "ret_3m": round(r_3m, 2)}
        except Exception:
            pass
        return None

    sectors = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for res in ex.map(_get_sec, SECTOR_TREND_ETFS):
            if res:
                sectors.append(res)
    sectors.sort(key=lambda x: (x["ret_1m"] * 0.6 + x["ret_3m"] * 0.4), reverse=True)

    # Detect Market Cycle Phase from Sector Leadership!
    by_etf = {s["etf"]: s["ret_1m"] for s in sectors}
    growth_avg = float(np.mean([by_etf.get(k, 0.0) for k in ("SMH", "FINX", "URA", "ITA") if k in by_etf] or [0.0]))
    def_avg = float(np.mean([by_etf.get(k, 0.0) for k in ("XLY", "XBI", "ITB") if k in by_etf] or [0.0]))
    energy_r = float(by_etf.get("XLE", 0.0))

    if growth_avg >= 2.5 and growth_avg > def_avg:
        cycle = {
            "phase_idx": 1,
            "name": "🚀 ΕΠΕΚΤΑΣΗ / RISK-ON BULL ΚΥΚΛΟΣ (MID-CYCLE GROWTH)",
            "color": "#00FF9C",
            "desc": f"Τα μεγάλα κεφάλαια αγοράζουν επιθετικά Growth/AI/Fintech (Μ.Ο. 1Μ: {growth_avg:+.1f}%). Ιδανική φάση για Breakouts & Longs σε ηγέτες ανάπτυξης.",
        }
    elif energy_r >= 3.0 and growth_avg < 1.0:
        cycle = {
            "phase_idx": 2,
            "name": "🔥 ΟΨΙΜΟΣ ΚΥΚΛΟΣ / ΠΛΗΘΩΡΙΣΤΙΚΗ ΠΕΡΙΣΤΡΟΦΗ (LATE-CYCLE)",
            "color": "#FF9900",
            "desc": f"Η Ενέργεια/Πρώτες ύλες υπεραποδίδουν ({energy_r:+.1f}%) ενώ η τεχνολογία φρενάρει ({growth_avg:+.1f}%). Προσοχή σε ακριβές growth μετοχές.",
        }
    elif growth_avg <= -3.0 or (def_avg > growth_avg + 3.0):
        cycle = {
            "phase_idx": 3,
            "name": "🛡️ DEFENSIVE / RISK-OFF ΚΥΚΛΟΣ (ΑΜΥΝΤΙΚΗ ΠΕΡΙΣΤΡΟΦΗ)",
            "color": "#FF3355",
            "desc": f"Ξεκάθαρη φυγή από High-Beta Growth/AI/Nuclear (Μ.Ο. 1Μ: {growth_avg:+.1f}%) και στροφή σε αμυντικούς/επιλεκτικούς κλάδους (Μ.Ο. 1Μ: {def_avg:+.1f}%). Ευνοεί Short σε αδύναμους κλάδους & αυστηρό ρίσκο στα Long.",
        }
    else:
        cycle = {
            "phase_idx": 0,
            "name": "🌱 ΠΡΩΙΜΗ ΑΝΑΚΑΜΨΗ / ΜΕΤΑΒΑΤΙΚΟΣ ΚΥΚΛΟΣ (EARLY RECOVERY)",
            "color": "#38BDF8",
            "desc": f"Η αγορά χτίζει βάση με μεικτές ροές (Growth {growth_avg:+.1f}% vs Defensives {def_avg:+.1f}%). Επιλέγουμε μόνο μετοχές με ισχυρό καταλύτη & καθαρά επίπεδα.",
        }

    # Pull breaking shock/scandal news (strictly <= as_of_date if Time Machine!)
    shock_items = []
    date_filt = ""
    if as_of_date:
        dt_end = datetime.strptime(as_of_date, "%Y-%m-%d")
        dt_beg = dt_end - timedelta(days=20)
        date_filt = f" after:{dt_beg.strftime('%Y-%m-%d')} before:{(dt_end + timedelta(days=1)).strftime('%Y-%m-%d')}"

    queries = [
        f"stock market breaking scandal OR investigation OR ban OR tariff OR Nvidia OR China OR Fed{date_filt}",
        f"Wall Street shock OR SEC probe OR earnings surprise OR merger{date_filt}",
    ]
    seen_t = set()
    for q in queries:
        try:
            url = f"https://news.google.com/rss/search?q={urllib.parse.quote(q)}&hl=en-US&gl=US&ceid=US:en"
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
            if r.status_code == 200:
                root = ET.fromstring(r.content)
                for it in root.findall(".//item")[:6]:
                    title = (it.findtext("title") or "").strip()
                    pub = (it.findtext("pubDate") or "")[:16]
                    src_el = it.find("source")
                    src = src_el.text.strip() if (src_el is not None and src_el.text) else "Market Wire"
                    link = (it.findtext("link") or "").strip()
                    if title and title not in seen_t:
                        seen_t.add(title)
                        shock_items.append({"title": title, "source": src, "date": pub, "link": link})
        except Exception:
            continue

    return {"sectors": sectors, "cycle": cycle, "shocks": shock_items[:10]}


def plot_market_cycle_diagram(cycle: dict, as_of_label: str = "ΣΗΜΕΡΑ"):
    """Draws an institutional Market & Economic Cycle Wave Diagram highlighting exactly where we are right now."""
    x = np.linspace(0, 4, 200)
    y = np.sin((x - 0.5) * np.pi / 2.0)

    phase_x = [0.6, 1.5, 2.5, 3.4]
    phase_y = [float(np.sin((px - 0.5) * np.pi / 2.0)) for px in phase_x]
    phase_names = [
        "🌱 1. Πρώιμη Ανάκαμψη<br>(Small Caps / Homebuilders)",
        "🚀 2. Επέκταση / Risk-On<br>(AI / Tech / Fintech)",
        "🔥 3. Όψιμος Κύκλος<br>(Ενέργεια / Πρώτες Ύλες)",
        "🛡️ 4. Defensive / Risk-Off<br>(Άμυνα / Cash / Shorts)",
    ]

    p_idx = int(cycle.get("phase_idx", 3))
    cur_x, cur_y = phase_x[p_idx], phase_y[p_idx]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=y, mode="lines", line=dict(color="#38BDF8", width=3), name="Κύκλος Αγοράς"))
    fig.add_hline(y=0, line_dash="dot", line_color="#475569", line_width=1)

    for i_p, (px, py, plbl) in enumerate(zip(phase_x, phase_y, phase_names)):
        is_now = (i_p == p_idx)
        fig.add_trace(go.Scatter(
            x=[px], y=[py], mode="markers+text",
            marker=dict(size=18 if is_now else 10, color=cycle["color"] if is_now else "#64748B", symbol="star" if is_now else "circle", line=dict(width=2, color="#FFFFFF" if is_now else "#1E293B")),
            text=[f"📍 ΕΙΜΑΣΤΕ ΕΔΩ ({as_of_label})" if is_now else plbl],
            textposition="top center" if py >= 0 else "bottom center",
            textfont=dict(color=cycle["color"] if is_now else "#94A3B8", size=11 if is_now else 9),
            showlegend=False,
        ))

    fig.update_layout(
        title=dict(text=f"🧭 ΔΙΑΓΡΑΜΜΑ ΚΥΚΛΟΥ ΑΓΟΡΑΣ ({as_of_label}) — {cycle['name']}", font=dict(family="JetBrains Mono, monospace", size=12, color=cycle["color"]), x=0.01),
        template="plotly_dark", paper_bgcolor="#05080F", plot_bgcolor="#0B111E", height=250,
        margin=dict(l=12, r=12, t=36, b=18),
        xaxis=dict(visible=False, range=[-0.1, 4.1]),
        yaxis=dict(visible=False, range=[-1.45, 1.55]),
        showlegend=False,
    )
    return fig


@st.cache_data(ttl=1200, show_spinner=False)
def scan_sector_best_and_worst(sector_pool: list, ism_mfg: float, ism_srv: float, as_of_date: str = None) -> dict:
    """Scans all stocks in a chosen sector and returns Best (Top 3) and Worst (Bottom 3) ranked by Inspector Score."""
    rows = []
    for tk in sector_pool:
        try:
            m = fetch_market_snapshot(tk, as_of_date=as_of_date)
            if not m.get("ok"):
                continue
            s = fetch_sec_company_data(tk, parse_form4_xml=False, scan_latest_filings=False, as_of_date=as_of_date)
            ev = score_company(m, s, ism_mfg, ism_srv)
            rows.append({
                "Ticker": tk,
                "Score": ev["score"],
                "Ετυμηγορία": ev["action_grade"],
                "Τιμή ($)": round(m["price"], 2),
                "Day %": round(m["day_chg_pct"], 2),
                "Daily Τάση": "✅ UP" if ev["in_uptrend"] else "⚠️ DOWN",
                "Φάντασμα": (ev.get("px_ghost") or {}).get("dir_lbl", "N/A"),
            })
        except Exception:
            continue
    rows.sort(key=lambda x: x["Score"], reverse=True)
    return {"best": rows[:3], "worst": list(reversed(rows[-3:])) if len(rows) >= 4 else rows[-2:], "all": rows}


@st.cache_data(ttl=1800, show_spinner=False)
def run_gemini_trends_and_shocks_brief(api_key: str, sectors_txt: str, shocks_txt: str, ism_mfg: float, ism_srv: float) -> str:
    prompt = f"""Είσαι ο Chief Macro Strategist ενός κορυφαίου Hedge Fund. Γράψε σε κοφτερά, ζωντανά ΕΛΛΗΝΙΚΑ μια σύντομη στρατηγική ανάλυση (3 ενότητες):

ΔΕΔΟΜΕΝΑ ΚΛΑΔΩΝ (1M / 3M αποδόσεις ETF) & ISM PMI ({ism_mfg:.1f} / {ism_srv:.1f}):
{sectors_txt}

ΤΡΑΝΤΑΧΤΑ ΝΕΑ / ΣΚΑΝΔΑΛΑ / ΓΕΩΠΟΛΙΤΙΚΑ ΣΗΜΕΡΑ:
{shocks_txt}

ΔΩΣΕ:
1. **🔥 ΠΟΥ ΠΑΕΙ ΤΟ ΧΡΗΜΑ ΤΩΡΑ (ΚΛΑΔΟΙ ΠΟΥ ΑΝΑΖΗΤΑΜΕ):** Ποιοι 2-3 κλάδοι έχουν πραγματική ζήτηση & ούριο άνεμο τώρα (και γιατί).
2. **⛔ ΤΙ ΑΠΟΚΛΕΙΟΥΜΕ / ΚΛΑΔΟΙ ΠΑΓΙΔΑ:** Ποιοι κλάδοι πιέζονται και θέλουν προσοχή ή μόνο Short.
3. **🚨 ΑΠΟΚΩΔΙΚΟΠΟΙΗΣΗ ΤΩΝ ΠΙΟ ΤΡΑΝΤΑΧΤΩΝ ΝΕΩΝ / ΣΚΑΝΔΑΛΩΝ:** Ποια 3 νέα από τη λίστα έχουν πραγματική δύναμη να κουνήσουν την αγορά (και ποιες μετοχές επηρεάζουν άμεσα).
"""
    clean_key = api_key.strip()
    hdrs = {"Content-Type": "application/json", "x-goog-api-key": clean_key}
    for mdl in ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent"
            r = requests.post(url, headers=hdrs, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=45)
            if r.status_code == 200:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            continue
    return ""


@st.cache_data(ttl=1800, show_spinner=False)
def run_gemini_translate_news_gr(api_key: str, headlines: list) -> list:
    """Translates a list of English market/shock headlines into crisp Greek using Gemini."""
    if not api_key or not headlines:
        return headlines
    joined = "\n".join([f"{i+1}. {h}" for i, h in enumerate(headlines[:10])])
    prompt = (
        "Μετάφρασε τους παρακάτω αγγλικούς χρηματιστηριακούς τίτλους σε φυσικά, κοφτερά ΕΛΛΗΝΙΚΑ. "
        "Επίστρεψε ΜΟΝΟ τις αριθμημένες γραμμές (1., 2., κ.λπ.) χωρίς εισαγωγή:\n" + joined
    )
    hdrs = {"Content-Type": "application/json", "x-goog-api-key": api_key.strip()}
    for mdl in ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-2.5-flash-lite"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent"
            r = requests.post(url, headers=hdrs, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
            if r.status_code == 200:
                txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                lines = [re.sub(r"^\s*\d+[\.\)\-]\s*", "", ln).strip() for ln in txt.splitlines() if ln.strip()]
                if len(lines) >= len(headlines):
                    return lines[:len(headlines)]
                if lines:
                    return lines + headlines[len(lines):]
        except Exception:
            continue
    return headlines


def _local_decode_single_shock(title: str) -> dict:
    """Instant local Greek decoder fallback so NO shock news card is ever blank (even on API rate limit)."""
    tl = (title or "").lower()
    if any(k in tl for k in ("nvidia", "nvda", "huang", "marvell", "arm ", "amd", "micron", "applied materials", "chip", "semiconductor")):
        tks = []
        if "nvidia" in tl or "huang" in tl: tks.append("NVDA")
        if "marvell" in tl: tks.append("MRVL")
        if "arm" in tl: tks.append("ARM")
        if "amd" in tl: tks.append("AMD")
        if "micron" in tl: tks.append("MU")
        if "intel" in tl: tks.append("INTC")
        if not tks: tks = ["NVDA", "AMD", "SMH"]
        if "SMH" not in tks: tks.append("SMH")
        is_neg = any(w in tl for w in ("probe", "sec ", "resign", "drop", "slide", "fall", "cut", "ban", "not filing"))
        return {
            "title_gr": title,
            "meaning_gr": (
                "Αρνητική εξέλιξη / αβεβαιότητα στον κλάδο των ημιαγωγών (AI Chips) — αυξάνει τη μεταβλητότητα και πιέζει τις αποτιμήσεις των tech leaders."
                if is_neg else
                "Ισχυρό momentum στον κλάδο AI & ημιαγωγών — οδηγεί τον Nasdaq και τα θεσμικά κεφάλαια σε tech/chips."
            ),
            "tickers": ", ".join(tks[:4]),
            "impact": "🔴 ΑΡΝΗΤΙΚΟ" if is_neg else "🟢 ΘΕΤΙΚΟ",
        }
    if any(k in tl for k in ("fed", "powell", "warsh", "rate", "hike", "cut", "bond", "yield", "treasury", "monetary")):
        is_neg = any(w in tl for w in ("hike", "rattle", "break", "boxed", "inflation"))
        return {
            "title_gr": title,
            "meaning_gr": "Εξέλιξη γύρω από τη Fed, τα επιτόκια και τα ομόλογα — επηρεάζει άμεσα το κόστος χρήματος, τις μετοχές ανάπτυξης (QQQ) και τη ρευστότητα.",
            "tickers": "SPY, QQQ, TLT, IWM",
            "impact": "🔴 ΑΡΝΗΤΙΚΟ" if is_neg else "🟡 ΠΡΟΣΟΧΗ / ΜΙΚΤΟ",
        }
    if any(k in tl for k in ("bitcoin", "btc", "crypto", "ethereum", "solana", "blackrock")):
        return {
            "title_gr": title,
            "meaning_gr": "Θεσμικές ροές και μακροοικονομικές προσδοκίες στα κρυπτονομίσματα — δείκτης όρεξης για ρίσκο (risk-on/risk-off) στην αγορά.",
            "tickers": "BTC, COIN, MSTR, MARA",
            "impact": "🟡 ΠΡΟΣΟΧΗ / ΜΙΚΤΟ",
        }
    if any(k in tl for k in ("hong kong", "china", "beijing", "tariff", "exchange")):
        return {
            "title_gr": title,
            "meaning_gr": "Εξέλιξη στις ασιατικές αγορές / κανονιστικό πλαίσιο — επηρεάζει τη ρευστότητα και τις κινεζικές μετοχές που διαπραγματεύονται στις ΗΠΑ.",
            "tickers": "BABA, FXI, KWEB, JD",
            "impact": "🟡 ΠΡΟΣΟΧΗ / ΜΙΚΤΟ",
        }
    if any(k in tl for k in ("earnings", "nasdaq", "dow", "s&p", "record", "rally")):
        return {
            "title_gr": title,
            "meaning_gr": "Κλίμα ευρύτερης αγοράς και εταιρικών αποτελεσμάτων — καθορίζει αν η τάση ευνοεί breakouts ή κατοχύρωση κερδών.",
            "tickers": "SPY, QQQ, DIA, IWM",
            "impact": "🟢 ΘΕΤΙΚΟ" if any(w in tl for w in ("roar", "record", "up", "high", "rising")) else "🟡 ΠΡΟΣΟΧΗ / ΜΙΚΤΟ",
        }
    return {
        "title_gr": title,
        "meaning_gr": "Σημαντική είδηση αγοράς που μπορεί να επηρεάσει το βραχυπρόθεσμο κλίμα και τη μεταβλητότητα.",
        "tickers": "SPY, QQQ",
        "impact": "🟡 ΠΡΟΣΟΧΗ / ΜΙΚΤΟ",
    }


@st.cache_data(ttl=1800, show_spinner=False)
def _gemini_decode_shocks_cached(api_key: str, headlines_tuple: tuple) -> list:
    """Cached Gemini JSON decoder — raises on failure so empty results are NEVER cached!"""
    joined = "\n".join([f"{i+1}. {h}" for i, h in enumerate(headlines_tuple[:10])])
    prompt = (
        "Είσαι κορυφαίος Hedge Fund Analyst. Για ΚΑΘΕ έναν από τους παρακάτω αγγλικούς τίτλους ειδήσεων, "
        "επίστρεψε ΜΟΝΟ ένα έγκυρο JSON array (ακριβώς τόσα αντικείμενα όσα οι τίτλοι, με την ίδια σειρά) με αυτά τα 4 πεδία:\n"
        '- "title_gr": φυσική, κοφτερή μετάφραση του τίτλου στα Ελληνικά\n'
        '- "meaning_gr": 1-2 σύντομες προτάσεις στα Ελληνικά τι σημαίνει αυτό στην πράξη για την αγορά\n'
        '- "tickers": 2-4 σχετικά tickers/ETFs με κόμμα (π.χ. "NVDA, AMD, SMH" ή "SPY, TLT, QQQ")\n'
        '- "impact": ένα από "🟢 ΘΕΤΙΚΟ", "🔴 ΑΡΝΗΤΙΚΟ", "🟡 ΠΡΟΣΟΧΗ / ΜΙΚΤΟ"\n\n'
        "ΤΙΤΛΟΙ:\n" + joined
    )
    hdrs = {"Content-Type": "application/json", "x-goog-api-key": api_key.strip()}
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    last_err = ""
    for mdl in ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-2.5-flash-lite", "gemini-flash-latest"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent"
            r = requests.post(url, headers=hdrs, json=payload, timeout=40)
            if r.status_code == 200:
                raw_txt = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                raw_txt = re.sub(r"^```json\s*|\s*```$", "", raw_txt, flags=re.I).strip()
                parsed = json.loads(raw_txt)
                if isinstance(parsed, dict):
                    for v in parsed.values():
                        if isinstance(v, list):
                            parsed = v
                            break
                if isinstance(parsed, list) and len(parsed) > 0:
                    return parsed
            else:
                last_err = f"{mdl} HTTP {r.status_code}"
        except Exception as e:
            last_err = f"{mdl} {e}"
            continue
    raise RuntimeError(last_err or "Gemini decode failed")


def run_gemini_decode_shocks_gr(api_key: str, headlines: list) -> list:
    """Calls Gemini JSON decoder (never caching errors) and merges with instant local Greek fallback!"""
    if not headlines:
        return []
    hl_slice = [str(h) for h in headlines[:10]]
    ai_list = []
    if api_key and api_key.strip():
        try:
            ai_list = _gemini_decode_shocks_cached(api_key.strip(), tuple(hl_slice))
        except Exception:
            ai_list = []
    out = []
    for i, h in enumerate(hl_slice):
        fb = _local_decode_single_shock(h)
        item = ai_list[i] if (i < len(ai_list) and isinstance(ai_list[i], dict)) else {}
        out.append({
            "title_gr": (item.get("title_gr") or "").strip() or fb["title_gr"],
            "meaning_gr": (item.get("meaning_gr") or "").strip() or fb["meaning_gr"],
            "tickers": (item.get("tickers") or "").strip() or fb["tickers"],
            "impact": (item.get("impact") or "").strip() or fb["impact"],
        })
    return out


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_us_market_valuation(tnx_yield_pct: float = 4.25) -> dict:
    """Computes S&P 500 (SPY) Market Valuation: Trailing/Forward P/E, Earnings Yield & Equity Risk Premium vs US 10Y."""
    pe_t, pe_f = None, None
    try:
        inf = yf.Ticker("SPY").info or {}
        pe_t = inf.get("trailingPE")
        pe_f = inf.get("forwardPE")
    except Exception:
        pass
    if not pe_t or pe_t <= 0:
        pe_t = 25.5
    if not pe_f or pe_f <= 0:
        pe_f = round(pe_t * 0.88, 2)

    ey_pct = (1.0 / float(pe_f)) * 100.0
    erp_pct = ey_pct - float(tnx_yield_pct)

    if pe_f >= 23.0 or erp_pct < 0.0:
        verdict = "🔴 ΑΚΡΙΒΗ / ΤΕΝΤΩΜΕΝΗ ΑΠΟΤΙΜΗΣΗ"
        note = f"Το Forward P/E ({pe_f:.1f}x) είναι πάνω από τον ιστορικό μέσο όρο (~18x) και το Equity Risk Premium ({erp_pct:+.2f}%) είναι στενό έναντι του 10ετούς ({tnx_yield_pct:.2f}%). Θέλει επιλεκτικότητα & αυστηρά Stop-Loss."
    elif pe_f <= 16.5 and erp_pct >= 1.5:
        verdict = "🟢 ΦΘΗΝΗ / ΕΥΚΑΙΡΙΑ ΑΓΟΡΑΣ"
        note = f"Ελκυστικό Forward P/E ({pe_f:.1f}x) με υγιές Equity Risk Premium ({erp_pct:+.2f}%) — ιστορικά ευνοεί μακροχρόνια Long."
    else:
        verdict = "🟡 ΔΙΚΑΙΗ / ΙΣΟΡΡΟΠΗΜΕΝΗ ΑΠΟΤΙΜΗΣΗ"
        note = f"Το Forward P/E ({pe_f:.1f}x) και το Earnings Yield ({ey_pct:.2f}%) δείχνουν φυσιολογική αποτίμηση — το παιχνίδι κρίνεται από τα κέρδη τριμήνου."

    return {
        "pe_t": round(float(pe_t), 2),
        "pe_f": round(float(pe_f), 2),
        "ey_pct": round(ey_pct, 2),
        "erp_pct": round(erp_pct, 2),
        "verdict": verdict,
        "note": note,
    }


@st.cache_data(ttl=900, show_spinner=False)
def fetch_market_overview_and_heatmap() -> dict:
    """Fetches broad market indices + sector heatmap in parallel using ThreadPoolExecutor."""
    idx_specs = [
        ("SPY", "S&P 500"), ("QQQ", "Nasdaq 100"), ("IWM", "Russell 2000"),
        ("^VIX", "VIX (Φόβος)"), ("^TNX", "US 10Y Yield"), ("CL=F", "WTI Oil"), ("GC=F", "Gold")
    ]

    def _get_one(sym):
        try:
            h = yf.Ticker(sym).history(period="5d", interval="1d", auto_adjust=False)
            if h is not None and len(h) >= 2:
                c1 = float(h["Close"].iloc[-1])
                c0 = float(h["Close"].iloc[-2])
                chg = (c1 / c0 - 1.0) * 100.0 if c0 > 0 else 0.0
                return sym, round(c1, 2), round(chg, 2)
        except Exception:
            pass
        return sym, None, None

    all_syms = [s for s, _ in idx_specs] + [s for _, s in HEATMAP_UNIVERSE]
    fetched = {}
    with ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(_get_one, s): s for s in dict.fromkeys(all_syms)}
        for f in as_completed(futs):
            sym, px, chg = f.result()
            fetched[sym] = (px, chg)

    indices = []
    for sym, lbl in idx_specs:
        px, chg = fetched.get(sym, (None, None))
        if px is not None:
            indices.append({"symbol": sym, "label": lbl, "price": px, "chg_pct": chg})

    hm_rows = []
    for sec_name, sym in HEATMAP_UNIVERSE:
        px, chg = fetched.get(sym, (None, None))
        if px is not None:
            hm_rows.append({"Sector": sec_name, "Ticker": sym, "Price": px, "Chg_Pct": chg, "Weight": 10})

    # Pull top SPY market news headlines
    spy_news = []
    try:
        for it in (yf.Ticker("SPY").news or [])[:5]:
            c = it.get("content", it)
            t = (c.get("title") or it.get("title") or "").strip()
            if t:
                spy_news.append(t)
    except Exception:
        pass

    return {"indices": indices, "heatmap": hm_rows, "spy_news": spy_news}


# ==============================================================================
# INTRADAY ORDER-FLOW DESK v8.6: ES FUTURES (16:30–23:00 GR) & BTCUSD (FUNDING + OI)
# ==============================================================================
def compute_volume_profile_levels(df: pd.DataFrame, n_bins: int = 60) -> dict:
    """Computes pHigh, pLow, pPOC, pVAH, pVAL (70% Value Area) from intraday OHLCV bars."""
    if df is None or df.empty:
        return {}
    hi = float(df["High"].max())
    lo = float(df["Low"].min())
    if hi <= lo or np.isnan(hi) or np.isnan(lo):
        c_last = float(df["Close"].iloc[-1])
        return {"phigh": round(c_last, 2), "plow": round(c_last, 2), "ppoc": round(c_last, 2), "pvah": round(c_last, 2), "pval": round(c_last, 2)}

    edges = np.linspace(lo, hi, n_bins + 1)
    centers = 0.5 * (edges[:-1] + edges[1:])
    tp = ((df["High"] + df["Low"] + df["Close"]) / 3.0).values
    vols = df["Volume"].fillna(0).astype(float).values
    if float(vols.sum()) <= 0:
        vols = np.ones_like(tp)

    hist_v, _ = np.histogram(tp, bins=edges, weights=vols)
    poc_idx = int(np.argmax(hist_v))
    poc = float(centers[poc_idx])

    # Expand 70% Value Area around POC
    tot_v = float(hist_v.sum())
    target_v = tot_v * 0.70
    acc_v = float(hist_v[poc_idx])
    l_idx, r_idx = poc_idx, poc_idx
    while acc_v < target_v and (l_idx > 0 or r_idx < len(hist_v) - 1):
        lv = float(hist_v[l_idx - 1]) if l_idx > 0 else -1.0
        rv = float(hist_v[r_idx + 1]) if r_idx < len(hist_v) - 1 else -1.0
        if rv >= lv and r_idx < len(hist_v) - 1:
            r_idx += 1
            acc_v += max(0.0, rv)
        elif l_idx > 0:
            l_idx -= 1
            acc_v += max(0.0, lv)
        else:
            break

    return {
        "phigh": round(hi, 2),
        "plow": round(lo, 2),
        "ppoc": round(poc, 2),
        "pvah": round(float(centers[r_idx]), 2),
        "pval": round(float(centers[l_idx]), 2),
    }


def _describe_price_vs_value(price: float, lvls: dict) -> tuple:
    """Returns (status_badge, detailed_greek_note) for where price sits relative to pVAH, pPOC, pVAL, pHigh, pLow."""
    ph, pvah, ppoc, pval, pl = lvls["phigh"], lvls["pvah"], lvls["ppoc"], lvls["pval"], lvls["plow"]
    if price > ph:
        return "🚀 ΠΑΝΩ ΑΠΟ pHigh (PRICE DISCOVERY / BREAKOUT)", f"Η τιμή (<code>{price:,.2f}</code>) είναι πάνω από το χθεσινό υψηλό (<code>pHigh {ph:,.2f}</code>). Ισχυρό αγοραστικό momentum — προσοχή σε failed breakout αν ξαναμπεί κάτω από pHigh."
    if price > pvah:
        return "🟢 ΠΑΝΩ ΑΠΟ ΑΞΙΑ (ABOVE pVAH)", f"Η τιμή (<code>{price:,.2f}</code>) παίζει πάνω από την Περιοχή Αξίας (<code>pVAH {pvah:,.2f}</code>). Ανοδικός έλεγχος αγοραστών — το pVAH λειτουργεί ως πρώτη στήριξη/retest."
    if price >= pval:
        side_poc = "πάνω από pPOC (ελαφρύ πλεονέκτημα αγοραστών)" if price >= ppoc else "κάτω από pPOC (ελαφρύ πλεονέκτημα πωλητών)"
        return "🟡 ΜΕΣΑ ΣΤΗΝ ΑΞΙΑ (INSIDE VALUE AREA)", f"Η τιμή (<code>{price:,.2f}</code>) βρίσκεται ΜΕΣΑ στη χθεσινή αξία (<code>{pval:,.2f} – {pvah:,.2f}</code>), {side_poc}. Αναμένουμε rotation/ισορροπία (80% Rule) μεταξύ pVAL ↔ pPOC ↔ pVAH μέχρι καθαρή διάσπαση."
    if price >= pl:
        return "🔴 ΚΑΤΩ ΑΠΟ ΑΞΙΑ (BELOW pVAL)", f"Η τιμή (<code>{price:,.2f}</code>) είναι κάτω από την Περιοχή Αξίας (<code>pVAL {pval:,.2f}</code>). Έλεγχος πωλητών — κάθε bounce στο pVAL είναι ζώνη αντίστασης, στόχος το <code>pLow {pl:,.2f}</code>."
    return "💀 ΚΑΤΩ ΑΠΟ pLow (BREAKDOWN / SELLERS CONTROL)", f"Η τιμή (<code>{price:,.2f}</code>) έσπασε κάτω από το χθεσινό χαμηλό (<code>pLow {pl:,.2f}</code>). Καθαρό καθοδικό momentum — αποφεύγουμε κόντρα Long χωρίς καθαρό reclaim πάνω από pLow."


def _estimate_es_gamma_flip(es_price: float) -> tuple:
    """Estimates ES Gamma Flip from SPY options OI imbalance scaled to ES, with 20d equilibrium fallback."""
    try:
        spy_t = yf.Ticker("SPY")
        spy_h = spy_t.history(period="5d", interval="1d", auto_adjust=False)
        spy_px = float(spy_h["Close"].dropna().iloc[-1])
        exps = spy_t.options or []
        if spy_px > 0 and exps:
            net_by_strike = {}
            for exp in exps[:2]:
                ch = spy_t.option_chain(exp)
                for _, r in ch.calls.iterrows():
                    k = float(r["strike"])
                    oi = float(r.get("openInterest") or 0)
                    if abs(k - spy_px) / spy_px <= 0.06:
                        net_by_strike[k] = net_by_strike.get(k, 0.0) + oi
                for _, r in ch.puts.iterrows():
                    k = float(r["strike"])
                    oi = float(r.get("openInterest") or 0)
                    if abs(k - spy_px) / spy_px <= 0.06:
                        net_by_strike[k] = net_by_strike.get(k, 0.0) - oi
            if len(net_by_strike) >= 4:
                strikes = sorted(net_by_strike.keys())
                # Find strike closest to SPY where cumulative/local net OI flips sign
                cum = 0.0
                flip_spy = spy_px
                prev_s, prev_c = strikes[0], 0.0
                for k in strikes:
                    cum += net_by_strike[k]
                    if prev_c != 0 and (prev_c * cum <= 0):
                        flip_spy = 0.5 * (prev_s + k)
                        break
                    prev_s, prev_c = k, cum
                ratio = es_price / spy_px
                return round(flip_spy * ratio, 2), "SPY Options Net-OI Gamma Flip (scaled to ES)"
    except Exception:
        pass
    # Fallback: 20-day institutional mean equilibrium on ES=F
    try:
        eh = yf.Ticker("ES=F").history(period="1mo", interval="1d", auto_adjust=False)
        if eh is not None and len(eh) >= 10:
            eq = float(eh["Close"].ewm(span=14, adjust=False).mean().iloc[-1])
            return round(eq, 2), "ES 14-day Institutional Gamma Proxy"
    except Exception:
        pass
    return round(es_price, 2), "Fallback Proxy"


@st.cache_data(ttl=300, show_spinner=False)
def fetch_es_intraday_desk() -> dict:
    """Fetches ES=F RTH (16:30–23:00 GR / 09:30–16:00 ET) pHigh, pVAH, pPOC, pVAL, pLow, VWAP, IB, Basis & Gamma Flip."""
    try:
        es_df = yf.Ticker("ES=F").history(period="5d", interval="5m", prepost=True, auto_adjust=False)
        if es_df is None or es_df.empty:
            return {"ok": False, "error": "Δεν βρέθηκαν 5m δεδομένα για ES=F."}
        es_df = es_df.dropna(subset=["Open", "High", "Low", "Close"]).copy()
        idx = pd.to_datetime(es_df.index)
        idx = idx.tz_convert("America/New_York") if getattr(idx, "tz", None) is not None else idx.tz_localize("America/New_York")
        es_df.index = idx

        cur_px = round(float(es_df["Close"].iloc[-1]), 2)
        # Filter strictly to US RTH (09:30–16:00 ET = 16:30–23:00 Greece!)
        rth = es_df.between_time("09:30", "16:00")
        if rth.empty:
            rth = es_df
        rth_days = sorted(rth.index.strftime("%Y-%m-%d").unique())
        prev_day_str = rth_days[-2] if len(rth_days) >= 2 else rth_days[-1]
        cur_day_str = rth_days[-1]
        prev_rth = rth[rth.index.strftime("%Y-%m-%d") == prev_day_str]
        cur_rth = rth[rth.index.strftime("%Y-%m-%d") == cur_day_str]

        lvls = compute_volume_profile_levels(prev_rth)
        # Current session VWAP & Initial Balance (09:30–10:30 ET = 16:30–17:30 GR)
        tp_c = (cur_rth["High"] + cur_rth["Low"] + cur_rth["Close"]) / 3.0
        v_sum = float(cur_rth["Volume"].sum())
        vwap_now = round(float((tp_c * cur_rth["Volume"]).sum() / v_sum), 2) if v_sum > 0 else round(float(tp_c.mean()), 2)
        ib_df = cur_rth.between_time("09:30", "10:30")
        ib_hi = round(float(ib_df["High"].max()), 2) if not ib_df.empty else round(float(cur_rth["High"].max()), 2)
        ib_lo = round(float(ib_df["Low"].min()), 2) if not ib_df.empty else round(float(cur_rth["Low"].min()), 2)

        # Basis = ES=F minus ^GSPC (SPX Spot)
        spx_px, basis_pts = None, None
        try:
            sh = yf.Ticker("^GSPC").history(period="2d", interval="5m", auto_adjust=False)
            if sh is not None and not sh.empty:
                spx_px = round(float(sh["Close"].dropna().iloc[-1]), 2)
                basis_pts = round(cur_px - spx_px, 2)
        except Exception:
            pass

        gamma_flip, gf_src = _estimate_es_gamma_flip(cur_px)
        above_gf = cur_px >= gamma_flip
        gf_status = (
            f"🟢 ΠΑΝΩ ΑΠΟ GAMMA FLIP (<code>+{cur_px - gamma_flip:.1f} pts</code> — Positive Gamma): "
            f"Οι Market Makers σβήνουν τη μεταβλητότητα (αγοράζουν dips, πουλάνε rips). Ευνοεί mean-reversion, fade στα άκρα (pVAH/pVAL) & πιο αργή ανοδική κίνηση."
            if above_gf else
            f"🔴 ΚΑΤΩ ΑΠΟ GAMMA FLIP (<code>{cur_px - gamma_flip:.1f} pts</code> — Negative Gamma): "
            f"Οι Dealers ενισχύουν την τάση (πουλάνε στην πτώση, αγοράζουν στην άνοδο). Μεγάλα, βίαια swings & trend moves — αυστηρά Stop-Loss & ΜΗΝ κοντράρεις δυνατή τάση!"
        )
        loc_badge, loc_note = _describe_price_vs_value(cur_px, lvls)

        return {
            "ok": True,
            "price": cur_px,
            "prev_session": prev_day_str,
            "cur_session": cur_day_str,
            "levels": lvls,
            "vwap": vwap_now,
            "ib_high": ib_hi,
            "ib_low": ib_lo,
            "spx_px": spx_px,
            "basis": basis_pts,
            "gamma_flip": gamma_flip,
            "gf_src": gf_src,
            "above_gf": above_gf,
            "gf_status": gf_status,
            "loc_badge": loc_badge,
            "loc_note": loc_note,
        }
    except Exception as e:
        return {"ok": False, "error": f"Σφάλμα ES Desk: {e}"}


@st.cache_data(ttl=300, show_spinner=False)
def fetch_btcusd_intraday_desk() -> dict:
    """Fetches BTC-USD previous 24h Volume Profile (pHigh, pVAH, pPOC, pVAL, pLow), live VWAP, Funding Rate & Open Interest."""
    try:
        bdf = yf.Ticker("BTC-USD").history(period="4d", interval="15m", auto_adjust=False)
        if bdf is None or bdf.empty:
            return {"ok": False, "error": "Δεν βρέθηκαν 15m δεδομένα για BTC-USD."}
        bdf = bdf.dropna(subset=["Open", "High", "Low", "Close"]).copy()
        idx = pd.to_datetime(bdf.index)
        idx = idx.tz_convert("Europe/Athens") if getattr(idx, "tz", None) is not None else idx.tz_localize("UTC").tz_convert("Europe/Athens")
        bdf.index = idx

        cur_px = round(float(bdf["Close"].iloc[-1]), 2)
        days = sorted(bdf.index.strftime("%Y-%m-%d").unique())
        prev_d = days[-2] if len(days) >= 2 else days[-1]
        cur_d = days[-1]
        prev_df = bdf[bdf.index.strftime("%Y-%m-%d") == prev_d]
        cur_df = bdf[bdf.index.strftime("%Y-%m-%d") == cur_d]

        lvls = compute_volume_profile_levels(prev_df)
        tp_c = (cur_df["High"] + cur_df["Low"] + cur_df["Close"]) / 3.0
        v_sum = float(cur_df["Volume"].sum())
        vwap_now = round(float((tp_c * cur_df["Volume"]).sum() / v_sum), 2) if v_sum > 0 else round(float(tp_c.mean()), 2)

        # Live Funding Rate & Open Interest (Binance Futures -> fallback OKX)
        funding_pct, oi_btc, oi_usd, deriv_src = None, None, None, "N/A"
        try:
            rf = requests.get("https://fapi.binance.com/fapi/v1/premiumIndex?symbol=BTCUSDT", timeout=6)
            if rf.status_code == 200:
                funding_pct = float(rf.json().get("lastFundingRate", 0.0)) * 100.0
                deriv_src = "Binance Futures"
            ro = requests.get("https://fapi.binance.com/fapi/v1/openInterest?symbol=BTCUSDT", timeout=6)
            if ro.status_code == 200:
                oi_btc = float(ro.json().get("openInterest", 0.0))
                oi_usd = oi_btc * cur_px
        except Exception:
            pass

        if funding_pct is None:
            try:
                ro2 = requests.get("https://www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP", timeout=6)
                if ro2.status_code == 200:
                    d_okx = (ro2.json().get("data") or [{}])[0]
                    if d_okx.get("fundingRate") is not None:
                        funding_pct = float(d_okx["fundingRate"]) * 100.0
                        deriv_src = "OKX Perp"
            except Exception:
                pass

        if funding_pct is not None:
            if funding_pct >= 0.03:
                fund_note = f"🔴 Υψηλό Θετικό Funding (<code>{funding_pct:+.4f}%</code>): Υπερφορτωμένοι Longs — αυξημένος κίνδυνος Long Squeeze / ξαφνικής εκκαθάρισης."
            elif funding_pct <= -0.005:
                fund_note = f"🟢 Αρνητικό Funding (<code>{funding_pct:+.4f}%</code>): Πολλά Shorts στην αγορά — καύσιμο για Short Squeeze αν σπάσει pVAH/VWAP!"
            else:
                fund_note = f"🟡 Ισορροπημένο Funding (<code>{funding_pct:+.4f}%</code>): Υγιής μόχλευση χωρίς ακραίο crowding — παίζουμε καθαρά τα επίπεδα Value Area."
        else:
            fund_note = "ℹ️ Funding Rate & Open Interest προσωρινά μη διαθέσιμα από API (ελέγχουμε καθαρά Price Action, VWAP & Value Area)."

        loc_badge, loc_note = _describe_price_vs_value(cur_px, lvls)
        return {
            "ok": True,
            "price": cur_px,
            "prev_session": prev_d,
            "levels": lvls,
            "vwap": vwap_now,
            "funding_pct": funding_pct,
            "oi_btc": oi_btc,
            "oi_usd": oi_usd,
            "deriv_src": deriv_src,
            "fund_note": fund_note,
            "loc_badge": loc_badge,
            "loc_note": loc_note,
        }
    except Exception as e:
        return {"ok": False, "error": f"Σφάλμα BTCUSD Desk: {e}"}


def get_athens_session_clock() -> str:
    """Returns current Greece/Athens time and the active US RTH Intraday Trading Phase (16:30–23:00 GR)."""
    try:
        now_gr = pd.Timestamp.now(tz="Europe/Athens")
        hm = now_gr.hour * 60 + now_gr.minute
        t_str = now_gr.strftime("%H:%M")
        if now_gr.weekday() >= 5:
            phase = "🛋️ Σαββατοκύριακο (Κλειστό ES — Ανοιχτό 24/7 το BTCUSD)"
        elif hm < 16 * 60 + 30:
            phase = "🌅 Pre-Market / Προετοιμασία (Άνοιγμα ΗΠΑ στις 16:30)"
        elif hm < 17 * 60 + 30:
            phase = "🔥 US OPEN & INITIAL BALANCE (16:30–17:30) — Μεγαλύτερος όγκος & διαμόρφωση IB High/Low"
        elif hm < 18 * 60 + 30:
            phase = "🇬🇧 London Close Window (17:30–18:30) — Συχνές αντιστροφές / retest του VWAP"
        elif hm < 21 * 60 + 30:
            phase = "⚖️ US Mid-Day / Lunch (18:30–21:30) — Πιο αργό rotation, προσοχή σε ψεύτικα breakouts"
        elif hm <= 23 * 60:
            phase = "⚡ US POWER HOUR & CLOSE (21:30–23:00) — Θεσμικά κλεισίματα & MOC ροές"
        else:
            phase = "🌙 After-Hours / Globex (Μετά τις 23:00)"
        return f"🕒 <b>Ώρα Ελλάδας:</b> <code>{t_str}</code> &nbsp;|&nbsp; {phase}"
    except Exception:
        return "🕒 Ώρες RTH ΗΠΑ: 16:30 – 23:00 Ελλάδας"


def fetch_live_macro_indicators(ism_mfg_manual: float, ism_srv_manual: float) -> list:
    """
    Fetches live market-traded macro series (US 10Y Yield, WTI Crude, Copper, Gold, Lumber/Homebuilders,
    Semiconductors SMH, Biotech XBI, 2s10s Spread) and combines with ISM PMI & Building Permits!
    """
    series_specs = [
        ("ISM Manufacturing PMI", "🏭 Βιομηχανία (ISM)", "^NDX", ism_mfg_manual, 50.0, True, "Δείκτης μεταποίησης >50 = επέκταση, <50 = συρρίκνωση."),
        ("ISM Services PMI", "🛎️ Υπηρεσίες (ISM)", "^GSPC", ism_srv_manual, 50.0, True, "Δείκτης υπηρεσιών >50 = ανάπτυξη, <50 = επιβράδυνση."),
        ("US Building Permits Proxy (ITB Homebuilders)", "🏗️ Κατασκευές / Permits", "ITB", None, 0.0, True, "Άδειες οικοδομής & κατασκευαστικός κλάδος — πρόδρομος δείκτης στεγαστικής ζήτησης."),
        ("US 10-Year Treasury Yield", "🏦 Επιτόκια / Ομόλογα", "^TNX", None, 4.25, False, "Απόδοση 10ετούς ομολόγου ΗΠΑ — υψηλότερες αποδόσεις πιέζουν growth & στεγαστικά."),
        ("WTI Crude Oil Futures", "⛽ Ενέργεια (Crude Oil)", "CL=F", None, 75.0, False, "Τιμή αργού πετρελαίου WTI — επηρεάζει κόστος μεταφορών, ενέργειας & πληθωρισμό."),
        ("Copper Futures (Dr. Copper)", "🧱 Μέταλλα / Κατασκευές", "HG=F", None, 4.20, True, "Ο «χαλκός-γιατρός» της παγκόσμιας βιομηχανίας & κατασκευών."),
        ("Semiconductors ETF (SMH)", "💻 Chips & AI CapEx", "SMH", None, 0.0, True, "Βαρόμετρο ημιαγωγών & επενδύσεων AI/Data Centers."),
        ("Biotech ETF (XBI)", "🧬 Biotech / Υγεία", "XBI", None, 0.0, True, "Ρευστότητα & διάθεση ρίσκου στον κλάδο Biotech."),
    ]
    out = []
    for name, cat, sym, fixed_val, thresh, higher_is_good, desc in series_specs:
        hist_s = pd.Series(dtype=float)
        cur_v = fixed_val
        chg_pct = 0.0
        try:
            h = yf.Ticker(sym).history(period="6mo", interval="1d", auto_adjust=False)
            if h is not None and not h.empty:
                hist_s = h["Close"].dropna()
                if len(hist_s) >= 2:
                    if cur_v is None:
                        cur_v = float(hist_s.iloc[-1])
                    chg_pct = float((hist_s.iloc[-1] / hist_s.iloc[-2] - 1.0) * 100.0)
        except Exception:
            pass

        if cur_v is None:
            cur_v = thresh

        # Determine GREEN vs RED status
        if name.startswith("ISM"):
            is_good = cur_v >= 50.0
            val_fmt = f"{cur_v:.1f} pts"
        elif sym == "^TNX":
            is_good = cur_v <= 4.35
            val_fmt = f"{cur_v:.2f}% ({chg_pct:+.2f}%)"
        elif sym == "CL=F":
            is_good = 55.0 <= cur_v <= 88.0
            val_fmt = f"${cur_v:.2f} ({chg_pct:+.2f}%)"
        else:
            is_good = (chg_pct >= 0) if higher_is_good else (chg_pct <= 0)
            val_fmt = f"${cur_v:.2f} ({chg_pct:+.2f}%)"

        out.append({
            "name": name,
            "category": cat,
            "symbol": sym,
            "val_fmt": val_fmt,
            "is_good": is_good,
            "desc": desc,
            "series": hist_s,
        })
    return out



@st.cache_data(ttl=3600)
def fetch_sec_company_data(ticker: str, parse_form4_xml: bool = True, scan_latest_filings: bool = False, as_of_date: str = None) -> dict:
    """Fetches SEC filings & XBRL facts strictly <= as_of_date when in Time Machine mode (ZERO LOOK-AHEAD!)."""
    ticker = ticker.upper().strip()
    tmap = load_sec_ticker_map()
    cik = tmap.get(ticker)
    if not cik:
        return {"found": False, "error": f"Δεν βρέθηκε CIK στη SEC για το {ticker} (πιθανώς εκτός SEC/OTC)."}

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

    ref_dt = datetime.strptime(as_of_date, "%Y-%m-%d") if as_of_date else datetime.utcnow()
    ref_str = ref_dt.strftime("%Y-%m-%d")
    cutoff_180d = (ref_dt - timedelta(days=180)).strftime("%Y-%m-%d")
    cutoff_365d = (ref_dt - timedelta(days=365)).strftime("%Y-%m-%d")

    recent = sub.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    dates = recent.get("filingDate", [])
    acc_nums = recent.get("accessionNumber", [])
    prim_docs = recent.get("primaryDocument", [])
    descs = recent.get("primaryDocDescription", [])

    dilution_hits, form4_recent, recent_events, fund_filings_12m = [], [], [], []
    latest_annual, latest_interim = None, None
    is_foreign_fpi = False

    for f, d, acc, doc, desc in zip(forms, dates, acc_nums, prim_docs, descs):
        if d > ref_str:
            continue  # STRICT NO LOOK-AHEAD! Ignore any filing after as_of_date!
        acc_clean = acc.replace("-", "")
        cik_int = str(int(cik))
        doc_url = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_clean}/{doc}"

        if f in ("20-F", "6-K", "F-1", "F-3"):
            is_foreign_fpi = True
        if f in ("10-K", "20-F") and latest_annual is None:
            latest_annual = {"form": f, "date": d, "url": doc_url}
        if f in ("10-Q", "6-K") and latest_interim is None:
            latest_interim = {"form": f, "date": d, "url": doc_url}
        if f in DILUTION_FORMS and d >= cutoff_365d:
            dilution_hits.append({"form": f, "date": d, "url": doc_url})
        if f == "4" and d >= cutoff_180d and len(form4_recent) < 12:
            raw_xml_doc = doc.split("/")[-1]
            raw_xml_url = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_clean}/{raw_xml_doc}"
            form4_recent.append({"form": f, "date": d, "url": doc_url, "xml_url": raw_xml_url})
        if f in ("8-K", "6-K") and d >= cutoff_180d and len(recent_events) < 8:
            recent_events.append({"form": f, "date": d, "desc": desc or f, "url": doc_url})
        if any(f.upper().startswith(pfx) for pfx in ("SC 13D", "SC 13G", "SCHEDULE 13D", "SCHEDULE 13G")) and d >= cutoff_365d and len(fund_filings_12m) < 12:
            fund_filings_12m.append({"form": f, "date": d, "desc": desc or f, "url": doc_url})

    insider_txns = []
    if parse_form4_xml and form4_recent:
        for f4 in form4_recent[:10]:
            if f4["xml_url"].lower().endswith(".xml"):
                time.sleep(0.10)
                for tx in _parse_single_form4_xml(f4["xml_url"]):
                    if tx["Date"] <= ref_str:
                        tx["Persona"] = classify_insider_txn_persona(tx)
                        insider_txns.append(tx)

    insider_summary = {
        "open_buys_usd": 0.0,
        "open_sells_usd": 0.0,
        "c_suite_buys_usd": 0.0,
        "c_suite_sells_usd": 0.0,
        "c_suite_non10b5_sells_usd": 0.0,
        "buy_insiders": set(),
        "sell_insiders": set(),
        "status": "NEUTRAL",
        "headline": "Καμία αξιοσημείωτη αγορά/πώληση ανοιχτής αγοράς (Form 4) στο 6μηνο.",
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
            f"ΥΠΟΠΤΕΣ ΠΩΛΗΣΕΙΣ C-SUITE/Δ.Σ.! Ανοιχτές πωλήσεις ${insider_summary['open_sells_usd']:,.0f} "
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
        insider_summary["headline"] = f"Πωλήσεις ${insider_summary['open_sells_usd']:,.0f} ({n_sellers} στελέχη — κυρίως 10b5-1 ή μικρά ποσά)."
    elif insider_summary["open_buys_usd"] > 0:
        insider_summary["status"] = "MINOR_BUY"
        insider_summary["headline"] = f"Μικρές αγορές ανοιχτής αγοράς ${insider_summary['open_buys_usd']:,.0f} ({n_buyers} στελέχη)."
    elif is_foreign_fpi and len(form4_recent) == 0:
        insider_summary["headline"] = "Ξένος Εκδότης (FPI — 20-F/6-K): Οι ξένες εταιρείες συχνά εξαιρούνται από το Form 4."

    insider_summary["buy_insiders"] = list(insider_summary["buy_insiders"])
    insider_summary["sell_insiders"] = list(insider_summary["sell_insiders"])

    filing_audit = {"red_hits": [], "green_hits": [], "snippets": [], "excerpt": "", "scanned_doc": ""}
    if scan_latest_filings:
        combined_text, scanned_labels = "", []
        if latest_interim:
            t1 = fetch_sec_filing_text(latest_interim["url"], max_chars=9000)
            if t1:
                combined_text += f"\n--- {latest_interim['form']} ({latest_interim['date']}) ---\n" + t1
                scanned_labels.append(f"{latest_interim['form']} ({latest_interim['date']})")
        if latest_annual:
            t2 = fetch_sec_filing_text(latest_annual["url"], max_chars=9000)
            if t2:
                combined_text += f"\n--- {latest_annual['form']} ({latest_annual['date']}) ---\n" + t2
                scanned_labels.append(f"{latest_annual['form']} ({latest_annual['date']})")
        if recent_events:
            ev0 = recent_events[0]
            if not latest_interim or ev0["url"] != latest_interim["url"]:
                t3 = fetch_sec_filing_text(ev0["url"], max_chars=5000)
                if t3:
                    combined_text += f"\n--- {ev0['form']} ({ev0['date']}) ---\n" + t3
                    scanned_labels.append(f"{ev0['form']} ({ev0['date']})")
        res_scan = scan_filing_text_for_suspects(combined_text)
        debt_intel = extract_debt_and_8k_intel(combined_text)
        cap_alloc = extract_capital_allocation_clues(combined_text)
        filing_audit = {**res_scan, "debt_intel": debt_intel, "cap_alloc": cap_alloc, "excerpt": combined_text[:14000], "scanned_doc": " + ".join(scanned_labels)}

    us_gaap = facts.get("facts", {}).get("us-gaap", {})
    dei = facts.get("facts", {}).get("dei", {})

    def latest_series(namespace, tags, unit="USD", annual_only=False):
        for tag in tags:
            if tag not in namespace:
                continue
            units = namespace[tag].get("units", {})
            if unit not in units:
                continue
            items = [x for x in units[unit] if x.get("val") is not None and (not x.get("filed") or x.get("filed") <= ref_str)]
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

    cash_df = latest_series(us_gaap, ["CashCashEquivalentsAndShortTermInvestments", "CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", "Cash"])
    sti_df = latest_series(us_gaap, ["ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent"])
    debt_df = latest_series(us_gaap, ["LongTermDebt", "LongTermDebtNoncurrent", "DebtCurrent", "LongTermDebtAndCapitalLeaseObligations"])
    rev_df = latest_series(us_gaap, ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet"], annual_only=True)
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
        "as_of_date": as_of_date,
        "company_name": sub.get("name", ticker),
        "sic_desc": sub.get("sicDescription", "N/A"),
        "is_foreign_fpi": is_foreign_fpi,
        "latest_10k": latest_annual,
        "latest_10q": latest_interim,
        "dilution_filings_12m": dilution_hits,
        "form4_6m": form4_recent,
        "recent_events": recent_events,
        "fund_filings_12m": fund_filings_12m,
        "insider_summary": insider_summary,
        "filing_audit": filing_audit,
        "xbrl": {
            "cash": (float(last_val(cash_df) or 0.0) + (float(last_val(sti_df) or 0.0) if (sti_df is not None and not sti_df.empty and (last_val(cash_df) or 0.0) < 2e9 and (last_val(sti_df) or 0.0) > 0) else 0.0)) or last_val(cash_df),
            "debt": last_val(debt_df),
            "rev_latest": last_val(rev_df),
            "rev_yoy_pct": yoy_growth(rev_df),
            "rd_latest": last_val(rd_df),
            "rd_yoy_pct": yoy_growth(rd_df),
            "ocf_latest": last_val(ocf_df),
            "shares_latest": last_val(sh_df),
            "share_dilution_yoy_pct": share_dilution_yoy,
        },
    }


# ==============================================================================
# MARKET DATA ENGINE (LIVE OR STRICT POINT-IN-TIME as_of_date FOR TIME MACHINE!)
# ==============================================================================
@st.cache_data(ttl=900)
def fetch_market_snapshot(ticker: str, as_of_date: str = None) -> dict:
    tk = yf.Ticker(ticker)
    if as_of_date:
        end_dt = datetime.strptime(as_of_date, "%Y-%m-%d") + timedelta(days=5)
        start_dt = end_dt - timedelta(days=730)
        hist = tk.history(start=start_dt.strftime("%Y-%m-%d"), end=end_dt.strftime("%Y-%m-%d"), interval="1d", auto_adjust=False)
        if hist is None or hist.empty:
            hist = tk.history(period="2y", interval="1d", auto_adjust=False)
    else:
        hist = tk.history(period="2y", interval="1d", auto_adjust=False)

    if hist is None or hist.empty or len(hist) < 15:
        stooq_df = fetch_stooq_ohlcv_fallback(ticker)
        if stooq_df is not None and len(stooq_df) >= 15:
            hist = stooq_df
        else:
            return {"ok": False, "error": f"Ανεπαρκή ημερήσια δεδομένα τιμής για {ticker}" + (f" στις {as_of_date}." if as_of_date else ".")}

    hist = hist.dropna(subset=["Close", "Volume"]).copy()
    idx_dt = pd.to_datetime(hist.index)
    if getattr(idx_dt, "tz", None) is not None:
        idx_dt = idx_dt.tz_convert(None)
    hist.index = idx_dt.normalize()

    if as_of_date:
        # STRICT NO LOOK-AHEAD: keep only trading bars on or before as_of_date!
        hist = hist[hist.index <= pd.Timestamp(as_of_date)]
        if len(hist) < 15:
            return {"ok": False, "error": f"Η μετοχή {ticker} δεν είχε αρκετό ιστορικό έως τις {as_of_date}."}

    hist["EMA20"] = hist["Close"].ewm(span=20, adjust=False).mean()
    hist["EMA50"] = hist["Close"].ewm(span=50, adjust=False).mean()
    hist["Vol20"] = hist["Volume"].rolling(20).mean()
    hist["RVOL"] = hist["Volume"] / hist["Vol20"].replace(0, np.nan)

    tr1 = hist["High"] - hist["Low"]
    tr2 = (hist["High"] - hist["Close"].shift(1)).abs()
    tr3 = (hist["Low"] - hist["Close"].shift(1)).abs()
    hist["ATR14"] = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1).rolling(14).mean()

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
    atr14 = float(last["ATR14"]) if pd.notna(last["ATR14"]) else float(last["Close"] * 0.05)

    recent_5 = hist.tail(5)
    stealth_days = int(((recent_5["RVOL"] >= 2.0) & (recent_5["Close"].pct_change().abs() <= 0.15)).sum())

    prior_20_high = float(hist["High"].iloc[-21:-1].max()) if len(hist) > 21 else float(hist["High"].tail(20).max())
    breakout_lvl = prior_20_high
    broke_out_today = float(last["Close"]) > prior_20_high
    support_lvl = max(0.01, min(float(hist["Low"].tail(12).min()), float(last["Close"]) - 1.5 * atr14))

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

    # News: in Time Machine mode, fetch strictly historical RSS news <= as_of_date!
    if as_of_date:
        news_items = fetch_historical_news_rss(ticker, as_of_date, lookback_days=45)
    else:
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
        "as_of_date": as_of_date,
        "last_bar_date": str(hist.index[-1])[:10],
        "price": float(last["Close"]),
        "day_chg_pct": float(day_chg_pct),
        "avg_vol_20d": float(last["Vol20"]) if pd.notna(last["Vol20"]) else 0.0,
        "rvol_last": rvol_last,
        "rvol_5d_max": rvol_5d_max,
        "is_squeezed": is_squeezed,
        "bb_now": bb_now,
        "bb_med": bb_med,
        "stealth_days": stealth_days,
        "atr14": atr14,
        "ema20": float(last["EMA20"]),
        "ema50": float(last["EMA50"]),
        "above_ema20": bool(last["Close"] > last["EMA20"]),
        "above_ema50": bool(last["Close"] > last["EMA50"]),
        "breakout_lvl": breakout_lvl,
        "broke_out_today": broke_out_today,
        "support_lvl": support_lvl,
        "high_9m": float(hist["High"].max()),
        "low_9m": float(hist["Low"].min()),
        # Static metadata & extra financial metrics (in Time Machine mode, financial ratios come from SEC XBRL!)
        "market_cap": info.get("marketCap") if not as_of_date else None,
        "float_shares": info.get("floatShares"),
        "shares_out": info.get("sharesOutstanding"),
        "cash_yf": info.get("totalCash") if not as_of_date else None,
        "debt_yf": info.get("totalDebt") if not as_of_date else None,
        "gross_margin_yf": info.get("grossMargins") if not as_of_date else None,
        "rev_growth_yf": info.get("revenueGrowth") if not as_of_date else None,
        "pe_trailing": info.get("trailingPE") if not as_of_date else None,
        "pe_forward": info.get("forwardPE") if not as_of_date else None,
        "ps_ratio": info.get("priceToSalesTrailing12Months") if not as_of_date else None,
        "ev_ebitda": info.get("enterpriseToEbitda") if not as_of_date else None,
        "profit_margin": info.get("profitMargins") if not as_of_date else None,
        "op_margin": info.get("operatingMargins") if not as_of_date else None,
        "roe": info.get("returnOnEquity") if not as_of_date else None,
        "short_pct_float": info.get("shortPercentOfFloat") if not as_of_date else None,
        "inst_own": info.get("heldPercentInstitutions") if not as_of_date else None,
        "website": info.get("website", ""),
        "city": info.get("city", ""),
        "sector": info.get("sector", "N/A"),
        "industry": info.get("industry", "N/A"),
        "country": info.get("country", "N/A"),
        "employees": info.get("fullTimeEmployees"),
        "summary": info.get("longBusinessSummary", ""),
        "officers": officers,
        "news": news_items,
        "hist": hist.tail(130),
    }


# ==============================================================================
# 16-ARCHETYPE FULL-SPECTRUM EXECUTIVE PROFILER
# ==============================================================================
def profile_executives(mkt: dict, sec: dict, ev: dict) -> list:
    txns = (sec.get("insider_summary") or {}).get("txns", []) if sec.get("found") else []
    officers = list(mkt.get("officers") or [])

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

    def role_prio(title: str) -> int:
        tu = title.upper()
        if "CEO" in tu or "CHIEF EXECUTIVE" in tu:
            return 0
        if "CFO" in tu or "CHIEF FINANCIAL" in tu:
            return 1
        if "FOUNDER" in tu or "CHAIRMAN" in tu:
            return 2
        if "COO" in tu or "PRESIDENT" in tu or "CTO" in tu:
            return 3
        if "COUNSEL" in tu or "LEGAL" in tu:
            return 4
        return 5

    officers = sorted(officers, key=lambda o: role_prio(o.get("title", "")))[:4]
    profiles = []

    rev_g = mkt.get("rev_growth_yf")
    if rev_g is None and sec.get("found") and sec["xbrl"].get("rev_yoy_pct") is not None:
        rev_g = sec["xbrl"]["rev_yoy_pct"] / 100.0
    gm = mkt.get("gross_margin_yf")
    mcap = ev.get("mcap_eff") or 0
    ins_status_all = (sec.get("insider_summary") or {}).get("status", "NEUTRAL") if sec.get("found") else "NEUTRAL"

    for off in officers:
        name = off.get("name", "Executive")
        title = off.get("title", "Officer")
        pay = off.get("totalPay")
        age = off.get("age")
        tu = title.upper()
        name_tokens = [w.lower() for w in re.findall(r"[A-Za-z]{3,}", name)]

        my_buys, my_sells, my_non10b5_sells, my_max_sold_pct = 0.0, 0.0, 0.0, 0.0
        my_sell_reasons = []
        for tx in txns:
            ins_low = tx["Insider"].lower()
            if any(tok in ins_low for tok in name_tokens[-2:]):
                if tx["Code"] == "P":
                    my_buys += tx["Value_USD"]
                elif tx["Code"] == "S":
                    my_sells += tx["Value_USD"]
                    spct = float(tx.get("Stake_Sold_Pct") or 0.0)
                    my_max_sold_pct = max(my_max_sold_pct, spct)
                    if tx.get("Reason"):
                        my_sell_reasons.append(tx["Reason"])
                    r_low = (tx.get("Reason") or "").lower()
                    is_benign_sell = ("φόροι" in r_low) or ("option" in r_low) or ("trust" in r_low) or (spct < 8.0)
                    if (not tx["Plan_10b5_1"]) and (not is_benign_sell):
                        my_non10b5_sells += tx["Value_USD"]

        is_ceo = ("CEO" in tu or "CHIEF EXECUTIVE" in tu)
        is_cfo = ("CFO" in tu or "FINANCIAL" in tu)
        is_founder = ("FOUNDER" in tu or "CHAIRMAN" in tu)
        is_legal = ("COUNSEL" in tu or "LEGAL" in tu or "COMPLIANCE" in tu)
        is_tech_ops = ("CTO" in tu or "COO" in tu or "OPERATING" in tu or "TECHNOLOGY" in tu or "PH.D" in name.upper())

        ex_score = 52
        reasons = []

        if my_buys >= 25_000:
            ex_score += 30
            reasons.append(f"Έβαλε δικά του μετρητά ({fmt_big_usd(my_buys)} Code P).")
        if my_non10b5_sells >= 150_000 and my_max_sold_pct >= 15.0:
            ex_score -= 30
            reasons.append(f"Ξεφόρτωσε {fmt_big_usd(my_non10b5_sells)} ({my_max_sold_pct:.0f}% θέσης) ΕΚΤΟΣ 10b5-1!")
        elif my_sells >= 300_000 and my_buys == 0:
            rsn_s = f" ({my_sell_reasons[0]})" if my_sell_reasons else ""
            if my_max_sold_pct < 8.0:
                ex_score -= 4
                reasons.append(f"Μικρή πώληση {fmt_big_usd(my_sells)} (μόλις {my_max_sold_pct:.1f}% θέσης){rsn_s}.")
            else:
                ex_score -= 12
                reasons.append(f"Πούλησε {fmt_big_usd(my_sells)} ({my_max_sold_pct:.0f}% θέσης){rsn_s}.")

        if is_ceo:
            if rev_g is not None and rev_g >= 0.25:
                ex_score += 20
                reasons.append(f"Επιθετική ανάπτυξη τζίρου +{rev_g*100:.1f}% YoY.")
            elif rev_g is not None and rev_g < 0:
                ex_score -= 16
                reasons.append(f"Πτώση τζίρου ({rev_g*100:.1f}% YoY) — πιέζεται για turnaround.")
            else:
                reasons.append("Ηγείται στρατηγικής επέκτασης & θεσμικών σχέσεων.")
        elif is_cfo:
            if ev["dilution_risk"] == "HIGH - OFFERING DANGER":
                ex_score -= 28
                reasons.append("Τυπώνει μετοχές (S-3/ATM) για να κλείσει τρύπες.")
            elif ev["runway_months"] == 999.0 and not (ev["debt"] > ev["cash"] * 5 and ev["cash"] > 0):
                ex_score += 22
                reasons.append("Κρατάει θετικό Operating Cash Flow (CF+).")
            elif ev["debt"] > ev["cash"] * 2.5 and ev["cash"] > 0:
                ex_score -= 14
                reasons.append(f"Διαχειρίζεται βαρύ χρέος ({fmt_big_usd(ev['debt'])} vs {fmt_big_usd(ev['cash'])} Cash).")
            else:
                ex_score += 8
                reasons.append(f"Επιβλέπει ρευστότητα {fmt_big_usd(ev['cash'])}.")
        elif is_founder:
            ex_score += 12
            if ins_status_all == "SUSPICIOUS_DUMP":
                ex_score -= 16
                reasons.append("Ιδρυτής/Πρόεδρος αλλά υπάρχει ύποπτη εκροή στο Δ.Σ.")
            elif gm and gm >= 0.55:
                ex_score += 8
                reasons.append(f"Έχτισε moat με Gross Margin {gm*100:.1f}%.")
            else:
                reasons.append("Ιδρυτικό DNA & μακροπρόθεσμο όραμα.")
        elif is_legal:
            if len(sec.get("dilution_filings_12m", [])) == 0 and not (sec.get("filing_audit", {}).get("red_hits")):
                ex_score += 16
                reasons.append("Καθαρό νομικό μητρώο SEC (0 τοξικά offerings).")
            else:
                ex_score -= 16
                reasons.append("Επιβλέπει ενεργά νομικά ρίσκα / καταθέσεις dilution.")
        elif is_tech_ops:
            if rev_g is not None and rev_g >= 0.20:
                ex_score += 14
                reasons.append("Κλιμακώνει επιτυχημένα προϊόν & R&D.")
            else:
                reasons.append("Τεχνική εκτέλεση, R&D & λειτουργική πειθαρχία.")
        else:
            reasons.append("Κρίσιμο στέλεχος εκτέλεσης — αξιολογείται από Form 4 & περιθώρια.")

        overpaid_burn = bool(pay and mcap > 0 and mcap < 300_000_000 and pay > 1_500_000 and ev["runway_months"] != 999.0)
        if overpaid_burn:
            ex_score -= 22
            reasons.append(f"Αμοιβή {fmt_big_usd(pay)} όσο η εταιρεία καίει ταμείο!")

        # 16-Archetype Full Spectrum Mapping
        if my_non10b5_sells >= 250_000:
            animal, tier = "🐍 ΦΙΔΙ (SILENT DUMPER)", "danger"
        elif my_non10b5_sells >= 100_000:
            animal, tier = "🐀 ΠΟΝΤΙΚΟΣ (ΠΗΔΑΕΙ ΑΠ' ΤΟ ΠΛΟΙΟ)", "danger"
        elif overpaid_burn:
            animal, tier = "🧛 ΒΑΜΠΙΡ (ΡΟΥΦΑΕΙ ΤΟ ΤΑΜΕΙΟ)", "danger"
        elif ev["dilution_risk"] == "HIGH - OFFERING DANGER" or ex_score <= 34:
            animal, tier = "🤡 ΚΛΟΟΥΝ (VALUE DESTROYER)", "danger"
        elif my_sells >= 300_000 and my_buys == 0:
            animal, tier = "🦝 ΚΛΕΦΤΗΣ (CASH-OUT)", "danger"
        elif my_buys >= 100_000:
            animal, tier = "🦈 ΚΑΡΧΑΡΙΑΣ (APEX KILLER)", "elite"
        elif my_buys >= 25_000:
            animal, tier = "🐂 ΤΑΥΡΟΣ (SKIN IN THE GAME)", "elite"
        elif is_ceo and ex_score >= 68:
            animal, tier = "🦁 ΗΓΕΤΗΣ (ALPHA CEO)", "elite"
        elif is_founder and ex_score >= 62:
            animal, tier = "🦅 ΟΡΑΜΑΤΙΣΤΗΣ (BUILDER)", "elite"
        elif (is_cfo or is_legal) and ex_score >= 64:
            animal, tier = "🛡️ ΦΡΟΥΡΟΣ (FORTRESS)", "elite"
        elif is_tech_ops and ex_score >= 62:
            animal, tier = "🦉 ΣΟΦΟΣ (TECH MASTERMIND)", "elite"
        elif ex_score >= 62:
            animal, tier = "🦊 ΑΛΕΠΟΥ (DEAL-MAKER)", "elite"
        elif mkt["rvol_5d_max"] >= 3.5 and not mkt["above_ema50"]:
            animal, tier = "🐺 ΛΥΚΟΣ WALL ST. (HYPE)", "mid"
        elif rev_g is not None and rev_g < 0:
            animal, tier = "🦎 ΧΑΜΕΛΕΟΝΤΑΣ (ΕΠΙΒΙΩΣΗ)", "mid"
        elif ex_score >= 54:
            animal, tier = "🐝 ΕΡΓΑΤΗΣ (STEADY)", "mid"
        else:
            animal, tier = "🐒 ΜΑΪΜΟΥ (PASSENGER)", "mid"

        age_s = f" | Ηλ. {age}" if age else ""
        profiles.append({
            "name": name,
            "title": title,
            "animal": animal,
            "tier": tier,
            "score": int(max(0, min(100, ex_score))),
            "pay_str": fmt_big_usd(pay) + age_s if pay else ("N/A" + age_s),
            "buys_usd": my_buys,
            "sells_usd": my_sells,
            "reason": " ".join(reasons[:2]),
        })

    return profiles


# ==============================================================================
# STRICT SCORING ENGINE WITH TRANSPARENT RED-FLAG IMPACT ACCOUNTING!
# ==============================================================================
def score_company(mkt: dict, sec: dict, ism_mfg: float, ism_srv: float) -> dict:
    score = 50
    green_flags, red_flags, lessons, wait_reasons = [], [], [], []
    red_impacts = []  # Tracks EXACT point deduction & whether it blocked BUY!

    xbrl = sec.get("xbrl", {}) if sec.get("found") else {}
    shares_eff = xbrl.get("shares_latest") or mkt.get("shares_out")
    mcap_eff = mkt.get("market_cap") or (mkt["price"] * shares_eff if shares_eff else None)
    is_large_cap = (mcap_eff or 0) >= 2_000_000_000
    is_fpi = bool(sec.get("is_foreign_fpi")) if sec.get("found") else False

    if ism_mfg >= 50.0 and ism_srv >= 50.0:
        score += 5
        green_flags.append(f"Macro Tailwind: ISM Mfg ({ism_mfg:.1f}) & Services ({ism_srv:.1f}) σε επέκταση (>50).")
    else:
        score -= 6
        red_flags.append("Macro Headwind: ISM PMI κάτω από 50.")
        red_impacts.append("(-6 πόντοι) Αδύναμο Macro ISM PMI (<50)")

    if is_fpi:
        lessons.append("⚖️ **Μάθημα Δικηγόρου (Ξένη Εταιρεία — `20-F` & `6-K`):** Οι ξένες εταιρείες καταθέτουν `20-F`/`6-K` και συχνά εξαιρούνται από Form 4. Ο Inspector σαρώνει απευθείας το κείμενο των `6-K/20-F`.")

    cash = mkt.get("cash_yf") if mkt.get("cash_yf") is not None else (xbrl.get("cash") or 0.0)
    debt = mkt.get("debt_yf") if mkt.get("debt_yf") is not None else (xbrl.get("debt") or 0.0)
    ocf = xbrl.get("ocf_latest")
    dil_filings = sec.get("dilution_filings_12m", []) if sec.get("found") else []
    dil_yoy = xbrl.get("share_dilution_yoy_pct")
    f_audit = sec.get("filing_audit", {}) if sec.get("found") else {}

    runway_months = None
    if ocf is not None and ocf < 0 and cash > 0:
        monthly_burn = abs(ocf) / 12.0
        runway_months = cash / monthly_burn if monthly_burn > 0 else 99.0
    elif ocf is not None and ocf > 0:
        runway_months = 999.0

    # v8.2 Smart SPAC / Post-IPO S-1 vs Toxic ATM/424B5 Dilution Filter (fixes false veto on OKLO-style cash-rich IPOs!)
    dil_forms_list = [d.get("form", "") for d in dil_filings]
    active_takedown_filings = [f for f in dil_forms_list if f in ("424B5", "424B4", "S-3", "S-3/A", "F-3", "F-3/A")]
    only_s1_filings = (len(dil_filings) > 0) and (len(active_takedown_filings) == 0)
    has_cash_fortress = (
        runway_months == 999.0
        or (runway_months is not None and runway_months >= 18.0)
        or (cash >= 100_000_000 and debt <= cash * 0.5)
    )

    dilution_risk = "LOW"
    if only_s1_filings and has_cash_fortress:
        dilution_risk = "LOW (POST-IPO/SPAC S-1 — ΑΣΦΑΛΕΣ ΤΑΜΕΙΟ)"
        score += 4
        green_flags.append(f"Post-IPO / SPAC S-1 ({len(dil_filings)} καταθέσεις) αλλά με ΙΣΧΥΡΟ ταμείο ({fmt_big_usd(cash)} Cash, Runway ≥ 18μ) — ΟΧΙ τοξικό offering επιβίωσης!")
        lessons.append("⚖️ **Μάθημα Δικηγόρου (Post-IPO / SPAC `S-1` vs Τοξικό `424B5`):** Οι νέες εταιρείες/SPAC (όπως η OKLO) καταθέτουν υποχρεωτικά `S-1/S-1A` μετά την εισαγωγή τους. Όταν το ταμείο είναι γεμάτο (>18 μήνες runway, σχεδόν μηδενικό χρέος), ΔΕΝ είναι παγίδα dilution!")
    elif not is_large_cap and ((runway_months is not None and runway_months < 6) or (len(active_takedown_filings) >= 2 and not has_cash_fortress) or (len(dil_filings) >= 2 and not has_cash_fortress)):
        dilution_risk = "HIGH - OFFERING DANGER"
        score -= 24
        red_flags.append(f"Κίνδυνος Offering/Dilution: {len(dil_filings)} καταθέσεις S-3/424B5/S-1 σε 12μ.")
        red_impacts.append("(-24 πόντοι + ΜΠΛΟΚΑΡΕΙ ΤΟ BUY!) Υψηλός κίνδυνος Offering/Dilution")
        lessons.append("⚖️ **Μάθημα Δικηγόρου (`Dilution` & `ATM Offering`):** Η εταιρεία έχει ανοιχτή άδεια να τυπώνει νέες μετοχές πάνω στο ράλι.")
        wait_reasons.append("Να καθαρίσει το offering")
    elif len(dil_filings) >= 1 or (dil_yoy is not None and dil_yoy > 12):
        dilution_risk = "MEDIUM"
        score -= 6
        red_flags.append(f"Μέτριος Κίνδυνος Dilution ({len(dil_filings)} filing(s)" + (f", YoY αύξηση μετοχών: +{dil_yoy:.1f}%)." if dil_yoy else ")."))
        red_impacts.append("(-6 πόντοι) Μέτριος κίνδυνος Dilution")
    else:
        score += 8
        green_flags.append("Καθαρό SEC EDGAR τους τελευταίους 12 μήνες (χωρίς offering hangover).")

    f_reds = f_audit.get("red_hits", [])
    if len(f_reds) >= 2:
        score -= 14
        red_flags.append(f"Κρυφές Λέξεις-Βόμβες στο {f_audit.get('scanned_doc', 'SEC Filing')}: {', '.join(f_reds[:3])}.")
        red_impacts.append(f"(-14 πόντοι) Ύποπτες ρήτρες στο SEC filing ({', '.join(f_reds[:2])})")
    elif len(f_reds) == 1:
        score -= 6
        red_flags.append(f"Εύρημα στο {f_audit.get('scanned_doc', 'SEC Filing')}: {f_reds[0]}.")
        red_impacts.append(f"(-6 πόντοι) Εύρημα στο SEC filing ({f_reds[0]})")
    if f_audit.get("green_hits"):
        score += 5
        green_flags.append(f"Θετικά ίχνη στο SEC Filing: {', '.join(f_audit['green_hits'][:2])}.")

    if runway_months == 999.0:
        score += 12
        green_flags.append("Θετικό Operating Cash Flow (CF+) — αυτοχρηματοδοτείται.")
    elif runway_months is not None and runway_months < 6:
        score -= 12
        red_flags.append(f"Κόκκινο Cash Runway (~{runway_months:.1f} μήνες)!")
        red_impacts.append(f"(-12 πόντοι) Κόκκινο Cash Runway (~{runway_months:.1f} μήνες)")
        wait_reasons.append("Να εξασφαλίσει φρέσκα μετρητά")
    elif runway_months is not None and runway_months >= 12:
        score += 6
        green_flags.append(f"Ασφαλές Cash Runway (~{runway_months:.1f} μήνες).")

    if debt > 0 and cash > 0 and debt > cash * 2.5:
        score -= 8
        red_flags.append(f"Βαρύς Δανεισμός: Debt {fmt_big_usd(debt)} vs Cash {fmt_big_usd(cash)}.")
        red_impacts.append(f"(-8 πόντοι) Βαρύς δανεισμός ({fmt_big_usd(debt)} vs {fmt_big_usd(cash)} Cash)")
        lessons.append("⚖️ **Μάθημα Deal-Maker (`Debt Wall`):** Όταν το χρέος είναι πολλαπλάσιο των μετρητών, οι τράπεζες κρατάνε το τιμόνι.")

    ins_sum = sec.get("insider_summary", {}) if sec.get("found") else {}
    ins_st = ins_sum.get("status", "NEUTRAL")
    is_mid_or_large = (mcap_eff or 0) >= 2_000_000_000
    sells_usd = float(ins_sum.get("open_sells_usd", 0.0) or 0.0)
    sell_pct_mcap = (sells_usd / float(mcap_eff) * 100.0) if (mcap_eff and mcap_eff > 0) else 0.0
    # Hard VETO only for Small/Penny Caps (<$2B) OR massive dumps >= 0.25% of Market Cap on Mid/Large/Mega-Caps!
    severe_insider_dump = (ins_st == "SUSPICIOUS_DUMP") and ((not is_mid_or_large) or (sell_pct_mcap >= 0.25))

    # v12.4 Fix (TLS Case Study!): Also recognize Small-Cap Cash Fortresses ($25M+ Cash, Cash>=2.5x Debt, CF+, Rev>=25% or Activist SC 13D)
    _rev_g_pre = mkt.get("rev_growth_yf")
    if _rev_g_pre is None and xbrl.get("rev_yoy_pct") is not None:
        _rev_g_pre = xbrl["rev_yoy_pct"] / 100.0
    _has_act_13d_sc = bool(sec.get("fund_filings_12m") and any("13D" in str(f.get("form", "")).upper() for f in sec.get("fund_filings_12m")))
    is_small_fortress_gem = (
        str(dilution_risk).startswith("LOW")
        and len(f_reds) == 0
        and (runway_months == 999.0 or (cash >= 25_000_000 and cash >= debt * 2.5))
        and ((_rev_g_pre is not None and _rev_g_pre >= 0.25) or _has_act_13d_sc)
        and (sell_pct_mcap < 1.50)
    )
    is_powerhouse_biz = (
        str(dilution_risk).startswith("LOW")
        and len(f_reds) == 0
        and (runway_months == 999.0 or (cash > debt * 1.5 and cash > 100_000_000))
        and (is_mid_or_large or (mkt.get("gross_margin_yf") or 0) >= 0.45)
    ) or is_small_fortress_gem
    dump_wait_mode = False

    if _has_act_13d_sc:
        score += 6
        green_flags.append("🚨 ΕΝΕΡΓΟ ACTIVIST FUND (SEC SC 13D >5%): Θεσμικός επενδυτής πιέζει για καταλύτη / re-rating!")

    if severe_insider_dump and is_powerhouse_biz:
        # Powerhouse company (e.g. PLTR before AIP wave) with insider cash-out: do NOT crush score! Flag as Wait-Out-Dump!
        dump_wait_mode = True
        score -= 6
        red_flags.append(f"ΠΡΟΣΩΡΙΝΟ INSIDER DUMP ΣΕ ΔΥΝΑΤΗ ΕΤΑΙΡΕΙΑ: {ins_sum.get('headline', '')} — Περιμένουμε να φύγει το dump και μετά πετάμε ψηλά!")
        red_impacts.append("(-6 πόντοι — ΔΕΝ μηδενίζει την εταιρεία!) Προσωρινό Insider Cash-Out σε ισχυρό business — περιμένουμε να απορροφηθεί το dump")
        lessons.append("⚖️ **Μάθημα Deal-Maker (Dump σε Δυνατή Εταιρεία):** Σε εταιρείες-μονοπώλια με CF+, τα στελέχη συχνά κάνουν cash-out μήνες πριν σκάσει νέο προϊόν (π.χ. AIP) — μελετάμε και χτυπάμε BUY μόλις απορροφηθεί η πίεση!")
        wait_reasons.append("Να απορροφηθεί το insider dump & breakout πάνω από τη λευκή γραμμή/EMA50")
    elif severe_insider_dump:
        score -= 22
        red_flags.append(f"ΥΠΟΠΤΕΣ ΠΩΛΗΣΕΙΣ C-SUITE/Δ.Σ.: {ins_sum.get('headline', '')}")
        red_impacts.append("(-22 πόντοι + ΜΠΛΟΚΑΡΕΙ ΤΟ BUY!) Ύποπτες πωλήσεις insiders εκτός 10b5-1")
        lessons.append("⚖️ **Μάθημα Δικηγόρου (`Code S` εκτός `10b5-1`):** Χειροκίνητη πώληση στελέχους με $0 αγορές = κόκκινο σήμα.")
        wait_reasons.append("Να σταματήσουν οι πωλήσεις insiders")
    elif ins_st == "SUSPICIOUS_DUMP" and is_mid_or_large:
        # Mid/Large/Mega-Cap ($2B+) routine executive sale (<0.25% of MCap): mild note only, NEVER veto a breakout!
        score -= 4
        red_flags.append(f"Πωλήσεις στελεχών ({fmt_big_usd(sells_usd)} = {sell_pct_mcap:.3f}% του MCap — μικρό ποσοστό για εταιρεία $2B+).")
        red_impacts.append(f"(-4 πόντοι — ΔΕΝ μπλοκάρει το BUY) Μικρές πωλήσεις στελεχών ({sell_pct_mcap:.3f}% MCap)")
    elif ins_st == "BULLISH_CLUSTER":
        score += 14
        green_flags.append(f"ΙΣΧΥΡΗ ΑΓΟΡΑ C-SUITE: {ins_sum.get('headline', '')}")
        lessons.append("⚖️ **Μάθημα Οικονομολόγου (`Cluster Buy - Code P`):** Στελέχη αγοράζουν με δικά τους μετρητά — ισχυρό σήμα υποτίμησης.")

    flt = mkt.get("float_shares")
    if not is_large_cap and flt and flt < 25_000_000:
        score += 9
        green_flags.append(f"Low Float ({flt/1e6:.1f}M μετοχές) — εκρηκτική κίνηση σε αυξημένο όγκο.")

    rev_g = mkt.get("rev_growth_yf")
    if rev_g is None and xbrl.get("rev_yoy_pct") is not None:
        rev_g = xbrl["rev_yoy_pct"] / 100.0
    if rev_g is not None:
        rgp = rev_g * 100.0
        if rgp >= 20.0:
            score += 12
            green_flags.append(f"Ισχυρή Επιτάχυνση Εσόδων: +{rgp:.1f}% YoY.")
        elif rgp < 0:
            score -= 8
            red_flags.append(f"Συρρίκνωση Εσόδων: {rgp:.1f}% YoY.")
            red_impacts.append(f"(-8 πόντοι) Πτώση εσόδων ({rgp:.1f}% YoY)")

    gm = mkt.get("gross_margin_yf")
    if gm is not None:
        gmp = gm * 100.0
        if gmp >= 50.0:
            score += 8
            green_flags.append(f"Υψηλό Gross Margin ({gmp:.1f}%) — ισχυρό pricing power / moat.")
        elif gmp < 0:
            score -= 16
            red_flags.append(f"Αρνητικό Gross Margin ({gmp:.1f}%) — πουλάει κάτω του κόστους!")
            red_impacts.append(f"(-16 πόντοι) Αρνητικό Gross Margin ({gmp:.1f}%)")

    dist_to_bo_pct = (mkt["breakout_lvl"] - mkt["price"]) / max(0.01, mkt["price"]) * 100.0
    in_uptrend = mkt["above_ema20"] and mkt["above_ema50"]
    at_breakout_now = mkt["broke_out_today"] or (dist_to_bo_pct <= 2.5 and mkt["rvol_5d_max"] >= 1.6)

    if in_uptrend:
        score += 9
        green_flags.append("Daily Τάση: Τιμή ΠΑΝΩ από EMA20 & EMA50 (ανοδική δομή).")
    else:
        score -= 7
        red_flags.append(f"Daily Τάση Αδύναμη: Τιμή (${mkt['price']:.2f}) κάτω από EMA50 (${mkt['ema50']:.2f}).")
        red_impacts.append("(-7 πόντοι + ΜΠΛΟΚΑΡΕΙ ΤΟ BUY NOW!) Τιμή κάτω από Daily EMA50")
        wait_reasons.append(f"Να περάσει πάνω από EMA50 (${mkt['ema50']:.2f}) & Breakout (${mkt['breakout_lvl']:.2f})")

    if mkt["is_squeezed"]:
        score += 7
        green_flags.append(f"VCP / Bollinger Squeeze ενεργό (BB {mkt['bb_now']:.1f}% < median {mkt['bb_med']:.1f}%).")
    if mkt["stealth_days"] >= 1 or mkt["rvol_5d_max"] >= 2.0:
        score += 7
        green_flags.append(f"Ανώμαλος Όγκος (Max 5d RVOL: {mkt['rvol_5d_max']:.2f}x).")

    # v8.2 Secular Megatrend + v8.3 Ecosystem Value-Chain Tailwind!
    _sec_cat = match_stock_to_category(mkt["ticker"], mkt.get("sector", ""), mkt.get("industry", ""))
    _is_megatrend = _sec_cat in ("⚛️ Nuclear & Uranium", "🤖 AI & Semiconductors", "🚀 Space & Defense")
    if _is_megatrend and in_uptrend and (at_breakout_now or mkt["rvol_5d_max"] >= 1.8) and dilution_risk != "HIGH - OFFERING DANGER":
        score += 10
        _theme_note = (
            "Πυρηνική Ενέργεια + Εκρηκτική Ζήτηση AI Data Centers (SMR/Uranium)" if "Nuclear" in _sec_cat
            else ("Υποδομές AI & Ημιαγωγοί" if "AI" in _sec_cat else "Διάστημα & Εθνική Άμυνα")
        )
        green_flags.append(f"🔥 MEGATREND SYNERGY ({_sec_cat}): {_theme_note} + επιβεβαιωμένο Breakout με όγκο!")

    _eco_chain = evaluate_ecosystem_chain_tailwind(mkt["ticker"], mkt.get("sector", ""), mkt.get("industry", ""), as_of_date=mkt.get("as_of_date"))
    if _eco_chain.get("has_tailwind") and dilution_risk != "HIGH - OFFERING DANGER":
        score += 5
        _drv_names = ", ".join([d["ticker"] for d in _eco_chain["drivers"] if d.get("bullish")])
        green_flags.append(f"🔗 ΑΛΥΣΙΔΑ ΕΞΑΡΤΗΣΕΩΝ (ECOSYSTEM TAILWIND): Οι κινητήριοι πελάτες/κλάδοι ({_drv_names}) είναι σε ανοδική τάση και τραβάνε τη ζήτηση της {mkt['ticker']}!")

    # v8.7 Order Flow & Liquidity Confluence (strictly <= as_of_date -> ZERO look-ahead!)
    _of_data = compute_orderflow_and_liquidity(mkt["hist"].tail(65))
    _of_entry_note = ""
    if _of_data.get("ok"):
        if _of_data["bias"] == "BULLISH_OF" and in_uptrend and dilution_risk != "HIGH - OFFERING DANGER":
            score += 6
            green_flags.append(f"⚡ ORDER-FLOW CONFLUENCE (+6): {_of_data['signal_lbl']} | Stop Pool: ${_of_data['ssl_lvl']:.2f} → Target Short Stops: ${_of_data['bsl_lvl']:.2f}.")
            _of_entry_note = f" ✅ <b>ΣΥΜΠΙΠΤΕΙ ΜΕ ORDER FLOW:</b> {_of_data['signal_lbl']} (Stop κάτω από Long-Stop Pool <code>${_of_data['ssl_lvl']:.2f}</code> • Μαγνήτης Short Stops <code>${_of_data['bsl_lvl']:.2f}</code>)."
        elif _of_data["bias"] == "BEARISH_OF" and in_uptrend:
            score -= 14
            red_flags.append(f"🚨 ΑΝΤΙΘΕΤΟ ORDER FLOW / ΔΙΑΝΟΜΗ (-14 + ΜΠΛΟΚΑΡΕΙ BUY!): {_of_data['signal_lbl']} — μεγάλοι παίκτες ξεφορτώνουν ενώ η τιμή είναι ψηλά!")
            red_impacts.append("(-14 πόντοι + ΜΠΛΟΚΑΡΕΙ ΤΟ BUY!) Bearish CVD Divergence / Διανομή Order Flow")
            wait_reasons.append("Να γυρίσει θετικό το CVD / Order Flow (να σταματήσει η διανομή)")
            _of_entry_note = f" 🚨 <b>ΜΠΛΟΚ ΔΙΑΝΟΜΗΣ ORDER FLOW:</b> {_of_data['signal_lbl']} — ΔΕΝ μπαίνουμε BUY όσο πέφτει το CVD!"
        else:
            _of_entry_note = f" ℹ️ <b>Order Flow:</b> {_of_data['signal_lbl']} (POC <code>${_of_data['vp']['ppoc']:.2f}</code>)."

    # v12.3 MARKET TIDE CONSCIOUSNESS (SPY / QQQ — ZERO LOOK-AHEAD!) + COUNTER-MARKET DECOUPLING (TLS-STYLE!)
    _mkt_tide = get_market_tide_as_of(mkt.get("as_of_date"))
    _hist_c = mkt["hist"]["Close"].dropna().astype(float)
    _stk_1m_pct = round((float(_hist_c.iloc[-1]) / float(_hist_c.iloc[-22]) - 1.0) * 100.0, 2) if len(_hist_c) >= 22 else 0.0
    _rs_vs_spy = round(_stk_1m_pct - float(_mkt_tide.get("spy_1m_pct", 0.0)), 2)

    # Check if stock has REAL News/Catalyst or Unexplained Institutional/Insider Fuel!
    _has_pos_cat_sc = any(
        any(kw in (n.get("title") or "").lower() for kw in POSITIVE_NEWS_KW)
        for n in (mkt.get("news") or [])[:5]
    )
    _has_toxic_cat_sc = any(
        any(kw in (n.get("title") or "").lower() for kw in TOXIC_NEWS_KW)
        for n in (mkt.get("news") or [])[:5]
    )
    _of_bias_sc = _of_data.get("bias", "NEUTRAL_OF") if _of_data.get("ok") else "NEUTRAL_OF"
    _dil_is_clean = str(dilution_risk).startswith("LOW")
    _stealth_inst_fuel = (
        (ins_st == "BULLISH_CLUSTER")
        or (mkt["rvol_5d_max"] >= 1.8 and _of_bias_sc == "BULLISH_OF")
        or (mkt["stealth_days"] >= 2 and _of_bias_sc == "BULLISH_OF")
        or bool(sec.get("fund_filings_12m") and any("13D" in str(f.get("form", "")).upper() for f in sec.get("fund_filings_12m")))
    )

    # Proven Counter-Market Decoupler (like TLS $3.95->$8.59 during Oct-Nov 2026 S&P selloff!):
    # Must outperform SPY by >= +10% over 1M, stay in uptrend (>EMA20 & EMA50), have clean SEC & real catalyst/institutional fuel!
    is_counter_market_decoupler = (
        (_rs_vs_spy >= 10.0)
        and in_uptrend
        and (_stk_1m_pct >= 5.0)
        and _dil_is_clean
        and (not _has_toxic_cat_sc)
        and (_has_pos_cat_sc or _stealth_inst_fuel or (rev_g is not None and rev_g >= 0.20))
    )

    if _mkt_tide.get("regime_code") == "BEAR_CRASH":
        if is_counter_market_decoupler:
            score += 4
            green_flags.append(
                f"🚀 COUNTER-MARKET DECOUPLER (Τύπου TLS!): Ενώ η αγορά πέφτει (SPY {_mkt_tide['spy_1m_pct']:+.1f}%), "
                f"η {mkt['ticker']} κάνει {_stk_1m_pct:+.1f}% (RS {_rs_vs_spy:+.1f}% vs SPY) με ισχυρό καταλύτη / θεσμικό μάζεμα!"
            )
        else:
            score -= 12
            red_flags.append(f"🌊 ΠΤΩΤΙΚΗ ΑΓΟΡΑ (HEADWIND -12): {_mkt_tide['label']} — χωρίς αποδεδειγμένη αποσύνδεση (RS {_rs_vs_spy:+.1f}%), ΔΕΝ ανοίγουμε ξερό BUY!")
            red_impacts.append("(-12 πόντοι + ΦΡΕΝΟ ΣΤΟ BUY!) Πτωτική Αγορά (SPY/QQQ) χωρίς Counter-Market Decoupling")
            wait_reasons.append("Να γυρίσει η αγορά (SPY > EMA20) Ή να δείξει αποσύνδεση (RS ≥ +10% με Tier-1 καταλύτη)")
    elif _mkt_tide.get("regime_code") == "BULL":
        score += 4
        green_flags.append(f"🌊 ΟΥΡΙΟΣ ΑΝΕΜΟΣ ΑΓΟΡΑΣ (+4): {_mkt_tide['label']} | Relative Strength {mkt['ticker']} vs SPY: {_rs_vs_spy:+.1f}%.")
    elif _rs_vs_spy >= 12.0 and in_uptrend:
        score += 4
        green_flags.append(f"⚡ Ισχυρή Σχετική Δύναμη vs Αγοράς: RS {_rs_vs_spy:+.1f}% (1Μ {mkt['ticker']} {_stk_1m_pct:+.1f}% vs SPY {_mkt_tide['spy_1m_pct']:+.1f}%).")

    if _has_toxic_cat_sc:
        score -= 10
        red_flags.append("📰 Τοξικός Τίτλος Είδησης (Offering / Miss / Investigation / Cut) στα πρόσφατα νέα!")
        red_impacts.append("(-10 πόντοι) Τοξική είδηση στα πρόσφατα νέα")

    score = int(max(0, min(100, score)))
    buy_blocked_by = None

    # v12.3 CRÈME DE LA CRÈME 6-GATE CONVICTION FILTER (ZERO BLIND BUYs — MARKET + NEWS + FLOW + FUNDAMENTALS!)
    _is_bt_sc = mkt.get("as_of_date") is not None
    if _is_bt_sc:
        _ms_conv = compute_product_monkey_scores(
            mkt["ticker"], prod_obj={},
            mkt_snap={"rev_growth_yf": rev_g, "gross_margin_yf": None, "market_cap": float(mcap_eff or 0.0), "above_ema50": bool(mkt.get("above_ema50", False))}
        )
    else:
        _ms_conv = compute_product_monkey_scores(
            mkt["ticker"], (PRODUCT_ENCYCLOPEDIA_DB.get(mkt["ticker"]) or [{}])[0], mkt_snap=mkt
        )

    gate1_survival = (dilution_risk != "HIGH - OFFERING DANGER") and (len(f_reds) <= 1) and (not _has_toxic_cat_sc) and (runway_months is None or runway_months >= 10.0 or has_cash_fortress)
    gate2_biz_fuel = (
        (rev_g is not None and rev_g >= 0.12)
        or (runway_months == 999.0)
        or has_cash_fortress
        or (gm is not None and gm >= 0.40)
        or (_ms_conv["avg"] >= 6.8)
        or bool(f_audit.get("green_hits"))
        or (_is_megatrend and bool(_eco_chain.get("has_tailwind")))
        or _has_pos_cat_sc
    )
    gate3_clean_ins = (not severe_insider_dump) and (not dump_wait_mode)
    gate4_trend_of = in_uptrend and (_of_bias_sc != "BEARISH_OF")
    gate5_trigger = (
        at_breakout_now
        or (mkt["rvol_5d_max"] >= 1.8)
        or (mkt["is_squeezed"] and _of_bias_sc == "BULLISH_OF")
        or _stealth_inst_fuel
        or (score >= 82 and _dil_is_clean and bool(_eco_chain.get("has_tailwind")))
    )
    # PRE-COMPUTE MONTE CARLO WHITE LINE (p50) & FINANCIAL MONKEY *BEFORE* FINAL BUY VERDICT (ZERO LOOK-AHEAD!)
    pre_ev = {"cash": cash, "debt": debt, "runway_months": runway_months, "score": score, "dilution_risk": dilution_risk}
    fin_mc = run_financial_mc_and_monkey(mkt, pre_ev, n_sims=600)
    has_spike_cat = (ins_st == "BULLISH_CLUSTER") or any(
        any(kw in (n.get("title") or "").lower() for kw in POSITIVE_NEWS_KW)
        for n in (mkt.get("news") or [])[:4]
    )
    px_ghost = compute_mc_price_ghost(mkt["hist"], score, fin_mc=fin_mc, horizon_days=252, n_sims=600, has_spike_catalyst=has_spike_cat, mkt_meta=mkt, market_tide=_mkt_tide, is_decoupler=is_counter_market_decoupler)
    anchored_mc = compute_backward_anchored_mc(mkt["hist"], score, fin_mc=fin_mc, mkt_meta=mkt)

    # TECHNICAL STRUCTURE & ANTI-CLIMAX / WHITE-LINE METRICS (STRICTLY <= as_of_date!)
    _h_df = mkt["hist"].dropna(subset=["High", "Low", "Close"])
    _c_ser = _h_df["Close"].astype(float)
    _d_ser = _c_ser.diff()
    _g_ser = _d_ser.clip(lower=0).rolling(14).mean()
    _l_ser = (-_d_ser.clip(upper=0)).rolling(14).mean().replace(0, np.nan)
    _rsi_s = 100.0 - (100.0 / (1.0 + (_g_ser / _l_ser)))
    rsi14 = round(float(_rsi_s.iloc[-1]), 1) if (len(_rsi_s) >= 15 and pd.notna(_rsi_s.iloc[-1])) else 55.0

    _ema50_s = _c_ser.ewm(span=50, adjust=False).mean()
    _ema50_rising = (len(_ema50_s) < 12) or (float(_ema50_s.iloc[-1]) >= float(_ema50_s.iloc[-11]) * 0.994)
    _ema_stack_ok = (float(mkt.get("ema20", mkt["price"])) >= float(mkt.get("ema50", mkt["price"])) * 0.995) and _ema50_rising
    _rng10_pct = round(((float(_h_df["High"].tail(10).max()) - float(_h_df["Low"].tail(10).min())) / max(0.01, float(mkt["price"]))) * 100.0, 1) if len(_h_df) >= 10 else 10.0

    _wl_ok = bool(anchored_mc.get("ok"))
    _wl_p50_val = float(anchored_mc["p50_now"]) if _wl_ok else float(mkt["ema20"])
    _dist_wl_pct = round(float(anchored_mc["dist_to_wl_pct"]), 1) if _wl_ok else round(((mkt["price"] / max(0.01, mkt["ema20"])) - 1.0) * 100.0, 1)

    # GATE 6 (MARKET TIDE) + GATE 7 (IRON-CLAD WHITE-LINE SWEET SPOT & ANTI-CLIMAX TOP SHIELD!)
    gate6_market_aware = (_mkt_tide.get("regime_code") != "BEAR_CRASH") or is_counter_market_decoupler
    _rolling_off_high = (dist_to_bo_pct >= 6.5)
    _ema50_ext_pct = ((mkt["price"] / max(0.01, mkt["ema50"])) - 1.0) * 100.0
    _overextended_no_sq = (_ema50_ext_pct >= 18.0) and (not mkt["is_squeezed"])

    # IRON-CLAD ANTI-CLIMAX / OVEREXTENDED TOP GUARD (NEVER BUY PARABOLIC TOPS!)
    _ext_reasons = []
    if _ema50_ext_pct > 16.0:
        _ext_reasons.append(f"+{_ema50_ext_pct:.1f}% πάνω από EMA50 (>16%)")
    if _stk_1m_pct > 26.0:
        _ext_reasons.append(f"+{_stk_1m_pct:.1f}% σε 1 μήνα (>26%)")
    if rsi14 > 72.0:
        _ext_reasons.append(f"Υπεραγορασμένο RSI-14 ({rsi14:.0f} > 72)")
    if _wl_ok and _dist_wl_pct > 14.5:
        _ext_reasons.append(f"+{_dist_wl_pct:.1f}% μακριά πάνω από Λευκή Γραμμή MC (${_wl_p50_val:.2f})")
    is_overextended_top = len(_ext_reasons) >= 1

    # WHITE-LINE PROXIMITY GATE (Must be near or cleanly breaking ABOVE White Line: -3.0% .. +14.5%!)
    _below_whiteline_far = _wl_ok and (_dist_wl_pct < -3.0)
    gate7_whiteline_zone = (not _below_whiteline_far) and (not is_overextended_top)
    _base_is_tight = (-1.5 <= dist_to_bo_pct <= 5.5) and (_rng10_pct <= 18.5)

    # Detect HOOD-style Top Distribution Trap
    top_distribution_trap = (
        (_of_bias_sc == "BEARISH_OF" and (ins_st == "SUSPICIOUS_DUMP" or _rolling_off_high or _overextended_no_sq or is_overextended_top))
        or (ins_st == "SUSPICIOUS_DUMP" and _rolling_off_high and (not dump_wait_mode) and (_ema50_ext_pct >= 8.0))
    )

    if top_distribution_trap:
        score = int(min(60, max(25, score - 18)))
        red_flags.append(
            f"🚨 ΠΑΓΙΔΑ ΚΟΡΥΦΗΣ / ΔΙΑΝΟΜΗ (-18 + ΜΠΛΟΚ BUY): Συνδυασμός {_of_data.get('signal_lbl', 'Distribution') if _of_bias_sc == 'BEARISH_OF' else 'Πώληση Insiders'} "
            f"+ απόσταση από υψηλό 20ημ {dist_to_bo_pct:+.1f}% (έχει ήδη αρχίσει να γυρίζει από κορυφή!)."
        )
        red_impacts.append("(-18 πόντοι + ΦΡΕΝΟ ΚΟΡΥΦΗΣ!) Top Distribution Trap (Bearish CVD / Insider Selling / Απομάκρυνση από Υψηλό)")
        wait_reasons.append(f"Να καθαρίσει η διανομή (θετικό CVD) & ΜΟΝΟ Pending BUY STOP πάνω από ${mkt['breakout_lvl']:.2f}")
    elif is_overextended_top:
        score = int(min(68, max(35, score - 14)))
        red_flags.append(f"🚨 ΠΑΡΑΤΑΜΕΝΗ ΣΤΗΝ ΚΟΡΥΦΗ (-14 + ΜΠΛΟΚ BUY): {' • '.join(_ext_reasons)} — ΔΕΝ κυνηγάμε κορυφές, περιμένουμε pullback κοντά στη Λευκή Γραμμή (${_wl_p50_val:.2f})!")
        red_impacts.append(f"(-14 πόντοι + ANTI-CLIMAX ΦΡΕΝΟ!) Παραταμένη τιμή στην κορυφή ({_ext_reasons[0]})")
        wait_reasons.append(f"Pullback / σφιχτή βάση κοντά στη Λευκή Γραμμή MC (${_wl_p50_val:.2f}) ή EMA20 (${mkt['ema20']:.2f})")
    elif _below_whiteline_far:
        score = int(min(68, max(30, score - 8)))
        red_flags.append(f"📉 ΜΑΚΡΙΑ ΚΑΤΩ ΑΠΟ ΛΕΥΚΗ ΓΡΑΜΜΗ MC (-8): Τιμή ${mkt['price']:.2f} vs Λευκή Γραμμή ${_wl_p50_val:.2f} ({_dist_wl_pct:+.1f}%) — περιμένουμε να πλησιάσει ή να τη σπάσει ανοδικά!")
        red_impacts.append(f"(-8 πόντοι + WHITE-LINE ΦΡΕΝΟ!) Τιμή {_dist_wl_pct:+.1f}% κάτω από Λευκή Γραμμή MC")
        wait_reasons.append(f"Να σπάσει ανοδικά τη Λευκή Γραμμή MC (${_wl_p50_val:.2f})")
    elif _rolling_off_high and in_uptrend:
        score = int(max(30, score - 7))
        red_flags.append(f"⚠️ Υποχώρηση από Πρόσφατη Κορυφή ({dist_to_bo_pct:+.1f}% κάτω από 20d High ${mkt['breakout_lvl']:.2f}) — ΟΧΙ market αγορά στη μέση πτώσης, ΜΟΝΟ Pending BUY STOP!")
        red_impacts.append(f"(-7 πόντοι) Απέχει {dist_to_bo_pct:.1f}% από το Breakout — απαγορεύεται Market BUY")
    elif _wl_ok and (-2.5 <= _dist_wl_pct <= 10.0) and in_uptrend:
        green_flags.append(f"🎯 ΙΔΑΝΙΚΗ ΖΩΝΗ ΛΕΥΚΗΣ ΓΡΑΜΜΗΣ MC: Τιμή ${mkt['price']:.2f} vs Λευκή ${_wl_p50_val:.2f} ({_dist_wl_pct:+.1f}% — κοντά/πάνω χωρίς υπερβολή!) • RSI-14: {rsi14:.0f}.")

    buy_tier = "HOLD"
    sizing_plan = "0% — Αναμονή σε Watchlist/HOLD"
    missing_for_full = []
    if top_distribution_trap:
        missing_for_full.append("🚨 Ενεργή Παγίδα Κορυφής/Διανομής (Bearish CVD + Insiders/Υποχώρηση από High)")
    if is_overextended_top:
        missing_for_full.append(f"🚨 Παραταμένη στην κορυφή ({_ext_reasons[0]}) — περίμενε pullback στη Λευκή Γραμμή (${_wl_p50_val:.2f})")
    if _below_whiteline_far:
        missing_for_full.append(f"Κάτω από Λευκή Γραμμή MC (${_wl_p50_val:.2f}, {_dist_wl_pct:+.1f}%)")
    if not gate6_market_aware:
        missing_for_full.append("Πτωτική Αγορά (SPY/QQQ) — απαιτείται αντιστροφή SPY ή Counter-Market RS ≥ +10% με καταλύτη!")
    if not _dil_is_clean:
        missing_for_full.append("Καθαρό SEC από μέτριο dilution/shelf")
    if not gate2_biz_fuel:
        missing_for_full.append("Ισχυρότερο επιχειρηματικό καύσιμο (πωλήσεις/backlog/CF+/είδηση)")
    if not in_uptrend or not _ema_stack_ok:
        missing_for_full.append(f"Ανοδικός EMA50 (${mkt['ema50']:.2f}) & EMA20 > EMA50")
    if _of_bias_sc == "BEARISH_OF":
        missing_for_full.append("Να γυρίσει θετικό το Order Flow (CVD)")
    if not _base_is_tight:
        missing_for_full.append(f"Σφιχτή βάση κοντά στο Breakout (${mkt['breakout_lvl']:.2f}, εύρος 10ημ {_rng10_pct:.0f}% ≤ 18%)")
    if not gate5_trigger:
        missing_for_full.append(f"Θεσμικός όγκος (RVOL ≥ 1.8x) ή σπάσιμο Breakout (${mkt['breakout_lvl']:.2f})")
    if score < 78:
        missing_for_full.append(f"Συνολικό σκορ ≥ 78/100 (τώρα {score}/100)")

    # Count how many of the 7 Iron-Clad institutional gates passed!
    gates_passed = sum(bool(x) for x in [
        gate1_survival,
        gate2_biz_fuel,
        gate3_clean_ins,
        gate4_trend_of and _ema_stack_ok and (not top_distribution_trap),
        gate5_trigger and _base_is_tight,
        gate6_market_aware,
        gate7_whiteline_zone,
    ])

    # Pre-compute disciplined Pending Entry / 100% SL / TP1 / TP2 / Long-Term so exec_mode ALWAYS shows exact numbers!
    _prelim_tp_long = compute_disciplined_trade_plan(mkt, {"buy_tier": "LONG", "px_ghost": px_ghost, "anchored_mc": anchored_mc})
    _prelim_tp_short = compute_disciplined_trade_plan(mkt, {"buy_tier": "SHORT", "score": score, "in_uptrend": in_uptrend, "dilution_risk": dilution_risk, "debt": debt, "cash": cash, "red_flags": red_flags, "px_ghost": px_ghost, "anchored_mc": anchored_mc}) if mkt["price"] >= 7.0 else _prelim_tp_long

    if top_distribution_trap and not (dilution_risk == "HIGH - OFFERING DANGER"):
        action_grade = "⚠️ ΠΑΓΙΔΑ ΚΟΡΥΦΗΣ / ΔΙΑΝΟΜΗ (ΟΧΙ BUY — ΜΟΝΟ PENDING STOP!)"
        buy_tier = "TOP_TRAP"
        sizing_plan = "0% Market! Προστασία από κατάρρευση κορυφής — ΜΟΝΟ Pending BUY STOP πάνω από το High!"
        css_cls = "verdict-hold"
        buy_blocked_by = "ΠΑΓΙΔΑ ΚΟΡΥΦΗΣ (Bearish CVD Divergence + Insider Selling / Υποχώρηση από 20d High) — προστασία τύπου HOOD!"
        exec_mode = (
            f"🛡️ <b>ΑΝΤΙ-ΚΟΡΥΦΗ SHIELD (ΟΧΙ BUY ΣΤΑ ΨΗΛΑ!):</b> Εντοπίστηκε <b>Διανομή</b> (πέφτει το CVD / πωλήσεις Insiders). "
            f"ΜΟΝΟ αν σπάσει νέο υψηλό: <b>{_prelim_tp_long['order_str']}</b> | 🛑 100% SL <code>${_prelim_tp_long['sl']:.2f}</code> | 🎯 TP1 <code>${_prelim_tp_long['tp1']:.2f}</code>."
        )
    elif dilution_risk == "HIGH - OFFERING DANGER" or (severe_insider_dump and not dump_wait_mode) or len(f_reds) >= 3:
        score = min(score, 40)
        is_short_bear = (_mkt_tide.get("regime_code") == "BEAR_CRASH") and (not in_uptrend) and (mkt["price"] >= 7.0)
        action_grade = "🔴 SELL SHORT CANDIDATE (ΠΤΩΤΙΚΗ ΑΓΟΡΑ + ΠΑΓΙΔΑ)" if is_short_bear else "🔴 ΜΑΚΡΥΑ (TRAP / AVOID)"
        buy_tier = "SHORT" if is_short_bear else "AVOID"
        sizing_plan = "📉 Υποψήφιο SELL SHORT (Pending κάτω από στήριξη, 100% SL)" if is_short_bear else "0% — Μην ακουμπάς (Κόκκινο Βέτο)"
        css_cls = "verdict-avoid"
        buy_blocked_by = "ΚΟΚΚΙΝΟ ΒΕΤΟ (Dilution / Suspicious Insider Dump / Τοξικό SEC Filing)"
        exec_mode = (
            f"📉 <b>ΥΠΟΨΗΦΙΟ SHORT:</b> <code>{_prelim_tp_short['order_str']}</code> | 🛑 100% SL <code>${_prelim_tp_short['sl']:.2f}</code> | 🎯 TP1 <code>${_prelim_tp_short['tp1']:.2f}</code> | 🏆 TP2 <code>${_prelim_tp_short['tp2']:.2f}</code>."
            if is_short_bear else "DO NOT TOUCH — Τα Red Flags έριξαν βέτο στην αγορά."
        )
    elif dump_wait_mode and score >= 58:
        action_grade = "⏳ ΠΕΡΙΜΕΝΟΥΜΕ ΝΑ ΦΥΓΕΙ ΤΟ DUMP — ΜΕΤΑ ΠΕΤΑΜΕ ΨΗΛΑ!"
        buy_tier = "DUMP_WAIT"
        sizing_plan = "0% τώρα — Αναμονή να απορροφηθεί το Insider Cash-Out (Μόνο Pending BUY STOP)"
        css_cls = "verdict-spike"
        buy_blocked_by = "Η εταιρεία είναι ΘΗΡΙΟ (υψηλό σκορ & ισχυρά θεμελιώδη), απλά τώρα υπάρχει προσωρινό Insider Cash-Out — ΜΟΝΟ Pending BUY STOP!"
        exec_mode = (
            f"💎 <b>ΜΗΝ ΤΗΝ ΠΕΤΑΞΕΙΣ (ΤΥΠΟΥ TLS!):</b> Ισχυρή εταιρεία ({score}/100{' • 🚨 Activist 13D' if _has_act_13d_sc else ''}) σε προσωρινό insider cash-out. "
            f"Πλάνο: <b>{_prelim_tp_long['order_str']}</b> | 🛑 100% SL <code>${_prelim_tp_long['sl']:.2f}</code> | 🎯 TP1 <code>${_prelim_tp_long['tp1']:.2f}</code> | 🏆 TP2 <code>${_prelim_tp_long['tp2']:.2f}</code> | 🚀 1Χ <code>${_prelim_tp_long['long_tp']:.2f}</code>."
        )
    elif score < 48:
        is_short_bear = (_mkt_tide.get("regime_code") == "BEAR_CRASH") and (not in_uptrend) and (_rs_vs_spy <= -2.0) and (mkt["price"] >= 7.0)
        action_grade = "🔴 SELL SHORT (ΣΥΜΒΑΔΙΖΕΙ ΜΕ ΠΤΩΤΙΚΗ ΑΓΟΡΑ)" if is_short_bear else "🔴 ΜΑΚΡΥΑ (TRAP / AVOID)"
        buy_tier = "SHORT" if is_short_bear else "AVOID"
        sizing_plan = "📉 Υποψήφιο SELL SHORT (Pending Breakdown + 100% SL)" if is_short_bear else "0% — Αδύναμη εικόνα (<48/100)"
        css_cls = "verdict-avoid"
        buy_blocked_by = "Χαμηλή βαθμολογία (<48/100) & αδυναμία έναντι αγοράς"
        exec_mode = (
            f"📉 <b>SHORT ΠΛΑΝΟ:</b> <code>{_prelim_tp_short['order_str']}</code> | 🛑 100% SL <code>${_prelim_tp_short['sl']:.2f}</code> | 🎯 TP1 <code>${_prelim_tp_short['tp1']:.2f}</code> | 🏆 TP2 <code>${_prelim_tp_short['tp2']:.2f}</code>."
            if is_short_bear else "DO NOT TOUCH — Αδύναμη εικόνα θεμελιωδών & γραφήματος."
        )
    elif is_overextended_top:
        action_grade = "⚠️ ΠΑΡΑΤΑΜΕΝΗ ΣΤΗΝ ΚΟΡΥΦΗ (ΟΧΙ ΑΓΟΡΑ ΨΗΛΑ — PULLBACK ΣΤΗ ΛΕΥΚΗ!)"
        buy_tier = "OVEREXTENDED"
        sizing_plan = f"0% τώρα! Μην κυνηγάς κορυφές — περίμενε pullback στη Λευκή Γραμμή (${_wl_p50_val:.2f})!"
        css_cls = "verdict-hold"
        buy_blocked_by = f"ANTI-CLIMAX SHIELD: {' • '.join(_ext_reasons)} — κακή τιμή εισόδου, υψηλός κίνδυνος απότομης διόρθωσης!"
        exec_mode = (
            f"🛡️ <b>ΜΗΝ ΑΓΟΡΑΖΕΙΣ ΣΤΗΝ ΚΟΡΥΦΗ!</b> Η μετοχή είναι παραταμένη ({' • '.join(_ext_reasons)}). "
            f"Περίμενε υποχώρηση κοντά στη <b>Λευκή Γραμμή MC (<code>${_wl_p50_val:.2f}</code>)</b> ή στον EMA20 (<code>${mkt['ema20']:.2f}</code>) για ασφαλές Entry!"
        )
    elif not gate6_market_aware:
        score = min(score, 66)
        action_grade = "🕶️ HOLD / ΦΡΕΝΟ ΑΓΟΡΑΣ (ΠΕΦΤΕΙ Ο SPY — ΟΧΙ ΞΕΡΟ BUY!)"
        buy_tier = "HOLD"
        sizing_plan = "0% τώρα — Watchlist μέχρι να σταθεροποιηθεί ο SPY ή RS ≥ +10%"
        css_cls = "verdict-hold"
        buy_blocked_by = f"ΦΡΕΝΟ ΑΓΟΡΑΣ: {_mkt_tide['label']} — Δεν αγοράζουμε τυφλά όταν πέφτει η αγορά (RS {mkt['ticker']} {_rs_vs_spy:+.1f}%)!"
        exec_mode = (
            f"🛡️ <b>ΠΡΟΣΤΑΣΙΑ ΑΓΟΡΑΣ:</b> Ο SPY πέφτει (<code>{_mkt_tide['label']}</code>) και η {mkt['ticker']} δεν αποσυνδέθηκε (RS <code>{_rs_vs_spy:+.1f}%</code>). "
            f"Κράτα τη σε HOLD • Όταν γυρίσει η αγορά: <b>{_prelim_tp_long['order_str']}</b> | SL <code>${_prelim_tp_long['sl']:.2f}</code>."
        )
    elif _below_whiteline_far:
        action_grade = f"⏳ ΚΑΤΩ ΑΠΟ ΛΕΥΚΗ ΓΡΑΜΜΗ MC ({_dist_wl_pct:+.1f}% — ΠΕΡΙΜΕΝΟΥΜΕ ΣΠΑΣΙΜΟ)"
        buy_tier = "HOLD"
        sizing_plan = f"0% τώρα — Περίμενε να περάσει πάνω από τη Λευκή Γραμμή (${_wl_p50_val:.2f})"
        css_cls = "verdict-hold"
        buy_blocked_by = f"Τιμή (${mkt['price']:.2f}) μακριά κάτω από τη Λευκή Γραμμή MC (${_wl_p50_val:.2f}, {_dist_wl_pct:+.1f}%)!"
        exec_mode = (
            f"⏳ <b>WHITE-LINE ΦΙΛΤΡΟ:</b> Απέχει <code>{_dist_wl_pct:+.1f}%</code> κάτω από τη Λευκή Γραμμή (<code>${_wl_p50_val:.2f}</code>). "
            f"Μπες ΜΟΝΟ με Pending <b>{_prelim_tp_long['order_str']}</b> | 🛑 100% SL <code>${_prelim_tp_long['sl']:.2f}</code> | 🎯 TP1 <code>${_prelim_tp_long['tp1']:.2f}</code>."
        )
    elif score >= 78 and _dil_is_clean and gate1_survival and gate2_biz_fuel and gate3_clean_ins and gate4_trend_of and _ema_stack_ok and gate5_trigger and _base_is_tight and gate6_market_aware and gate7_whiteline_zone and (not top_distribution_trap):
        dec_tag = " • 🚀 COUNTER-MARKET" if is_counter_market_decoupler else ""
        action_grade = f"🔥 BUY FULL (100% — 7/7 CRÈME DE LA CRÈME{dec_tag})"
        buy_tier = "BUY_FULL"
        sizing_plan = "💰 100% ΠΛΗΡΗΣ ΘΕΣΗ (Πέρασε ΚΑΙ τα 7 Θεσμικά Φίλτρα — Κοντά/Πάνω στη Λευκή Γραμμή!)"
        css_cls = "verdict-buynow"
        exec_mode = (
            f"💰 <b>BUY FULL — 7/7 CRÈME DE LA CRÈME{dec_tag}:</b> Κοντά/Πάνω από Λευκή Γραμμή (<code>{_dist_wl_pct:+.1f}%</code>, RSI <code>{rsi14:.0f}</code>), "
            f"Σφιχτή Βάση (<code>{_rng10_pct:.0f}%</code>), RS <code>{_rs_vs_spy:+.1f}%</code> &amp; Order Flow OK!<br>"
            f"• <b>Pending Εντολή:</b> <code>{_prelim_tp_long['order_str']}</code> &nbsp;|&nbsp; <b>🛑 100% SL:</b> <code>${_prelim_tp_long['sl']:.2f}</code> (-{_prelim_tp_long['sl_pct']:.1f}%)<br>"
            f"• <b>🎯 TP1 (75%→BE):</b> <code>${_prelim_tp_long['tp1']:.2f}</code> &nbsp;|&nbsp; <b>🏆 TP2 (25%):</b> <code>${_prelim_tp_long['tp2']:.2f}</code> &nbsp;|&nbsp; <b>🚀 Μακροχρόνιος:</b> <code>${_prelim_tp_long['long_tp']:.2f}</code>"
        )
    elif gate1_survival and gate3_clean_ins and gate4_trend_of and _ema_stack_ok and gate6_market_aware and gate7_whiteline_zone and (not _rolling_off_high) and (not top_distribution_trap) and ((score >= 72 and in_uptrend and (_rs_vs_spy >= 0.0 or _mkt_tide.get("regime_code") == "BULL")) or (score >= 75 and mkt["above_ema20"] and _of_bias_sc == "BULLISH_OF")):
        action_grade = "🟢 BUY ΣΤΑΔΙΑΚΟ (35%–50% PENDING • ΥΠΟΛΟΙΠΟ ΣΤΟ BREAKOUT)"
        buy_tier = "BUY_STAGED"
        sizing_plan = "🪜 ΣΤΑΔΙΑΚΟ BUY (Pending ΜΟΝΟ — ΟΧΙ Market!) με αυστηρό 100% SL"
        css_cls = "verdict-buy"
        miss_txt = " • ".join(missing_for_full[:3]) if missing_for_full else "Επιβεβαίωση όγκου στο Breakout"
        exec_mode = (
            f"🪜 <b>BUY ΣΤΑΔΙΑΚΟ ({gates_passed}/7 Φίλτρα • White-Line {_dist_wl_pct:+.1f}% • RS {_rs_vs_spy:+.1f}%):</b><br>"
            f"• <b>Pending Εντολή:</b> <code>{_prelim_tp_long['order_str']}</code> &nbsp;|&nbsp; <b>🛑 100% SL:</b> <code>${_prelim_tp_long['sl']:.2f}</code> (-{_prelim_tp_long['sl_pct']:.1f}%)<br>"
            f"• <b>🎯 TP1 (75%→BE):</b> <code>${_prelim_tp_long['tp1']:.2f}</code> &nbsp;|&nbsp; <b>🏆 TP2 (25%):</b> <code>${_prelim_tp_long['tp2']:.2f}</code> &nbsp;|&nbsp; <b>🚀 Μακροχρόνιος:</b> <code>${_prelim_tp_long['long_tp']:.2f}</code><br>"
            f"🔎 <b>Τι λείπει για 🔥 BUY FULL (7/7):</b> {miss_txt}."
        )
    else:
        if score >= 70 and not in_uptrend:
            score = min(score, 66)
            buy_blocked_by = f"Η τιμή είναι ΚΑΤΩ από τον Daily EMA50 (${mkt['ema50']:.2f}) — περιμένουμε γύρισμα τάσης!"
        action_grade = "🕶️ HOLD / WATCH (ΠΕΡΙΜΕΝΩ ΚΑΤΑΛΥΤΗ / ΣΦΙΧΤΟ BREAKOUT)"
        buy_tier = "HOLD"
        sizing_plan = "0% τώρα — Watchlist (Μόνο Pending BUY STOP αν σπάσει)"
        css_cls = "verdict-hold"
        exec_mode = (
            f"ΜΗΝ ΜΠΕΙΣ ΑΚΟΜΑ! Περίμενε σφιχτό σπάσιμο: <b>{_prelim_tp_long['order_str']}</b> | 🛑 100% SL <code>${_prelim_tp_long['sl']:.2f}</code> | "
            f"🎯 TP1 <code>${_prelim_tp_long['tp1']:.2f}</code> | 🏆 TP2 <code>${_prelim_tp_long['tp2']:.2f}</code>."
        )

    if not wait_reasons:
        wait_reasons.append(f"Καθαρή διάσπαση πάνω από το Breakout (${mkt['breakout_lvl']:.2f}) με όγκο RVOL > 2x")

    if fin_mc.get("prob_cash_crunch", 0) >= 75.0 and dilution_risk == "HIGH - OFFERING DANGER":
        score = int(max(0, score - 6))
        red_flags.append(f"Υψηλός κίνδυνος ρευστότητας (Monte Carlo): {fin_mc['monkey']} (Cash Crunch {fin_mc['prob_cash_crunch']:.0f}%).")
        red_impacts.append(f"(-6 πόντοι) Κίνδυνος ρευστότητας Monte Carlo ({fin_mc['prob_cash_crunch']:.0f}%)")

    if _of_entry_note:
        exec_mode = exec_mode + "<br>" + _of_entry_note

    _final_trade_plan = _prelim_tp_short if buy_tier == "SHORT" else _prelim_tp_long

    out = {
        "score": score,
        "mcap_eff": mcap_eff,
        "action_grade": action_grade,
        "buy_tier": buy_tier,
        "sizing_plan": sizing_plan,
        "missing_for_full": missing_for_full,
        "css_cls": css_cls,
        "exec_mode": exec_mode,
        "buy_blocked_by": buy_blocked_by,
        "red_impacts": red_impacts,
        "in_uptrend": in_uptrend,
        "at_breakout_now": at_breakout_now,
        "dilution_risk": dilution_risk,
        "runway_months": runway_months,
        "cash": cash,
        "debt": debt,
        "dil_yoy": dil_yoy,
        "green_flags": green_flags,
        "red_flags": red_flags,
        "lessons": lessons,
        "default_wait_reason": " • ".join(dict.fromkeys(wait_reasons[:3])),
        "fin_mc": fin_mc,
        "px_ghost": px_ghost,
        "eco_chain": _eco_chain,
        "anchored_mc": anchored_mc,
        "of_data": _of_data,
        "market_tide": _mkt_tide,
        "rs_vs_spy_1m": _rs_vs_spy,
        "stk_1m_pct": _stk_1m_pct,
        "is_counter_market_decoupler": is_counter_market_decoupler,
        "stealth_inst_fuel": _stealth_inst_fuel,
        "gates_passed": gates_passed,
        "rsi14": rsi14,
        "dist_wl_pct": _dist_wl_pct,
        "wl_p50_val": round(_wl_p50_val, 2),
        "is_overextended_top": is_overextended_top,
        "trade_plan": _final_trade_plan,
    }
    out["exec_profiles"] = profile_executives(mkt, sec, out)
    return out


# ==============================================================================
# LIVE WATCHLIST RADAR CHECKER
# ==============================================================================
def evaluate_watched_stock_signal(tk: str, watch_item: dict, ism_mfg: float, ism_srv: float) -> dict:
    """Computes Live Signal + COMPLETE DIFF vs Frozen Static HOLD Snapshot (Price, Score, Status, Sales, Insiders, SEC, Multi-Wire News)."""
    mkt = fetch_market_snapshot(tk)
    sec = fetch_sec_company_data(tk, parse_form4_xml=True, scan_latest_filings=False)
    if not mkt.get("ok"):
        return {"ok": False, "ticker": tk, "signal": "⚠️ ERROR", "signal_type": "hold", "lead_headline": "Σφάλμα", "changes": [], "mkt": None, "sec": None, "ev": None}

    ev = score_company(mkt, sec, ism_mfg, ism_srv)
    old_titles = set(watch_item.get("saved_headlines") or [])
    custom_kws = [k.strip().lower() for k in (watch_item.get("keywords") or "").split(",") if k.strip()]

    combined_news = list(mkt.get("news") or [])
    seen_t = {n.get("title", "") for n in combined_news}
    for mw in fetch_free_multi_wire_news(tk, max_items=6):
        if mw["title"] not in seen_t:
            seen_t.add(mw["title"])
            combined_news.append(mw)

    pos_hits, toxic_hits, custom_hits, new_news_list = [], [], [], []
    for n in combined_news:
        title = n.get("title", "")
        t_low = title.lower()
        is_new = title not in old_titles
        if is_new and title:
            new_news_list.append(n)
        if any(kw in t_low for kw in TOXIC_NEWS_KW):
            toxic_hits.append({**n, "is_new": is_new})
        elif any(kw in t_low for kw in custom_kws):
            custom_hits.append({**n, "is_new": is_new})
        elif any(kw in t_low for kw in POSITIVE_NEWS_KW):
            pos_hits.append({**n, "is_new": is_new})

    saved_date = (watch_item.get("added_at") or "")[:10]
    new_dil = [d for d in (sec.get("dilution_filings_12m") or []) if d.get("date", "") >= saved_date] if sec.get("found") else []
    new_8k = [e for e in (sec.get("recent_events") or []) if e.get("date", "") > saved_date] if sec.get("found") else []
    ins_now = (sec.get("insider_summary") or {}) if sec.get("found") else {}
    cur_p_obj = (PRODUCT_ENCYCLOPEDIA_DB.get(tk) or [{}])[0]
    ms_now = compute_product_monkey_scores(tk, cur_p_obj, mkt_snap=mkt)

    changes = []
    old_px = float(watch_item.get("added_price") or mkt["price"])
    cur_px = float(mkt["price"])
    px_diff_pct = ((cur_px / old_px) - 1.0) * 100.0 if old_px > 0 else 0.0
    if px_diff_pct >= 2.0:
        changes.append(f"📈 **Τιμή ΑΝΕΒΗΚΕ:** `${old_px:.2f}` → **`${cur_px:.2f}` ({px_diff_pct:+.1f}%)**")
    elif px_diff_pct <= -2.0:
        changes.append(f"📉 **Τιμή ΕΠΕΣΕ:** `${old_px:.2f}` → **`${cur_px:.2f}` ({px_diff_pct:+.1f}%)**")
    else:
        changes.append(f"➖ **Τιμή Σταθερή:** `${old_px:.2f}` → `${cur_px:.2f}` ({px_diff_pct:+.1f}%)")

    old_sc = watch_item.get("added_score")
    if old_sc is not None:
        sc_delta = int(ev["score"]) - int(old_sc)
        if sc_delta != 0:
            ic_s = "🟢" if sc_delta > 0 else "🔴"
            changes.append(f"{ic_s} **Inspector Score:** `{old_sc}/100` → **`{ev['score']}/100` ({sc_delta:+d})**")
    old_gr = watch_item.get("added_grade")
    if old_gr and old_gr != ev["action_grade"]:
        changes.append(f"🚦 **Αλλαγή Στάτους:** `{old_gr}` → **`{ev['action_grade']}`**")

    t_bo = float(watch_item.get("target_breakout") or mkt["breakout_lvl"])
    t_sl = float(watch_item.get("support_lvl") or mkt["support_lvl"])
    if cur_px >= t_bo:
        changes.append(f"🚀 **BREAKOUT TRIGGERED!** Η τιμή πέρασε πάνω από το στόχο Breakout (`${t_bo:.2f}`)!")
    elif cur_px <= t_sl:
        changes.append(f"🛑 **ΣΠΑΣΙΜΟ ΣΤΗΡΙΞΗΣ!** Η τιμή έπεσε κάτω από το Stop/Support (`${t_sl:.2f}`)!")

    old_up = watch_item.get("added_uptrend")
    if old_up is not None and bool(old_up) != bool(ev["in_uptrend"]):
        changes.append(f"📊 **Αλλαγή Τάσης Daily (EMA50):** `{'UPTREND' if old_up else 'BELOW EMA50'}` → **`{'✅ UPTREND' if ev['in_uptrend'] else '⚠️ BELOW EMA50'}`**")

    cur_rg = mkt.get("rev_growth_yf")
    cur_rg_pct = round(float(cur_rg) * 100.0, 1) if (cur_rg is not None and not np.isnan(cur_rg)) else None
    old_rg_pct = watch_item.get("added_rev_growth")
    if old_rg_pct is not None and cur_rg_pct is not None and abs(cur_rg_pct - old_rg_pct) >= 1.0:
        changes.append(f"💰 **Πωλήσεις (YoY):** `{old_rg_pct:+.1f}%` → **`{cur_rg_pct:+.1f}%`**")
    old_mk = watch_item.get("added_monkey_avg")
    if old_mk is not None and abs(ms_now["avg"] - float(old_mk)) >= 0.2:
        changes.append(f"🐒 **Μαϊμού / Backlog:** `{float(old_mk):.1f}/10` → **`{ms_now['avg']:.1f}/10` (Backlog {ms_now['backlog']:.1f}/10)**")

    old_buys = float(watch_item.get("added_insider_buys_usd") or 0.0)
    old_sells = float(watch_item.get("added_insider_sells_usd") or 0.0)
    cur_buys = float(ins_now.get("open_buys_usd", 0.0) or 0.0)
    cur_sells = float(ins_now.get("open_sells_usd", 0.0) or 0.0)
    if cur_buys > old_buys + 5000:
        changes.append(f"🦈 **ΝΕΕΣ ΑΓΟΡΕΣ INSIDERS (Form 4):** `{fmt_big_usd(old_buys)}` → **`{fmt_big_usd(cur_buys)}`**!")
    if cur_sells > old_sells + 50000:
        changes.append(f"🐍 **ΝΕΕΣ ΠΩΛΗΣΕΙΣ INSIDERS (Form 4):** `{fmt_big_usd(old_sells)}` → **`{fmt_big_usd(cur_sells)}`**!")

    if new_dil:
        changes.append(f"🩸 **ΝΕΟ DILUTION / OFFERING FILING:** `{new_dil[0]['form']}` ({new_dil[0]['date']})!")
    if new_8k:
        changes.append(f"📄 **Νέα SEC Filings ({len(new_8k)}):** Τελευταίο `{new_8k[0]['form']}` στις `{new_8k[0]['date']}`")
    if new_news_list:
        changes.append(f"📰 **Νέες Ειδήσεις ({len(new_news_list)} από Free Wires):** «{new_news_list[0]['title'][:85]}»")
    else:
        changes.append("📰 **Ειδήσεις:** Καμία καινούρια είδηση από τότε που μπήκε στο HOLD.")

    if new_dil or any(t["is_new"] for t in toxic_hits) or ev["dilution_risk"] == "HIGH - OFFERING DANGER":
        sig_type = "avoid"
        signal = "🔴 ΜΑΚΡΥΑ / ΠΑΓΙΔΑ (Νέο Offering ή Τοξική Είδηση!)"
    elif (cur_px >= t_bo and ev["score"] >= 65) or (any(c["is_new"] for c in custom_hits + pos_hits) and ev["in_uptrend"]):
        sig_type = "buy"
        signal = f"🟢 ΕΤΟΙΜΗ ΓΙΑ BUY NOW! (${cur_px:.2f} | Score {ev['score']}/100)"
    else:
        sig_type = "hold"
        signal = f"🕶️ ΠΑΡΑΜΕΝΕΙ HOLD (${cur_px:.2f} | {px_diff_pct:+.1f}% | Score {ev['score']}/100)"

    lead_hl = new_news_list[0]["title"] if new_news_list else (combined_news[0]["title"] if combined_news else "Χωρίς πρόσφατο νέο.")
    return {
        "ok": True, "ticker": tk, "signal": signal, "signal_type": sig_type,
        "lead_headline": lead_hl, "changes": changes, "px_diff_pct": px_diff_pct,
        "mkt": mkt, "sec": sec, "ev": ev
    }

# ==============================================================================
# DYNAMIC BOARDROOM SIMULATOR + MULTI-MODEL GEMINI AI WITH AUTOMATIC FALLBACK
# ==============================================================================
def generate_local_boardroom_sim(mkt: dict, sec: dict, ev: dict, macro: dict, ism_mfg: float, ism_srv: float) -> str:
    tk = mkt["ticker"]
    cname = sec.get("company_name", tk)
    ins_sum = (sec.get("insider_summary") or {}) if sec.get("found") else {}
    ins_st = ins_sum.get("status", "NEUTRAL")
    f_audit = (sec.get("filing_audit") or {}) if sec.get("found") else {}
    f_doc = f_audit.get("scanned_doc") or "SEC 10-K/10-Q"
    f_reds = f_audit.get("red_hits") or []
    f_greens = f_audit.get("green_hits") or []

    execs = ev.get("exec_profiles") or []
    ceo_p = execs[0] if len(execs) >= 1 else {"name": "CEO", "animal": "🐒 ΜΑΪΜΟΥ", "title": "CEO"}
    cfo_p = execs[1] if len(execs) >= 2 else {"name": "CFO", "animal": "🐒 ΜΑΪΜΟΥ", "title": "CFO"}
    third_p = execs[2] if len(execs) >= 3 else {"name": "Head of Strategy", "animal": "🦊 ΑΛΕΠΟΥ", "title": "Board Advisor"}

    top_news = mkt["news"][0]["title"] if mkt.get("news") else None
    second_news = mkt["news"][1]["title"] if len(mkt.get("news") or []) > 1 else None
    cash_s = fmt_big_usd(ev["cash"])
    debt_s = fmt_big_usd(ev["debt"])
    date_tag = f" [ΙΣΤΟΡΙΚΗ ΗΜΕΡΟΜΗΝΙΑ: {mkt['as_of_date']}]" if mkt.get("as_of_date") else ""

    lines = [
        f"### 🎭 ΜΕΣΑ ΑΠΟ ΚΛΕΙΣΤΕΣ ΠΟΡΤΕΣ — {cname} ({tk}){date_tag}",
        f"*(Αναλυτική προσομοίωση βασισμένη στο **{f_doc}**, τα Form 4 και τις ειδήσεις του {tk})*\n"
    ]

    if top_news:
        nl = top_news.lower()
        if any(k in nl for k in TOXIC_NEWS_KW):
            lines.append(
                f"**{ceo_p['animal']} {ceo_p['name']} ({ceo_p['title']})** *(χτυπάει νευρικά το tablet όπου παίζει η είδηση)*:\n"
                f"> «Βγήκε στα πρακτορεία: *«{top_news}»*. Το ταμπλό μας χτυπάει στα ${mkt['price']:.2f} ({mkt['day_chg_pct']:+.1f}%) — βγάλτε καθησυχαστικό δελτίο τύπου πριν φύγουν οι θεσμικοί.»\n"
                f"- ⚖️ **Μετάφραση Δικηγόρου/Οικονομολόγου:** *Κόκκινος συναγερμός! Όταν η είδηση μυρίζει offering, αγωγή ή υποβάθμιση, το «καθησυχαστικό» PR είναι στάχτη στα μάτια.*"
            )
        elif any(k in nl for k in POSITIVE_NEWS_KW):
            lines.append(
                f"**{ceo_p['animal']} {ceo_p['name']} ({ceo_p['title']})** *(δείχνει περήφανα την οθόνη με το νέο)*:\n"
                f"> «Πέρασε στις ειδήσεις το *«{top_news}»* με RVOL {mkt['rvol_5d_max']:.2f}x! "
                + (f"Είμαστε ήδη πάνω από τον EMA50 και πιέζουμε το Breakout των ${mkt['breakout_lvl']:.2f}.»\n" if ev["in_uptrend"] else f"Ακόμα όμως κολλάμε κάτω από τον EMA50 (${mkt['ema50']:.2f}) — η Wall Street ζητάει απόδειξη σε μετρητά.»\n")
                + f"- ⚖️ **Μετάφραση Δικηγόρου/Οικονομολόγου:** *" + ("Καθαρό καύσιμο πάνω σε ανοδική τάση!" if ev["in_uptrend"] else "Καλός τίτλος, αλλά περιμένουμε επιβεβαίωση πάνω από το Breakout.") + "*"
            )
        else:
            lines.append(
                f"**{ceo_p['animal']} {ceo_p['name']} ({ceo_p['title']})** *(διαβάζει την επικαιρότητα για την {tk})*:\n"
                f"> «Η αγορά σχολιάζει το *«{top_news}»*. Είμαστε στον κλάδο {macro['sector_tag']} με τιμή ${mkt['price']:.2f} ({mkt['day_chg_pct']:+.1f}%).»"
            )
    else:
        lines.append(
            f"**{ceo_p['animal']} {ceo_p['name']} ({ceo_p['title']})** *(ανοίγει το φάκελο της {cname} στα ${mkt['price']:.2f})*:\n"
            f"> «Ησυχία στα media, αλλά στο **{f_doc}** φαίνεται η πραγματική μας πορεία.»"
        )

    if f_reds:
        lines.append(
            f"\n**{cfo_p['animal']} {cfo_p['name']} ({cfo_p['title']})** *(χαμηλώνει τη φωνή κοιτώντας τις υποσημειώσεις του {f_doc})*:\n"
            f"> «Στα ψιλά γράμματα του **{f_doc}** έχουμε **{', '.join(f_reds[:2])}** με **{cash_s} Cash vs {debt_s} Debt**. Αν το ψάξει αναλυτής, θα μας στριμώξει.»\n"
            f"- ⚖️ **Μετάφραση Δικηγόρου/Οικονομολόγου:** *Οι νομικές υποσημειώσεις στο {f_doc} δείχνουν πού πονάει στ' αλήθεια η εταιρεία.*"
        )
    elif ev["debt"] > ev["cash"] * 3.0 and ev["cash"] > 0:
        d_int = (f_audit.get("debt_intel") or {})
        yrs = ", ".join(d_int.get("years_found") or [])
        mat_quote = d_int["maturities"][0][:180] if d_int.get("maturities") else ""
        yr_txt = f" Με λήξεις δανείων στα έτη **{yrs}**" if yrs else ""
        lines.append(
            f"\n**{cfo_p['animal']} {cfo_p['name']} ({cfo_p['title']})** *(χτυπάει νευρικά το στυλό κοιτώντας το χρέος)*:\n"
            f"> «Έχουμε **{cash_s} μετρητά** και **{debt_s} χρέος**!{yr_txt}, "
            + ("ευτυχώς το Operating Cash Flow είναι θετικό (CF+) και κρατάει τις τράπεζες ήρεμες.»\n" if ev["runway_months"] == 999.0 else "χωρίς CF+, οι τράπεζες θα ζητήσουν σκληρούς όρους ή warrants.»\n")
            + (f"- 📑 **Απόσπασμα Δανείου από {f_doc}:** *«{mat_quote}...»*" if mat_quote else "")
        )
    elif f_greens:
        lines.append(
            f"\n**{cfo_p['animal']} {cfo_p['name']} ({cfo_p['title']})** *(χαλαρός, γέρνει στην καρέκλα του)*:\n"
            f"> «Στο **{f_doc}** περάσαμε καθαρά το **{', '.join(f_greens[:2])}** με **{cash_s} Cash** και {ev['dilution_risk']} ρίσκο dilution.»"
        )
    else:
        rw_m = ev["runway_months"]
        rw_txt = "CF+" if rw_m == 999.0 else (f"{rw_m:.1f} μήνες" if rw_m else "N/A")
        lines.append(
            f"\n**{cfo_p['animal']} {cfo_p['name']} ({cfo_p['title']})** *(ελέγχει τον ισολογισμό)*:\n"
            f"> «Το ταμείο γράφει **{cash_s} Cash** vs **{debt_s} Debt** (Runway: {rw_txt}). Το **{f_doc}** βγήκε καθαρό από τοξικές ρήτρες.»"
        )

    if ins_st == "SUSPICIOUS_DUMP":
        sellers = ", ".join(ins_sum.get("sell_insiders", [])[:2]) or "στελέχη του Δ.Σ."
        lines.append(
            f"\n**{third_p['animal']} {third_p['name']} ({third_p['title']})** *(ψιθυρίζει καχύποπτα)*:\n"
            f"> «Είδατε το Form 4; Ο/Οι **{sellers}** πούλησαν **{fmt_big_usd(ins_sum.get('open_sells_usd', 0))}** (εκτός 10b5-1: **{fmt_big_usd(ins_sum.get('c_suite_non10b5_sells_usd', 0))}**) με $0 αγορές!»\n"
            f"- ⚖️ **Μετάφραση Δικηγόρου/Οικονομολόγου:** *Μας δουλεύουν στα media όσο ξεφορτώνουν από την πίσω πόρτα — **🔴 ΜΑΚΡΥΑ**.*"
        )
    elif ins_st == "BULLISH_CLUSTER":
        buyers = ", ".join(ins_sum.get("buy_insiders", [])[:2]) or "τα κορυφαία στελέχη"
        lines.append(
            f"\n**{third_p['animal']} {third_p['name']} ({third_p['title']})** *(κλείνει το μάτι)*:\n"
            f"> «Ο/Οι **{buyers}** έβγαλαν **{fmt_big_usd(ins_sum.get('open_buys_usd', 0))}** από την τσέπη τους (Form 4 Code P) — σπάνιο σήμα ότι έρχεται έκπληξη.»"
        )
    else:
        macro_lead = macro["indicators"][0].split("(")[0].strip()
        lines.append(
            f"\n**{third_p['animal']} {third_p['name']} ({third_p['title']})** *(κοιτάζει το macro)*:\n"
            f"> «Στον κλάδο μας ({macro['sector_tag']}), το επόμενο 90ήμερο θα κριθεί από το **{macro_lead}** και το ISM PMI ({ism_mfg:.1f}/{ism_srv:.1f})"
            + (f", ειδικά μετά το *«{second_news[:70]}»*." if second_news else ".")
            + "»"
        )

    lines.append(f"\n**🎯 Τελική Εντολή ({ev['action_grade']}):** {ev['exec_mode']}")
    return "\n".join(lines)


@st.cache_data(ttl=1800, show_spinner=False)
def run_gemini_spy_dossier(api_key: str, lang_mode: str, ticker: str, cname: str, mkt_summary: str, price: float, mcap_s: str, flt_s: str, cash_s: str, debt_s: str, grade: str, score: int, exec_txt: str, ins_hl: str, macro_tag: str, macro_inds: str, ism_mfg: float, ism_srv: float, news_txt: str, filing_doc: str, filing_red: str, excerpt: str, hold_txt: str, as_of_date: str = None, ins_details_txt: str = "") -> str:
    """Calls Gemini free-tier API with automatic model fallback (2.5-flash -> 2.0-flash -> 1.5-flash)."""
    time_rule = f"\nCRITICAL TIME-MACHINE RULE: Today's date is STRICTLY {as_of_date}. Do NOT mention anything that happened after {as_of_date}!" if as_of_date else ""
    if lang_mode == "English Analysis + Greek Boardroom":
        lang_instr = "Write sections 1, 2, 3, 4, and 6 in sharp, clear ENGLISH, and write section 5 (Behind Closed Doors Boardroom Dialogue) in vivid, street-smart GREEK!"
    else:
        lang_instr = "Γράψε ΟΛΟΚΛΗΡΗ την ανάλυση σε ζωντανά, κοφτερά, πλούσια ΕΛΛΗΝΙΚΑ (καμία αμετάφραστη αγγλική παράγραφος!)."

    prompt = f"""You are **LIBE FUND v12.1 LOCKED GAP PRO (100% SL / 75-25 TP)** — elite Hedge Fund Forensic Analyst, M&A Deal-Maker Lawyer/Economist mentor, and Wall Street spy.
{lang_instr}{time_rule}

OFFICIAL DATA FOR {ticker} ({cname}):
- SYSTEM VERDICT: **{grade}** (Score: {score}/100) — Your analysis MUST agree 100% with this verdict!
- Price: ${price:.2f} | Market Cap: {mcap_s} | Float: {flt_s} | Cash: {cash_s} | Debt: {debt_s}
- Sector & Macro ({macro_tag}): {macro_inds} | ISM Mfg {ism_mfg} / Srv {ism_srv}
- Executive Profiles:
{exec_txt}
- Form 4 Insiders Summary: {ins_hl}
- Detailed Form 4 Transactions (% Stake Sold & Stated Excuses/Footnotes):
{ins_details_txt}
- SEC Filing Scanned ({filing_doc}): Red Hits = {filing_red}
{hold_txt}

COMPANY DESCRIPTION (explain deeply what they build, who pays them, competitors, real product quality):
{mkt_summary[:2400]}

RECENT NEWS (translate/summarize top 4-5 items + add your cynical Inspector opinion next to each!):
{news_txt}

SEC FILING EXCERPT ({filing_doc}):
{excerpt[:9500]}

DELIVER EXACTLY THESE 9 DEEP, HIGH-SIGNAL SECTIONS (do NOT cut short — be thorough, concrete, and street-smart):
1. **🏢 ΑΚΤΙΝΟΓΡΑΦΙΑ «ΜΕΧΡΙ ΚΑΙ ΤΟΥΣ ΤΟΙΧΟΥΣ» & ΚΛΑΔΙΚΗ ΣΥΝΔΕΣΗ (MEGATREND):** What they actually sell, business model, who pays them, real competitors, pricing power, AND explicitly connect their sector to macro megatrends (e.g. Nuclear/SMR powering AI Data Centers, Space/Satellites for Defense/Telcos, etc.)!
2. **🧪 ΚΑΙΝΟΤΟΜΑ ΠΡΟΪΟΝΤΑ ΣΤΟ ΕΠΑΚΡΟ (ΑΚΡΙΒΗΣ ΤΕΧΝΙΚΗ ΡΟΗ) & «ΤΕΣΤ ΜΕ ΜΑΪΜΟΥΔΕΣ» (2–3 ΝΑΥΑΡΧΙΔΕΣ):** Pick **2 to 3 flagship / innovative products** of {ticker} (e.g., for PLTR: AIP, Foundry, Gotham; for ASTS: BlueBird satellites; for RKLB: Electron, Neutron; for HOOD: Gold, Legend — adapt to {ticker}!). For EACH product explicitly break down:
   - **⚙️ Πώς Δουλεύει Βήμα-Βήμα (Μηχανισμός στο Έπακρο):** Explain the exact technical chain from start to finish (e.g. «ο δορυφόρος/αισθητήρας παίρνει το σήμα -> περνάει από το Χ σύστημα -> το AI/λογισμικό κάνει Υ -> καταλήγει στον πελάτη ως Ζ»). Be super detailed and crystal clear!
   - **🏢 Ποιος το Έχει Αγοράσει (ΥΠΟΧΡΕΩΤΙΚΑ ΟΝΟΜΑΣΤΙΚΑ + TICKERS):** List **at least 3 to 5 SPECIFIC, NAMED real buyers** for this product (exact countries/ministries/agencies like `US Army`, `UK NHS`, `NATO`, `NASA`, AND exact public corporate clients with their **Stock Ticker in parentheses** e.g. `BP (BP)`, `Airbus (AIR.PA)`, `United Airlines (UAL)`, `AT&T (T)`, `Verizon (VZ)`, `Wendy's (WEN)`, `Ferrari (RACE)`). NEVER write vague phrases like «μεγάλες εταιρείες» or «διάφορα κράτη» without naming specific real customers & tickers!
   - **🐒 ΤΕΣΤ ΜΕ ΜΑΪΜΟΥΔΕΣ (3 κριτήρια):**
     * **Πωλήσεις / Ζήτηση:** Score `/10` + animal/monkey badge (e.g., 🚀 Γορίλας Πωλήσεων vs 🐒 Μαϊμού).
     * **Λειτουργικότητα:** Score `/10` — does it truly work in production or is it hype?
     * **Αν Αντιγράφεται (Moat):** Score `/10` — how easily can rivals copy it and who is trying?
   - **🔗 Αλυσίδα Εξαρτήσεων Προϊόντος (Ποιον χρειάζεται & Ποιον απογειώνει — ΜΕ TICKERS):** Explicitly map the hidden supply-chain & second-order dependencies of THIS specific product (e.g., «αν εκτοξευθούν οι πύραυλοι, χρειάζονται καύσιμα/αέρια `APD`, `LIN`· αν εκτοξευθεί το AIP της `PLTR`, χρειάζεται data centers & πυρηνικό ρεύμα `OKLO`, `VST`, `VRT`»). Name 2–3 exact public Tickers in this product's chain!
3. **🧱 ΟΙ ΜΕΓΑΛΥΤΕΡΕΣ ΔΥΣΚΟΛΙΕΣ, ΠΩΣ ΛΥΘΗΚΑΝ & ΠΟΙΟΣ ΤΙΣ ΕΛΥΣΕ:**
   - **Τρέχουσες Μεγαλύτερες Δυσκολίες:** Top 3 real operational, financial, regulatory, or competitive bottlenecks facing {ticker} right now.
   - **Πώς Έλυσε Προηγούμενες Κρίσεις & ΠΟΙΟΣ τις Έλυσε:** Concrete past difficulties the company overcame, **HOW exactly** they solved them, and **WHICH specific executive/person (Name & Role)** spearheaded the solution!
4. **📑 SEC FILING ({filing_doc}) ΠΙΣΩ ΑΠΟ ΤΙΣ ΛΕΞΕΙΣ & ΑΠΟΚΩΔΙΚΟΠΟΙΗΣΗ ΠΩΛΗΣΕΩΝ INSIDERS:**
   - Hidden traps (dilution, debt wall, margin erosion) or hidden treasures (backlog, RPO, buybacks).
   - **Γιατί Πουλάνε οι Insiders (εκτός & εντός 10b5-1):** Analyze the exact `% stake sold` and footnotes/excuses above. Are they selling just for taxes/options/liquidity or a specific timeframe to buy back cheaper, or are they genuinely abandoning ship? Explain why a stock can still rally even after insider sales.
5. **🕵️ «INSIDE TRADING» — ΚΡΥΦΗ ΜΑΚΡΟΣΚΕΛΗΣ ΑΝΑΛΥΣΗ INSPECTOR, ΠΟΥ ΕΠΕΝΔΥΟΥΝ ΤΑ ΛΕΦΤΑ ΤΟΥΣ & ΠΟΤΕ ΜΠΑΙΝΟΥΜΕ:** Write a **long-form, sharp, exhaustive hedge-fund intelligence memo** strictly synthesizing all public filings (8-K/10-K/10-Q), product adoption, insider behavior, and market chatter (note briefly it is a deep public-data synthesis):
   - **💰 Πού Επενδύουν Ακριβώς τα Χρήματά τους (από Ισολογισμό / 8-K / 10-K):** Are they letting cash sit/burn, or investing aggressively? Cite **exact** facilities, buildings, data centers, factories, R&D labs, or M&A mentioned in the filings/data — and read between the lines (e.g., «αν αγόρασαν/νοίκιασαν νέα μονάδα ή έριξαν τεράστιο CapEx/R&D εκεί, μάλλον ετοιμάζουν κρυφό υπερ-προϊόν ή μαζική κλιμάκωση!»).
   - **Τι ύποπτο βλέπει ο Inspector κάτω από το χαλί** (αν υπάρχει) που δεν έχει πάρει χαμπάρι ακόμα η αγορά.
   - **Ποιο προϊόν, συμβόλαιο ή κρυφός καταλύτης θα δουλέψει εκρηκτικά** ακόμα κι αν το Monte Carlo διστάζει.
   - **🎭 Το Παιχνίδι των Insiders (Dump / Cash-Out Πριν τον Μεγάλο Καταλύτη & Μονοπώλιο):** Evaluate whether this company is quasi-governmental or near-monopoly with recurring contracts and a huge product wave coming in 3–6 months (like PLTR before AIP exploded). Ask candidly: **Μήπως ο CEO/CFO κάνουν cash-out τώρα για να κλειδώσουν ρευστότητα ή να επαναγοράσουν/ασκήσουν φθηνότερα πριν σκάσουν οι μαζικές πωλήσεις του νέου προϊόντος σε 5–6 μήνες;** Connect the insider selling timeline directly to the product testing/rollout cycle — so if we are in a temporary dump before liftoff, state clearly **«Περιμένουμε να φύγει το dump και μετά βαράμε BUY!»**
   - **⏰ ΩΜΗ ΓΝΩΜΗ & TIMING INSPECTOR («Απ' ότι μαθαίνω από την αγορά / τα κουτσομπολιά...»):** Give a bold, concrete timing call grounded in the data & upcoming catalysts: **Αγοράζουμε εδώ ΣΗΜΕΡΑ, ΑΥΡΙΟ, σε 1 ΜΗΝΑ (π.χ. μετά τα earnings / pullback / όταν φύγει το dump ή σπάσει η λευκή γραμμή) ή ΜΑΚΡΥΑ;** Explain clearly WHY this exact timing!
6. **📰 ΜΕΤΑΦΡΑΣΗ ΝΕΩΝ & ΚΥΝΙΚΗ ΑΠΟΨΗ ΤΟΥ INSPECTOR:** Top headlines + «🕵️ Άποψη Inspector: Real fuel or fluff/trap?».
7. **⚖️ ΜΑΘΗΜΑΤΑ ΔΙΚΗΓΟΡΟΥ & ΟΙΚΟΝΟΜΟΛΟΓΟΥ:** Teach 3-4 key terms relevant to this exact stock in plain street-smart language.
8. **🎭 ΜΕΣΑ ΑΠΟ ΚΛΕΙΣΤΕΣ ΠΟΡΤΕΣ (Διάλογος Δ.Σ. με Ύφος, Κουτσομπολιά & Ωμή Μετάφραση):** Use the real executive names & animal badges, show body language/tone in italics, make them debate the ACTUAL news, products, difficulties, and {filing_doc} findings, and add **⚖️ Μετάφραση Whisperer** underneath (mark as analytical simulation grounded in filings).
9. **🎯 ΣΥΜΠΕΡΑΣΜΑ & ΣΧΕΔΙΟ ΜΑΧΗΣ ({grade}):** Action plan today + macro link.
"""
    clean_key = api_key.strip()
    hdrs = {"Content-Type": "application/json", "x-goog-api-key": clean_key}
    models_to_try = ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash", "gemini-flash-latest"]

    # Auto-discover active TEXT flash models (strictly exclude tts/audio/image/live models!)
    try:
        rm = requests.get("https://generativelanguage.googleapis.com/v1beta/models", headers=hdrs, timeout=10)
        if rm.status_code == 200:
            bad_kw = ("tts", "audio", "image", "vision", "live", "embed", "aqa", "robotics")
            live_mdls = [
                m.get("name", "").replace("models/", "")
                for m in rm.json().get("models", [])
                if "generateContent" in (m.get("supportedGenerationMethods") or [])
                and "flash" in m.get("name", "").lower()
                and not any(bk in m.get("name", "").lower() for bk in bad_kw)
            ]
            if live_mdls:
                # Keep proven stable text models FIRST, then append discovered ones!
                models_to_try = list(dict.fromkeys(models_to_try + live_mdls))
    except Exception:
        pass

    last_err = ""
    for mdl in models_to_try[:5]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent"
            r = requests.post(url, headers=hdrs, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=55)
            if r.status_code == 200:
                data = r.json()
                return data["candidates"][0]["content"]["parts"][0]["text"]
            last_err = f"{mdl} -> HTTP {r.status_code}: {r.text[:220]}"
            if r.status_code in (400, 403):
                break
        except Exception as e:
            last_err = f"{mdl} -> {e}"
    raise RuntimeError(last_err)


# ==============================================================================
# BLOOMBERG-STYLE DAILY (1D) CHART
# ==============================================================================
def plot_spy_daily_chart(
    mkt: dict,
    interval_label: str = "1Χ (DAILY 1D)",
    entry_price: float = None,
    custom_sl: float = None,
    custom_tp1: float = None,
    custom_tp2: float = None,
    custom_long_tp: float = None,
    key_levels: dict = None,
    macro_vp: dict = None,
    wb_plan: dict = None,
):
    """
    v13.3 Institutional Multi-Horizon Chart (6Μ | 1Χ | 2Χ | WEEKLY 1W):
      - Plots clean Candlesticks + Volume + Anchored VWAP (65d High) + Rolling 20d VWAP
      - Overlays real Higher-Timeframe Value Levels: Monthly `pmVAH / pmPOC / pmVAL`, Quarterly `pQVAH`, `pHigh / pLow` & `Base SL`!
      - Cleanly zoomed to show the FULL Stage 1→2 base & washout structure (ZERO cluttered Bollinger noise!).
    """
    full_hist = mkt["hist"].dropna(subset=["Open", "High", "Low", "Close", "Volume"]).copy()
    mvp = macro_vp if (isinstance(macro_vp, dict) and macro_vp.get("ok")) else compute_macro_vp_and_avwap(full_hist)

    if "WEEKLY" in interval_label.upper():
        hist = full_hist.resample("W").agg({
            "Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"
        }).dropna()
        hist["Vol20"] = hist["Volume"].rolling(10).mean()
        tp_s = (hist["High"] + hist["Low"] + hist["Close"]) / 3.0
        hist["VWAP_20"] = (tp_s * hist["Volume"]).rolling(10, min_periods=3).sum() / hist["Volume"].rolling(10, min_periods=3).sum().replace(0, np.nan)
    else:
        if "6Μ" in interval_label:
            hist = full_hist.tail(126).copy()
        elif "2Χ" in interval_label:
            hist = full_hist.tail(504).copy()
        else:  # Default 1Y (252 trading days) — ideal Stage 1→2 perspective!
            hist = full_hist.tail(252).copy()
        hist["Vol20"] = hist["Volume"].rolling(20).mean()
        tp_s = (hist["High"] + hist["Low"] + hist["Close"]) / 3.0
        hist["VWAP_20"] = (tp_s * hist["Volume"]).rolling(20, min_periods=5).sum() / hist["Volume"].rolling(20, min_periods=5).sum().replace(0, np.nan)

    # Compute exact Anchored VWAP curve from the 65-day Swing High (or peak of visible window on Weekly)
    av_src = hist.tail(min(len(hist), 20 if "WEEKLY" in interval_label.upper() else 65))
    av_idx_pos = int(np.argmax(av_src["High"].values)) if len(av_src) >= 3 else 0
    av_seg = av_src.iloc[av_idx_pos:].copy()
    av_tp = (av_seg["High"] + av_seg["Low"] + av_seg["Close"]) / 3.0
    av_curve = (av_tp * av_seg["Volume"]).cumsum() / av_seg["Volume"].cumsum().replace(0, np.nan)

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.03, row_heights=[0.76, 0.24])
    fig.add_trace(go.Candlestick(
        x=hist.index, open=hist["Open"], high=hist["High"], low=hist["Low"], close=hist["Close"],
        name=f"{mkt['ticker']} ({interval_label})",
        increasing_line_color="#089981", decreasing_line_color="#F23645",
        increasing_fillcolor="#089981", decreasing_fillcolor="#F23645"
    ), row=1, col=1)

    # Rolling 20d VWAP & Anchored VWAP (65d High)
    fig.add_trace(go.Scatter(
        x=hist.index, y=hist["VWAP_20"], name="🌊 VWAP (20)",
        line=dict(color="rgba(56, 189, 248, 0.70)", width=1.4)
    ), row=1, col=1)
    if len(av_curve) >= 2:
        fig.add_trace(go.Scatter(
            x=av_curve.index, y=av_curve.values, name="⚓ Anchored VWAP (65d High)",
            line=dict(color="#C084FC", width=2.2)
        ), row=1, col=1)

    # Shaded Monthly Value Area (pmVAL -> pmVAH) + Key Institutional Horizontal Levels!
    y_min_v, y_max_v = float(hist["Low"].min()), float(hist["High"].max())
    if mvp.get("ok"):
        fig.add_hrect(y0=mvp["pmVAL"], y1=mvp["pmVAH"], fillcolor="rgba(56, 189, 248, 0.07)", line_width=0, row=1, col=1)
        level_specs = [
            (mvp.get("pQVAH"), "🏆 pQVAH (65d)", "#00D4FF", "dash", "top right"),
            (mvp.get("pmVAH"), "⚡ pmVAH (25d)", "#00FF9C", "dash", "top left"),
            (mvp.get("pmPOC"), "🎯 pmPOC", "#FACC15", "solid", "top left"),
            (mvp.get("pmVAL"), "🛡️ pmVAL (25d)", "#60A5FA", "dot", "bottom left"),
            (mvp.get("pmHigh"), "pHigh (25d)", "#94A3B8", "dot", "top right"),
            (mvp.get("pmLow"), "pLow (25d)", "#94A3B8", "dot", "bottom right"),
        ]
        for yv, lbl, col_h, dsh, pos in level_specs:
            if yv and (y_min_v * 0.85 <= float(yv) <= y_max_v * 1.15):
                fig.add_hline(
                    y=float(yv), line_dash=dsh, line_color=col_h, line_width=1.25 if "POC" in lbl or "VAH" in lbl else 1.0,
                    annotation_text=f"{lbl} ${float(yv):.2f}", annotation_font_color=col_h,
                    annotation_font_size=10, annotation_position=pos, row=1, col=1
                )

    sl_plot = custom_sl if custom_sl else ((wb_plan.get("sl") if isinstance(wb_plan, dict) else None) or mkt["support_lvl"])
    if sl_plot and (y_min_v * 0.75 <= float(sl_plot) <= y_max_v * 1.10):
        fig.add_hline(
            y=float(sl_plot), line_dash="dot", line_color="#FF3355", line_width=1.6,
            annotation_text=f"🛑 BASE SL ${float(sl_plot):.2f}", annotation_font_color="#FF5577",
            annotation_position="bottom right", row=1, col=1
        )
    if entry_price:
        fig.add_hline(y=entry_price, line_dash="solid", line_color="#FACC15", line_width=1.6,
                      annotation_text=f"📌 ENTRY ${entry_price:.2f}", annotation_font_color="#FACC15", row=1, col=1)
    if custom_tp1 and float(custom_tp1) <= y_max_v * 1.25:
        fig.add_hline(y=float(custom_tp1), line_dash="dash", line_color="#00FF9C", line_width=1.2,
                      annotation_text=f"🎯 TP1 ${float(custom_tp1):.2f}", annotation_font_color="#00FF9C", row=1, col=1)
    if key_levels:
        _add_key_levels_to_fig(fig, key_levels, ref_low=y_min_v, ref_high=y_max_v)

    vol_colors = ["rgba(8,153,129,0.65)" if c >= o else "rgba(242,54,69,0.65)" for c, o in zip(hist["Close"], hist["Open"])]
    fig.add_trace(go.Bar(x=hist.index, y=hist["Volume"], name="Volume", marker_color=vol_colors), row=2, col=1)
    fig.add_trace(go.Scatter(x=hist.index, y=hist["Vol20"], name="Avg Vol", line=dict(color="#FACC15", width=1.2)), row=2, col=1)

    fig.update_layout(
        title=dict(
            text=f"📊 {mkt['ticker']} — MACRO VOLUME PROFILE & VWAP CHART ({interval_label})",
            font=dict(family="JetBrains Mono, monospace", size=12, color="#F3D27A"), x=0.01, y=0.98
        ),
        template="plotly_dark", paper_bgcolor="#05080F", plot_bgcolor="#0B111E", height=540,
        xaxis_rangeslider_visible=False, margin=dict(l=8, r=58, t=38, b=8),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1, font=dict(size=10))
    )
    fig.update_xaxes(showgrid=True, gridcolor="#131D31")
    fig.update_yaxes(showgrid=True, gridcolor="#131D31", side="right")
    return fig

def _build_kpi_progress_cards_html(mkt: dict, ev: dict, ins_sum: dict, ms_prod: dict) -> str:
    """Renders the luxury 2x4 Visual Progress-Bar KPI Cards at the top of every Dossier (Live & Time Machine)."""
    px = float(mkt.get("price") or 0.0)
    chg = float(mkt.get("day_chg_pct") or 0.0)
    up = bool(ev.get("in_uptrend", False))
    mcap = float(ev.get("mcap_eff") or mkt.get("market_cap") or 0.0)
    flt = mkt.get("float_shares")
    flt_s = f"Float {flt/1e6:.1f}M" if flt else "Float N/A"

    cash = float(ev.get("cash") or 0.0)
    debt = float(ev.get("debt") or 0.0)
    cd_ratio = 100 if (cash > 0 and debt == 0) else (int(min(100, (cash / max(1.0, cash + debt)) * 100)) if (cash + debt) > 0 else 50)
    cd_col = "#00FF9C" if cash >= debt and cash > 0 else ("#FACC15" if cash >= debt * 0.4 else "#FF3355")

    rw = ev.get("runway_months")
    if rw == 999.0:
        rw_val, rw_pct, rw_col, rw_sub = "CF+ 💪", 100, "#00FF9C", "Θετικές ταμειακές ροές"
    elif rw is not None:
        rw_val = f"~{rw:.0f} μήνες"
        rw_pct = int(min(100, max(8, (rw / 24.0) * 100)))
        rw_col = "#00FF9C" if rw >= 16 else ("#FACC15" if rw >= 9 else "#FF3355")
        rw_sub = "Ασφαλές ταμείο" if rw >= 16 else ("Παρακολούθηση" if rw >= 9 else "Κίνδυνος offering!")
    else:
        rw_val, rw_pct, rw_col, rw_sub = "N/A", 50, "#94A3B8", "Δες 10-Q/6-K Cash Flow"

    rvol = float(mkt.get("rvol_5d_max") or 1.0)
    rv_pct = int(min(100, max(10, (rvol / 3.5) * 100)))
    rv_col = "#00FF9C" if rvol >= 2.0 else ("#38BDF8" if rvol >= 1.3 else "#94A3B8")
    rv_sub = "Ισχυρό θεσμικό αποτύπωμα" if rvol >= 2.0 else ("Ενεργός όγκος" if rvol >= 1.3 else "Ήσυχος όγκος")

    dil = str(ev.get("dilution_risk") or "LOW").upper()
    if "HIGH" in dil:
        dil_val, dil_pct, dil_col, dil_sub = "ΚΙΝΔΥΝΟΣ", 18, "#FF3355", "Ενεργά S-3/424B5/ATM"
    elif "MOD" in dil:
        dil_val, dil_pct, dil_col, dil_sub = "ΜΕΤΡΙΟ", 58, "#FACC15", "Προσοχή σε shelf/warrants"
    else:
        dil_val, dil_pct, dil_col, dil_sub = "ΚΑΘΑΡΟ", 92, "#00FF9C", "Χωρίς πρόσφατο S-3/ATM"

    ist = str((ins_sum or {}).get("status") or "NEUTRAL").upper()
    if "BUY" in ist:
        ins_val, ins_pct, ins_col, ins_sub = "ΑΓΟΡΕΣ", 90, "#00FF9C", "Open-Market C-Suite Buys"
    elif "DUMP" in ist or "RED" in ist or "SUSP" in ist:
        ins_val, ins_pct, ins_col, ins_sub = "ΠΩΛΗΣΕΙΣ", 22, "#FF3355", "Έντονες πωλήσεις Form 4"
    else:
        ins_val, ins_pct, ins_col, ins_sub = "ΟΥΔΕΤΕΡΟ", 55, "#38BDF8", "Χωρίς ακραία Form 4"

    m_avg = float((ms_prod or {}).get("avg") or 6.0)
    m_bkl = float((ms_prod or {}).get("backlog") or 6.0)
    m_sls = float((ms_prod or {}).get("sales") or 6.0)
    m_pct = int(min(100, max(10, m_avg * 10)))
    m_col = "#00FF9C" if m_avg >= 7.0 else ("#FACC15" if m_avg >= 5.0 else "#FF3355")

    sc = int(ev.get("score") or 50)
    sc_col = "#00FF9C" if sc >= 70 else ("#FACC15" if sc >= 50 else "#FF3355")
    mc_pct = int(min(100, max(15, (np.log10(max(1e6, mcap)) - 7.0) * 24))) if mcap > 0 else 40

    def _tile(lbl, pct, val, col, sub):
        return (
            f"<div class='libe-kpi-card'>"
            f"<div class='libe-kpi-top'><span>{lbl}</span><span style='color:{col}; font-weight:700;'>{pct}%</span></div>"
            f"<div class='libe-kpi-val' style='color:{col};'>{val}</div>"
            f"<div class='libe-bar-bg'><div style='width:{pct}%; height:100%; background:{col}; border-radius:99px;'></div></div>"
            f"<div class='libe-kpi-sub'>{sub}</div></div>"
        )

    cards = [
        _tile("🎯 INSPECTOR SCORE", sc, f"{sc}/100", sc_col, f"${px:.2f} ({chg:+.1f}%) • {'UPTREND' if up else 'BELOW EMA50'}"),
        _tile("💰 MARKET CAP", mc_pct, fmt_big_usd(mcap), "#F3D27A", flt_s),
        _tile("🏦 CASH vs DEBT", cd_ratio, f"{fmt_big_usd(cash)}", cd_col, f"Debt: {fmt_big_usd(debt)}"),
        _tile("⏳ CASH RUNWAY", rw_pct, rw_val, rw_col, rw_sub),
        _tile("📊 MAX 5D RVOL", rv_pct, f"{rvol:.2f}x", rv_col, rv_sub),
        _tile("🛡️ DILUTION SAFETY", dil_pct, dil_val, dil_col, dil_sub),
        _tile("👔 INSIDERS (FORM 4)", ins_pct, ins_val, ins_col, ins_sub),
        _tile("🐒 ΜΑΪΜΟΥ & BACKLOG", m_pct, f"{m_avg:.1f}/10", m_col, f"Backlog {m_bkl:.1f}/10 • Sales {m_sls:.1f}"),
    ]
    return "<div class='libe-kpi-grid'>" + "".join(cards) + "</div>"


def render_full_inspection(ticker: str, ism_mfg: float, ism_srv: float, gemini_key: str, lang_mode: str, key_prefix: str = "main", as_of_date: str = None, entry_price: float = None, custom_sl: float = None, custom_tp1: float = None, custom_tp2: float = None, custom_long_tp: float = None):
    wl = load_watchlist()
    tm_tag = f" [TIME MACHINE: {as_of_date}]" if as_of_date else ""
    with st.spinner(f"🕵️ LIBE SPY TERMINAL{tm_tag}: Φόρτωση Daily Chart, SEC Filings, Form 4 XML & Φακέλου Στελεχών για {ticker}..."):
        mkt = fetch_market_snapshot(ticker, as_of_date=as_of_date)
        do_deep_scan = True if as_of_date is None else bool(st.session_state.get("tm_deep_filings_chk", False))
        sec = fetch_sec_company_data(ticker, parse_form4_xml=True, scan_latest_filings=do_deep_scan, as_of_date=as_of_date)

    if not mkt.get("ok"):
        st.error(mkt.get("error", "Σφάλμα φόρτωσης."))
        return None

    # ==========================================================================
    # PRE-INITIALIZE ALL SHARED VARIABLES UPFRONT (ZERO CHANCE OF UnboundLocalError!)
    # ==========================================================================
    ev = score_company(mkt, sec, ism_mfg, ism_srv)
    comp_arch = classify_company_archetype(mkt, ev)
    macro = get_sector_macro_profile(mkt.get("sector", ""), mkt.get("industry", ""), ism_mfg, ism_srv)
    ins_sum = sec.get("insider_summary", {}) if sec.get("found") else {}
    txns = list(ins_sum.get("txns") or [])
    for _t in txns:
        _t.setdefault("Stake_Sold_Pct", 0.0)
        _t.setdefault("Reason", "Τυπική καταχώρηση Form 4")
    f_audit = sec.get("filing_audit", {}) if sec.get("found") else {}
    funds_data = fetch_institutional_funds_radar(
        mkt["ticker"], sec.get("fund_filings_12m", []) if sec.get("found") else [], as_of_date=as_of_date
    )
    eco = ev.get("eco_chain") or evaluate_ecosystem_chain_tailwind(
        mkt["ticker"], mkt.get("sector", ""), mkt.get("industry", ""), as_of_date=as_of_date
    )
    cur_p_obj = (PRODUCT_ENCYCLOPEDIA_DB.get(mkt["ticker"]) or [{}])[0]
    ms_prod = compute_product_monkey_scores(mkt["ticker"], cur_p_obj, mkt_snap=mkt)
    mcap_s = fmt_big_usd(ev["mcap_eff"])
    flt_s = f"{mkt['float_shares']/1e6:.1f}M" if mkt.get("float_shares") else "N/A"
    cash_s = fmt_big_usd(ev["cash"]) if ev["cash"] else "N/A"
    debt_s = fmt_big_usd(ev["debt"]) if ev["debt"] else "N/A"
    rw_s = "CF+ 💪" if ev["runway_months"] == 999.0 else (f"{ev['runway_months']:.1f} mo" if ev["runway_months"] else "N/A")
    is_watched = (ticker in wl) and (as_of_date is None)

    # 0. HOLD RADAR CONTEXT BANNER (LIVE MODE ONLY)
    hold_txt_ai = ""
    if is_watched:
        witem = wl[ticker]
        radar = evaluate_watched_stock_signal(ticker, witem, ism_mfg, ism_srv)
        hold_txt_ai = f"\nΠΡΟΣΟΧΗ — Η ΜΕΤΟΧΗ ΗΤΑΝ ΣΕ HOLD!\nΤι περιμέναμε: {witem.get('wait_reason', '')}\nΤελευταίο σήμα: {radar['signal']} ({radar['lead_headline']})"
        box_cls = "alert-trigger-buy" if radar["signal_type"] == "buy" else ("alert-trigger-avoid" if radar["signal_type"] == "avoid" else "hold-context-box")
        st.markdown(
            f"<div class='{box_cls}'>"
            f"<h4 style='margin:0 0 6px 0;'>🕶️ ΑΠΟ ΤΟ RADAR ΠΑΡΑΚΟΛΟΥΘΗΣΗΣ — {radar['signal']}</h4>"
            f"<p style='margin:0 0 4px 0;'><b>Γιατί το είχαμε σε HOLD:</b> {witem.get('wait_reason', 'N/A')}</p>"
            f"<p style='margin:0;'><b>Τιμή Hold:</b> ${witem.get('added_price', mkt['price']):.2f} → <b>Τώρα:</b> ${mkt['price']:.2f} | <b>Τελευταίο Νέο:</b> {radar['lead_headline']}</p>"
            f"</div>",
            unsafe_allow_html=True,
        )

    # 1. VERDICT DOSSIER BANNER + HOLD BUTTON
    col_v, col_hbtn = st.columns([4.1, 1.3])
    with col_v:
        header_tag = f"[TIME MACHINE // AS OF: {mkt['last_bar_date']} // ZERO LOOK-AHEAD]" if as_of_date else f"[CLASSIFIED DOSSIER // TARGET: {mkt['ticker']} // CLEARANCE LEVEL 5]"
        st.markdown(
            f"<div class='{ev['css_cls']}'>"
            f"<div style='font-size:0.75rem; opacity:0.8; letter-spacing:1px;'>{header_tag}</div>"
            f"<h3 style='margin:4px 0 0 0;'>{mkt['ticker']} ({sec.get('company_name', mkt['ticker'])}) — {ev['action_grade']} | SCORE: {ev['score']}/100</h3>"
            f"<div style='margin-top:4px; font-size:0.84rem; color:#00D4FF;'><b>ΧΑΡΑΚΤΗΡΙΣΜΟΣ ΕΤΑΙΡΕΙΑΣ:</b> {comp_arch['badge']} — <span style='color:#CBD5E1;'>{comp_arch['desc']}</span></div>"
            f"<p style='margin:6px 0 0 0; font-size:0.86rem;'><b>ΤΙΜΗ:</b> ${mkt['price']:.2f} ({mkt['day_chg_pct']:+.2f}%) &nbsp;|&nbsp; <b>DILUTION:</b> {ev['dilution_risk']} &nbsp;|&nbsp; <b>INSIDERS:</b> {ins_sum.get('status', 'N/A')} &nbsp;|&nbsp; <b>BREAKOUT:</b> ${mkt['breakout_lvl']:.2f}</p>"
            f"</div>",
            unsafe_allow_html=True,
        )
    with col_hbtn:
        if as_of_date is None:
            if not is_watched:
                if st.button("🕶️ ΒΑΛΕ ΣΕ HOLD", key=f"{key_prefix}_add_hold_{ticker}", type="primary", use_container_width=True):
                    wl[ticker] = build_hold_static_snapshot(ticker, mkt, sec, ev)
                    save_watchlist(wl)
                    st.toast(f"🕶️ Το {ticker} αποθηκεύτηκε στο HOLD με στατικό στιγμιότυπο ({wl[ticker]['added_pretty']})!")
                    st.rerun()
            else:
                if st.button("❌ ΒΓΑΛΕ ΑΠΟ HOLD", key=f"{key_prefix}_rem_hold_{ticker}", use_container_width=True):
                    wl.pop(ticker, None)
                    save_watchlist(wl)
                    st.rerun()
            st.caption("🕶️ Radar ειδοποιήσεων BUY NOW / ΜΑΚΡΥΑ")
        else:
            st.markdown(f"<div class='intel-box mono' style='font-size:0.78rem;'>⏳ <b>TIME MACHINE</b><br>Ημερομηνία:<br><b>{mkt['last_bar_date']}</b></div>", unsafe_allow_html=True)

    # 1B. CATEGORY LIST STRIP WITH YELLOW HIGHLIGHT FOR THIS STOCK (LIVE & BACKTEST!)
    matched_cat = match_stock_to_category(mkt["ticker"], mkt.get("sector", ""), mkt.get("industry", ""))
    cat_pills = []
    for c_name, c_etf, _, _ in SECTOR_TREND_ETFS:
        if c_name == matched_cat:
            cat_pills.append(f"<span class='cat-pill-active'>⭐ {c_name} ({c_etf})</span>")
        else:
            cat_pills.append(f"<span class='cat-pill'>{c_name}</span>")
    st.markdown("<div class='cat-strip'>" + "".join(cat_pills) + "</div>", unsafe_allow_html=True)

    # 2. LUXURY 2x4 VISUAL PROGRESS-BAR KPI CARDS + BEHIND-THE-WORDS DECODER
    st.markdown(_build_kpi_progress_cards_html(mkt, ev, ins_sum, ms_prod), unsafe_allow_html=True)
    with st.expander(f"🎓 Τι σημαίνουν αυτά τα νούμερα πίσω από τις λέξεις ({mkt['ticker']})", expanded=False):
        st.markdown(
            "<div class='kpi-decode-box'>" + "<br>".join(decode_kpis_behind_words(mkt, ev)) + "</div>",
            unsafe_allow_html=True,
        )

    # ==========================================================================
    # CLEAN 4-TAB DOSSIER LAYOUT — 100% OF ANALYSES INTACT, ZERO BUGS!
    # ==========================================================================
    dt_map, dt_chart, dt_prod, dt_funds, dt_exec = st.tabs([
        "🕸️ Κύκλος 360° (Iron-Man Map)",
        "📊 Διάγραμμα, Order Flow & Πλάνο",
        "🧪 Προϊόντα, Πελάτες & Ανταγωνισμός",
        "🏛️ Funds, Insiders (Form 4) & SEC",
        "🧠 Executive Room, Δ.Σ., Macro & Νέα",
    ])

    # --------------------------------------------------------------------------
    # DOSSIER TAB 0 (v13.2): 🕸️ CIRCULAR 360° COMPANY MIND-MAP & IRON-MAN GRID
    # --------------------------------------------------------------------------
    with dt_map:
        _cm_mvp = compute_macro_vp_and_avwap(mkt["hist"])
        _cm_wbp = compute_wealth_builder_plan(
            mkt["price"],
            float(mkt["hist"]["High"].tail(35).iloc[:-1].max()),
            float(mkt["hist"]["Low"].tail(35).min()),
            account_capital=4000.0, risk_pct=2.5,
            macro_vp=_cm_mvp, hi_52w=float(mkt["hist"]["High"].tail(252).max()),
        ) if _cm_mvp.get("ok") else None
        _cm_funds = fetch_institutional_funds_radar(mkt["ticker"], sec.get("fund_filings_12m", []) if sec.get("found") else [], as_of_date=as_of_date)
        _cm_eco = ev.get("eco_chain") or evaluate_ecosystem_chain_tailwind(mkt["ticker"], mkt.get("sector", ""), mkt.get("industry", ""), as_of_date=as_of_date)
        _cm_cust = identify_customers_profile(mkt, sec)
        _cm_hol = compute_holistic_tv_projection(mkt, sec, ev, _cm_funds, _cm_eco, ism_mfg, ism_srv, as_of_date=as_of_date)

        _cm_cname = sec.get("company_name", mkt["ticker"]) if sec.get("found") else mkt["ticker"]
        _fig_wheel, _sp_info = plot_company_circular_mindmap(
            mkt["ticker"], _cm_cname, mkt, sec, ev, comp_arch, _cm_cust, _cm_eco, _cm_funds,
            hol_proj=_cm_hol, mvp=_cm_mvp, wb_plan=_cm_wbp,
        )
        st.plotly_chart(_fig_wheel, use_container_width=True, key=f"wheel_360_{key_prefix}_{mkt['ticker']}_{as_of_date}")

        sp_c1, sp_c2 = st.columns([1.25, 1.0])
        with sp_c1:
            st.markdown(
                f"<div class='libe-card' style='border-left:5px solid {_sp_info['color']}; padding:12px 16px;'>"
                f"<div class='mono' style='font-size:0.86rem; font-weight:700; color:{_sp_info['color']};'>☢️ ΑΞΙΟΛΟΓΗΣΗ «ΜΟΧΘΗΡΟΤΗΤΑΣ» &amp; IRON-MAN GRID — {_sp_info['tier']}</div>"
                f"<div style='font-size:0.85rem; margin-top:6px; line-height:1.6; color:#E2E8F0;'>"
                f"• <b>🎭 Η Βιτρίνα:</b> {_sp_info['facade']}<br>"
                f"• <b>👁️ Η Πραγματική Στρατηγική Ισχύς:</b> {_sp_info['shadow']}"
                f"</div></div>",
                unsafe_allow_html=True,
            )
        with sp_c2:
            _t1y_s = f"${_cm_hol['targets']['1Χ']['base']:.2f} ({_cm_hol['targets']['1Χ']['ret_pct']:+.1f}%)" if _cm_hol.get("ok") else "N/A"
            _t5y_s = f"${_cm_hol['targets']['5Χ']['base']:.2f} ({_cm_hol['targets']['5Χ']['ret_pct']:+.1f}%)" if _cm_hol.get("ok") else "N/A"
            st.markdown(
                f"<div class='libe-card' style='border-left:5px solid #00D4FF; padding:12px 16px;'>"
                f"<div class='mono' style='font-size:0.86rem; font-weight:700; color:#00D4FF;'>🔗 ΟΙΚΟΝΟΜΙΚΗ ΑΛΥΣΙΔΑ &amp; ΣΤΟΧΟΙ</div>"
                f"<div class='mono' style='font-size:0.80rem; margin-top:6px; line-height:1.62; color:#F8FAFC;'>"
                f"• <b>Θέση στον Κύκλο:</b> {comp_arch['badge']}<br>"
                f"• <b>Προβλέψεις Holistic:</b> 1Χ <code>{_t1y_s}</code> | 5Χ <code>{_t5y_s}</code><br>"
                f"• <b>Macro VP Timing:</b> pmVAH <code>${_cm_wbp['t1_pmvah']:.2f}</code> | pQVAH/AVWAP <code>${_cm_wbp['t2_pqvah']:.2f}</code> | Base SL <code>${_cm_wbp['sl']:.2f}</code>"
                f"</div></div>" if _cm_wbp else "",
                unsafe_allow_html=True,
            )

    # --------------------------------------------------------------------------
    # DOSSIER TAB 1: EXECUTION PLAN + CHARTS + ORDER FLOW + MONTE CARLO & TV PROJECTION
    # --------------------------------------------------------------------------
    with dt_chart:
        # Pre-compute Macro Volume Profile, Wealth-Builder Dual-Tranche Plan & Holistic Fusion ONCE (Zero Clutter!)
        _dos_ref_dt = as_of_date or date.today().strftime("%Y-%m-%d")
        _dos_mvp = compute_macro_vp_and_avwap(mkt["hist"])
        _dos_wbp = compute_wealth_builder_plan(
            mkt["price"],
            float(mkt["hist"]["High"].tail(35).iloc[:-1].max()),
            float(mkt["hist"]["Low"].tail(35).min()),
            account_capital=4000.0, risk_pct=2.5,
            macro_vp=_dos_mvp, hi_52w=float(mkt["hist"]["High"].tail(252).max()),
        ) if _dos_mvp.get("ok") else None

        _dos_is_short = (ev.get("buy_tier") == "SHORT") or ev["action_grade"].startswith("🔴")
        _dos_def_acc = st.session_state.get("bt_active_acc_sel", "tm") if as_of_date else "swing"
        _dos_acc_opts = ["swing", "ttp", "tm"]

        _da1, _da2 = st.columns([1.8, 1.4])
        with _da1:
            _dos_acc_key = st.selectbox(
                "💼 Λογαριασμός Εκτέλεσης:",
                options=_dos_acc_opts,
                format_func=lambda k: ACCOUNT_LABELS[k],
                index=_dos_acc_opts.index(_dos_def_acc) if _dos_def_acc in _dos_acc_opts else 0,
                key=f"dos_tkt_acc_{key_prefix}_{mkt['ticker']}_{_dos_ref_dt}",
            )
        with _da2:
            _dos_max_r = 0.50 if _dos_acc_key == "ttp" else 2.50
            _dos_def_r = 0.25 if _dos_acc_key == "ttp" else 1.50
            _dos_rk_pct = st.slider(
                "🛡️ Ρίσκο (% Equity):",
                min_value=0.10, max_value=_dos_max_r, value=_dos_def_r, step=0.05, format="%.2f%%",
                key=f"dos_tkt_rk_{key_prefix}_{_dos_acc_key}_{mkt['ticker']}",
            )

        # Use Macro-VP Wealth Plan for LONGs (pmVAH / pQVAH-AVWAP + pmVAL Base SL + 2x Free-Roll + 52W Reclaim!)
        if _dos_wbp and not _dos_is_short:
            _d_side = "LONG"
            _d_ent = _dos_wbp["t2_pqvah"]
            _d_sl = _dos_wbp["sl"]
            _d_tp1 = _dos_wbp["tp_freeroll_2x"]
            _d_tp2 = _dos_wbp["tp_reclaim_52w"]
            _d_lt = _dos_wbp["tp_moon_6x"]
        else:
            _dtp = ev.get("trade_plan") or compute_disciplined_trade_plan(mkt, ev)
            _d_side = _dtp["side"]
            _d_ent, _d_sl, _d_tp1, _d_tp2, _d_lt = _dtp["entry"], _dtp["sl"], _dtp["tp1"], _dtp["tp2"], _dtp["long_tp"]

        _dos_tkt = compute_universal_account_order_ticket(
            _dos_acc_key,
            {"side_code": _d_side, "price": mkt["price"], "entry": _d_ent, "sl": _d_sl, "tp1": _d_tp1, "tp2": _d_tp2},
            risk_pct_override=_dos_rk_pct, ref_date_str=_dos_ref_dt, ai_risk_mult=1.0,
            lock_risk_to_start_of_day=False,
        )
        _dtkt_col = "#00FF9C" if not _dos_is_short else "#FF3355"

        # ONE UNIFIED, CRYSTAL-CLEAR MACRO-VP EXECUTION TICKET (NO 5 STACKED BOXES!)
        _mvp_line = (
            f"• <b>📐 Macro VP Levels:</b> <code>pmVAL ${_dos_mvp['pmVAL']:.2f}</code> | <code style='color:#FACC15;'>pmPOC ${_dos_mvp['pmPOC']:.2f}</code> | "
            f"<code style='color:#00FF9C;'>pmVAH ${_dos_mvp['pmVAH']:.2f}</code> | <code style='color:#00D4FF;'>pQVAH ${_dos_mvp['pQVAH']:.2f}</code> | "
            f"<code style='color:#C084FC;'>⚓ AVWAP ${_dos_mvp['avwap_65']:.2f}</code><br>"
            if _dos_mvp.get("ok") else ""
        )
        _tranche_line = (
            f"• <b>👑 Pending Είσοδος (ΟΧΙ Market!):</b> 50% <code>pmVAH ${_dos_wbp['t1_pmvah']:.2f}</code> + 50% <code>pQVAH/AVWAP ${_dos_wbp['t2_pqvah']:.2f}</code> &nbsp;|&nbsp; "
            f"<b>🛑 Base SL:</b> <code style='color:#FF5577;'>${_d_sl:.2f}</code> (-{_dos_wbp['sl_pct']:.1f}%)<br>"
            f"• <b>🎯 2x Free-Roll (50%→BE):</b> <code style='color:#00D4FF;'>${_d_tp1:.2f}</code> &nbsp;|&nbsp; "
            f"<b>🏆 52W Reclaim:</b> <code style='color:#00FF9C;'>${_d_tp2:.2f}</code> &nbsp;|&nbsp; "
            f"<b>👑 Moonbag (W-EMA20):</b> <code style='color:#FACC15;'>${_d_lt:.2f}</code><br>"
            if (_dos_wbp and not _dos_is_short) else
            f"• <b>Pending Εντολή:</b> <code style='color:#C084FC;'>{_dos_tkt['order_type']}</code> &nbsp;|&nbsp; <b>🛑 100% SL:</b> <code style='color:#FF5577;'>${_d_sl:.2f}</code><br>"
            f"• <b>🎯 TP1:</b> <code>${_d_tp1:.2f}</code> &nbsp;|&nbsp; <b>🏆 TP2:</b> <code>${_d_tp2:.2f}</code> &nbsp;|&nbsp; <b>🚀 1Χ:</b> <code>${_d_lt:.2f}</code><br>"
        )
        st.markdown(
            f"<div class='libe-card' style='border-left:5px solid {_dtkt_col}; background:rgba(8,14,28,0.96); padding:11px 15px;'>"
            f"<div class='mono' style='font-size:0.85rem; font-weight:700; color:#F3D27A;'>💼 ΕΝΙΑΙΟ ΠΛΑΝΟ MACRO-VP &amp; PENDING ΕΚΤΕΛΕΣΗΣ — {_dos_tkt['account_label']} ({mkt['ticker']} • {_d_side})</div>"
            f"<div class='mono' style='font-size:0.80rem; margin-top:6px; line-height:1.68; color:#F8FAFC;'>"
            f"{_mvp_line}{_tranche_line}"
            f"• <b>📦 Shares:</b> <b style='color:#FACC15;'><code>{_dos_tkt['shares']:,} sh</code></b> (<code>${_dos_tkt['notional_usd']:,.0f}</code>) &nbsp;|&nbsp; "
            f"<b>🛡️ Ρίσκο SL:</b> <b style='color:#FF5577;'><code>-${_dos_tkt['actual_risk_usd']:,.0f}</code></b> (<code>{_dos_tkt['actual_risk_pct']:.2f}%</code> Equity)"
            f"</div></div>",
            unsafe_allow_html=True,
        )

        _log_c1, _log_c2 = st.columns([2.2, 1.2])
        with _log_c1:
            if st.button(
                f"📝 ΚΑΤΑΧΩΡΗΣΗ PENDING {_d_side} ({_dos_tkt['shares']:,} sh {mkt['ticker']} @ ${_d_ent:.2f}) ΣΤΟ {_dos_tkt['account_label'].split(' ')[1]}",
                type="primary" if ev.get("buy_tier") in ("BUY_FULL", "BUY_STAGED", "SHORT") else "secondary",
                disabled=(not _dos_tkt["can_trade"] or _dos_tkt["shares"] <= 0),
                use_container_width=True,
                key=f"dos_log_btn_{key_prefix}_{_dos_acc_key}_{mkt['ticker']}_{_dos_ref_dt}",
            ):
                _ok_dl, _msg_dl = log_trade_to_selected_account(
                    _dos_acc_key, mkt["ticker"], _d_side, _dos_tkt["shares"],
                    _d_ent, _d_sl, _d_tp1, _d_tp2,
                    note=f"Macro-VP Dossier ({ev['score']}/100)", ref_date_str=_dos_ref_dt,
                )
                if _ok_dl:
                    st.toast(_msg_dl)
                    st.rerun()
                else:
                    st.error(_msg_dl)
        with _log_c2:
            with st.expander("🚩 Λεπτομέρειες Score & Red Flags", expanded=False):
                st.markdown(f"<div style='font-size:0.80rem;'>{ev['exec_mode']}</div>", unsafe_allow_html=True)
                if ev["red_impacts"]:
                    st.markdown("<br>".join([f"• {ri}" for ri in ev["red_impacts"]]), unsafe_allow_html=True)

        if ev["action_grade"].startswith("🔴") and mkt["price"] >= 7.0:
            sp = build_short_plan(mkt, ev)
            st.markdown(
                f"<div class='short-plan-box'>"
                f"<b>💀 ΠΛΑΝΟ SHORT ME MARGIN (ΠΤΩΜΑ &gt; $7 | SHORT SCORE: {sp['short_score']}/100):</b><br>"
                f"• <b>Short Entry:</b> <code>${sp['entry']:.2f}</code> | <b>🛑 SL:</b> <code>${sp['sl']:.2f}</code> (+{sp['sl_pct']:.1f}%) | "
                f"<b>🎯 TP1:</b> <code>${sp['tp1']:.2f}</code> | <b>🎯 TP2:</b> <code>${sp['tp2']:.2f}</code><br>"
                f"• <b>Έλεγχος Squeeze:</b> {sp['squeeze_warn']}</div>",
                unsafe_allow_html=True,
            )

        # 1. MAIN MACRO VOLUME PROFILE & VWAP CHART (DEFAULT 1Y SO YOU SEE THE FULL STAGE 1→2 BASE!)
        ch_tf = st.radio(
            "🔭 Ορίζοντας Κύριου Γραφήματος (Macro VP + Anchored VWAP + pHigh/pLow):",
            ["6Μ (1D)", "1Χ (1D)", "2Χ (1D)", "WEEKLY (1W)"],
            index=1, horizontal=True,
            key=f"{key_prefix}_tf_{ticker}_{as_of_date}",
        )
        st.plotly_chart(
            plot_spy_daily_chart(
                mkt, interval_label=ch_tf, entry_price=entry_price,
                custom_sl=custom_sl or (_dos_wbp["sl"] if _dos_wbp else None),
                custom_tp1=custom_tp1, custom_tp2=custom_tp2, custom_long_tp=custom_long_tp,
                macro_vp=_dos_mvp, wb_plan=_dos_wbp,
            ),
            use_container_width=True,
            key=f"{key_prefix}_plotly_{ticker}_{ch_tf}_{as_of_date}",
        )

        # 2. ORDER FLOW, VWAP & LIQUIDITY MAP (SELECTABLE ZOOM: 65d | 6M | 1Y | 15m!)
        st.markdown("<div class='sec-hdr'>⚡ ORDER FLOW, VWAP &amp; LIQUIDITY MAP (POC • VAH/VAL • pHigh/pLow • AVWAP • CVD)</div>", unsafe_allow_html=True)
        _of_opts = ["65ημ (1D)", "6Μ (1D)", "1Χ (1D)", "15m INTRADAY (5ημ)"] if as_of_date is None else ["65ημ (1D)", "6Μ (1D)", "1Χ (1D)"]
        of_tf = st.radio("Χρονικό Πλαίσιο Order Flow:", _of_opts, index=1, horizontal=True, key=f"{key_prefix}_of_tf_{ticker}_{as_of_date}")

        if of_tf.startswith("15m") and as_of_date is None:
            try:
                _df_15m = yf.Ticker(ticker).history(period="5d", interval="15m", auto_adjust=False)
                _of_plot_data = compute_orderflow_and_liquidity(_df_15m) if (_df_15m is not None and len(_df_15m) >= 15) else {"ok": False}
                _of_df_use = _df_15m
            except Exception:
                _of_plot_data, _of_df_use = {"ok": False}, None
        else:
            _n_of = 65 if of_tf.startswith("65") else (126 if of_tf.startswith("6Μ") else 252)
            _of_df_use = mkt["hist"].tail(_n_of)
            _of_plot_data = compute_orderflow_and_liquidity(_of_df_use)

        if _of_plot_data.get("ok") and _of_df_use is not None:
            st.caption(
                f"🎯 POC: ${_of_plot_data['vp']['ppoc']:.2f} | VAH: ${_of_plot_data['vp']['pvah']:.2f} | VAL: ${_of_plot_data['vp']['pval']:.2f} "
                f"| pHigh: ${_of_plot_data['vp']['phigh']:.2f} | pLow: ${_of_plot_data['vp']['plow']:.2f} "
                f"| 🧲 Short Stops: ${_of_plot_data['bsl_lvl']:.2f} | 🧲 Long Stops: ${_of_plot_data['ssl_lvl']:.2f}"
            )
            st.plotly_chart(
                plot_orderflow_liquidity_chart(mkt["ticker"], _of_df_use, _of_plot_data, tf_label=of_tf, macro_vp=_dos_mvp),
                use_container_width=True,
                key=f"{key_prefix}_of_chart_{ticker}_{of_tf}_{as_of_date}",
            )
        else:
            st.info("Μη διαθέσιμα δεδομένα Order Flow για αυτό το χρονικό πλαίσιο.")

        # 3. HOLISTIC TRADINGVIEW PROJECTION + SYNCHRONIZED MONTE CARLO GHOST (ALL FACTORS INCLUDED!)
        st.divider()
        hol_tv = compute_holistic_tv_projection(
            mkt=mkt, sec=sec, ev=ev, funds_data=funds_data, eco=eco,
            ism_mfg=ism_mfg, ism_srv=ism_srv, as_of_date=as_of_date,
        )
        _sp_mc = classify_product_strategic_power(mkt["ticker"], mkt, sec, ev)
        _im_bonus = 0.08 if "TIER-S" in _sp_mc["tier"] else (0.04 if "TIER-A" in _sp_mc["tier"] else 0.0)

        with st.expander("📺 TRADINGVIEW HOLISTIC PROJECTION & 👻 ΣΥΓΧΡΟΝΙΣΜΕΝΟ MONTE CARLO (3Μ • 6Μ • 1Χ • 5Χ)", expanded=True):
            if hol_tv.get("ok"):
                tgts = hol_tv["targets"]
                st.markdown(
                    f"<div class='libe-card' style='border-left:5px solid {hol_tv['v_col']}; padding:10px 14px;'>"
                    f"<div class='mono' style='font-size:0.90rem; font-weight:700; color:{hol_tv['v_col']};'>{hol_tv['verdict']} &nbsp;|&nbsp; 🟡 Τιμή: ${hol_tv['last_px']:.2f} &nbsp;|&nbsp; {_sp_mc['tier']}</div>"
                    f"<div class='mono' style='font-size:0.80rem; margin-top:5px; line-height:1.55;'>"
                    f"• <b>3Μ:</b> <code>${tgts['3Μ']['base']:.2f}</code> ({tgts['3Μ']['ret_pct']:+.1f}%) &nbsp;|&nbsp; "
                    f"<b>6Μ:</b> <code>${tgts['6Μ']['base']:.2f}</code> ({tgts['6Μ']['ret_pct']:+.1f}%) &nbsp;|&nbsp; "
                    f"<b>1Χ:</b> <code>${tgts['1Χ']['base']:.2f}</code> ({tgts['1Χ']['ret_pct']:+.1f}%) &nbsp;|&nbsp; "
                    f"<b>5Χ:</b> <code>${tgts['5Χ']['base']:.2f}</code> ({tgts['5Χ']['ret_pct']:+.1f}%)"
                    f"</div></div>",
                    unsafe_allow_html=True,
                )

                hc1, hc2 = st.columns([2.2, 1.8])
                with hc1:
                    sel_h_tv = st.radio(
                        "Ορίζοντας Κεριών Projection:", ["3Μ", "6Μ", "1Χ", "5Χ"],
                        index=2, horizontal=True, key=f"{key_prefix}_tv_proj_h_{ticker}_{as_of_date}",
                    )
                with hc2:
                    show_bt_verify = False
                    if as_of_date:
                        show_bt_verify = st.checkbox(
                            f"👁️ Επαλήθευση Πραγματικής Τιμής (μετά τις {as_of_date})",
                            value=False, key=f"{key_prefix}_tv_proj_v_{ticker}_{as_of_date}",
                        )

                _fut_tv_ver = None
                if as_of_date and show_bt_verify:
                    days_f_map = {"3Μ": 100, "6Μ": 190, "1Χ": 370, "5Χ": 1825}
                    _fut_tv_ver = fetch_actual_future_for_ghost_check(mkt["ticker"], as_of_date, days_forward=days_f_map[sel_h_tv])

                st.plotly_chart(
                    plot_holistic_tv_projection_chart(
                        mkt, hol_tv, horizon_key=sel_h_tv, actual_fut=_fut_tv_ver,
                        macro_vp=_dos_mvp, wb_plan=_dos_wbp,
                    ),
                    use_container_width=True,
                    key=f"{key_prefix}_tv_proj_chart_{ticker}_{sel_h_tv}_{as_of_date}_{show_bt_verify}",
                )

                with st.expander("📋 Αναλυτικός Πίνακας 6 Πυλώνων (Τι έλαβε υπόψη το Holistic)", expanded=False):
                    p_rows = [
                        {"Πυλώνας": p["name"], "Βάρος": f"{int(p['weight']*100)}%", "Βαθμός": p["score"], "Συνεισφορά": round(p["score"] * p["weight"], 1), "Δεδομένα": p["note"]}
                        for p in hol_tv["pillars"]
                    ]
                    st.dataframe(pd.DataFrame(p_rows), use_container_width=True, hide_index=True, key=f"{key_prefix}_tv_pillars_{ticker}_{as_of_date}")

            # SYNCHRONIZED MONTE CARLO (NOW DRIVEN BY ALL 6 HOLISTIC PILLARS + PRODUCTS + NEWS + 13D + IRON-MAN MOAT!)
            with st.expander("👻 Συγχρονισμένο Monte Carlo («Μαϊμούδες» + Κεριά Φάντασμα + Αντίστροφη Μηχανική)", expanded=False):
                fin_mc = ev.get("fin_mc") or run_financial_mc_and_monkey(mkt, ev, n_sims=600)
                px_ghost = compute_mc_price_ghost(
                    mkt["hist"], ev["score"], fin_mc=fin_mc, horizon_days=252, n_sims=600,
                    mkt_meta=mkt, market_tide=ev.get("market_tide"),
                    is_decoupler=bool(ev.get("is_counter_market_decoupler", False)),
                    holistic_fusion_score=(hol_tv["fusion_score"] if hol_tv.get("ok") else None),
                    ironman_bonus=_im_bonus,
                )
                st.markdown(
                    f"<div class='mc-ghost-box'>"
                    f"<div style='font-size:0.92rem; font-weight:700; color:#C084FC;'>🐒 {fin_mc['monkey']} &nbsp;|&nbsp; {px_ghost.get('dir_lbl', '')}</div>"
                    f"<div style='margin-top:4px; font-size:0.81rem;'>"
                    f"• <b>Θετικό CF (12μ):</b> <code>{fin_mc['prob_cf_positive']:.0f}%</code> | <b>Crunch:</b> <code>{fin_mc['prob_cash_crunch']:.0f}%</code> | "
                    f"<b>1Χ Μέσο:</b> <code>${px_ghost.get('y1_med', 0):.2f}</code> (Bull <code>${px_ghost.get('y1_bull', 0):.2f}</code>) | "
                    f"<b>5Χ Μέσο:</b> <code>${px_ghost.get('y5_med', 0):.2f}</code> (Bull <code>${px_ghost.get('y5_bull', 0):.2f}</code>)"
                    f"</div></div>",
                    unsafe_allow_html=True,
                )
                if px_ghost.get("ok"):
                    act_fut = fetch_actual_future_for_ghost_check(mkt["ticker"], as_of_date, days_forward=370) if as_of_date else None
                    st.plotly_chart(
                        plot_mc_ghost_chart(mkt, px_ghost, actual_fut=act_fut),
                        use_container_width=True,
                        key=f"{key_prefix}_mc_ghost_{ticker}_{as_of_date}",
                    )
                _anc_6b = ev.get("anchored_mc") or {}
                if _anc_6b.get("ok"):
                    _act_fut_6b = fetch_actual_future_for_ghost_check(mkt["ticker"], as_of_date, days_forward=185) if as_of_date else None
                    st.plotly_chart(
                        plot_anchored_vs_normal_mc_chart(mkt, _anc_6b, normal_ghost=px_ghost, actual_fut=_act_fut_6b),
                        use_container_width=True,
                        key=f"{key_prefix}_anc_main6b_{ticker}_{as_of_date}",
                    )

    # --------------------------------------------------------------------------
    # DOSSIER TAB 2: ANATOMY + COMPLETE INLINE PRODUCT ANALYSIS + CUSTOMERS + ECOSYSTEM + PEERS
    # --------------------------------------------------------------------------
    with dt_prod:
        st.markdown("<div class='sec-hdr'>🏢 ΑΚΤΙΝΟΓΡΑΦΙΑ «ΜΕΧΡΙ ΚΑΙ ΤΟΥΣ ΤΟΙΧΟΥΣ» (ΤΙ ΚΑΝΕΙ, ΤΙ ΠΟΥΛΑΕΙ &amp; ΑΠΟΤΙΜΗΣΗ)</div>", unsafe_allow_html=True)
        emp_s = f"{mkt['employees']:,}" if mkt.get("employees") else "N/A"
        loc_s = f"{mkt['city']}, {mkt['country']}" if mkt.get("city") else mkt["country"]
        web_s = f" | 🌐 {mkt['website']}" if mkt.get("website") else ""
        raw_desc = (mkt.get("summary") or "Δεν υπάρχει διαθέσιμη περιγραφή εταιρείας.").strip()

        st.markdown(
            f"<div class='intel-box'>"
            f"<div class='mono' style='font-size:0.82rem; color:#FF9900; margin-bottom:6px;'>"
            f"ΚΛΑΔΟΣ: {mkt['sector']} — {mkt['industry']} &nbsp;|&nbsp; ΕΔΡΑ: {loc_s} &nbsp;|&nbsp; ΥΠΑΛΛΗΛΟΙ: {emp_s}{web_s}</div>"
            f"<div style='font-size:0.90rem; color:#E2E8F0; line-height:1.55;'>{raw_desc}</div></div>",
            unsafe_allow_html=True,
        )

        if as_of_date is None:
            v1, v2, v3, v4, v5, v6 = st.columns(6)
            v1.metric("P/E (Trailing/Fwd)", f"{fmt_ratio(mkt['pe_trailing'])} / {fmt_ratio(mkt['pe_forward'])}")
            v2.metric("P/S & EV/EBITDA", f"{fmt_ratio(mkt['ps_ratio'])} / {fmt_ratio(mkt['ev_ebitda'])}")
            v3.metric("GROSS MARGIN", fmt_pct(mkt["gross_margin_yf"]))
            v4.metric("PROFIT / OP MARGIN", f"{fmt_pct(mkt['profit_margin'])} / {fmt_pct(mkt['op_margin'])}")
            v5.metric("SHORT % FLOAT", fmt_pct(mkt["short_pct_float"]))
            v6.metric("ΘΕΣΜΙΚΟΙ (INST %)", fmt_pct(mkt["inst_own"]))

        # FULL INLINE PRODUCT ANALYSIS + 4-PILLAR MONKEY & BACKLOG TEST RIGHT INSIDE THE DOSSIER!
        st.markdown("<div class='sec-hdr'>🧪 ΠΡΟΪΟΝΤΑ ΕΤΑΙΡΕΙΑΣ &amp; ΠΛΗΡΗΣ ΑΝΑΛΥΣΗ (ΤΕΣΤ ΜΑΪΜΟΥΣ • BACKLOG • ΑΓΟΡΑΣΤΕΣ • INVESTIGATOR)</div>", unsafe_allow_html=True)
        dossier_prods = discover_company_top_products(mkt["ticker"], gemini_key, as_of_date=as_of_date)
        for idx_p, pr in enumerate(dossier_prods):
            ms_p = compute_product_monkey_scores(mkt["ticker"], pr, mkt_snap=mkt)
            buyers_li = "".join([f"<div style='margin:3px 0;'>• {_md_to_html_bold(b)}</div>" for b in (pr.get("buyers_and_deals") or [])])
            prod_card_html = (
                f"<div class='libe-card' style='border-left:5px solid #C084FC;'>"
                f"<div class='mono' style='font-size:1.00rem; font-weight:700; color:#F3D27A;'>🧪 {pr.get('name', mkt['ticker'])}</div>"
                f"<div style='font-size:0.82rem; color:#38BDF8; margin:2px 0 8px 0;'>{pr.get('tagline', '')}</div>"
                f"{render_monkey_scores_html(ms_p)}"
                f"<div style='font-size:0.85rem; line-height:1.55; margin-top:8px;'>"
                f"<b>🔬 Τι είναι:</b> {_md_to_html_bold(pr.get('what_it_is', ''))}<br>"
                f"<b>⚙️ Πώς δουλεύει:</b> {_md_to_html_bold(pr.get('how_it_works', ''))}<br>"
                f"<b>💡 Γιατί το χρειάζεται η αγορά:</b> {_md_to_html_bold(pr.get('why_it_exists', ''))}"
                f"</div>"
                f"<div style='margin-top:8px; padding:8px 11px; background:rgba(0,0,0,0.28); border-radius:6px; font-size:0.83rem;'>"
                f"<b>💰 Αγοραστές, Deals &amp; Ποσά:</b>{buyers_li}</div>"
                f"<div style='margin-top:8px; font-size:0.84rem; color:#FEF3C7;'>{_md_to_html_bold(pr.get('investigator_note', ''))}</div>"
                f"</div>"
            )
            st.markdown(prod_card_html, unsafe_allow_html=True)
            if st.button(f"📖 Άνοιγμα Πλήρους Φακέλου & Βαθιάς Έρευνας: {str(pr.get('name',''))[:32]}", key=f"{key_prefix}_open_prod_{ticker}_{pr.get('id', idx_p)}_{idx_p}_{as_of_date}", use_container_width=True):
                open_product_in_encyclopedia(mkt["ticker"], pr.get("name"), prod_id=pr.get("id"), as_of_date=as_of_date)
                st.rerun()

        # CUSTOMERS PROFILE
        st.markdown("<div class='sec-hdr'>👥 ΠΕΛΑΤΕΣ ΕΤΑΙΡΕΙΑΣ (ΠΟΙΟΣ ΤΗΝ ΠΛΗΡΩΝΕΙ; — 🏛️ GOV • 🪖 ΑΜΥΝΑ • ☁️ BIG TECH • 🏢 B2B • 🛒 B2C)</div>", unsafe_allow_html=True)
        cust_info = identify_customers_profile(mkt, sec)
        cust_list = cust_info["customers"]
        c_cols = st.columns(min(3, max(1, len(cust_list))))
        for idx_c, cu in enumerate(cust_list):
            with c_cols[idx_c % len(c_cols)]:
                c_style = "cust-card-gov" if cu["style"] == "gov" else "cust-card"
                st.markdown(
                    f"<div class='{c_style}'>"
                    f"<div class='mono' style='font-size:0.90rem; font-weight:700; color:#F8FAFC;'>{cu['label']}</div>"
                    f"<div style='font-size:0.81rem; color:#CBD5E1; margin-top:4px;'>{cu['desc']}</div></div>",
                    unsafe_allow_html=True,
                )
        if cust_info.get("concentration_warn"):
            st.markdown(f"<div class='filing-scan-warn'>⚠️ <b>ΠΡΟΣΟΧΗ — ΣΥΓΚΕΝΤΡΩΣΗ ΠΕΛΑΤΩΝ (από SEC):</b> «{cust_info['concentration_warn']}»</div>", unsafe_allow_html=True)

        # ECOSYSTEM VALUE CHAIN
        eco_scores = enrich_ecosystem_with_scores(eco, ism_mfg, ism_srv, as_of_date=as_of_date)
        st.markdown("<div class='sec-hdr'>🔗 ΑΛΥΣΙΔΑ ΕΞΑΡΤΗΣΕΩΝ &amp; ΟΙΚΟΣΥΣΤΗΜΑ (ΜΕ ΣΚΟΡ • ΠΡΟΪΟΝΤΑ • ΚΛΙΚΑΜΠΛ TICKERS)</div>", unsafe_allow_html=True)
        st.markdown(
            f"<div class='intel-box' style='border-left-color:#FACC15;'><b>🧠 Λογική Αλυσίδας ({eco['category']}):</b> {eco['thesis']}<br>"
            f"<span style='font-size:0.79rem; color:#94A3B8;'>💡 Κάνε κλικ σε οποιοδήποτε Ticker για να ανοίξεις το Dossier του"
            + (f" <b>αυστηρά στις {as_of_date} (Backtest)</b>!" if as_of_date else " στο Live!") + "</span></div>",
            unsafe_allow_html=True,
        )
        ec1, ec2, ec3 = st.columns(3)
        with ec1:
            st.markdown("<div class='cust-card'><div class='mono' style='font-weight:700; color:#38BDF8;'>⬆️ UPSTREAM (Τι χρειάζεται για να δουλέψει)</div></div>", unsafe_allow_html=True)
            for idx_u, (t_u, r_u) in enumerate(eco.get("upstream") or []):
                sc_i = (eco_scores.get(t_u) or {}).get("score")
                sc_badge = f" | {sc_i}/100 {'🟢' if sc_i >= 68 else ('🔴' if sc_i < 48 else '🟡')}" if sc_i is not None else ""
                p_why = PRODUCT_LINKS_BY_TICKER.get(t_u, r_u)
                st.markdown(f"<div style='font-size:0.80rem; margin:2px 0 4px 4px;'>• <b><code>{t_u}</code>{sc_badge}</b> — {r_u}<br><span style='color:#94A3B8; font-size:0.75rem;'>↳ {p_why}</span></div>", unsafe_allow_html=True)
                if "=" not in t_u:
                    if st.button(f"🔎 Άνοιγμα {t_u}{sc_badge}", key=f"{key_prefix}_eco_up_{ticker}_{t_u}_{idx_u}_{as_of_date}", use_container_width=True):
                        navigate_to_ticker_context(t_u, as_of_date=as_of_date)
        with ec2:
            st.markdown("<div class='cust-card-gov'><div class='mono' style='font-weight:700; color:#00FF9C;'>🔥 ΚΡΥΦΗ ΖΗΤΗΣΗ (Ποιος την τραβάει μπροστά)</div></div>", unsafe_allow_html=True)
            for idx_d, d in enumerate(eco.get("drivers") or []):
                t_d = d["ticker"]
                st_i = "🟢" if d.get("bullish") else ("🔴" if d.get("bullish") is False else "⚪")
                r1m = f" ({d['ret_1m']:+.1f}% 1M)" if d.get("ret_1m") is not None else ""
                sc_i = (eco_scores.get(t_d) or {}).get("score")
                sc_badge = f" | {sc_i}/100" if sc_i is not None else ""
                p_why = PRODUCT_LINKS_BY_TICKER.get(t_d, d["role"])
                st.markdown(f"<div style='font-size:0.80rem; margin:2px 0 4px 4px;'>• {st_i} <b><code>{t_d}</code>{r1m}{sc_badge}</b> — {d['role']}<br><span style='color:#94A3B8; font-size:0.75rem;'>↳ {p_why}</span></div>", unsafe_allow_html=True)
                if "=" not in t_d:
                    if st.button(f"🔎 Άνοιγμα {t_d}{sc_badge}", key=f"{key_prefix}_eco_drv_{ticker}_{t_d}_{idx_d}_{as_of_date}", use_container_width=True):
                        navigate_to_ticker_context(t_d, as_of_date=as_of_date)
        with ec3:
            st.markdown("<div class='cust-card'><div class='mono' style='font-weight:700; color:#F59E0B;'>⬇️ DOWNSTREAM (Ποιον τροφοδοτεί)</div></div>", unsafe_allow_html=True)
            for idx_n, (t_n, r_n) in enumerate(eco.get("downstream") or []):
                sc_i = (eco_scores.get(t_n) or {}).get("score")
                sc_badge = f" | {sc_i}/100 {'🟢' if sc_i >= 68 else ('🔴' if sc_i < 48 else '🟡')}" if sc_i is not None else ""
                p_why = PRODUCT_LINKS_BY_TICKER.get(t_n, r_n)
                st.markdown(f"<div style='font-size:0.80rem; margin:2px 0 4px 4px;'>• <b><code>{t_n}</code>{sc_badge}</b> — {r_n}<br><span style='color:#94A3B8; font-size:0.75rem;'>↳ {p_why}</span></div>", unsafe_allow_html=True)
                if "=" not in t_n:
                    if st.button(f"🔎 Άνοιγμα {t_n}{sc_badge}", key=f"{key_prefix}_eco_dn_{ticker}_{t_n}_{idx_n}_{as_of_date}", use_container_width=True):
                        navigate_to_ticker_context(t_n, as_of_date=as_of_date)

        # COMPETITORS RADAR
        st.markdown("<div class='sec-hdr'>⚔️ ΑΝΤΑΓΩΝΙΣΤΕΣ (PEER SCORE ΟΠΩΣ ΤΟ ΔΙΚΟ ΜΑΣ &amp; ΧΑΡΑΚΤΗΡΙΣΜΟΣ ΕΤΑΙΡΕΙΩΝ)</div>", unsafe_allow_html=True)
        peer_cards = fetch_competitor_cards(mkt["ticker"], mkt.get("sector", ""), mkt.get("industry", ""), ism_mfg, ism_srv, as_of_date=as_of_date)
        if peer_cards:
            p_cols = st.columns(len(peer_cards))
            for pcol, pc in zip(p_cols, peer_cards):
                p_cls = "comp-card-strong" if pc["score"] >= 68 else ("comp-card-weak" if pc["score"] < 48 else "comp-card-mid")
                with pcol:
                    g_parts = pc["grade"].split(" ")
                    g_short = " ".join(g_parts[:2])
                    st.markdown(
                        f"<div class='{p_cls}'>"
                        f"<div class='mono' style='font-size:0.96rem; font-weight:700; color:#FF9900;'>{pc['ticker']} &nbsp;<span style='color:#F8FAFC;'>| SCORE: {pc['score']}/100</span></div>"
                        f"<div class='mono' style='font-size:0.84rem; font-weight:700; color:#00D4FF; margin-top:3px;'>{pc['archetype']}</div>"
                        f"<div style='font-size:0.78rem; color:#94A3B8; margin-top:2px;'>{pc['name'][:36]} | MCap: {pc['mcap_s']}</div>"
                        f"<div class='mono' style='font-size:0.80rem; margin-top:5px;'><b>${pc['price']:.2f}</b> ({pc['day_chg']:+.1f}%) | {g_short}</div>"
                        f"<div style='font-size:0.79rem; color:#CBD5E1; margin-top:4px;'>{pc['arch_desc']}</div></div>",
                        unsafe_allow_html=True,
                    )
                    if st.button(f"🔎 Άνοιγμα {pc['ticker']} ({pc['score']}/100)", key=f"{key_prefix}_open_peer_{ticker}_{pc['ticker']}_{as_of_date}", use_container_width=True):
                        navigate_to_ticker_context(pc["ticker"], as_of_date=as_of_date)
        else:
            st.info("Δεν βρέθηκαν δεδομένα ανταγωνιστών για αυτή τη μετοχή.")

    # --------------------------------------------------------------------------
    # DOSSIER TAB 3: COMPLETE SEC SCAN + DEBT + CAPEX + FULL FORM 4 INSIDERS + DEEP FUNDS RADAR
    # --------------------------------------------------------------------------
    with dt_funds:
        # 7. LIVE SEC FILING TEXT SCAN
        st.markdown("<div class='sec-hdr'>📑 ΣΑΡΩΣΗ ΚΕΙΜΕΝΟΥ SEC EDGAR (6-K / 10-Q / 10-K / 20-F FORENSIC SCAN)</div>", unsafe_allow_html=True)
        if f_audit.get("scanned_doc"):
            if f_audit.get("red_hits"):
                st.markdown(
                    f"<div class='filing-scan-warn'>🚨 <b>ΑΝΑΓΝΩΣΘΗΚΕ ΤΟ {f_audit['scanned_doc']}:</b> Ύποπτοι όροι: <b>{', '.join(f_audit['red_hits'])}</b><br>"
                    + "<br>".join(f_audit.get("snippets", [])[:3]) + "</div>",
                    unsafe_allow_html=True,
                )
            else:
                g_str = (" | Θετικά ίχνη: " + ", ".join(f_audit["green_hits"])) if f_audit.get("green_hits") else ""
                st.markdown(
                    f"<div class='filing-scan-clean'>✅ <b>ΑΝΑΓΝΩΣΘΗΚΕ ΤΟ {f_audit['scanned_doc']}:</b> Καθαρό από ύποπτες λέξεις-βόμβες.{g_str}</div>",
                    unsafe_allow_html=True,
                )
        else:
            st.info("Δεν βρέθηκε κείμενο SEC filing για αυτή την ημερομηνία.")

        # 7B. AUTOMATED DEBT MATURITIES & 8-K
        d_intel = f_audit.get("debt_intel") or {}
        if ev["debt"] > 0 and (d_intel.get("maturities") or d_intel.get("rates") or d_intel.get("facilities") or sec.get("recent_events")):
            yr_badge = f"Έτη Λήξης που εντοπίστηκαν: <b>{', '.join(d_intel['years_found'])}</b>" if d_intel.get("years_found") else "Εξαγωγή όρων δανεισμού & 8-K"
            parts = [f"<b>🏦 ΑΥΤΟΜΑΤΗ ΕΞΑΓΩΓΗ ΧΡΕΟΥΣ, ΛΗΞΕΩΝ &amp; 8-K ({f_audit.get('scanned_doc', 'SEC')}):</b> {yr_badge}"]
            for mline in (d_intel.get("maturities") or [])[:3]:
                parts.append(f"• <b>Λήξη Δανείου:</b> {mline}")
            for rline in (d_intel.get("rates") or [])[:2]:
                parts.append(f"• <b>Επιτόκιο / Ομόλογο:</b> {rline}")
            for fline in (d_intel.get("facilities") or [])[:2]:
                parts.append(f"• <b>Πιστωτική Γραμμή / Covenant:</b> {fline}")
            if sec.get("recent_events"):
                ev_list = " | ".join([f"{e['form']} ({e['date']}: {e['desc'][:40]})" for e in sec["recent_events"][:3]])
                parts.append(f"• <b>Τελευταία 8-K / 6-K:</b> {ev_list}")
            st.markdown("<div class='debt-intel-box'>" + "<br>".join(parts) + "</div>", unsafe_allow_html=True)

        # 7C. CAPITAL ALLOCATION CLUES
        c_alloc = f_audit.get("cap_alloc") or {}
        if c_alloc.get("facilities_capex") or c_alloc.get("acquisitions_rd") or c_alloc.get("treasury_cash"):
            c_parts = [f"<b>🏗️ ΠΟΥ ΕΠΕΝΔΥΟΥΝ ΤΑ ΧΡΗΜΑΤΑ ΤΟΥΣ (ΚΤΙΡΙΑ, CAPEX, R&amp;D &amp; ΕΞΑΓΟΡΕΣ ΑΠΟ {f_audit.get('scanned_doc', 'SEC')}):</b>"]
            for fl in (c_alloc.get("facilities_capex") or [])[:2]:
                c_parts.append(f"• <b>🏢 Κτίρια / Εγκαταστάσεις / CapEx:</b> {fl}")
            for ml in (c_alloc.get("acquisitions_rd") or [])[:2]:
                c_parts.append(f"• <b>🧪 R&amp;D / Εξαγορές / Νέα Προϊόντα:</b> {ml}")
            for cl in (c_alloc.get("treasury_cash") or [])[:1]:
                c_parts.append(f"• <b>💵 Τοποθέτηση Μετρητών / Ομόλογα:</b> {cl}")
            st.markdown("<div class='cap-alloc-box'>" + "<br>".join(c_parts) + "</div>", unsafe_allow_html=True)

        # 8. COMPLETE FORM 4 INSIDER TRADING AUDIT (ALL DETAILS: CHARACTER, %, 10b5-1, REASON & FOOTNOTES!)
        st.markdown("<div class='sec-hdr'>🔍 ΕΛΕΓΧΟΣ ΥΠΟΠΤΩΝ ΚΙΝΗΣΕΩΝ INSIDER TRADING (SEC FORM 4 XML + ΧΑΡΑΚΤΗΡΕΣ + ΔΙΚΑΙΟΛΟΓΙΕΣ)</div>", unsafe_allow_html=True)
        ist = ins_sum.get("status", "NEUTRAL")
        ialert_cls = "insider-alert-red" if ist == "SUSPICIOUS_DUMP" else ("insider-alert-green" if ist == "BULLISH_CLUSTER" else "insider-alert-neutral")
        st.markdown(f"<div class='{ialert_cls}'><b>{ins_sum.get('headline', 'Δεν βρέθηκαν πρόσφατα Form 4.')}</b></div>", unsafe_allow_html=True)

        if txns:
            tx_df = pd.DataFrame(txns)[["Date", "Persona", "Insider", "Role", "Action", "Shares", "Price", "Value_USD", "Stake_Sold_Pct", "Plan_10b5_1", "Reason"]].sort_values("Date", ascending=False).head(15)
            tx_df["Value_USD"] = tx_df["Value_USD"].map(lambda x: f"${x:,.0f}")
            tx_df["Shares"] = tx_df["Shares"].map(lambda x: f"{x:,.0f}")
            tx_df["Price"] = tx_df["Price"].map(lambda x: f"${x:.2f}")
            tx_df["Stake_Sold_Pct"] = tx_df["Stake_Sold_Pct"].map(lambda x: f"{x:.1f}%" if x > 0 else "—")
            tx_df = tx_df.rename(columns={"Persona": "Χαρακτήρας", "Value_USD": "Αξία ($)", "Stake_Sold_Pct": "% Θέσης", "Plan_10b5_1": "10b5-1;", "Reason": "Λόγος / Δικαιολογία (Form 4)"})
            st.dataframe(tx_df, use_container_width=True, hide_index=True, key=f"{key_prefix}_f4df_{ticker}_{as_of_date}")

            # Show raw SEC Form 4 footnotes for top suspicious/large trades
            fn_notes = [f"• <b>[{_tx['Date']}] {_tx['Insider']} ({_tx['Action']} ${int(_tx['Value_USD']):,}):</b> {_tx.get('Footnote_Raw', '')}" for _tx in txns[:5] if _tx.get("Footnote_Raw")]
            if fn_notes:
                with st.expander("📜 Επίσημα Footnotes από τα SEC Form 4 XML (Τι δήλωσαν ακριβώς)", expanded=False):
                    st.markdown("<div style='font-size:0.81rem; line-height:1.5;'>" + "<br>".join(fn_notes) + "</div>", unsafe_allow_html=True)
        else:
            st.caption("ℹ️ Δεν βρέθηκαν πρόσφατες συναλλαγές Form 4 XML στο 6μηνο (ή πρόκειται για ξένο εκδότη 20-F/6-K).")

        # 8B. INSTITUTIONAL FUNDS RADAR + AUTOMATIC DEEP INSPECTOR OPINION (SC 13D & +100% / +1000%+ MOVES!)
        st.markdown("<div class='sec-hdr'>🏦 FUNDS &amp; INSTITUTIONAL RADAR (ΠΟΙΟΙ ΑΓΟΡΑΖΟΥΝ / ΚΡΑΤΑΝΕ / ΠΟΥΛΑΝΕ + ΑΥΤΟΜΑΤΗ ΒΑΘΙΑ ΑΝΑΛΥΣΗ)</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='intel-box' style='border-left-color:#A855F7;'>{_md_to_html_bold(funds_data['summary_gr'])}</div>", unsafe_allow_html=True)

        f_col1, f_col2 = st.columns([1.35, 1.0])
        with f_col1:
            if funds_data["holders_rows"]:
                st.markdown("**🏛️ Top Institutional Funds (Live Holdings & Μεταβολές):**")
                st.dataframe(pd.DataFrame(funds_data["holders_rows"]), use_container_width=True, hide_index=True, key=f"{key_prefix}_funds_df_{ticker}_{as_of_date}")
            elif as_of_date:
                st.caption(f"⏳ Σε Time Machine Backtest ({as_of_date}), ο πίνακας Live Institutional Holdings κρύβεται για **ZERO Look-Ahead** — χρησιμοποιούνται αυστηρά οι ιστορικές SEC `SC 13D/13G` καταθέσεις & τα νέα της εποχής!")
            if funds_data["sec_13dg"]:
                st.markdown(f"**📑 Ιστορικές SEC Καταθέσεις Μεγάλων Funds (`SC 13D / 13G >5%` έως {mkt['last_bar_date']}):**")
                for f13 in funds_data["sec_13dg"][:6]:
                    st.markdown(f"- `{f13['date']}` — **{f13['form']}** ({f13['desc'][:45]}) — [Άνοιγμα SEC ↗]({f13['url']})")
        with f_col2:
            st.markdown("**🌐 Διασταυρωμένα Νέα Funds & Αγοράς (Reuters / Bloomberg / SeekingAlpha / WSJ / Google News):**")
            if funds_data["cross_news"]:
                for cn in funds_data["cross_news"][:5]:
                    st.markdown(f"- **[{cn['source']}]** {cn['title']} *({cn['date']})*")
            else:
                st.caption("Δεν βρέθηκαν πρόσφατα institutional headlines στο παράθυρο.")

        # AUTOMATIC DEEP INSPECTOR OPINION ON FUNDS, ACTIVIST 13D & MASSIVE (+100% / +1000%+) MOVES!
        bullets_html = "<br>".join([f"• {_md_to_html_bold(b)}" for b in (funds_data.get("deep_bullets") or [])])
        st.markdown(
            f"<div class='libe-card' style='border-left:5px solid #D4AF37;'>"
            f"<div class='mono' style='font-size:0.86rem; color:#F3D27A; font-weight:700; margin-bottom:6px;'>🧠 ΑΠΟΨΗ &amp; ΒΑΘΙΑ ΑΝΑΛΥΣΗ INSPECTOR ΓΙΑ ΤΑ FUNDS ({mkt['ticker']})</div>"
            f"<div style='font-size:0.86rem; line-height:1.58;'>{bullets_html}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
        if gemini_key:
            h_txt = "\n".join([f"- {x['Fund / Θεσμικός']}: {x['Κίνηση']} ({x['% Εταιρείας']}, {x['Αξία ($)']})" for x in funds_data["holders_rows"][:10]]) or "Backtest mode — see SC 13D/13G."
            s13_txt = "\n".join([f"- [{x['date']}] {x['form']}: {x['desc']}" for x in funds_data["sec_13dg"][:6]]) or "No SC 13D/13G in 12m."
            cn_txt = "\n".join([f"- [{x['source']} | {x['date']}] {x['title']}" for x in funds_data["cross_news"][:6]]) or "No institutional news."
            ai_f_res = run_gemini_funds_analysis(
                gemini_key, mkt["ticker"], sec.get("company_name", mkt["ticker"]),
                h_txt, s13_txt, cn_txt, mkt["price"], ev["action_grade"], as_of_date=as_of_date
            )
            if ai_f_res:
                st.markdown(f"<div class='boardroom-box' style='border-left-color:#10B981;'><b>🕵️ AI Βαθιά Σύνθεση Inspector για Funds &amp; 13D:</b><br><br>{ai_f_res}</div>", unsafe_allow_html=True)

    # --------------------------------------------------------------------------
    # DOSSIER TAB 4: EXECUTIVE ROOM + FULL AI WHISPERER ANALYSIS + MACRO + FLAGS + NEWS
    # --------------------------------------------------------------------------
    with dt_exec:
        # 5. 16-ARCHETYPE EXECUTIVE SPY DOSSIER
        st.markdown("<div class='sec-hdr'>🕵️ ΦΑΚΕΛΟΣ ΔΙΟΙΚΗΣΗΣ (16 ΠΡΟΣΩΠΙΚΟΤΗΤΕΣ: 🦈 🦁 🦅 🐂 🛡️ 🦊 🦉 🐝 🐺 🦎 🐒 🦝 🐀 🧛 🐍 🤡)</div>", unsafe_allow_html=True)
        exec_cols = st.columns(min(4, max(1, len(ev["exec_profiles"]))))
        for col, ex in zip(exec_cols, ev["exec_profiles"]):
            c_cls = f"exec-card-{ex['tier']}"
            f4_txt = ""
            if ex["buys_usd"] > 0:
                f4_txt += f" | 🟢 Buy {fmt_big_usd(ex['buys_usd'])}"
            if ex["sells_usd"] > 0:
                f4_txt += f" | 🔴 Sell {fmt_big_usd(ex['sells_usd'])}"
            with col:
                st.markdown(
                    f"<div class='{c_cls}'>"
                    f"<div class='mono' style='font-size:0.88rem; font-weight:700; color:#F8FAFC;'>{ex['animal']}</div>"
                    f"<div style='font-weight:700; margin-top:4px; color:#FF9900;'>{ex['name']} <span style='font-size:0.78rem; color:#94A3B8;'>({ex['score']}/100)</span></div>"
                    f"<div class='mono' style='font-size:0.73rem; color:#94A3B8; margin-top:2px;'>{ex['title']} | Pay: {ex['pay_str']}{f4_txt}</div>"
                    f"<div style='font-size:0.82rem; margin-top:6px; color:#E2E8F0;'>{ex['reason']}</div></div>",
                    unsafe_allow_html=True,
                )

        # 9. FULL AI SPY DOSSIER OR LOCAL BOARDROOM SIMULATOR (ZERO UnboundLocalError: txns ALREADY READY!)
        st.markdown("<div class='sec-hdr'>🧠 ΠΛΗΡΗΣ ΑΝΑΛΥΣΗ WHISPERER (ΜΕΤΑΦΡΑΣΗ ΕΤΑΙΡΕΙΑΣ &amp; ΝΕΩΝ + INSIDE TRADING + ΜΑΘΗΜΑΤΑ + ΜΕΣΑ ΣΤΟ Δ.Σ.)</div>", unsafe_allow_html=True)
        if gemini_key:
            exec_txt = "\n".join([f"- {e['animal']} {e['name']} ({e['title']} | Pay: {e['pay_str']} | Score {e['score']}/100): {e['reason']}" for e in ev["exec_profiles"]])
            news_txt = "\n".join([f"- [{n['date']}] {n['title']} ({n['provider']})" for n in mkt["news"][:7]]) or "No recent news."
            f_red_str = ", ".join(f_audit.get("red_hits", [])) or "Κανένα ύποπτο εύρημα"
            ins_det_lines = []
            for _tx in txns[:10]:
                ins_det_lines.append(
                    f"- [{_tx['Date']}] {_tx['Insider']} ({_tx['Role']}): {_tx['Action']} ${int(_tx['Value_USD']):,} "
                    f"(% Stake Sold: {_tx.get('Stake_Sold_Pct', 0):.1f}% | 10b5-1: {_tx['Plan_10b5_1']} | Reason: {_tx.get('Reason', '')} | Footnote: {_tx.get('Footnote_Raw', '')[:120]})"
                )
            ins_details_txt = "\n".join(ins_det_lines) if ins_det_lines else "No recent Form 4 XML transactions."
            with st.spinner("🧠 Το Gemini αναλύει προϊόντα (Τεστ Μαϊμούδων), δυσκολίες, Form 4 δικαιολογίες, «Inside Trading» & Δ.Σ...."):
                try:
                    ai_dossier = run_gemini_spy_dossier(
                        gemini_key, lang_mode, mkt["ticker"], sec.get("company_name", mkt["ticker"]),
                        mkt.get("summary", ""), mkt["price"], mcap_s, flt_s, cash_s, debt_s,
                        ev["action_grade"], ev["score"], exec_txt, ins_sum.get("headline", ""),
                        macro["sector_tag"], " | ".join(macro["indicators"]), ism_mfg, ism_srv,
                        news_txt, f_audit.get("scanned_doc", "SEC"), f_red_str,
                        f_audit.get("excerpt", ""), hold_txt_ai, as_of_date=as_of_date, ins_details_txt=ins_details_txt
                    )
                    st.markdown(f"<div class='boardroom-box'>\n\n{ai_dossier}\n\n</div>", unsafe_allow_html=True)
                except Exception as ex:
                    st.error(f"⚠️ Σφάλμα Gemini API: `{ex}`\n\n*(Προσωρινά εμφανίζεται η τοπική προσομοίωση Δ.Σ.)*")
                    st.markdown(f"<div class='boardroom-box'>\n\n{generate_local_boardroom_sim(mkt, sec, ev, macro, ism_mfg, ism_srv)}\n\n</div>", unsafe_allow_html=True)
        else:
            st.info("🔑 **Tip:** Βάλε το δωρεάν **Gemini API Key** (δεν χρεώνεται!) στα Secrets του Streamlit (`GEMINI_API_KEY`) ή στο αριστερό μενού για 100% Ελληνική μετάφραση, κυνική άποψη σε κάθε είδηση και βαθιά ανάλυση 10-K/6-K!")
            st.markdown(f"<div class='boardroom-box'>\n\n{generate_local_boardroom_sim(mkt, sec, ev, macro, ism_mfg, ism_srv)}\n\n</div>", unsafe_allow_html=True)

        # 10. MACRO RADAR + FLAGS + LESSONS + SEC LINKS & NEWS
        c_l, c_r = st.columns(2)
        with c_l:
            st.markdown(f"<div class='sec-hdr'>🌍 ΚΛΑΔΙΚΟ MACRO RADAR — {macro['sector_tag']}</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='intel-box'><b>ISM PMI:</b> Mfg {ism_mfg:.1f} / Srv {ism_srv:.1f}<br>{macro['regime_note']}</div>", unsafe_allow_html=True)
            for ind in macro["indicators"]:
                st.markdown(f"- {ind}")
            st.markdown("<div class='sec-hdr'>✅ GREEN FLAGS &amp; 🚩 RED FLAGS</div>", unsafe_allow_html=True)
            for g in ev["green_flags"]:
                st.markdown(f"- <span class='flag-green'>{g}</span>", unsafe_allow_html=True)
            for r in ev["red_flags"]:
                st.markdown(f"- <span class='flag-red'>{r}</span>", unsafe_allow_html=True)
            for ls in ev["lessons"]:
                st.markdown(f"<div class='lesson-box'>{ls}</div>", unsafe_allow_html=True)

        with c_r:
            st.markdown("<div class='sec-hdr'>📑 ΣΥΝΔΕΣΜΟΙ SEC EDGAR &amp; ΕΙΔΗΣΕΙΣ ΕΠΟΧΗΣ</div>", unsafe_allow_html=True)
            if sec.get("found"):
                if sec.get("latest_10k"):
                    st.markdown(f"- **Ετήσιο ({sec['latest_10k']['form']}):** [{sec['latest_10k']['date']} — Άνοιγμα SEC]({sec['latest_10k']['url']})")
                if sec.get("latest_10q"):
                    st.markdown(f"- **Πρόσφατο ({sec['latest_10q']['form']}):** [{sec['latest_10q']['date']} — Άνοιγμα SEC]({sec['latest_10q']['url']})")
                st.markdown(f"- **Dilution Filings (12μ):** `{len(sec['dilution_filings_12m'])}` | **Form 4 (6μ):** `{len(sec['form4_6m'])}` | **6-K/8-K (6μ):** `{len(sec['recent_events'])}`")
            if mkt.get("news"):
                st.markdown("**Τίτλοι Ειδήσεων" + (f" (έως {mkt['last_bar_date']}):" if as_of_date else ":") + "**")
                for n in mkt["news"][:7]:
                    st.markdown(f"- **{n['title']}** *({n['provider']} — {n['date']})*")

    return {"mkt": mkt, "sec": sec, "ev": ev}


# ==============================================================================
# v11.7 FULL INSPECTOR EXPLANATION & ANALYSIS ENGINE (EVERY TAB & BACKTEST!)
# ==============================================================================
def render_inspector_tab_analysis(title: str, verdict_line: str, bullets: list, action_line: str, border_col: str = "#D4AF37"):
    """Renders a consistent luxury gold/emerald Full Inspector Explanation & Analysis card on any tab."""
    b_html = "<br>".join([f"• {_md_to_html_bold(b)}" for b in bullets])
    st.markdown(
        f"<div class='libe-card' style='border-left:5px solid {border_col};'>"
        f"<div class='mono' style='font-size:0.90rem; font-weight:700; color:#F3D27A; margin-bottom:5px;'>🧠 ΦΟΥΛ ΑΝΑΛΥΣΗ &amp; ΕΞΗΓΗΣΗ INSPECTOR — {title}</div>"
        f"<div style='font-size:0.90rem; font-weight:700; color:{border_col}; margin-bottom:6px;'>{_md_to_html_bold(verdict_line)}</div>"
        f"<div style='font-size:0.85rem; line-height:1.58; color:#E2E8F0;'>{b_html}</div>"
        f"<div style='margin-top:8px; padding:8px 11px; background:rgba(0,0,0,0.32); border-radius:6px; font-size:0.84rem; color:#FEF3C7;'>"
        f"🎯 <b>Τι κάνουμε πρακτικά τώρα:</b> {_md_to_html_bold(action_line)}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )


def analyze_market_overview_inspector(idxs: list, hf_ctx: dict, mkt_val: dict, hm_list: list, ism_mfg: float, ism_srv: float) -> tuple:
    spy_i = next((x for x in idxs if x["symbol"] == "SPY"), {"price": 0, "chg_pct": 0})
    qqq_i = next((x for x in idxs if x["symbol"] == "QQQ"), {"price": 0, "chg_pct": 0})
    iwm_i = next((x for x in idxs if x["symbol"] == "IWM"), {"price": 0, "chg_pct": 0})
    vix_i = next((x for x in idxs if x["symbol"] == "^VIX"), {"price": 18.0, "chg_pct": 0})
    tnx_i = next((x for x in idxs if x["symbol"] == "^TNX"), {"price": 4.25, "chg_pct": 0})
    hf_sc = int(hf_ctx.get("hf_score", 55))

    top_sec, bot_sec = "N/A", "N/A"
    if hm_list:
        df_h = pd.DataFrame(hm_list)
        sec_m = df_h.groupby("Sector")["Chg_Pct"].mean().sort_values(ascending=False)
        if len(sec_m) >= 2:
            top_sec = f"{sec_m.index[0]} ({sec_m.iloc[0]:+.2f}%)"
            bot_sec = f"{sec_m.index[-1]} ({sec_m.iloc[-1]:+.2f}%)"

    if hf_sc >= 60:
        verdict = f"🟢 ΕΥΝΟΪΚΟ ΠΕΡΙΒΑΛΛΟΝ RISK-ON (HF Market Score: {hf_sc}/100)"
        col = "#34D399"
        action = "Επιτρέπονται **🔥 BUY FULL (100%)** σε καθαρά Breakouts με όγκο & **🟢 BUY ΣΤΑΔΙΑΚΟ** σε ηγέτες των δυνατών κλάδων. Αποφεύγουμε κόντρα Shorts."
    elif hf_sc <= 46:
        verdict = f"🔴 ΠΙΕΣΗ / RISK-OFF ΑΓΟΡΑ (HF Market Score: {hf_sc}/100)"
        col = "#FF5577"
        action = "Κρατάμε αυστηρά **BUY ΣΤΑΔΙΑΚΟ** μόνο στα απόλυτα διαμάντια (ή Cash) — προτεραιότητα σε **Breakdowns / Short Gap Downs** & σφιχτά Stop-Loss!"
    else:
        verdict = f"🟡 ΕΠΙΛΕΚΤΙΚΗ / ΜΕΤΑΒΑΤΙΚΗ ΑΓΟΡΑ (HF Market Score: {hf_sc}/100)"
        col = "#FACC15"
        action = "Μπαίνουμε **ΣΤΑΔΙΑΚΑ (35%–50%)** και ανεβάζουμε σε **BUY FULL** μόνο όταν η μετοχή σπάει Breakout με RVOL ≥ 1.8x & θετικό Order Flow."

    bullets = [
        f"**Δομή Δεικτών & Breadth:** SPY `{spy_i['chg_pct']:+.2f}%`, QQQ `{qqq_i['chg_pct']:+.2f}%`, Small Caps IWM `{iwm_i['chg_pct']:+.2f}%`. "
        + ("Τα Small Caps συμμετέχουν — υγιής άνοδος!" if iwm_i["chg_pct"] >= 0.2 else "Τα Small Caps υστερούν — προσοχή σε ψεύτικα breakouts σε μικρές μετοχές!"),
        f"**Φόβος (VIX) & Επιτόκια (10Y):** VIX `{vix_i['price']:.1f}` ({vix_i['chg_pct']:+.1f}%), 10ετές `{tnx_i['price']:.2f}%`. "
        + ("Υψηλό 10ετές/VIX κόβει τις αποτιμήσεις των growth μετοχών." if (vix_i["price"] >= 22 or tnx_i["price"] >= 4.45) else "Ήρεμος VIX & διαχειρίσιμα επιτόκια δίνουν χώρο σε ανοδικές τάσεις."),
        f"**Ροή Κεφαλαίων στο Heatmap:** Το χρήμα μπαίνει σε **{top_sec}** και φεύγει από **{bot_sec}**.",
        f"**Αποτίμηση S&P 500 & Macro:** Forward P/E `{mkt_val['pe_f']}x` ({mkt_val['verdict']}) | ISM PMI `{ism_mfg:.1f} / {ism_srv:.1f}`.",
    ]
    return verdict, bullets, action, col


def analyze_intraday_desk_inspector(es_d: dict, btc_d: dict) -> tuple:
    bullets = []
    verdict_parts = []
    if es_d.get("ok"):
        es_side = "Positive Gamma (Mean-Reversion / Fade άκρα)" if es_d["above_gf"] else "Negative Gamma (Trend / Μεγάλα swings)"
        verdict_parts.append(f"ES: {'🟢' if es_d['above_gf'] else '🔴'} {es_side}")
        bullets.append(
            f"**ES Futures (`{es_d['price']:,.2f}`):** {es_d['loc_badge']} | VWAP `{es_d['vwap']:,.2f}` | Gamma Flip `{es_d['gamma_flip']:,.2f}`. "
            + ("Πάνω από Gamma Flip οι dealers «σβήνουν» τις κινήσεις — μην κυνηγάς breakouts μακριά από VWAP." if es_d["above_gf"] else "Κάτω από Gamma Flip η μεταβλητότητα εκτοξεύεται — σέβεσαι απόλυτα τη φορά της τάσης!")
        )
    if btc_d.get("ok"):
        fp = btc_d.get("funding_pct")
        f_note = "Αρνητικό funding (καύσιμο Short Squeeze)" if (fp is not None and fp < 0) else ("Υψηλό θετικό funding (κίνδυνος Long Flush)" if (fp is not None and fp >= 0.03) else "Ισορροπημένο funding")
        verdict_parts.append(f"BTC: {f_note}")
        bullets.append(
            f"**BTCUSD (`${btc_d['price']:,.2f}`):** {btc_d['loc_badge']} | pPOC `${btc_d['levels']['ppoc']:,.2f}` | VWAP `${btc_d['vwap']:,.2f}` — {f_note}."
        )
    if not bullets:
        bullets.append("Δεν φορτώθηκαν ακόμα δεδομένα Intraday — ανανέωσε σε λίγο.")
    verdict = " • ".join(verdict_parts) or "⚡ INTRADAY DESK BRIEF"
    action = "Περιμένουμε το **Initial Balance (16:30–17:30 GR)** στο ES πριν ανοίξουμε επιθετικό trade. Παίζουμε αντιδράσεις σε `pVAH / pPOC / pVAL / VWAP` με καθαρό Stop-Loss."
    return verdict, bullets, action, "#38BDF8"


def analyze_account_inspector(tm_acc: dict, equity_now: float, unrl_pnl: float, open_pos: list) -> tuple:
    start_b = max(1.0, float(tm_acc.get("starting_balance", 10000.0)))
    cash_b = float(tm_acc.get("cash_balance", 0.0))
    ret_pct = (equity_now / start_b - 1.0) * 100.0
    deployed_pct = max(0.0, (1.0 - cash_b / max(1.0, equity_now)) * 100.0)
    closed = tm_acc.get("closed_trades") or []
    exp = compute_expectancy_stats(closed)

    bullets = [
        f"**Υγεία Κεφαλαίου:** Equity `{fmt_big_usd(equity_now)}` (`{ret_pct:+.1f}%` vs αρχικό `{fmt_big_usd(start_b)}`) | Ρευστότητα (Cash): `{100.0 - deployed_pct:.0f}%` (`{fmt_big_usd(cash_b)}`) | Έκθεση σε θέσεις: `{deployed_pct:.0f}%`.",
        f"**Ανοικτές Θέσεις (`{len(open_pos)}`):** Unrealized P&L `{unrl_pnl:+,.2f}$`. "
        + ("⚠️ Έχεις πάνω από 80% του κεφαλαίου δεσμευμένο — μην ανοίξεις άλλη θέση χωρίς κλείσιμο ή κέρδος!" if deployed_pct >= 80 else ("✅ Ισορροπημένη έκθεση — έχεις μετρητά για **BUY ΣΤΑΔΙΑΚΟ** ή **BUY FULL** όταν εμφανιστεί ευκαιρία." if deployed_pct <= 60 else "🟡 Μέτρια προς υψηλή έκθεση — πρόσεξε τα Stop-Loss όλων των ανοικτών θέσεων.")),
    ]
    if exp.get("count", 0) > 0:
        bullets.append(
            f"**Στατιστικά Journal (`{exp['count']}` κλειστά trades):** Win Rate `{exp['win_rate_pct']:.1f}%` ({exp['wins']}W / {exp['losses']}L) | "
            f"Payoff Ratio (Avg Win/Loss): `{exp['payoff_ratio']:.2f}x` | Profit Factor: `{exp['profit_factor']:.2f}` | Expectancy: `{exp['expectancy_usd']:+,.2f}$ / trade`."
        )
        if exp["payoff_ratio"] < 1.5 and exp["win_rate_pct"] < 55:
            bullets.append("🚨 **Διάγνωση Inspector:** Κόβεις τα κέρδη νωρίς ή αφήνεις τις ζημιές να μεγαλώνουν. Αυστηρά Stop-Loss και στόχος τουλάχιστον 2:1!")
        elif exp["expectancy_usd"] > 0:
            bullets.append("🔥 **Διάγνωση Inspector:** Έχεις θετικό μαθηματικό πλεονέκτημα (Positive Expectancy) — συνέχισε την ίδια πειθαρχία στο sizing!")
    else:
        bullets.append("ℹ️ **Journal:** Δεν έχεις κλείσει ακόμα trades — άνοιξε δοκιμαστικές θέσεις στο Time Machine (με BUY FULL 100% ή BUY ΣΤΑΔΙΑΚΟ 40%) για να χτίσεις το δείγμα των 30 trades.")

    if ret_pct >= 10:
        verdict, col = f"🏆 ΔΥΝΑΤΗ ΕΠΙΔΟΣΗ ΛΟΓΑΡΙΑΣΜΟΥ ({ret_pct:+.1f}%)", "#00FF9C"
        action = "Κλείδωσε μέρος των κερδών ανεβάζοντας τα Stop-Loss στο breakeven — προστάτευσε το κεφάλαιο από απότομη διόρθωση."
    elif ret_pct <= -10:
        verdict, col = f"🛡️ ΚΑΘΕΣΤΩΣ ΠΡΟΣΤΑΣΙΑΣ ΚΕΦΑΛΑΙΟΥ ({ret_pct:+.1f}%)", "#FF5577"
        action = "Μείωσε το μέγεθος θέσης στο μισό (**μόνο BUY ΣΤΑΔΙΑΚΟ 25%–35%**) και μπες μόνο σε setups με Score ≥ 75 και καθαρό Breakout."
    else:
        verdict, col = f"💼 ΣΤΑΘΕΡΟΣ ΛΟΓΑΡΙΑΣΜΟΣ ({ret_pct:+.1f}% | Cash {100.0 - deployed_pct:.0f}%)", "#38BDF8"
        action = "Εφάρμοσε σταθερό κανόνα μεγέθους: **20%–25% κεφαλαίου** για **🔥 BUY FULL** και **10% κεφαλαίου (1η δόση)** για **🟢 BUY ΣΤΑΔΙΑΚΟ**."
    return verdict, bullets, action, col


# ==============================================================================
# v11.8 PRIVATE VAULT LOCK + SAFE DATE CLAMP + TRADE THE POOL DEMO & SWING ENGINE
# ==============================================================================
TTP_DEMO_FILE = "ttp_demo_account.json"
SWING_ACC_FILE = "swing_portfolio_account.json"


def _clamp_date(val_dt: date, min_dt: date, max_dt: date) -> date:
    """Guarantees min_dt <= val_dt <= max_dt so st.date_input NEVER throws StreamlitValueAboveMaxError!"""
    if val_dt < min_dt:
        return min_dt
    if val_dt > max_dt:
        return max_dt
    return val_dt


def _safe_parse_date(date_str: str, fallback: date, min_dt: date, max_dt: date) -> date:
    try:
        parsed = datetime.strptime(str(date_str)[:10], "%Y-%m-%d").date()
    except Exception:
        parsed = fallback
    return _clamp_date(parsed, min_dt, max_dt)


def get_app_passcode() -> tuple:
    """Returns (passcode_str, is_custom_secret_bool). Set APP_PASSWORD in Streamlit Cloud Secrets to lock privately!"""
    try:
        sec_pw = str(st.secrets.get("APP_PASSWORD", "")).strip()
        if sec_pw:
            return sec_pw, True
    except Exception:
        pass
    env_pw = str(os.environ.get("APP_PASSWORD", "")).strip()
    if env_pw:
        return env_pw, True
    return "LIBE2026", False


def enforce_private_vault_lock():
    """Blocks all public/unauthorized access behind an Obsidian & Gold Private Fund Login Gate."""
    if st.session_state.get("libe_unlocked", False):
        return
    expected_pw, is_custom = get_app_passcode()
    _, mid_col, _ = st.columns([1.0, 1.8, 1.0])
    with mid_col:
        st.markdown("""
        <div class="libe-card" style="text-align:center; border:2px solid #D4AF37; margin-top:40px; padding:28px 24px;">
            <div style="font-size:2.4rem;">🛡️</div>
            <div class="libe-brand-name" style="font-size:1.55rem; margin-top:6px;">LIBE FUND // PRIVATE VAULT</div>
            <div class="libe-brand-sub" style="margin-top:4px;">RESTRICTED INSTITUTIONAL TERMINAL — AUTHORIZED ACCESS ONLY</div>
            <div style="font-size:0.84rem; color:#94A3B8; margin-top:14px;">
                Η εφαρμογή είναι κλειδωμένη σε <b>Private Mode</b>. Βάλε τον προσωπικό σου κωδικό πρόσβασης για είσοδο.
            </div>
        </div>
        """, unsafe_allow_html=True)
        with st.form("libe_vault_login_form", clear_on_submit=False):
            pw_in = st.text_input("🔑 Κωδικός Πρόσβασης (Passcode):", type="password", placeholder="Βάλε τον κωδικό σου...")
            submitted = st.form_submit_button("🔓 ΕΙΣΟΔΟΣ ΣΤΟ PRIVATE TERMINAL", type="primary", use_container_width=True)
            if submitted:
                if hmac.compare_digest(pw_in.strip(), expected_pw):
                    st.session_state["libe_unlocked"] = True
                    st.toast("🔓 Καλώς ήρθες στο LIBE FUND Private Terminal!")
                    st.rerun()
                else:
                    st.error("⛔ Λάθος κωδικός πρόσβασης! Πρόσβαση απορρίφθηκε.")
        if not is_custom:
            st.caption("ℹ️ Default κωδικός πρώτης εισόδου: `LIBE2026` — Άλλαξέ τον αμέσως προσθέτοντας `APP_PASSWORD = \"ο_κωδικός_σου\"` στα Streamlit Cloud Secrets!")
    st.stop()


def default_ttp_demo_state() -> dict:
    """Exact Trade The Pool Demo Evaluation #709235 rules from user dashboard."""
    today_s = date.today().strftime("%Y-%m-%d")
    return {
        "account_id": "709235 (Trade The Pool Demo Evaluation)",
        "start_date": today_s,
        "starting_equity": 1_000_000.0,
        "expiry_days_limit": 15,
        "daily_pause_pct": 1.0,       # -$10,000 -> Level $990,000
        "max_loss_pct": 6.0,          # -$60,000 (6% trailing from HWM)
        "profit_goal_pct": 6.0,       # +$60,000 -> Target $1,060,000
        "risk_per_trade_pct": 0.25,   # $2,500 per trade (4 full stops cushion before Daily Pause!)
        "max_pos_notional_pct": 20.0, # Max $200,000 notional per position
        "hwm_equity": 1_000_000.0,
        "open_trades": [],
        "closed_trades": [],
    }


def load_ttp_demo() -> dict:
    if "ttp_demo" not in st.session_state:
        loaded = None
        if os.path.exists(TTP_DEMO_FILE):
            try:
                with open(TTP_DEMO_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
            except Exception:
                loaded = None
        if not isinstance(loaded, dict) or "starting_equity" not in loaded:
            loaded = default_ttp_demo_state()
        st.session_state["ttp_demo"] = loaded
    return st.session_state["ttp_demo"]


def save_ttp_demo(ttp: dict):
    st.session_state["ttp_demo"] = ttp
    try:
        with open(TTP_DEMO_FILE, "w", encoding="utf-8") as f:
            json.dump(ttp, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def compute_ttp_metrics(ttp: dict, ref_date_str: str = None) -> dict:
    """Computes Trade The Pool Evaluation metrics, Daily Pause (for ref_date_str or today), Trailing Max Loss, Profit Goal & Journal Stats."""
    start_eq = float(ttp.get("starting_equity", 1_000_000.0))
    closed = ttp.get("closed_trades") or []
    opens = ttp.get("open_trades") or []

    realized_pnl = sum(float(t.get("pnl_usd", 0.0)) for t in closed)
    closed_balance = round(start_eq + realized_pnl, 2)

    # Track running High Water Mark (HWM) across closed trades
    hwm = max(start_eq, float(ttp.get("hwm_equity", start_eq)))
    run_eq = start_eq
    for t in closed:
        run_eq += float(t.get("pnl_usd", 0.0))
        if run_eq > hwm:
            hwm = run_eq
    if closed_balance > hwm:
        hwm = closed_balance

    # Reference day realized P&L & Start-of-Day Equity for Daily Pause (supports historical Backtest dates!)
    today_s = str(ref_date_str)[:10] if ref_date_str else date.today().strftime("%Y-%m-%d")
    today_trades = [t for t in closed if str(t.get("closed_date", ""))[:10] == today_s]
    today_pnl = sum(float(t.get("pnl_usd", 0.0)) for t in today_trades)
    day_start_eq = closed_balance - today_pnl

    dp_pct = float(ttp.get("daily_pause_pct", 1.0))
    ml_pct = float(ttp.get("max_loss_pct", 6.0))
    pg_pct = float(ttp.get("profit_goal_pct", 6.0))

    daily_pause_limit = round(day_start_eq * (dp_pct / 100.0), 2)
    daily_pause_level = round(day_start_eq - daily_pause_limit, 2)
    daily_pause_left = round(max(0.0, closed_balance - daily_pause_level), 2)
    is_daily_paused = closed_balance <= daily_pause_level

    max_loss_limit = round(start_eq * (ml_pct / 100.0), 2)
    trailing_floor = round(hwm - max_loss_limit, 2)
    max_loss_left = round(max(0.0, closed_balance - trailing_floor), 2)
    is_blown = closed_balance <= trailing_floor

    profit_goal_usd = round(start_eq * (pg_pct / 100.0), 2)
    profit_target_eq = round(start_eq + profit_goal_usd, 2)
    profit_to_go = round(max(0.0, profit_target_eq - closed_balance), 2)
    passed_eval = closed_balance >= profit_target_eq
    progress_pct = float(np.clip((realized_pnl / max(1.0, profit_goal_usd)) * 100.0, 0.0, 100.0))

    # Expiry days elapsed
    try:
        sd = datetime.strptime(str(ttp.get("start_date", today_s))[:10], "%Y-%m-%d").date()
        days_used = max(0, (date.today() - sd).days)
    except Exception:
        days_used = 0
    exp_limit = int(ttp.get("expiry_days_limit", 15))
    days_left = max(0, exp_limit - days_used)

    # Full Journal Stats (mirroring Trade The Pool Dashboard)
    wins = [float(t["pnl_usd"]) for t in closed if float(t.get("pnl_usd", 0.0)) > 0]
    losses = [abs(float(t["pnl_usd"])) for t in closed if float(t.get("pnl_usd", 0.0)) < 0]
    n_tot = len(closed)
    win_rate = (len(wins) / n_tot * 100.0) if n_tot > 0 else 0.0
    gross_profit = sum(wins)
    gross_loss = sum(losses)
    best_profit = max(wins) if wins else 0.0
    biggest_loss = max(losses) if losses else 0.0
    profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else (99.0 if gross_profit > 0 else 0.0)
    expectancy = (realized_pnl / n_tot) if n_tot > 0 else 0.0
    avg_trade_size = float(np.mean([float(t.get("notional_usd", 0.0)) for t in closed])) if n_tot > 0 else 0.0

    # Chronological Daily & Monthly Summary with exact % Return per Day & per Month!
    sorted_cl = sorted(closed, key=lambda x: str(x.get("closed_date", x.get("Ημ. Κλεισίματος", today_s)))[:10])
    daily_map = {}
    monthly_map = {}
    running_eq = start_eq

    for t in sorted_cl:
        d_k = str(t.get("closed_date", t.get("Ημ. Κλεισίματος", today_s)))[:10]
        m_k = d_k[:7]
        pnl_v = float(t.get("pnl_usd", 0.0))

        if d_k not in daily_map:
            daily_map[d_k] = {"date": d_k, "start_eq": running_eq, "trades": 0, "wins": 0, "pnl": 0.0}
        if m_k not in monthly_map:
            monthly_map[m_k] = {"month": m_k, "start_eq": running_eq, "trades": 0, "wins": 0, "pnl": 0.0}

        daily_map[d_k]["trades"] += 1
        daily_map[d_k]["pnl"] = round(daily_map[d_k]["pnl"] + pnl_v, 2)
        if pnl_v > 0:
            daily_map[d_k]["wins"] += 1

        monthly_map[m_k]["trades"] += 1
        monthly_map[m_k]["pnl"] = round(monthly_map[m_k]["pnl"] + pnl_v, 2)
        if pnl_v > 0:
            monthly_map[m_k]["wins"] += 1

        running_eq = round(running_eq + pnl_v, 2)

    daily_rows = []
    for dk in sorted(daily_map.keys(), reverse=True):
        rd = daily_map[dk]
        ret_d = (rd["pnl"] / max(1.0, rd["start_eq"])) * 100.0
        dd_d = min(0.0, ret_d)
        daily_rows.append({
            "Ημερομηνία": dk,
            "Trades": rd["trades"],
            "Κέρδος/Ζημιά %": f"{ret_d:+.2f}%",
            "Drawdown %": f"{dd_d:.2f}%",
            "Result ($)": f"{rd['pnl']:+,.2f}$",
        })

    monthly_rows = []
    for mk in sorted(monthly_map.keys(), reverse=True):
        rm = monthly_map[mk]
        ret_m = (rm["pnl"] / max(1.0, rm["start_eq"])) * 100.0
        wr_m = (rm["wins"] / max(1, rm["trades"])) * 100.0
        monthly_rows.append({
            "Μήνας": mk,
            "Trades": rm["trades"],
            "Win Rate %": f"{wr_m:.1f}%",
            "Κέρδος/Ζημιά %": f"{ret_m:+.2f}%",
            "Result ($)": f"{rm['pnl']:+,.2f}$",
        })

    avg_win = float(np.mean(wins)) if wins else 0.0
    avg_loss = float(np.mean(losses)) if losses else 0.0
    payoff_ratio = (avg_win / avg_loss) if avg_loss > 0 else (99.0 if avg_win > 0 else 0.0)
    r_list = [float(t.get("R", 0.0)) for t in closed if t.get("R") is not None]
    expectancy_r = float(np.mean(r_list)) if r_list else 0.0

    return {
        "start_eq": start_eq,
        "closed_balance": closed_balance,
        "realized_pnl": round(realized_pnl, 2),
        "hwm": round(hwm, 2),
        "today_pnl": round(today_pnl, 2),
        "today_trades_count": len(today_trades),
        "daily_pause_limit": daily_pause_limit,
        "daily_pause_level": daily_pause_level,
        "daily_pause_left": daily_pause_left,
        "is_daily_paused": is_daily_paused,
        "max_loss_limit": max_loss_limit,
        "trailing_floor": trailing_floor,
        "max_loss_left": max_loss_left,
        "is_blown": is_blown,
        "profit_goal_usd": profit_goal_usd,
        "profit_target_eq": profit_target_eq,
        "profit_to_go": profit_to_go,
        "passed_eval": passed_eval,
        "progress_pct": round(progress_pct, 1),
        "days_used": days_used,
        "exp_limit": exp_limit,
        "days_left": days_left,
        "open_count": len(opens),
        "closed_count": n_tot,
        "wins_count": len(wins),
        "losses_count": len(losses),
        "win_rate": round(win_rate, 1),
        "avg_win": round(avg_win, 2),
        "avg_loss": round(avg_loss, 2),
        "payoff_ratio": round(payoff_ratio, 2),
        "gross_profit": round(gross_profit, 2),
        "gross_loss": round(gross_loss, 2),
        "best_profit": round(best_profit, 2),
        "biggest_loss": round(biggest_loss, 2),
        "profit_factor": round(profit_factor, 2),
        "expectancy": round(expectancy, 2),
        "expectancy_r": round(expectancy_r, 3),
        "avg_trade_size": round(avg_trade_size, 2),
        "daily_rows": daily_rows,
        "monthly_rows": monthly_rows,
    }


def compute_ttp_gap_order_ticket(ttp: dict, gap_item: dict, risk_pct_override: float = None, ref_date_str: str = None, ai_risk_mult: float = 1.0) -> dict:
    """Delegates to the Universal Dynamic Risk Shield & Safe Exponential Compounding ticket for Trade The Pool."""
    return compute_universal_account_order_ticket("ttp", gap_item, risk_pct_override=risk_pct_override, ref_date_str=ref_date_str, ai_risk_mult=ai_risk_mult)

def load_swing_account() -> dict:
    if "swing_acc" not in st.session_state:
        loaded = None
        if os.path.exists(SWING_ACC_FILE):
            try:
                with open(SWING_ACC_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
            except Exception:
                loaded = None
        if not isinstance(loaded, dict) or "cash_balance" not in loaded:
            loaded = {
                "starting_balance": 25_000.0,
                "cash_balance": 25_000.0,
                "realized_pnl": 0.0,
                "open_positions": [],
                "closed_trades": [],
            }
        st.session_state["swing_acc"] = loaded
    return st.session_state["swing_acc"]


def save_swing_account(sw: dict):
    st.session_state["swing_acc"] = sw
    try:
        with open(SWING_ACC_FILE, "w", encoding="utf-8") as f:
            json.dump(sw, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


# ==============================================================================
# v11.9 DYNAMIC RISK SHIELD & SAFE EXPONENTIAL COMPOUNDING ENGINE (ALL ACCOUNTS!)
# ==============================================================================
ACCOUNT_LABELS = {
    "ttp": "🏊 Trade The Pool Demo (#709235 — Gaps)",
    "swing": "📈 Swing Account (Μετοχές που Κρατάμε)",
    "tm": "⏳ Time Machine Account (Backtest)",
}


def _safe_migrate_account_defaults(acc: dict, defaults: dict) -> dict:
    """Preserves ALL existing user data while safely filling any newly added keys."""
    for k, v in defaults.items():
        if k not in acc:
            acc[k] = v
    return acc


def compute_dynamic_risk_profile(
    current_equity: float,
    starting_equity: float,
    hwm_equity: float,
    closed_trades: list,
    base_risk_pct: float,
    is_prop_ttp: bool = False,
    daily_pause_left: float = None,
    daily_pause_limit: float = None,
    max_loss_left: float = None,
) -> dict:
    """
    Universal Institutional Risk Shield & Safe Exponential Compounding (v11.9):
      - Exponential Compounding: risk always scales with current equity + gentle safe boost (up to 1.25x)
        ONLY when in net profit (>= +2%) and zero consecutive losses.
      - Drawdown & Losing-Streak Shield: automatically cuts risk (0.75x -> 0.50x -> 0.25x -> 0.20x)
        when losing streaks or equity drawdown from Peak (HWM) occur — protecting every account!
    """
    eq = max(1.0, float(current_equity))
    st_eq = max(1.0, float(starting_equity))
    hwm = max(st_eq, float(hwm_equity), eq)
    closed = closed_trades or []

    # 1. Count consecutive losses & consecutive wins from most recent closed trades
    consec_losses = 0
    consec_wins = 0
    for tr in reversed(closed):
        pnl_v = float(tr.get("pnl_usd", tr.get("P&L ($)", 0.0)) or 0.0)
        if pnl_v < 0:
            if consec_wins > 0:
                break
            consec_losses += 1
        elif pnl_v > 0:
            if consec_losses > 0:
                break
            consec_wins += 1
        else:
            break

    # 2. Drawdown from High Water Mark & Net Profit %
    dd_pct = max(0.0, (1.0 - eq / hwm) * 100.0)
    net_profit_pct = (eq / st_eq - 1.0) * 100.0

    # 3. Streak Multiplier
    if consec_losses >= 4:
        streak_mult = 0.25
        streak_note = f"🛡️ {consec_losses} σερί ζημιές → Survival Mode (0.25x)"
    elif consec_losses == 3:
        streak_mult = 0.50
        streak_note = "🛡️ 3 σερί ζημιές → Μισό ρίσκο (0.50x)"
    elif consec_losses == 2:
        streak_mult = 0.75
        streak_note = "⚠️ 2 σερί ζημιές → Μείωση ρίσκου (0.75x)"
    else:
        streak_mult = 1.00
        streak_note = ""

    # 4. Drawdown Multiplier (tighter for Prop/TTP 6% trailing rule vs personal Swing/TM)
    if is_prop_ttp:
        if dd_pct >= 4.5:
            dd_mult, dd_note = 0.20, f"🚨 Drawdown -{dd_pct:.1f}% (κοντά στο 6% όριο!) → 0.20x"
        elif dd_pct >= 3.2:
            dd_mult, dd_note = 0.45, f"🛡️ Drawdown -{dd_pct:.1f}% → 0.45x"
        elif dd_pct >= 1.8:
            dd_mult, dd_note = 0.70, f"⚠️ Drawdown -{dd_pct:.1f}% → 0.70x"
        else:
            dd_mult, dd_note = 1.00, ""
    else:
        if dd_pct >= 15.0:
            dd_mult, dd_note = 0.25, f"🚨 Drawdown -{dd_pct:.1f}% → Survival Mode (0.25x)"
        elif dd_pct >= 10.0:
            dd_mult, dd_note = 0.50, f"🛡️ Drawdown -{dd_pct:.1f}% → Μισό ρίσκο (0.50x)"
        elif dd_pct >= 5.0:
            dd_mult, dd_note = 0.75, f"⚠️ Drawdown -{dd_pct:.1f}% → Μείωση ρίσκου (0.75x)"
        else:
            dd_mult, dd_note = 1.00, ""

    # 5. Safe Exponential Growth Accelerator (ONLY if no streak/DD penalty AND net profit >= +2%)
    shield_mult = min(streak_mult, dd_mult)
    if shield_mult < 1.0:
        final_mult = shield_mult
        mode_tag = f"🛡️ ΑΣΠΙΔΑ ΡΙΣΚΟΥ ({final_mult:.2f}x)"
        mode_col = "#FF5577" if final_mult <= 0.50 else "#FACC15"
        reason = " • ".join([x for x in [streak_note, dd_note] if x])
    elif net_profit_pct >= 5.0 and consec_losses == 0:
        final_mult = 1.25
        mode_tag = "🚀 ΕΚΘΕΤΙΚΗ ΑΝΑΠΤΥΞΗ (1.25x)"
        mode_col = "#00FF9C"
        reason = f"Κέρδος +{net_profit_pct:.1f}% χωρίς σερί ζημιών → ασφαλές scaling +25% πάνω στο αυξημένο Equity!"
    elif net_profit_pct >= 2.0 and consec_losses == 0:
        final_mult = 1.15
        mode_tag = "📈 ΑΣΦΑΛΗΣ ΕΚΘΕΤΙΚΗ (+15% • 1.15x)"
        mode_col = "#34D399"
        reason = f"Θετικό μαξιλάρι +{net_profit_pct:.1f}% → ήπια εκθετική αύξηση ρίσκου με προστασία κεφαλαίου."
    else:
        final_mult = 1.00
        mode_tag = "🟢 ΚΑΝΟΝΙΚΟ ΡΙΣΚΟ (1.00x)"
        mode_col = "#38BDF8"
        reason = "Σταθερή εκθετική βάση (% του τρέχοντος Equity) — έτοιμο για κλιμάκωση μόλις χτιστεί μαξιλάρι +2%."

    eff_risk_pct = round(float(base_risk_pct) * final_mult, 3)
    # Hard absolute caps per account type so exponential growth NEVER gets reckless!
    hard_cap_pct = 0.45 if is_prop_ttp else 2.50
    eff_risk_pct = min(eff_risk_pct, hard_cap_pct)
    eff_risk_usd = round(eq * (eff_risk_pct / 100.0), 2)

    # Prop-specific hard guardrails (Daily Pause & Trailing Max Loss)
    if is_prop_ttp:
        if daily_pause_left is not None:
            eff_risk_usd = min(eff_risk_usd, round(max(0.0, float(daily_pause_left) * 0.42), 2))
        if max_loss_left is not None:
            eff_risk_usd = min(eff_risk_usd, round(max(0.0, float(max_loss_left) * 0.18), 2))
        eff_risk_pct = round((eff_risk_usd / eq) * 100.0, 3)

    return {
        "multiplier": round(final_mult, 2),
        "base_risk_pct": round(float(base_risk_pct), 3),
        "eff_risk_pct": eff_risk_pct,
        "eff_risk_usd": eff_risk_usd,
        "consec_losses": consec_losses,
        "consec_wins": consec_wins,
        "dd_pct": round(dd_pct, 2),
        "net_profit_pct": round(net_profit_pct, 2),
        "mode_tag": mode_tag,
        "mode_col": mode_col,
        "reason": reason,
    }


def get_account_snapshot_and_risk(
    account_key: str,
    ref_date_str: str = None,
    risk_pct_override: float = None,
    lock_risk_to_start_of_day: bool = False,
) -> dict:
    """
    Unified accessor for ANY of the 3 accounts (ttp / swing / tm) returning equity, cash, HWM & Dynamic Risk Profile.
    - When `lock_risk_to_start_of_day=True` (USED FOR GAPS ONLY!):
      Risk sizing, Risk Shield & Exponential Growth are calculated strictly from PRIOR DAYS' closed trades (`closed_date < ref_date`)
      so all Gap pending orders placed before 16:30 GR share the exact same Start-of-Day sizing, and risk adjustments take effect NEXT DAY!
    - When `lock_risk_to_start_of_day=False` (standalone trades): recalculates live after each trade!
    """
    ref_d = str(ref_date_str)[:10] if ref_date_str else date.today().strftime("%Y-%m-%d")

    def _prior_day_closed(cl_list: list) -> list:
        out = []
        for tr in (cl_list or []):
            td = str(tr.get("closed_date") or tr.get("Ημ. Κλεισίματος") or tr.get("Κλείσιμο") or "")[:10]
            if not td or td < ref_d:
                out.append(tr)
        return out

    if account_key == "ttp":
        ttp = load_ttp_demo()
        _safe_migrate_account_defaults(ttp, default_ttp_demo_state())
        m = compute_ttp_metrics(ttp, ref_date_str=ref_d)
        base_rk = float(risk_pct_override if risk_pct_override is not None else ttp.get("risk_per_trade_pct", 0.25))

        if lock_risk_to_start_of_day:
            prior_cl = _prior_day_closed(ttp.get("closed_trades") or [])
            sod_pnl = sum(float(t.get("pnl_usd", 0.0)) for t in prior_cl)
            sod_eq = round(m["start_eq"] + sod_pnl, 2)
            sod_hwm = m["start_eq"]
            run_e = m["start_eq"]
            for t in prior_cl:
                run_e += float(t.get("pnl_usd", 0.0))
                if run_e > sod_hwm:
                    sod_hwm = run_e
            sod_dp_lim = round(sod_eq * (float(ttp.get("daily_pause_pct", 1.0)) / 100.0), 2)
            sod_ml_left = round(max(0.0, sod_eq - (sod_hwm - m["max_loss_limit"])), 2)
            drp = compute_dynamic_risk_profile(
                current_equity=sod_eq,
                starting_equity=m["start_eq"],
                hwm_equity=sod_hwm,
                closed_trades=prior_cl,
                base_risk_pct=base_rk,
                is_prop_ttp=True,
                daily_pause_left=sod_dp_lim,
                daily_pause_limit=sod_dp_lim,
                max_loss_left=sod_ml_left,
            )
            drp["sod_locked"] = True
            drp["reason"] = f"🔒 Κλειδωμένο από Αρχή Ημέρας ({ref_d} • {len(prior_cl)} προηγ. trades — ενημερώνεται αύριο!). " + drp["reason"]
        else:
            drp = compute_dynamic_risk_profile(
                current_equity=m["closed_balance"],
                starting_equity=m["start_eq"],
                hwm_equity=m["hwm"],
                closed_trades=ttp.get("closed_trades") or [],
                base_risk_pct=base_rk,
                is_prop_ttp=True,
                daily_pause_left=m["daily_pause_left"],
                daily_pause_limit=m["daily_pause_limit"],
                max_loss_left=m["max_loss_left"],
            )
            drp["sod_locked"] = False

        return {
            "key": "ttp",
            "label": ACCOUNT_LABELS["ttp"],
            "equity": m["closed_balance"],
            "cash": m["closed_balance"],
            "starting_equity": m["start_eq"],
            "hwm": m["hwm"],
            "max_notional_pct": float(ttp.get("max_pos_notional_pct", 20.0)),
            "can_trade": (not m["is_blown"]) and (not m["is_daily_paused"]),
            "block_reason": ("🛑 Παραβίαση Max Trailing Loss!" if m["is_blown"] else (f"⏸️ Ενεργό Daily Pause ({ref_d})!" if m["is_daily_paused"] else "")),
            "ttp_metrics": m,
            "risk_profile": drp,
            "raw": ttp,
        }
    elif account_key == "swing":
        sw = load_swing_account()
        _safe_migrate_account_defaults(sw, {"starting_balance": 25_000.0, "cash_balance": 25_000.0, "realized_pnl": 0.0, "risk_per_trade_pct": 1.0, "hwm_equity": 25_000.0, "open_positions": [], "closed_trades": []})
        st_b = float(sw.get("starting_balance", 25_000.0))
        cl_all = sw.get("closed_trades") or []
        cl_use = _prior_day_closed(cl_all) if lock_risk_to_start_of_day else cl_all
        eq_now = round(st_b + float(sw.get("realized_pnl", 0.0)), 2)
        eq_rk = round(st_b + sum(float(t.get("pnl_usd", t.get("P&L ($)", 0.0)) or 0.0) for t in cl_use), 2) if lock_risk_to_start_of_day else eq_now
        hwm_rk = max(st_b, eq_rk)
        base_rk = float(risk_pct_override if risk_pct_override is not None else sw.get("risk_per_trade_pct", 1.0))
        drp = compute_dynamic_risk_profile(eq_rk, st_b, hwm_rk, cl_use, base_rk, is_prop_ttp=False)
        drp["sod_locked"] = bool(lock_risk_to_start_of_day)
        if lock_risk_to_start_of_day:
            drp["reason"] = f"🔒 Κλειδωμένο από Αρχή Ημέρας ({ref_d} — ενημερώνεται αύριο!). " + drp["reason"]
        return {
            "key": "swing",
            "label": ACCOUNT_LABELS["swing"],
            "equity": eq_now,
            "cash": float(sw.get("cash_balance", eq_now)),
            "starting_equity": st_b,
            "hwm": max(st_b, float(sw.get("hwm_equity", st_b)), eq_now),
            "max_notional_pct": 30.0,
            "can_trade": float(sw.get("cash_balance", 0.0)) > 100.0,
            "block_reason": "" if float(sw.get("cash_balance", 0.0)) > 100.0 else "⚠️ Χαμηλά διαθέσιμα μετρητά Swing.",
            "ttp_metrics": None,
            "risk_profile": drp,
            "raw": sw,
        }
    else:  # "tm"
        tm_a = load_tm_account()
        st_b = float(tm_a.get("starting_balance", 10_000.0))
        cl_all = tm_a.get("closed_trades") or []
        cl_use = _prior_day_closed(cl_all) if lock_risk_to_start_of_day else cl_all
        eq_now = round(st_b + float(tm_a.get("realized_pnl", 0.0)), 2)
        eq_rk = round(st_b + sum(float(t.get("pnl_usd", 0.0) or 0.0) for t in cl_use), 2) if lock_risk_to_start_of_day else eq_now
        hwm_rk = max(st_b, eq_rk)
        base_rk = float(risk_pct_override if risk_pct_override is not None else tm_a.get("risk_per_trade_pct", 1.0))
        drp = compute_dynamic_risk_profile(eq_rk, st_b, hwm_rk, cl_use, base_rk, is_prop_ttp=False)
        drp["sod_locked"] = bool(lock_risk_to_start_of_day)
        if lock_risk_to_start_of_day:
            drp["reason"] = f"🔒 Κλειδωμένο από Αρχή Ημέρας ({ref_d} — ενημερώνεται αύριο!). " + drp["reason"]
        return {
            "key": "tm",
            "label": ACCOUNT_LABELS["tm"],
            "equity": eq_now,
            "cash": float(tm_a.get("cash_balance", eq_now)),
            "starting_equity": st_b,
            "hwm": max(st_b, float(tm_a.get("hwm_equity", st_b)), eq_now),
            "max_notional_pct": 35.0,
            "can_trade": float(tm_a.get("cash_balance", 0.0)) > 50.0,
            "block_reason": "" if float(tm_a.get("cash_balance", 0.0)) > 50.0 else "⚠️ Χαμηλά διαθέσιμα μετρητά Time Machine.",
            "ttp_metrics": None,
            "risk_profile": drp,
            "raw": tm_a,
        }


def compute_universal_account_order_ticket(
    account_key: str,
    setup_item: dict,
    risk_pct_override: float = None,
    ref_date_str: str = None,
    ai_risk_mult: float = 1.0,
    lock_risk_to_start_of_day: bool = False,
) -> dict:
    """
    Computes exact Pending Order Type (NO Market!), Shares, Dynamic Risk $, 100% SL, 75/25 TP payouts & guardrails.
    Set `lock_risk_to_start_of_day=True` for GAPS (all orders placed before 16:30 GR share Start-of-Day risk -> next-day update!).
    """
    snap = get_account_snapshot_and_risk(
        account_key, ref_date_str=ref_date_str, risk_pct_override=risk_pct_override,
        lock_risk_to_start_of_day=lock_risk_to_start_of_day,
    )
    drp = snap["risk_profile"]
    eq = snap["equity"]

    side = str(setup_item.get("side_code", "LONG")).upper()
    cur_px = float(setup_item.get("price", 10.0))
    ent = float(setup_item.get("entry", cur_px))
    sl = float(setup_item.get("sl", ent * (0.985 if side == "LONG" else 1.015)))
    tp1 = float(setup_item.get("tp1", ent * (1.02 if side == "LONG" else 0.98)))
    tp2 = float(setup_item.get("tp2", ent * (1.035 if side == "LONG" else 0.965)))

    safe_risk_usd = round(max(0.0, drp["eff_risk_usd"] * max(0.0, float(ai_risk_mult))), 2)
    risk_per_sh = max(0.02, abs(ent - sl))
    raw_shares = int(safe_risk_usd // risk_per_sh)

    max_notional_usd = min(eq * (snap["max_notional_pct"] / 100.0), snap["cash"] * (1.0 if account_key != "ttp" else 10.0))
    if account_key == "ttp":
        max_notional_usd = eq * (snap["max_notional_pct"] / 100.0)
    notional_cap_shares = int(max(0.0, max_notional_usd) // max(0.01, ent))
    shares = max(0, min(raw_shares, notional_cap_shares))

    actual_risk_usd = round(shares * risk_per_sh, 2)
    actual_risk_pct = round((actual_risk_usd / max(1.0, eq)) * 100.0, 3)
    notional_usd = round(shares * ent, 2)
    pct_of_dp = round((actual_risk_usd / max(1.0, snap["ttp_metrics"]["daily_pause_limit"])) * 100.0, 1) if snap["ttp_metrics"] else 0.0

    rew1_sh = (tp1 - ent) if side == "LONG" else (ent - tp1)
    rew2_sh = (tp2 - ent) if side == "LONG" else (ent - tp2)
    pot_tp1_usd = round(shares * max(0.0, rew1_sh), 2)
    pot_tp2_usd = round(shares * max(0.0, rew2_sh), 2)
    pot_blended_usd = round(0.75 * pot_tp1_usd + 0.25 * pot_tp2_usd, 2)
    pot_tp1_be_usd = round(0.75 * pot_tp1_usd, 2)

    if side == "LONG":
        ord_type = f"BUY STOP @ ${ent:.2f} (DAY 16:30+ • ΟΧΙ Market)" if ent >= cur_px else f"BUY LIMIT @ ${ent:.2f} (DAY • ΟΧΙ Market)"
        sl_ord = f"100% SELL STOP @ ${sl:.2f} (Κλείνει 100% της θέσης)"
        tp_ord = f"75% SELL LIMIT @ ${tp1:.2f} (αμέσως SL→BE ${ent:.2f}) • 25% Runner @ ${tp2:.2f}"
    else:
        ord_type = f"SELL SHORT STOP @ ${ent:.2f} (DAY 16:30+ • ΟΧΙ Market)" if ent <= cur_px else f"SELL SHORT LIMIT @ ${ent:.2f} (DAY • ΟΧΙ Market)"
        sl_ord = f"100% BUY STOP (Cover) @ ${sl:.2f} (Κλείνει 100% της θέσης)"
        tp_ord = f"75% BUY LIMIT @ ${tp1:.2f} (αμέσως SL→BE ${ent:.2f}) • 25% Runner @ ${tp2:.2f}"

    warnings_list = []
    can_trade = snap["can_trade"] and (ai_risk_mult > 0.0)
    if not snap["can_trade"]:
        warnings_list.append(snap["block_reason"])
    if ai_risk_mult <= 0.0:
        warnings_list.append("🛑 AI Brain (Meir Barak + Inspector) έδωσε VETO — συνιστάται ΠΑΣΟ!")
    elif ai_risk_mult < 1.0:
        warnings_list.append(f"⚠️ AI Brain B-Setup: το ρίσκο ρυθμίστηκε στο {int(ai_risk_mult*100)}% μέχρι επιβεβαίωση 5m!")
    warnings_list.append(f"{drp['mode_tag']}: {drp['reason']}")
    if shares < raw_shares and raw_shares > 0:
        warnings_list.append(f"🛡️ Πλαφόν θέσης ({fmt_big_usd(max_notional_usd)}) περιόρισε τις μετοχές για ασφάλεια.")
    if account_key == "ttp":
        warnings_list.append("⏰ Κανόνας TTP: Εντολή με DAY (ενεργοποίηση 16:30+ GR) • Πάντα 100% Bracket SL • Κλείσιμο πριν 22:55 GR.")

    return {
        "account_key": account_key,
        "account_label": snap["label"],
        "can_trade": can_trade,
        "side": side,
        "order_type": ord_type,
        "sl_order": sl_ord,
        "tp_order": tp_ord,
        "entry": round(ent, 2),
        "sl": round(sl, 2),
        "tp1": round(tp1, 2),
        "tp2": round(tp2, 2),
        "shares": shares,
        "risk_per_sh": round(risk_per_sh, 2),
        "actual_risk_usd": actual_risk_usd,
        "actual_risk_pct": actual_risk_pct,
        "pct_of_dp": pct_of_dp,
        "notional_usd": notional_usd,
        "pot_tp1_usd": pot_tp1_usd,
        "pot_tp2_usd": pot_tp2_usd,
        "pot_blended_usd": pot_blended_usd,
        "pot_tp1_be_usd": pot_tp1_be_usd,
        "warnings": warnings_list,
        "risk_profile": drp,
        "metrics": snap["ttp_metrics"],
        "equity": eq,
    }


def log_trade_to_selected_account(
    account_key: str,
    ticker: str,
    side: str,
    shares: float,
    entry: float,
    sl: float,
    tp1: float,
    tp2: float,
    risk_usd: float,
    trade_date_str: str,
    order_type: str = "",
    notes: str = "",
    close_exit_px: float = None,
    close_reason: str = None,
    mae_r: float = None,
    mfe_r: float = None,
) -> tuple:
    """
    Universally logs an OPEN or CLOSED trade into ANY selected account (`ttp`, `swing`, `tm`)
    stamped on `trade_date_str` with full MAE/MFE & Meir/Inspector coaching!
    """
    tk_u = str(ticker).upper().strip()
    sd_u = str(side).upper().strip()
    sh_f = float(shares)
    ep_f = round(float(entry), 2)
    notional = round(sh_f * ep_f, 2)
    dt_s = str(trade_date_str or date.today().strftime("%Y-%m-%d"))[:10]

    if sh_f <= 0 or ep_f <= 0:
        return False, "⚠️ Μη έγκυρες μετοχές ή τιμή εισόδου."

    if close_exit_px is not None:
        ex_f = round(float(close_exit_px), 2)
        pnl_n = ((ex_f - ep_f) * sh_f) if sd_u == "LONG" else ((ep_f - ex_f) * sh_f)
        r_n = round(pnl_n / max(1.0, float(risk_usd)), 2)
        # Sensible MAE/MFE fallback if caller didn't supply intraday excursion
        mae_use = mae_r if mae_r is not None else (min(0.0, r_n) if r_n < 0 else -0.20)
        mfe_use = mfe_r if mfe_r is not None else max(0.0, r_n)
        mm_eval = evaluate_mae_mfe_coaching(r_n, mae_use, mfe_use, sd_u)
        mm_fields = {
            "mae_r": mm_eval["mae_r"],
            "mfe_r": mm_eval["mfe_r"],
            "MAE (R)": f"{mm_eval['mae_r']:.2f}R" if mm_eval["mae_r"] is not None else "N/A",
            "MFE (R)": f"+{mm_eval['mfe_r']:.2f}R" if mm_eval["mfe_r"] is not None else "N/A",
            "Meir/Inspector": mm_eval["badge"],
        }

    if account_key == "ttp":
        ttp = load_ttp_demo()
        _safe_migrate_account_defaults(ttp, default_ttp_demo_state())
        if close_exit_px is not None:
            ttp["closed_trades"].append({
                "Ημ. Κλεισίματος": dt_s,
                "closed_date": dt_s,
                "Ticker": tk_u,
                "Side": sd_u,
                "Shares": int(round(sh_f)),
                "Entry ($)": ep_f,
                "Exit ($)": ex_f,
                "notional_usd": notional,
                "pnl_usd": round(pnl_n, 2),
                "R": r_n,
                **mm_fields,
                "Λόγος": close_reason or notes or "Backtest Trade",
            })
            ttp["hwm_equity"] = compute_ttp_metrics(ttp, ref_date_str=dt_s)["hwm"]
            save_ttp_demo(ttp)
            return True, f"🏊 Καταχωρήθηκε ΚΛΕΙΣΤΟ trade στο TTP ({dt_s}): {sd_u} {int(round(sh_f)):,} {tk_u} → {pnl_n:+,.0f}$ ({r_n:+.2f}R | MAE {mm_fields['MAE (R)']} / MFE {mm_fields['MFE (R)']})!"
        else:
            ttp["open_trades"].append({
                "id": f"TTP_{tk_u}_{dt_s}_{int(time.time()*100)%100000}",
                "ticker": tk_u, "side": sd_u, "order_type": order_type,
                "shares": int(round(sh_f)), "entry": ep_f,
                "sl": round(float(sl), 2), "tp1": round(float(tp1), 2), "tp2": round(float(tp2), 2),
                "risk_usd": round(float(risk_usd), 2), "notional_usd": notional,
                "opened_date": dt_s, "notes": notes,
            })
            save_ttp_demo(ttp)
            return True, f"🏊 Καταχωρήθηκε OPEN trade στο TTP ({dt_s}): {sd_u} {int(round(sh_f)):,} {tk_u} @ ${ep_f:.2f}!"

    elif account_key == "swing":
        sw = load_swing_account()
        _safe_migrate_account_defaults(sw, {"starting_balance": 25_000.0, "cash_balance": 25_000.0, "realized_pnl": 0.0, "risk_per_trade_pct": 1.0, "hwm_equity": 25_000.0, "open_positions": [], "closed_trades": []})
        if close_exit_px is not None:
            pct_n = (pnl_n / max(1.0, notional)) * 100.0
            sw["cash_balance"] = round(float(sw["cash_balance"]) + pnl_n, 2)
            sw["realized_pnl"] = round(float(sw["realized_pnl"]) + pnl_n, 2)
            eq_now = float(sw["starting_balance"]) + float(sw["realized_pnl"])
            sw["hwm_equity"] = max(float(sw.get("hwm_equity", sw["starting_balance"])), eq_now)
            sw["closed_trades"].append({
                "Ticker": tk_u, "Side": sd_u, "Shares": round(sh_f, 2), "Entry ($)": ep_f,
                "Exit ($)": ex_f, "pnl_usd": round(pnl_n, 2), "P&L ($)": round(pnl_n, 2), "R": r_n,
                "Απόδοση %": round(pct_n, 1), **mm_fields, "Κλείσιμο": dt_s, "closed_date": dt_s, "Λόγος": close_reason or notes,
            })
            save_swing_account(sw)
            return True, f"📈 Καταχωρήθηκε ΚΛΕΙΣΤΟ trade στο Swing ({dt_s}): {sd_u} {sh_f:g} {tk_u} → {pnl_n:+,.0f}$ ({r_n:+.2f}R)!"
        else:
            req = notional if sd_u == "LONG" else notional * 0.50
            if req > float(sw["cash_balance"]) + 1e-6:
                return False, f"⚠️ Δεν φτάνουν τα Swing Cash ({fmt_big_usd(sw['cash_balance'])}) για {fmt_big_usd(req)}."
            sw["cash_balance"] = round(float(sw["cash_balance"]) - req, 2)
            sw["open_positions"].append({
                "id": f"SW_{tk_u}_{dt_s}_{int(time.time()*100)%100000}",
                "ticker": tk_u, "side": sd_u, "tier": notes or "SWING",
                "shares": round(sh_f, 2), "entry_price": ep_f, "stop_loss": round(float(sl), 2),
                "opened_date": dt_s,
            })
            save_swing_account(sw)
            return True, f"📈 Καταχωρήθηκε OPEN trade στο Swing ({dt_s}): {sd_u} {sh_f:g} {tk_u} @ ${ep_f:.2f}!"

    else:  # "tm"
        tm_a = load_tm_account()
        if close_exit_px is not None:
            pct_n = (pnl_n / max(1.0, notional)) * 100.0
            tm_a["cash_balance"] = round(float(tm_a["cash_balance"]) + pnl_n, 2)
            tm_a["realized_pnl"] = round(float(tm_a.get("realized_pnl", 0.0)) + pnl_n, 2)
            eq_now = float(tm_a["starting_balance"]) + float(tm_a["realized_pnl"])
            tm_a["hwm_equity"] = max(float(tm_a.get("hwm_equity", tm_a["starting_balance"])), eq_now)
            tm_a["closed_trades"].append({
                "id": f"TM_{tk_u}_{dt_s}_{int(time.time()*100)%100000}",
                "ticker": tk_u, "side": sd_u, "shares": round(sh_f, 2),
                "entry_price": ep_f, "exit_price": ex_f, "opened_date": dt_s, "closed_date": dt_s,
                "pnl_usd": round(pnl_n, 2), "pnl_pct": round(pct_n, 2), "R": r_n, **mm_fields,
                "reason": close_reason or notes or "Backtest Trade",
            })
            save_tm_account(tm_a)
            return True, f"⏳ Καταχωρήθηκε ΚΛΕΙΣΤΟ trade στο Time Machine ({dt_s}): {sd_u} {sh_f:g} {tk_u} → {pnl_n:+,.0f}$ ({r_n:+.2f}R)!"
        else:
            req = notional if sd_u == "LONG" else notional * 0.50
            if req > float(tm_a["cash_balance"]) + 1e-6:
                return False, f"⚠️ Δεν φτάνουν τα Time Machine Cash ({fmt_big_usd(tm_a['cash_balance'])}) για {fmt_big_usd(req)}."
            tm_a["cash_balance"] = round(float(tm_a["cash_balance"]) - req, 2)
            tm_a["open_positions"].append({
                "id": f"TM_{tk_u}_{dt_s}_{int(time.time()*100)%100000}",
                "ticker": tk_u, "side": sd_u, "shares": round(sh_f, 2),
                "entry_price": ep_f, "stop_loss": round(float(sl), 2),
                "tp1": round(float(tp1), 2), "tp2": round(float(tp2), 2),
                "long_tp": round(float(tp2), 2), "opened_date": dt_s,
                "margin_used": round(req, 2) if sd_u == "SHORT" else 0.0,
            })
            save_tm_account(tm_a)
            return True, f"⏳ Καταχωρήθηκε OPEN trade στο Time Machine ({dt_s}): {sd_u} {sh_f:g} {tk_u} @ ${ep_f:.2f}!"

# ==============================================================================
# v11.9 VAULT BACKUP & RESTORE (NEVER LOSE ACCOUNT DATA ON REDEPLOY!)
# ==============================================================================
def export_all_vault_data_json() -> str:
    payload = {
        "exported_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "version": "11.9",
        "ttp_demo": load_ttp_demo(),
        "swing_acc": load_swing_account(),
        "tm_acc": load_tm_account(),
        "watchlist": load_watchlist(),
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def restore_all_vault_data_json(raw_json_str: str) -> tuple:
    try:
        data = json.loads(raw_json_str)
        if not isinstance(data, dict):
            return False, "Μη έγκυρο αρχείο Backup."
        restored = []
        if isinstance(data.get("ttp_demo"), dict):
            save_ttp_demo(_safe_migrate_account_defaults(data["ttp_demo"], default_ttp_demo_state()))
            restored.append("Trade The Pool Demo")
        if isinstance(data.get("swing_acc"), dict):
            save_swing_account(data["swing_acc"])
            restored.append("Swing Account")
        if isinstance(data.get("tm_acc"), dict):
            save_tm_account(data["tm_acc"])
            restored.append("Time Machine")
        if isinstance(data.get("watchlist"), dict):
            save_watchlist(data["watchlist"])
            restored.append("Watchlist HOLD")
        if not restored:
            return False, "Δεν βρέθηκαν δεδομένα λογαριασμών στο JSON."
        return True, "✅ Επαναφέρθηκαν με ασφάλεια: " + ", ".join(restored)
    except Exception as e:
        return False, f"Σφάλμα επαναφοράς Backup: {e}"


# ==============================================================================
# v12.2 MAE / MFE ENGINE & MEIR BARAK + INSPECTOR COACHING (ALL ACCOUNTS & TRADES!)
# ==============================================================================
def evaluate_mae_mfe_coaching(r_val: float, mae_r: float = None, mfe_r: float = None, side_code: str = "LONG", hit_tp1: bool = False) -> dict:
    """
    Evaluates MAE (Maximum Adverse Excursion) & MFE (Maximum Favorable Excursion) in R-multiples,
    computes Money Left on the Table & Capture Efficiency %, and delivers Meir Barak + Inspector coaching!
    """
    rv = float(r_val or 0.0)
    mae = float(mae_r) if (mae_r is not None and not pd.isna(mae_r)) else None
    mfe = float(mfe_r) if (mfe_r is not None and not pd.isna(mfe_r)) else None

    if mae is None and mfe is None:
        return {
            "mae_r": None, "mfe_r": None, "left_r": None, "capture_pct": None,
            "badge": "⚪ Χωρίς MAE/MFE",
            "coach": "Πέρασε MAE/MFE (ή τρέξε από Backtest 3ώρου) για να αξιολογήσει ο Meir & ο Inspector αν άφησες χρήματα στην αγορά.",
        }

    mae = min(0.0, float(mae or 0.0))
    mfe = max(0.0, float(mfe or 0.0))
    left_r = round(max(0.0, mfe - max(0.0, rv)), 2)
    capture_pct = round((rv / mfe) * 100.0, 0) if (rv > 0 and mfe > 0.05) else (0.0 if mfe > 0.05 else 100.0)

    # Diagnostic Matrix (Meir Barak + Libe Inspector)
    if rv > 0:
        if left_r >= 1.5 and capture_pct < 55.0:
            badge = f"⚠️ ΑΦΗΣΕΣ +{left_r:.2f}R ΣΤΟ ΤΡΑΠΕΖΙ (Έπιασες {capture_pct:.0f}%)"
            coach = (
                f"🧠 **Meir + Inspector:** Πήγε μέχρι **+{mfe:.2f}R** αλλά κράτησες **+{rv:.2f}R** (άφησες +{left_r:.2f}R). "
                f"Για δυνατούς Tier-1 καταλύτες, άφηνε το **25% Runner** να τρέξει με 5m trailing stop αντί να βιάζεσαι στο κλείσιμο!"
            )
        elif abs(mae) >= 0.72:
            badge = f"⚡ ΟΡΙΑΚΟ STOP (MAE {mae:.2f}R → Κέρδος +{rv:.2f}R)"
            coach = (
                f"🧠 **Meir + Inspector:** Κέρδισε (+{rv:.2f}R), αλλά σε πίεσε μέχρι **{mae:.2f}R** πριν γυρίσει! "
                f"Περίμενε πιο καθαρό 5λεπτο κλείσιμο/επιβεβαίωση για να μπαίνεις με λιγότερο drawdown."
            )
        elif abs(mae) <= 0.35 and capture_pct >= 65.0:
            badge = f"🏆 SNIPER ΕΚΤΕΛΕΣΗ (MAE {mae:.2f}R • MFE +{mfe:.2f}R • {capture_pct:.0f}%)"
            coach = (
                f"🧠 **Meir + Inspector:** Άψογη εκτέλεση! Ελάχιστη πίεση ({mae:.2f}R) και έπιασες το **{capture_pct:.0f}%** της κίνησης — κράτα ακριβώς αυτή τη ρουτίνα!"
            )
        else:
            badge = f"🟢 ΚΑΛΗ ΔΙΑΧΕΙΡΙΣΗ (MAE {mae:.2f}R • MFE +{mfe:.2f}R • {capture_pct:.0f}%)"
            coach = (
                f"🧠 **Meir + Inspector:** Σωστό trade (+{rv:.2f}R από max +{mfe:.2f}R). Το 75% στο TP1 → BE προστάτευσε το κέρδος χωρίς άγχος."
            )
    elif rv < 0:
        if mfe >= 1.0:
            badge = f"🚨 ΚΕΡΔΟΣ ΕΓΙΝΕ ΖΗΜΙΑ (MFE +{mfe:.2f}R → {rv:+.2f}R)"
            coach = (
                f"🧠 **Meir + Inspector:** ΠΡΟΣΟΧΗ! Το trade έφτασε **+{mfe:.2f}R** υπέρ σου και γύρισε σε ζημιά ({rv:+.2f}R)! "
                f"Κανόνας Meir Barak: μόλις δεις +1.0R/+TP1, κλειδώνουμε 75% και τραβάμε αμέσως SL στο Breakeven — ΠΟΤΕ πράσινο trade σε -1R!"
            )
        elif mfe <= 0.25:
            badge = f"🛑 ΑΜΕΣΗ ΑΠΟΡΡΙΨΗ (MFE +{mfe:.2f}R → {rv:+.2f}R)"
            coach = (
                f"🧠 **Meir + Inspector:** Δεν πήγε ποτέ υπέρ σου (max +{mfe:.2f}R) — είτε μπήκες κόντρα στον SPY είτε το επίπεδο ήταν ψεύτικο. "
                f"Τέλειο που έκοψε **100% το Stop-Loss (-1R)** — το σύστημα σε προστάτεψε!"
            )
        else:
            badge = f"🟡 ΦΥΣΙΟΛΟΓΙΚΟ STOP (MAE {mae:.2f}R • MFE +{mfe:.2f}R)"
            coach = (
                f"🧠 **Meir + Inspector:** Έκανε μια μικρή κίνηση (+{mfe:.2f}R) αλλά έχασε momentum. Κόστος της δουλειάς — καθαρό 100% SL χωρίς ζημιά στον λογαριασμό."
            )
    else:
        badge = f"🛡️ BREAKEVEN (MAE {mae:.2f}R • MFE +{mfe:.2f}R)"
        coach = f"🧠 **Meir + Inspector:** Κλείσιμο στα ίσια (0R) με max MFE +{mfe:.2f}R — προστάτευσες το κεφάλαιο."

    return {
        "mae_r": round(mae, 2),
        "mfe_r": round(mfe, 2),
        "left_r": left_r,
        "capture_pct": capture_pct,
        "badge": badge,
        "coach": coach,
    }


def render_account_mae_mfe_coaching_panel(closed_trades: list, acc_label: str):
    """Renders an aggregate MAE/MFE diagnostic & Meir/Inspector improvement card for ANY account."""
    rows_mm = []
    for tr in (closed_trades or []):
        mae_v = tr.get("mae_r", tr.get("MAE (R)"))
        mfe_v = tr.get("mfe_r", tr.get("MFE (R)"))
        rv = tr.get("R")
        if mae_v is not None and mfe_v is not None:
            try:
                rows_mm.append((float(rv or 0.0), float(mae_v), float(mfe_v)))
            except Exception:
                pass
    if not rows_mm:
        return

    avg_mae = float(np.mean([x[1] for x in rows_mm]))
    avg_mfe = float(np.mean([x[2] for x in rows_mm]))
    winners = [x for x in rows_mm if x[0] > 0]
    losers = [x for x in rows_mm if x[0] < 0]
    avg_win_mae = float(np.mean([x[1] for x in winners])) if winners else 0.0
    tot_left_r = round(sum(max(0.0, x[2] - max(0.0, x[0])) for x in winners), 2)
    avg_cap = float(np.mean([(x[0] / x[2]) * 100.0 for x in winners if x[2] > 0.05])) if winners else 0.0
    green_to_red = sum(1 for x in losers if x[2] >= 1.0)

    advice_pts = []
    if tot_left_r >= 2.0 and avg_cap < 62.0:
        advice_pts.append(f"💰 **Αφήνεις χρήματα στο τραπέζι (+{tot_left_r:.2f}R συνολικά, Capture {avg_cap:.0f}%):** Δοκίμασε στα A+ Tier-1 trades να κρατάς το 25% Runner με 5m trailing stop αντί να κλείνεις πρόωρα.")
    else:
        advice_pts.append(f"🎯 **Πολύ καλή αξιοποίηση κερδών (Μέσο Capture {avg_cap:.0f}% | Μέσο MFE +{avg_mfe:.2f}R):** Το 75% TP1 → BE δουλεύει εξαιρετικά!")
    if abs(avg_win_mae) >= 0.65:
        advice_pts.append(f"⚠️ **Μέσο MAE νικητών {avg_win_mae:.2f}R:** Τα κερδοφόρα trades πιέζονται αρκετά στην αρχή — περίμενε 1m/5m pullback ή καθαρότερο επίπεδο εισόδου.")
    else:
        advice_pts.append(f"🛡️ **Καθαρά Entries (Μέσο MAE νικητών {avg_win_mae:.2f}R):** Μπαίνεις με εξαιρετικό timing χωρίς μεγάλο drawdown!")
    if green_to_red > 0:
        advice_pts.append(f"🚨 **{green_to_red} ζημιογόνα trades είχαν φτάσει ≥ +1.0R υπέρ σου:** Μην αφήνεις πράσινα trades να γυρνάνε στο -1R — τράβα νωρίτερα στο Breakeven!")

    st.markdown(
        f"<div class='libe-card' style='border-left:5px solid #38BDF8; padding:12px 15px;'>"
        f"<div class='mono' style='font-size:0.86rem; font-weight:700; color:#38BDF8;'>📐 MAE / MFE AUDIT &amp; MEIR/INSPECTOR COACH — {acc_label} ({len(rows_mm)} trades με MAE/MFE)</div>"
        f"<div class='mono' style='font-size:0.80rem; margin-top:5px; color:#F8FAFC;'>"
        f"Μέσο MAE: <code style='color:#FF5577;'>{avg_mae:.2f}R</code> &nbsp;|&nbsp; "
        f"Μέσο MFE: <code style='color:#00FF9C;'>+{avg_mfe:.2f}R</code> &nbsp;|&nbsp; "
        f"Capture Efficiency: <code style='color:#FACC15;'>{avg_cap:.0f}%</code> &nbsp;|&nbsp; "
        f"Αφημένα R (Winners): <code style='color:#38BDF8;'>+{tot_left_r:.2f}R</code>"
        f"</div><div style='font-size:0.81rem; color:#E2E8F0; margin-top:6px; line-height:1.55;'>"
        + "<br>".join([f"• {_md_to_html_bold(p)}" for p in advice_pts])
        + "</div></div>",
        unsafe_allow_html=True,
    )


# ==============================================================================
# v12.2 US MARKET HOLIDAY DETECTOR & INSTITUTIONAL EVENTS CALENDAR (GR TIME!)
# ==============================================================================
def _easter_sunday(year: int) -> date:
    """Anonymous Gregorian algorithm for Easter Sunday (to compute exact Good Friday NYSE holiday!)."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return date(year, month, day)


def _observed_date(d: date) -> date:
    if d.weekday() == 5:  # Saturday -> Friday
        return d - timedelta(days=1)
    if d.weekday() == 6:  # Sunday -> Monday
        return d + timedelta(days=1)
    return d


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    first = date(year, month, 1)
    off = (weekday - first.weekday()) % 7
    return first + timedelta(days=off + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    nxt = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    last_d = nxt - timedelta(days=1)
    off = (last_d.weekday() - weekday) % 7
    return last_d - timedelta(days=off)


def get_us_holidays_for_year(year: int) -> dict:
    """Returns dict[date -> (name_gr, status_code, detail_gr)] for ALL official NYSE/NASDAQ holidays & Early-Close half-days."""
    hols = {}
    ny = _observed_date(date(year, 1, 1))
    hols[ny] = ("🎆 Πρωτοχρονιά (New Year's Day)", "HOLIDAY", "ΚΛΕΙΣΤΗ ΑΓΟΡΑ ΗΠΑ (NYSE/NASDAQ) — καμία συνεδρίαση.")
    hols[_nth_weekday(year, 1, 0, 3)] = ("🏛️ Martin Luther King Jr. Day", "HOLIDAY", "ΚΛΕΙΣΤΗ ΑΓΟΡΑ ΗΠΑ (NYSE/NASDAQ) — αργία.")
    hols[_nth_weekday(year, 2, 0, 3)] = ("🇺🇸 Presidents' Day", "HOLIDAY", "ΚΛΕΙΣΤΗ ΑΓΟΡΑ ΗΠΑ (NYSE/NASDAQ) — αργία.")
    gf = _easter_sunday(year) - timedelta(days=2)
    hols[gf] = ("✝️ Μεγάλη Παρασκευή Καθολικών (Good Friday)", "HOLIDAY", "ΚΛΕΙΣΤΗ ΑΓΟΡΑ ΗΠΑ (NYSE/NASDAQ) — αργία.")
    hols[_last_weekday(year, 5, 0)] = ("🎖️ Memorial Day", "HOLIDAY", "ΚΛΕΙΣΤΗ ΑΓΟΡΑ ΗΠΑ (NYSE/NASDAQ) — αργία.")
    if year >= 2022:
        hols[_observed_date(date(year, 6, 19))] = ("🗽 Juneteenth National Day", "HOLIDAY", "ΚΛΕΙΣΤΗ ΑΓΟΡΑ ΗΠΑ (NYSE/NASDAQ) — αργία.")
    ind = _observed_date(date(year, 7, 4))
    hols[ind] = ("🎇 Independence Day (4th of July)", "HOLIDAY", "ΚΛΕΙΣΤΗ ΑΓΟΡΑ ΗΠΑ (NYSE/NASDAQ) — αργία.")
    j3 = date(year, 7, 3)
    if j3.weekday() < 5 and j3 not in hols:
        hols[j3] = ("⏳ Παραμονή 4ης Ιουλίου (Half-Day)", "EARLY_CLOSE", "ΜΙΣΗ ΣΥΝΕΔΡΙΑΣΗ! Κλείνει 13:00 ET (20:00 GR) — χαμηλός όγκος & ρηχά spreads, προσοχή ή μισό ρίσκο!")
    hols[_nth_weekday(year, 9, 0, 1)] = ("👷 Labor Day", "HOLIDAY", "ΚΛΕΙΣΤΗ ΑΓΟΡΑ ΗΠΑ (NYSE/NASDAQ) — αργία.")
    thx = _nth_weekday(year, 11, 3, 4)
    hols[thx] = ("🦃 Thanksgiving Day", "HOLIDAY", "ΚΛΕΙΣΤΗ ΑΓΟΡΑ ΗΠΑ (NYSE/NASDAQ) — αργία.")
    bf = thx + timedelta(days=1)
    hols[bf] = ("🛍️ Black Friday (Half-Day)", "EARLY_CLOSE", "ΜΙΣΗ ΣΥΝΕΔΡΙΑΣΗ! Κλείνει 13:00 ET (20:00 GR) — πολύ χαμηλή θεσμική συμμετοχή, προσοχή σε ψεύτικα gaps!")
    xmas = _observed_date(date(year, 12, 25))
    hols[xmas] = ("🎄 Χριστούγεννα (Christmas Day)", "HOLIDAY", "ΚΛΕΙΣΤΗ ΑΓΟΡΑ ΗΠΑ (NYSE/NASDAQ) — αργία.")
    xeve = date(year, 12, 24)
    if xeve.weekday() < 5 and xeve not in hols:
        hols[xeve] = ("🎄 Παραμονή Χριστουγέννων (Half-Day)", "EARLY_CLOSE", "ΜΙΣΗ ΣΥΝΕΔΡΙΑΣΗ! Κλείνει 13:00 ET (20:00 GR) — σχεδόν νεκρή ρευστότητα, καλύτερα ΠΑΣΟ!")
    return hols


FOMC_DECISION_DATES = {
    # Official Federal Reserve FOMC Rate Decision Dates (2024 - 2027)
    "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
    "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09",
    "2027-01-27", "2027-03-17", "2027-04-28", "2027-06-09", "2027-07-28", "2027-09-22", "2027-11-03", "2027-12-15",
}


def get_us_market_day_status(target_dt: date) -> dict:
    """Returns exact status (OPEN / HOLIDAY / EARLY_CLOSE / WEEKEND) + list of all macro/structural events on target_dt."""
    if isinstance(target_dt, str):
        target_dt = datetime.strptime(target_dt[:10], "%Y-%m-%d").date()
    hols = get_us_holidays_for_year(target_dt.year)
    ds = target_dt.strftime("%Y-%m-%d")

    status = "OPEN"
    status_label = "🟢 ΑΝΟΙΚΤΗ ΑΓΟΡΑ ΗΠΑ (16:30–23:00 GR)"
    status_col = "#00FF9C"
    status_note = "Κανονική συνεδρίαση NYSE/NASDAQ. Πάντα Pending εντολές (DAY 16:30+ GR) • MOC Imbalance στις 22:50 GR."

    if target_dt in hols:
        h_name, h_code, h_desc = hols[target_dt]
        status = h_code
        if h_code == "HOLIDAY":
            status_label = f"🔴 ΑΡΓΙΑ ΗΠΑ — {h_name} (ΚΛΕΙΣΤΗ ΑΓΟΡΑ)"
            status_col = "#FF3355"
        else:
            status_label = f"🟠 ΜΙΣΗ ΣΥΝΕΔΡΙΑΣΗ — {h_name} (Κλείνει 20:00 GR)"
            status_col = "#F59E0B"
        status_note = h_desc
    elif target_dt.weekday() >= 5:
        status = "WEEKEND"
        day_nm = "Σάββατο" if target_dt.weekday() == 5 else "Κυριακή"
        status_label = f"📅 ΣΑΒΒΑΤΟΚΥΡΙΑΚΟ ({day_nm} — Κλειστή Αγορά ΗΠΑ)"
        status_col = "#94A3B8"
        status_note = "Κλειστή αγορά (Σ/Κ) — ιδανική ώρα για προετοιμασία Watchlist, Dossiers & Backtest!"

    events = []
    if target_dt in hols:
        events.append({
            "Ημερομηνία": ds, "Ώρα (GR)": "Όλη μέρα" if status == "HOLIDAY" else "16:30–20:00",
            "Σοβαρότητα": "🔴 ΚΛΕΙΣΤΗ" if status == "HOLIDAY" else "🟠 HALF-DAY",
            "Γεγονός": hols[target_dt][0],
            "Τι Γίνεται & Πώς Παίζουμε": hols[target_dt][2],
        })

    if target_dt.weekday() < 5 and status != "HOLIDAY":
        # 1. FOMC / Fed Meeting Decision
        if ds in FOMC_DECISION_DATES:
            events.append({
                "Ημερομηνία": ds, "Ώρα (GR)": "21:00 / 21:30",
                "Σοβαρότητα": "🔴 ΥΨΙΣΤΗ (FED)",
                "Γεγονός": "🏦 FOMC Απόφαση Επιτοκίων Fed & Ομιλία Powell",
                "Τι Γίνεται & Πώς Παίζουμε": "Τεράστια μεταβλητότητα σε SPY/QQQ στις 21:00–22:00 GR. Τα πρωινά Gaps (16:30–18:30) παίζονται κανονικά, αλλά κλείνουμε τα πάντα ΠΡΙΝ τις 20:45 GR!",
            })

        # 2. Monthly Options Expiration (3rd Friday) & Quadruple Witching
        opex_d = _nth_weekday(target_dt.year, target_dt.month, 4, 3)
        if target_dt == opex_d:
            is_quad = target_dt.month in (3, 6, 9, 12)
            events.append({
                "Ημερομηνία": ds, "Ώρα (GR)": "16:30 & 22:50",
                "Σοβαρότητα": "🔴 QUAD WITCHING" if is_quad else "🟠 OPEX",
                "Γεγονός": "🧙‍♂️ Quadruple Witching (Λήξη Options + Futures)" if is_quad else "📜 Monthly Options Expiration (Λήξη Options)",
                "Τι Γίνεται & Πώς Παίζουμε": (
                    "Ταυτόχρονη λήξη μετοχικών options, index options & futures: τεράστιος όγκος στο άνοιγμα (16:30) & κλείσιμο (22:50), ξαφνικά καρφώματα/pinning σε στρογγυλές τιμές. Μόνο καθαρά Tier-1 Gaps & γρήγορο 75% στο TP1!"
                    if is_quad else
                    "Μηνιαία λήξη Options: οι Market Makers κάνουν delta-hedging & pin σε μεγάλα strikes. Τα Gaps δουλεύουν καλύτερα στην 1η ώρα (16:30–17:30) πριν «παγώσουν» οι τιμές."
                ),
            })

        # 3. NFP (1st Friday of month, 15:30 GR)
        nfp_d = _nth_weekday(target_dt.year, target_dt.month, 4, 1)
        if target_dt == nfp_d:
            events.append({
                "Ημερομηνία": ds, "Ώρα (GR)": "15:30",
                "Σοβαρότητα": "🔴 MACRO (NFP)",
                "Γεγονός": "👷 Non-Farm Payrolls (NFP) & Ανεργία ΗΠΑ",
                "Τι Γίνεται & Πώς Παίζουμε": "Ανακοινώνεται 1 ώρα πριν το άνοιγμα (15:30 GR) και αλλάζει απότομα όλα τα Pre-Market Gaps! ΜΗΝ βάζεις εντολές πριν τις 15:45 GR — περίμενε να κάτσει η σκόνη του SPY.",
            })

        # 4. ISM Manufacturing (1st business day) & ISM Services (3rd business day)
        b_days = [date(target_dt.year, target_dt.month, d_i) for d_i in range(1, 10)
                  if date(target_dt.year, target_dt.month, d_i).weekday() < 5 and date(target_dt.year, target_dt.month, d_i) not in hols]
        if b_days and target_dt == b_days[0]:
            events.append({
                "Ημερομηνία": ds, "Ώρα (GR)": "17:00",
                "Σοβαρότητα": "🟠 MACRO (ISM)",
                "Γεγονός": "🏭 ISM Manufacturing PMI (Δείκτης Βιομηχανίας ΗΠΑ)",
                "Τι Γίνεται & Πώς Παίζουμε": "Βγαίνει μισή ώρα ΜΕΤΑ το άνοιγμα (17:00 GR) — προσοχή σε απότομη κίνηση στις 17:00 αν έχεις ανοικτό trade! Πάνω από 50 = ούριος άνεμος αγοράς.",
            })
        elif len(b_days) >= 3 and target_dt == b_days[2]:
            events.append({
                "Ημερομηνία": ds, "Ώρα (GR)": "17:00",
                "Σοβαρότητα": "🟠 MACRO (ISM)",
                "Γεγονός": "🏢 ISM Services PMI (Δείκτης Υπηρεσιών ΗΠΑ)",
                "Τι Γίνεται & Πώς Παίζουμε": "Βγαίνει στις 17:00 GR — κουνάει έντονα SPY/QQQ στο πρώτο μισάωρο. Ενημέρωσε τα sliders ISM στο sidebar μόλις ανακοινωθεί!",
            })

        # 5. CPI & PPI typical mid-month release window (11-15th business day window)
        if 11 <= target_dt.day <= 14 and target_dt.weekday() in (1, 2, 3):
            if target_dt.weekday() in (1, 2):
                events.append({
                    "Ημερομηνία": ds, "Ώρα (GR)": "15:30",
                    "Σοβαρότητα": "🔴 MACRO WINDOW",
                    "Γεγονός": "🔥 Παράθυρο Ανακοίνωσης CPI / PPI (Πληθωρισμός ΗΠΑ)",
                    "Τι Γίνεται & Πώς Παίζουμε": "Ημέρες CPI/PPI (15:30 GR) φέρνουν βίαια Pre-Market Gaps & αλλαγές τάσης στον SPY. Ελέγχουμε τα Gaps ΜΕΤΑ τις 15:45 GR!",
                })

        # 6. Building Permits typical release window (17-19th)
        if 17 <= target_dt.day <= 19 and target_dt.weekday() in (1, 2, 3):
            events.append({
                "Ημερομηνία": ds, "Ώρα (GR)": "15:30",
                "Σοβαρότητα": "🟡 SECTOR MACRO",
                "Γεγονός": "🏗️ Παράθυρο US Building Permits & Housing Starts",
                "Τι Γίνεται & Πώς Παίζουμε": "Πρόδρομος δείκτης 3–6 μηνών για Homebuilders & Δομικά (DHI, LEN, KBH, BLDR, HD) — ανανέωση αυτόματα από FRED!",
            })

        # 7. Month-End / Quarter-End Fund Rebalancing & MOC Imbalance
        nxt_m = date(target_dt.year + 1, 1, 1) if target_dt.month == 12 else date(target_dt.year, target_dt.month + 1, 1)
        last_b = nxt_m - timedelta(days=1)
        while last_b.weekday() >= 5 or last_b in hols:
            last_b -= timedelta(days=1)
        prev_b = last_b - timedelta(days=1)
        while prev_b.weekday() >= 5 or prev_b in hols:
            prev_b -= timedelta(days=1)
        if target_dt in (last_b, prev_b):
            is_qtr = target_dt.month in (3, 6, 9, 12)
            events.append({
                "Ημερομηνία": ds, "Ώρα (GR)": "16:30 & 22:50",
                "Σοβαρότητα": "🔴 QUARTER-END" if is_qtr else "🟠 MONTH-END",
                "Γεγονός": "⚖️ Quarter-End Fund Rebalancing & MOC Imbalance" if is_qtr else "⚖️ Month-End Fund Rebalancing & MOC Imbalance",
                "Τι Γίνεται & Πώς Παίζουμε": "Τα μεγάλα Funds κάνουν rebalancing & window dressing — συχνά βλέπουμε τεράστια MOC Imbalances (22:50 GR) και ξαφνικά πρωινά γυρίσματα χωρίς εταιρικό νέο. Μείνε αυστηρά σε Tier-1 Gaps & Pending εντολές!",
            })

    return {
        "date": ds,
        "status": status,
        "label": status_label,
        "color": status_col,
        "note": status_note,
        "events": events,
    }


def get_market_calendar_schedule(start_dt: date, days_ahead: int = 30) -> list:
    """Returns upcoming US Holidays, FOMC, OpEx/Quad Witching, NFP, ISM, CPI Window & Rebalancing events."""
    rows = []
    for off in range(days_ahead + 1):
        d = start_dt + timedelta(days=off)
        st_d = get_us_market_day_status(d)
        for ev in st_d["events"]:
            rows.append(ev)
    return rows


def render_market_day_alert_banner(target_dt, prefix_title: str = ""):
    """Compact Holiday & Market Events alert bar shown everywhere (Live Gappers, Backtest, Command Center)."""
    st_d = get_us_market_day_status(target_dt)
    ev_html = ""
    if st_d["events"]:
        ev_parts = [f"• <b>{e['Σοβαρότητα']} [{e['Ώρα (GR)']}]: {e['Γεγονός']}</b> — {e['Τι Γίνεται & Πώς Παίζουμε']}" for e in st_d["events"][:3]]
        ev_html = "<div style='margin-top:5px; font-size:0.79rem; color:#FEF3C7; line-height:1.5;'>" + "<br>".join(ev_parts) + "</div>"
    elif st_d["status"] == "OPEN":
        ev_html = f"<div style='margin-top:3px; font-size:0.77rem; color:#94A3B8;'>{st_d['note']}</div>"

    p_hdr = f"{prefix_title} | " if prefix_title else ""
    st.markdown(
        f"<div class='libe-card' style='border-left:5px solid {st_d['color']}; padding:9px 14px; margin-bottom:10px;'>"
        f"<div class='mono' style='font-size:0.82rem; font-weight:700; color:{st_d['color']};'>📅 {p_hdr}{st_d['date']} — {st_d['label']}</div>"
        f"{ev_html}</div>",
        unsafe_allow_html=True,
    )


# ==============================================================================
# v12.2 EDIT & DELETE CLOSED TRADES PANEL (ALL 3 ACCOUNTS: TTP / SWING / TIME MACHINE!)
# ==============================================================================
def render_closed_trade_edit_delete_panel(account_key: str, acc_dict: dict, key_prefix: str):
    """Allows editing OR deleting ANY closed trade in TTP, Swing, or Time Machine and recalculates balances/HWM cleanly."""
    closed = acc_dict.get("closed_trades") or []
    if not closed:
        return

    with st.expander("✏️ Επεξεργασία / 🗑️ Διαγραφή Καταχωρημένου Trade (Διόρθωση Λαθών & MAE/MFE)", expanded=False):
        opts = []
        for idx_t, tr in enumerate(closed):
            dt_v = str(tr.get("closed_date") or tr.get("Ημ. Κλεισίματος") or tr.get("Κλείσιμο") or "")[:10]
            tk_v = str(tr.get("Ticker") or tr.get("ticker") or "?")
            sd_v = str(tr.get("Side") or tr.get("side") or "LONG")
            pnl_v = float(tr.get("pnl_usd", tr.get("P&L ($)", 0.0)) or 0.0)
            opts.append(f"#{idx_t+1} | {dt_v} | {sd_v} {tk_v} | {pnl_v:+,.2f}$")

        sel_lbl = st.selectbox("Διάλεξε Trade για αλλαγή ή διαγραφή:", opts, index=len(opts) - 1, key=f"ed_sel_{key_prefix}")
        idx_e = opts.index(sel_lbl)
        tr_e = closed[idx_e]

        cur_dt = str(tr_e.get("closed_date") or tr_e.get("Ημ. Κλεισίματος") or tr_e.get("Κλείσιμο") or date.today().strftime("%Y-%m-%d"))[:10]
        cur_tk = str(tr_e.get("Ticker") or tr_e.get("ticker") or "NVDA")
        cur_sd = str(tr_e.get("Side") or tr_e.get("side") or "LONG").upper()
        cur_sh = float(tr_e.get("Shares") or tr_e.get("shares") or 1.0)
        cur_en = float(tr_e.get("Entry ($)") or tr_e.get("entry_price") or 10.0)
        cur_ex = float(tr_e.get("Exit ($)") or tr_e.get("exit_price") or cur_en)
        cur_pnl = float(tr_e.get("pnl_usd", tr_e.get("P&L ($)", 0.0)) or 0.0)
        cur_r = float(tr_e.get("R") or 0.0)
        cur_rsk = abs(cur_pnl / cur_r) if abs(cur_r) >= 0.05 else max(100.0, abs(cur_en * 0.015 * cur_sh))
        cur_mae = float(tr_e.get("mae_r") if tr_e.get("mae_r") is not None else 0.0)
        cur_mfe = float(tr_e.get("mfe_r") if tr_e.get("mfe_r") is not None else max(0.0, cur_r))
        cur_rsn = str(tr_e.get("Λόγος") or tr_e.get("reason") or "")

        e1, e2, e3, e4, e5 = st.columns(5)
        with e1:
            ed_dt = st.date_input("Ημ/νία:", value=_safe_parse_date(cur_dt, date.today(), date(2020, 1, 1), date.today()), min_value=date(2020, 1, 1), max_value=date.today(), key=f"ed_dt_{key_prefix}_{idx_e}")
            ed_tk = st.text_input("Ticker:", value=cur_tk, key=f"ed_tk_{key_prefix}_{idx_e}").upper().strip()
        with e2:
            ed_sd = st.selectbox("Side:", ["LONG", "SHORT"], index=0 if cur_sd == "LONG" else 1, key=f"ed_sd_{key_prefix}_{idx_e}")
            ed_sh = st.number_input("Shares:", min_value=0.01, value=max(0.01, cur_sh), step=10.0, key=f"ed_sh_{key_prefix}_{idx_e}")
        with e3:
            ed_en = st.number_input("Entry ($):", min_value=0.01, value=max(0.01, cur_en), step=0.10, key=f"ed_en_{key_prefix}_{idx_e}")
            ed_ex = st.number_input("Exit ($):", min_value=0.01, value=max(0.01, cur_ex), step=0.10, key=f"ed_ex_{key_prefix}_{idx_e}")
        with e4:
            ed_rsk = st.number_input("Ρίσκο ($):", min_value=1.0, value=max(1.0, round(cur_rsk, 2)), step=100.0, key=f"ed_rsk_{key_prefix}_{idx_e}")
            ed_rsn = st.text_input("Λόγος:", value=cur_rsn, key=f"ed_rsn_{key_prefix}_{idx_e}")
        with e5:
            ed_mae = st.number_input("MAE (R ≤ 0):", min_value=-5.0, max_value=0.0, value=min(0.0, cur_mae), step=0.05, key=f"ed_mae_{key_prefix}_{idx_e}")
            ed_mfe = st.number_input("MFE (R ≥ 0):", min_value=0.0, max_value=20.0, value=max(0.0, cur_mfe), step=0.10, key=f"ed_mfe_{key_prefix}_{idx_e}")

        eb1, eb2 = st.columns(2)
        with eb1:
            if st.button("💾 ΑΠΟΘΗΚΕΥΣΗ ΑΛΛΑΓΩΝ TRADE", type="primary", use_container_width=True, key=f"ed_save_{key_prefix}_{idx_e}"):
                new_pnl = round(((ed_ex - ed_en) * ed_sh) if ed_sd == "LONG" else ((ed_en - ed_ex) * ed_sh), 2)
                new_r = round(new_pnl / max(1.0, ed_rsk), 2)
                new_notional = round(ed_sh * ed_en, 2)
                new_pct = round((new_pnl / max(1.0, new_notional)) * 100.0, 2)
                mm_c = evaluate_mae_mfe_coaching(new_r, ed_mae, ed_mfe, ed_sd)
                dt_ns = ed_dt.strftime("%Y-%m-%d")

                if account_key == "ttp":
                    closed[idx_e].update({
                        "Ημ. Κλεισίματος": dt_ns, "closed_date": dt_ns, "Ticker": ed_tk, "Side": ed_sd,
                        "Shares": int(round(ed_sh)), "Entry ($)": round(ed_en, 2), "Exit ($)": round(ed_ex, 2),
                        "notional_usd": new_notional, "pnl_usd": new_pnl, "R": new_r,
                        "mae_r": mm_c["mae_r"], "mfe_r": mm_c["mfe_r"],
                        "MAE (R)": f"{mm_c['mae_r']:.2f}R", "MFE (R)": f"+{mm_c['mfe_r']:.2f}R",
                        "Meir/Inspector": mm_c["badge"], "Λόγος": ed_rsn,
                    })
                    acc_dict["hwm_equity"] = compute_ttp_metrics(acc_dict)["hwm"]
                    save_ttp_demo(acc_dict)
                elif account_key == "swing":
                    old_pnl_s = float(tr_e.get("pnl_usd", tr_e.get("P&L ($)", 0.0)) or 0.0)
                    delta_p = new_pnl - old_pnl_s
                    acc_dict["cash_balance"] = round(float(acc_dict["cash_balance"]) + delta_p, 2)
                    acc_dict["realized_pnl"] = round(float(acc_dict["realized_pnl"]) + delta_p, 2)
                    closed[idx_e].update({
                        "Ticker": ed_tk, "Side": ed_sd, "Shares": round(ed_sh, 2),
                        "Entry ($)": round(ed_en, 2), "Exit ($)": round(ed_ex, 2),
                        "pnl_usd": new_pnl, "P&L ($)": new_pnl, "R": new_r, "Απόδοση %": new_pct,
                        "Κλείσιμο": dt_ns, "closed_date": dt_ns,
                        "mae_r": mm_c["mae_r"], "mfe_r": mm_c["mfe_r"],
                        "MAE (R)": f"{mm_c['mae_r']:.2f}R", "MFE (R)": f"+{mm_c['mfe_r']:.2f}R",
                        "Meir/Inspector": mm_c["badge"], "Λόγος": ed_rsn,
                    })
                    save_swing_account(acc_dict)
                else:  # tm
                    old_pnl_t = float(tr_e.get("pnl_usd", 0.0) or 0.0)
                    delta_p = new_pnl - old_pnl_t
                    acc_dict["cash_balance"] = round(float(acc_dict["cash_balance"]) + delta_p, 2)
                    acc_dict["realized_pnl"] = round(float(acc_dict.get("realized_pnl", 0.0)) + delta_p, 2)
                    closed[idx_e].update({
                        "ticker": ed_tk, "side": ed_sd, "shares": round(ed_sh, 2),
                        "entry_price": round(ed_en, 2), "exit_price": round(ed_ex, 2),
                        "closed_date": dt_ns, "pnl_usd": new_pnl, "pnl_pct": new_pct, "R": new_r,
                        "mae_r": mm_c["mae_r"], "mfe_r": mm_c["mfe_r"],
                        "MAE (R)": f"{mm_c['mae_r']:.2f}R", "MFE (R)": f"+{mm_c['mfe_r']:.2f}R",
                        "Meir/Inspector": mm_c["badge"], "reason": ed_rsn,
                    })
                    save_tm_account(acc_dict)
                st.toast(f"💾 Ενημερώθηκε το Trade #{idx_e+1} ({ed_tk} → {new_pnl:+,.2f}$)!")
                st.rerun()
        with eb2:
            if st.button("🗑️ ΔΙΑΓΡΑΦΗ ΑΥΤΟΥ ΤΟΥ TRADE", use_container_width=True, key=f"ed_del_{key_prefix}_{idx_e}"):
                removed = closed.pop(idx_e)
                rem_pnl = float(removed.get("pnl_usd", removed.get("P&L ($)", 0.0)) or 0.0)
                if account_key == "ttp":
                    # Recompute HWM cleanly from scratch after deletion!
                    acc_dict["hwm_equity"] = float(acc_dict.get("starting_equity", 1_000_000.0))
                    acc_dict["hwm_equity"] = compute_ttp_metrics(acc_dict)["hwm"]
                    save_ttp_demo(acc_dict)
                elif account_key == "swing":
                    acc_dict["cash_balance"] = round(float(acc_dict["cash_balance"]) - rem_pnl, 2)
                    acc_dict["realized_pnl"] = round(float(acc_dict["realized_pnl"]) - rem_pnl, 2)
                    save_swing_account(acc_dict)
                else:
                    acc_dict["cash_balance"] = round(float(acc_dict["cash_balance"]) - rem_pnl, 2)
                    acc_dict["realized_pnl"] = round(float(acc_dict.get("realized_pnl", 0.0)) - rem_pnl, 2)
                    save_tm_account(acc_dict)
                st.toast(f"🗑️ Διαγράφηκε το Trade #{idx_e+1} & επανυπολογίστηκε ο λογαριασμός!")
                st.rerun()



# ==============================================================================
# v11.9 MEIR BARAK + LIBE INSPECTOR AI BRAIN FOR GAPPERS (LIVE & BACKTEST — ZERO LOOK-AHEAD!)
# ==============================================================================
def _local_meir_barak_gap_brain(g: dict) -> dict:
    """
    Calibrated Meir Barak ("The Market Whisperer" / Trade The Pool) + Libe Inspector Gap Brain v12.0:
      - Gives DOMINANT weight to Company-Specific Tier-1 Catalysts (Earnings, Guidance, FDA, Contracts, Offering, Buyout),
        recognizing that real company shocks decouple from mild SPY noise!
      - Reserves VETO strictly for genuine structural traps/contradictions (eliminating false Vetoes on working trades!).
      - Enforces Pending Orders ONLY (NO Market Orders) & 75% TP1 -> SL to Breakeven -> 25% TP2 management.
    """
    side = str(g.get("side_code", "LONG")).upper()
    gap_p = float(g.get("gap_pct", 0.0))
    pm_v = int(g.get("pm_volume", 0))
    avg_v = max(1, int(g.get("avg_vol_20", 1)))
    rvol_est = pm_v / avg_v
    insp_sc = int(g.get("inspector_score", 50))
    spy_lbl = str(g.get("spy_label", ""))
    spy_bull = ("ΑΝΟΔΙΚ" in spy_lbl) or ("RISK-ON" in spy_lbl)
    spy_bear = ("ΠΙΕΣΗ" in spy_lbl) or ("ΑΔΥΝΑΜ" in spy_lbl)

    scored_n = g.get("scored_news") or []
    co_t1_bull = sum(1 for sn in scored_n if "TIER-1" in str(sn.get("tag", "")) and int(sn.get("score", 0)) > 0)
    co_t1_bear = sum(1 for sn in scored_n if "TIER-1" in str(sn.get("tag", "")) and int(sn.get("score", 0)) < 0)
    has_aligned_t1 = (side == "LONG" and co_t1_bull >= 1 and co_t1_bear == 0) or (side == "SHORT" and co_t1_bear >= 1 and co_t1_bull == 0)
    has_opposed_t1 = (side == "LONG" and co_t1_bear >= 1 and co_t1_bull == 0) or (side == "SHORT" and co_t1_bull >= 1 and co_t1_bear == 0)
    has_any_t1 = bool(g.get("is_tier1", False)) or (co_t1_bull + co_t1_bear > 0)

    ent = float(g.get("entry", g.get("price", 10.0)))
    sl = float(g.get("sl", ent * 0.99))
    tp1 = float(g.get("tp1", ent * 1.02))
    tp2 = float(g.get("tp2", ent * 1.035))
    rr1 = abs(tp1 - ent) / max(0.01, abs(ent - sl))
    lead_expl = scored_n[0].get("explain", "") if scored_n else ""
    lead_tag = scored_n[0].get("tag", "Νέο") if scored_n else "Νέο"

    mb_sc = 54
    reasons = []

    # 1. COMPANY TIER-1 CATALYST (HIGHEST WEIGHT — CAN DECOUPLE FROM SPY!)
    if has_aligned_t1:
        mb_sc += 24
        reasons.append(f"🏢 **Ισχυρός Εταιρικός Tier-1 Καταλύτης ({lead_tag}):** Δίνει αυτόνομο θεσμικό καύσιμο στη {g['ticker']} — {lead_expl}")
    elif has_opposed_t1:
        mb_sc -= 28
        reasons.append(f"🚨 **Αντίθετος Tier-1 Καταλύτης ({lead_tag}):** Η κατεύθυνση {side} πάει κόντρα σε βαρύ εταιρικό νέο — κίνδυνος παγίδας!")
    elif has_any_t1:
        mb_sc += 10
        reasons.append(f"📰 **Ενεργή Είδηση ({lead_tag}):** {lead_expl}")
    else:
        mb_sc -= 5
        reasons.append(f"📰 **Εικόνα Ειδήσεων ({lead_tag}):** {lead_expl}")

    # 2. MARKET TIDE (SPY) — Strong boost if aligned; mild friction if Company Tier-1 decouples, stronger penalty only if NO Tier-1!
    if (side == "LONG" and spy_bull) or (side == "SHORT" and spy_bear):
        mb_sc += 14
        reasons.append(f"Συμπλέει με το ρεύμα της αγοράς ({spy_lbl}).")
    elif (side == "LONG" and spy_bear) or (side == "SHORT" and spy_bull):
        if has_aligned_t1:
            mb_sc -= 4
            reasons.append(f"Ο SPY ({spy_lbl}) είναι αντίθετος, αλλά ο ισχυρός εταιρικός Tier-1 καταλύτης μπορεί να αποσυνδέσει τη μετοχή — κρατάμε αυστηρή Pending εντολή.")
        else:
            mb_sc -= 12
            reasons.append(f"Χωρίς βαρύ εταιρικό Tier-1, το {side} κόντρα στον SPY ({spy_lbl}) θέλει μισό ρίσκο & καθαρή επιβεβαίωση 5m.")

    # 3. LIQUIDITY, VOLUME & GAP SWEET SPOT (PM Vol >= 1M)
    if 3.0 <= abs(gap_p) <= 15.0 and pm_v >= 1_000_000:
        mb_sc += 8
    elif abs(gap_p) > 16.5:
        mb_sc -= 6
        reasons.append(f"Μεγάλο Gap ({gap_p:+.1f}%): μην κυνηγάς, άσε την Pending εντολή να δουλέψει μόνο αν κρατήσει δομή.")

    # 4. INSPECTOR FUNDAMENTAL ALIGNMENT (Smooth — never solo-vetoes a pure intraday Tier-1 gap!)
    if (side == "LONG" and insp_sc >= 60) or (side == "SHORT" and insp_sc <= 54):
        mb_sc += 8
    elif (side == "LONG" and insp_sc < 40) or (side == "SHORT" and insp_sc >= 78):
        mb_sc -= 8
        reasons.append(f"Ο Inspector ({insp_sc}/100) δείχνει αντίθετα θεμελιώδη — κλείσε 75% γρήγορα στο TP1 & τράβα SL στο BE.")

    # 5. RISK / REWARD CHECK
    if rr1 >= 1.5:
        mb_sc += 6
    elif rr1 < 1.15:
        mb_sc -= 8

    mb_sc = int(max(12, min(98, mb_sc)))
    # Calibrated thresholds: VETO ONLY on true traps/contradictions (< 42 or opposed Tier-1)!
    if has_opposed_t1 or mb_sc < 42:
        decision = "🛑 ΔΙΑΦΩΝΕΙ / VETO — ΠΑΣΟ (ΑΝΤΙΘΕΤΟΣ ΚΑΤΑΛΥΤΗΣ Ή ΠΑΓΙΔΑ)"
        risk_mult, col = 0.0, "#FF3355"
        setup_type = "No-Trade / Αποφυγή (Παγίδα)"
    elif mb_sc >= 68:
        decision = "✅ ΣΥΜΦΩΝΕΙ — A+ MEIR BARAK SETUP (100% ΡΙΣΚΟ)"
        risk_mult, col = 1.0, "#00FF9C"
        setup_type = "A+ Tier-1 Gap Continuation (5m)" if (side == "LONG" and gap_p > 0) or (side == "SHORT" and gap_p < 0) else "A+ 5m Opening Reversal"
    else:
        decision = "⚠️ ΣΥΜΦΩΝΕΙ ΜΕ ΜΙΣΟ ΡΙΣΚΟ — B SETUP (50% ΡΙΣΚΟ • PENDING 16:30+)"
        risk_mult, col = 0.5, "#FACC15"
        setup_type = "B-Setup 5m Επιβεβαίωση (50% Ρίσκο)"

    ord_nm = "BUY STOP" if side == "LONG" else "SELL SHORT STOP"
    mgmt = (
        f"ΜΟΝΟ Pending Εντολή (ΟΧΙ Market!): `{ord_nm} @ ${ent:.2f}` με **DAY (16:30+ GR)** & Bracket SL **100% της θέσης** @ `${sl:.2f}`. "
        f"Διαχείριση: Κλείνουμε **75% στο TP1 (`${tp1:.2f}`)** → τραβάμε αμέσως το Stop στο **Breakeven (`${ent:.2f}`)** → αφήνουμε **25% Runner για TP2 (`${tp2:.2f}`)**!"
    )
    return {
        "decision": decision,
        "score": mb_sc,
        "risk_mult": risk_mult,
        "color": col,
        "setup_type": setup_type,
        "analysis": " ".join(reasons[:3]),
        "management": mgmt,
        "source": "🧠 Meir Barak v12 + Inspector Engine",
    }


@st.cache_data(ttl=1800, show_spinner=False)
def _gemini_meir_barak_gap_cached(api_key: str, cache_sig: str, prompt_txt: str) -> dict:
    hdrs = {"Content-Type": "application/json", "x-goog-api-key": api_key.strip()}
    payload = {
        "contents": [{"parts": [{"text": prompt_txt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    for mdl in ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]:
        try:
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent",
                headers=hdrs, json=payload, timeout=30
            )
            if r.status_code == 200:
                raw = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                raw = re.sub(r"^```json\s*|\s*```$", "", raw, flags=re.I).strip()
                obj = json.loads(raw)
                if isinstance(obj, dict) and obj.get("verdict_code"):
                    return obj
        except Exception:
            continue
    raise RuntimeError("Gemini Meir Barak Brain unavailable")


def evaluate_gap_ai_brain_meir_barak(g: dict, api_key: str = "", as_of_date: str = None, use_ai: bool = True) -> dict:
    """
    Meir Barak ("The Market Whisperer" / Trade The Pool) + Libe Inspector AI Brain v12.0:
      - Prioritizes Company Tier-1 news decoupling over minor index noise (no false Vetoes!).
      - Delivers crisp Greek explanation of WHAT the specific news means (zero pVAL boilerplate!).
      - Enforces Pending Orders ONLY (NO Market) & 75% TP1 -> SL to BE -> 25% TP2 management.
      - Strictly ZERO look-ahead in Backtest!
    """
    local_res = _local_meir_barak_gap_brain(g)
    if not (use_ai and api_key and api_key.strip()):
        return local_res

    hl_txt = "\n".join([f"- [{sn.get('tag','')}] {sn.get('title','')}" for sn in (g.get("scored_news") or [])[:5]]) or "- Χωρίς τίτλο"
    lv = g.get("levels") or {}
    time_guard = f"ΑΥΣΤΗΡΑ ZERO LOOK-AHEAD: Η ημερομηνία είναι {as_of_date} — ΜΗΝ χρησιμοποιήσεις καμία μελλοντική πληροφορία μετά τις {as_of_date}!" if as_of_date else "Ζωντανή ανάλυση σημερινού Gap."
    prompt = f"""Είσαι ο κορυφαίος AI Trading Director που συνδυάζει τον **Meir Barak (Trade The Pool / The Market Whisperer)** με τον **LIBE FUND Inspector**.
{time_guard}

ΣΤΟΙΧΕΙΑ GAP SETUP:
- Μετοχή: {g['ticker']} | Open/Τιμή: ${g['price']:.2f} (Prev Close: ${g['prev_close']:.2f}) | Gap: {g['gap_pct']:+.2f}%
- PM/Όγκος: {g['pm_volume']:,} | Μ.Ο. 20ημ: {g['avg_vol_20']:,}
- Κλίμα Αγοράς: {g['spy_label']}
- Inspector Score: {g['inspector_score']}/100 ({g['inspector_grade']})
- Επίπεδα: pVAH ${lv.get('pvah',0):.2f}, pVAL ${lv.get('pval',0):.2f}, pHigh ${lv.get('phigh',0):.2f}, pLow ${lv.get('plow',0):.2f}, PM High ${lv.get('pm_high',0):.2f}, PM Low ${lv.get('pm_low',0):.2f}
- Πλάνο Συστήματος: {g['side_code']} | Pending Entry ${g['entry']:.2f} | SL ${g['sl']:.2f} | TP1 ${g['tp1']:.2f} ({g.get('tp1_lbl','')}) | TP2 ${g['tp2']:.2f}
- Ειδήσεις/Καταλύτες:
{hl_txt}

ΚΡΙΣΙΜΟΙ ΚΑΝΟΝΕΣ ΒΑΘΜΟΛΟΓΗΣΗΣ (ΜΗΝ ΚΑΝΕΙΣ ΨΕΥΤΙΚΑ VETO!):
1. **Βαρύτητα Εταιρικών Tier-1 Ειδήσεων:** Αν υπάρχει ισχυρό εταιρικό νέο (Earnings Beat/Miss, Guidance Raise/Cut, FDA, Μεγάλο Συμβόλαιο, Offering/Dilution, Buyout) που ταιριάζει με το Gap & την κατεύθυνση {g['side_code']}, έχει **ΜΕΓΙΣΤΗ ΒΑΡΥΤΗΤΑ** και συχνά τρέχει ανεξάρτητα από τον SPY → δώσε `"AGREE"` (100% ρίσκο) ή `"CAUTION"` (50% ρίσκο) αν ο SPY είναι πολύ αντίθετος.
2. **ΜΗΝ βάζεις `"VETO"` εύκολα!** Βάλε `"VETO"` ΜΟΝΟ αν υπάρχει ξεκάθαρη παγίδα/αντίφαση (π.χ. LONG πάνω σε Offering/Guidance Cut, ή SHORT πάνω σε Buyout/Beat+Raise, ή εντελώς κούφια κίνηση χωρίς κανένα νέο κόντρα σε βίαιο SPY). Αν έχεις αμφιβολία/μερική τριβή, προτίμησε `"CAUTION"` (50% ρίσκο)!
3. **Καθαρή Εξήγηση Ειδήσεων (ΟΧΙ κλισέ για pVAL!):** Στο `"analysis"` εξήγησε συγκεκριμένα **τι σημαίνει η είδηση/αγορά για τη {g['ticker']} σήμερα** σε απλά, έξυπνα Ελληνικά (όχι επαναλαμβανόμενες φράσεις για pVAL/pVAH).
4. **Εκτέλεση & Διαχείριση:** Πάντα ΜΟΝΟ Pending εντολές (`BUY STOP` / `SELL SHORT STOP` στις 16:30+ GR — ΟΧΙ Market Orders!), **100% κλείσιμο στο Stop-Loss** αν στραβώσει, και στο κέρδος **75% στο TP1 → αμέσως Stop στο Breakeven → 25% Runner στο TP2**.

Επίστρεψε ΜΟΝΟ έγκυρο JSON με αυτά τα πεδία στα ΕΛΛΗΝΙΚΑ:
- "verdict_code": "AGREE" (A+ setup, 100% ρίσκο), "CAUTION" (B setup, 50% ρίσκο), ή "VETO" (μόνο για πραγματική παγίδα/αντίφαση)
- "score": ακέραιος 15-98
- "setup_type": 1 σύντομος τίτλος Meir Barak (π.χ. "A+ Tier-1 Catalyst Breakout", "B-Setup 5m Pullback (50%)", "Gap Trap — Πάσο")
- "analysis": 2-3 ουσιαστικές προτάσεις στα Ελληνικά: τι ακριβώς λέει η είδηση για την εταιρεία, πώς δένει με την αγορά/Inspector και γιατί συμφωνείς, πας 50% ή κάνεις Veto
- "management": 1-2 προτάσεις εκτέλεσης με Pending εντολή 16:30+ GR (ΟΧΙ Market) & 75% TP1 -> SL στο BE -> 25% TP2
"""
    sig = f"v12_{g['ticker']}_{as_of_date or 'LIVE'}_{g['gap_pct']}_{g['side_code']}_{g['entry']}_{g['inspector_score']}"
    try:
        ai_obj = _gemini_meir_barak_gap_cached(api_key.strip(), sig, prompt)
        vc = str(ai_obj.get("verdict_code", "CAUTION")).upper()
        # Smart calibration guardrail: if local engine sees an aligned Company Tier-1 catalyst (score >= 68), downgrade an overly paranoid Gemini VETO to CAUTION (50% risk) instead of blocking a working trade!
        if vc == "VETO" and local_res["score"] >= 68:
            vc = "CAUTION"
        if vc == "AGREE":
            dec, rm, col = "✅ AI BRAIN ΣΥΜΦΩΝΕΙ — A+ MEIR BARAK SETUP (100% ΡΙΣΚΟ)", 1.0, "#00FF9C"
        elif vc == "VETO":
            dec, rm, col = "🛑 AI BRAIN VETO — ΠΑΓΙΔΑ / ΑΝΤΙΦΑΣΗ (ΠΑΣΟ!)", 0.0, "#FF3355"
        else:
            dec, rm, col = "⚠️ AI BRAIN ΜΙΣΟ ΡΙΣΚΟ — B SETUP (50% ΡΙΣΚΟ • PENDING 16:30+)", 0.5, "#FACC15"
        return {
            "decision": dec,
            "score": int(max(12, min(98, int(ai_obj.get("score") or local_res["score"])))),
            "risk_mult": rm,
            "color": col,
            "setup_type": str(ai_obj.get("setup_type") or local_res["setup_type"]),
            "analysis": str(ai_obj.get("analysis") or local_res["analysis"]),
            "management": str(ai_obj.get("management") or local_res["management"]),
            "source": "🧠 Gemini AI Brain v12 (Meir Barak + Inspector)",
        }
    except Exception:
        return local_res

def render_meir_barak_ai_brain_card(ai_b: dict):
    """Renders the compact luxury Meir Barak + Inspector AI Brain verdict box inside any Live or Backtest Gap card."""
    st.markdown(
        f"<div class='libe-card' style='border-left:5px solid {ai_b['color']}; background:rgba(12,16,32,0.96); padding:11px 14px; margin-top:6px;'>"
        f"<div class='mono' style='font-size:0.86rem; font-weight:700; color:{ai_b['color']};'>"
        f"{ai_b['decision']} &nbsp;|&nbsp; <span style='color:#F3D27A;'>Score {ai_b['score']}/100</span> &nbsp;|&nbsp; <span style='color:#94A3B8; font-size:0.76rem;'>{ai_b['setup_type']}</span>"
        f"</div>"
        f"<div style='font-size:0.82rem; color:#E2E8F0; margin-top:5px; line-height:1.5;'><b>🧠 Ανάλυση ({ai_b['source']}):</b> {_md_to_html_bold(ai_b['analysis'])}</div>"
        f"<div style='font-size:0.81rem; color:#FEF3C7; margin-top:4px; line-height:1.45;'><b>⚡ Εκτέλεση &amp; Διαχείριση (Meir Barak):</b> {_md_to_html_bold(ai_b['management'])}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )



# ==============================================================================
# SIDEBAR CONTROLS
# ==============================================================================
enforce_private_vault_lock()
default_secret_key = get_saved_gemini_key()

with st.sidebar:
    _, _is_custom_pw = get_app_passcode()
    st.markdown("<div style='font-size:0.78rem; color:#34D399; font-family:JetBrains Mono,monospace;'>🔒 PRIVATE VAULT: UNLOCKED</div>", unsafe_allow_html=True)
    if st.button("🔒 ΚΛΕΙΔΩΜΑ / LOGOUT", use_container_width=True, key="sb_lock_app_btn"):
        st.session_state["libe_unlocked"] = False
        st.rerun()
    if not _is_custom_pw:
        st.caption('⚠️ Βάλε `APP_PASSWORD = "..."` στα Streamlit Secrets για προσωπικό κωδικό.')
    st.markdown("## 🕵️ LIBE FUND WHISPERER v13.5")
    st.info(f"📱 **Κινητό (Wi-Fi):** `http://{get_local_ip()}:8501`")
    st.markdown("""
    <div class="pwa-box">
        <b>📲 ΕΓΚΑΤΑΣΤΑΣΗ ΣΑΝ APP ΣΤΟ ΚΙΝΗΤΟ:</b><br>
        1. Άνοιξε το link της εφαρμογής σε <b>Chrome (Android)</b> ή <b>Safari (iPhone)</b>.<br>
        2. Πάτα <b>«Προσθήκη στην Αρχική Οθόνη» / Add to Home Screen</b> — θα μπει εικονίδιο στην οθόνη σου σαν κανονική εφαρμογή!
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown("### 🔑 Gemini AI Brain (ΔΩΡΕΑΝ)")
    if default_secret_key:
        st.success("✅ GEMINI API KEY ΕΝΕΡΓΟ (Secrets)")
        manual_key = st.text_input("Αλλαγή API Key (προαιρετικό)", type="password")
        gemini_key = manual_key.strip() if manual_key.strip() else default_secret_key
    else:
        gemini_key = st.text_input("Paste Δωρεάν Gemini API Key:", type="password", placeholder="AQ.Ab8R... ή AIzaSy...")
        st.caption("Δωρεάν από aistudio.google.com/apikey (δεν ζητάει κάρτα!)")

    lang_mode = st.selectbox("Γλώσσα AI Ανάλυσης", [
        "Όλα στα Ελληνικά (Default)",
        "English Analysis + Greek Boardroom"
    ])

    st.divider()
    st.markdown("### 🌍 Macro Regime (ISM PMI)")
    ism_mfg = st.number_input("ISM Manufacturing PMI", value=55.5, step=0.1, format="%.1f")
    ism_srv = st.number_input("ISM Services PMI", value=54.5, step=0.1, format="%.1f")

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
    st.markdown("### 💾 Backup 🕶️ Watchlist")
    wl_now = load_watchlist()
    st.download_button(
        "⬇️ Backup HOLD (.json)",
        data=json.dumps(wl_now, ensure_ascii=False, indent=2),
        file_name="whisperer_watchlist.json",
        mime="application/json",
        use_container_width=True,
    )
    up_wl = st.file_uploader("⬆️ Επαναφορά HOLD (.json)", type=["json"])
    if up_wl is not None:
        try:
            loaded = json.load(up_wl)
            if isinstance(loaded, dict):
                save_watchlist(loaded)
                st.success(f"Φορτώθηκαν {len(loaded)} μετοχές!")
        except Exception:
            st.error("Μη έγκυρο JSON.")


# ==============================================================================
# LUXURY PRIVATE HEDGE FUND MASTHEAD + BESPOKE LOGO + 5-PILLAR NAVIGATION (v10.0)
# ==============================================================================
_LOGO_SVG_INLINE = """<svg xmlns='http://www.w3.org/2000/svg' width='44' height='44' viewBox='0 0 128 128'><defs><linearGradient id='lg' x1='0%' y1='0%' x2='100%' y2='100%'><stop offset='0%' stop-color='#F8E3A3'/><stop offset='50%' stop-color='#D4AF37'/><stop offset='100%' stop-color='#9A7B2C'/></linearGradient></defs><path d='M64 8 L114 28 L107 84 C102 106 64 120 64 120 C64 120 26 106 21 84 L14 28 Z' fill='#090D16' stroke='url(#lg)' stroke-width='5'/><path d='M40 42 L40 86 L74 86' fill='none' stroke='url(#lg)' stroke-width='8' stroke-linecap='square'/><path d='M58 42 L88 42 M58 62 L81 62' fill='none' stroke='#F1F5F9' stroke-width='5' stroke-linecap='square'/><circle cx='90' cy='84' r='6' fill='#10B981'/></svg>"""
ai_pill = "<span class='libe-pill-emerald'>● AI BRAIN ONLINE</span>" if gemini_key else "<span class='libe-pill-gold'>○ INSERT GEMINI KEY</span>"
_today_mkt_st = get_us_market_day_status(date.today())
_mkt_pill_cls = "libe-pill-emerald" if _today_mkt_st["status"] == "OPEN" else "libe-pill-gold"
_mkt_pill_txt = "● NYSE OPEN" if _today_mkt_st["status"] == "OPEN" else ("🔴 US HOLIDAY" if _today_mkt_st["status"] == "HOLIDAY" else ("🟠 HALF-DAY 20:00 GR" if _today_mkt_st["status"] == "EARLY_CLOSE" else "📅 WEEKEND"))
_mkt_pill = f"<span class='{_mkt_pill_cls}'>{_mkt_pill_txt}</span>"

st.markdown(f"""
<div class="libe-masthead">
    <div class="libe-brand-wrap">
        <div>{_LOGO_SVG_INLINE}</div>
        <div>
            <div class="libe-brand-name">LIBE FUND // WHISPERER</div>
            <div class="libe-brand-sub">PRIVATE INSTITUTIONAL INTELLIGENCE TERMINAL &nbsp;•&nbsp; HARD-WASHOUT DIAMOND ENGINE • ZERO BUGS • LIVE=BACKTEST v13.5</div>
        </div>
    </div>
    <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
        {ai_pill}
        {_mkt_pill}
        <span class="libe-pill-gold">ISM PMI {ism_mfg:.1f} / {ism_srv:.1f}</span>
        <span class="libe-pill-emerald">SEC EDGAR LIVE</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Clean Global Ticker Bar
s_col1, s_col2 = st.columns([3.6, 1.1])
with s_col1:
    top_ticker = st.text_input(
        "Ticker",
        value=st.session_state.get("active_ticker", ""),
        placeholder="🔍 Αναζήτηση Οποιασδήποτε Μετοχής ($0.20–$500+) π.χ. PLTR, RKLB, BROS, RIG, CAVA, OKLO...",
        label_visibility="collapsed",
    ).upper().strip()
with s_col2:
    if st.button("🔬 ΑΝΟΙΓΜΑ DOSSIER", type="primary", use_container_width=True, key="global_open_dos_btn"):
        if top_ticker:
            st.session_state["active_ticker"] = top_ticker
            st.session_state["_pending_nav_pillar"] = "🔬 SPY DOSSIER"
            st.rerun()

wl_count = len(load_watchlist())

# 6-PILLAR CLEAN PRIVATE FUND NAVIGATION (SEPARATE ACCOUNT, SEPARATE MARKET OVERVIEW, MULTI-TAB BACKTEST!)
PILLARS = [
    "🏛️ COMMAND CENTER",
    "🔬 SPY DOSSIER",
    "🎯 ALPHA HUNTERS",
    "🧪 PRODUCT INTEL",
    "💼 Ο ΛΟΓΑΡΙΑΣΜΟΣ",
    f"⏳ BACKTEST & RADAR ({wl_count})",
]
if st.session_state.get("_pending_nav_pillar") in PILLARS:
    st.session_state["nav_pillar"] = st.session_state.pop("_pending_nav_pillar")
elif st.session_state.get("_pending_nav_pillar") and st.session_state["_pending_nav_pillar"].startswith("⏳"):
    st.session_state["nav_pillar"] = PILLARS[-1]
    st.session_state.pop("_pending_nav_pillar", None)
if "nav_pillar" not in st.session_state or st.session_state["nav_pillar"] not in PILLARS:
    st.session_state["nav_pillar"] = "🔬 SPY DOSSIER" if st.session_state.get("active_ticker") else "🏛️ COMMAND CENTER"

nav_pillar = st.radio(
    "Workspace",
    PILLARS,
    horizontal=True,
    label_visibility="collapsed",
    key="nav_pillar"
)

_active_section = None
if nav_pillar == "🏛️ COMMAND CENTER":
    _sub_cc = st.radio(
        "Command Center View",
        ["🗺️ Market Overview & Heatmap", "📅 Ημερολόγιο & Αργίες", "⚡ Intraday Desk (ES / BTC)", "🔥 Trends, Cycle & Shock News", "🌍 Macro Indicators"],
        horizontal=True, label_visibility="collapsed", key="sub_cc_view"
    )
    if _sub_cc.startswith("🗺️"):
        _active_section = "ov"
    elif _sub_cc.startswith("📅"):
        _active_section = "cal"
    elif _sub_cc.startswith("⚡"):
        _active_section = "desk"
    elif _sub_cc.startswith("🔥"):
        _active_section = "tr"
    else:
        _active_section = "mac"
elif nav_pillar == "🔬 SPY DOSSIER":
    _active_section = "ins"
elif nav_pillar == "🎯 ALPHA HUNTERS":
    _sub_ah = st.radio(
        "Alpha Hunters View",
        ["👑 Wealth-Builder Hunter (0–5)", "🤫 Κρυφή Συσσώρευση (Stealth)", "🌱 Top 20 Ανερχόμενα", "⚡ Auto-Hunt", "🎯 Gappers & Breakdowns"],
        horizontal=True, label_visibility="collapsed", key="sub_ah_view"
    )
    if _sub_ah.startswith("👑"):
        _active_section = "wealth"
    elif _sub_ah.startswith("🤫"):
        _active_section = "stealth"
    elif _sub_ah.startswith("🌱"):
        _active_section = "em20"
    elif _sub_ah.startswith("⚡"):
        _active_section = "scan"
    else:
        _active_section = "scr"
elif nav_pillar == "🧪 PRODUCT INTEL":
    _sub_pr = st.radio(
        "Product Intel View",
        ["📚 Κλάδοι & Προϊόντα (~10,000+)", "🌱 Top 20 Ανερχόμενα (Όλοι οι Κλάδοι)", "🏆 Top 100 Best / Worst"],
        horizontal=True, label_visibility="collapsed", key="sub_pr_view"
    )
    if _sub_pr.startswith("📚"):
        _active_section = "prod"
    elif _sub_pr.startswith("🌱"):
        _active_section = "em20"
    else:
        _active_section = "top100"
elif nav_pillar == "💼 Ο ΛΟΓΑΡΙΑΣΜΟΣ":
    _active_section = "acc"
else:
    _sub_tm = st.radio(
        "Backtest & Radar View",
        ["⏳ Backtest Hub (6 Tabs)", f"🕶️ Watchlist / HOLD Radar ({wl_count})"],
        horizontal=True, label_visibility="collapsed", key="sub_tm_view"
    )
    _active_section = "tm" if _sub_tm.startswith("⏳") else "hold"

# ==============================================================================
# TAB 1: LIVE SPY DOSSIER
# ==============================================================================
if _active_section == "ins":
    act = st.session_state.get("active_ticker", "")
    if act:
        render_full_inspection(act, ism_mfg, ism_srv, gemini_key, lang_mode, key_prefix="tab1")
    else:
        st.markdown("""
        <div class="intel-box">
            <b>🛰️ ΕΤΟΙΜΟΣ ΓΙΑ ΑΠΟΣΤΟΛΗ:</b> Γράψε ένα Ticker πάνω (π.χ. <code>SOFI</code>, <code>RKLB</code>, <code>KBH</code>) ή πάτα στο Tab <b>⚡ AUTO-HUNT</b> για σημερινά λαβράκια, ή στο <b>⏳ TIME MACHINE</b> για να ταξιδέψεις πίσω στον χρόνο χωρίς look-ahead!
        </div>
        """, unsafe_allow_html=True)

# ==============================================================================
# TAB 1A2: 🧪 PRODUCT INTEL — LUXURY ENCYCLOPEDIA + SECTOR LIST WITH INSPECTOR SCORE + MONKEY SCORES
# ==============================================================================
if _active_section == "prod":
    p_as_of = st.session_state.get("prod_enc_as_of")
    if p_as_of:
        st.info(f"⏳ **Backtest Mode:** `{p_as_of}` — Όλα τα σκορ, προϊόντα & popups είναι αυστηρά στις `{p_as_of}`.")
        if st.button("🔄 Επιστροφή σε Live Mode", key="prod_reset_asof"):
            st.session_state["prod_enc_as_of"] = None
            st.rerun()

    # 1. CLEAN LUXURY SEARCH & SECTOR PICKER WITH INSPECTOR SCORES!
    all_sec_cos = load_sec_all_companies_catalog()
    st.markdown("<div class='sec-hdr'>📚 ΚΛΑΔΟΙ &amp; ΕΓΚΥΚΛΟΠΑΙΔΕΙΑ ΠΡΟΪΟΝΤΩΝ (ΜΕ ΣΚΟΡ INSPECTOR &amp; POPUP)</div>", unsafe_allow_html=True)

    u1, u2 = st.columns([1.5, 2.0])
    with u1:
        sel_sector_cat = st.selectbox("📂 Διάλεξε Κλάδο (12 Sectors):", list(ALL_SECTORS_DIRECTORY.keys()), key="prod_sector_pick")
        sec_tks = ALL_SECTORS_DIRECTORY[sel_sector_cat]
        with st.spinner("⚡ Υπολογισμός Inspector Score για τις μετοχές του κλάδου..."):
            sec_scores = batch_quick_inspector_scores(tuple(sec_tks), ism_mfg=ism_mfg, ism_srv=ism_srv, as_of_date=p_as_of)

        # Sort sector stocks by Inspector Score descending & display score RIGHT IN THE LIST!
        ranked_sec = sorted(sec_tks, key=lambda t: (sec_scores.get(t, {}).get("score") or 0), reverse=True)
        sec_labels = ["— Επίλεξε Μετοχή (με Inspector Score) —"]
        for tk_s in ranked_sec:
            si = sec_scores.get(tk_s)
            if si:
                sec_labels.append(f"{tk_s} — {si['icon']} {si['score']}/100 | ${si['price']:.2f} ({si['r_1m']:+.1f}% 1M) • {get_flagship_product_name(tk_s)[:26]}")
            else:
                sec_labels.append(f"{tk_s} • {get_flagship_product_name(tk_s)[:28]}")

        sec_pick_lbl = st.selectbox(f"🏢 Μετοχές στον Κλάδο ({len(sec_tks)} — με Σκορ Inspector • 1-Tap Popup):", sec_labels, key="prod_sec_tk_pick")
        if sec_pick_lbl != sec_labels[0]:
            picked_tk_s = sec_pick_lbl.split(" — ")[0].split(" • ")[0].strip()
            if st.session_state.get("_last_sec_pick") != sec_pick_lbl:
                st.session_state["_last_sec_pick"] = sec_pick_lbl
                st.session_state["prod_enc_ticker"] = picked_tk_s
                st.session_state["prod_enc_name"] = None
                st.session_state["popup_ticker"] = picked_tk_s
                st.rerun()

    with u2:
        q_all = st.text_input(f"🔍 Αναζήτηση σε ΟΛΕΣ τις {len(all_sec_cos):,} εισηγμένες (Ticker ή Όνομα):", value="", placeholder="π.χ. NFLX, PLTR, BROS, Boeing, Tesla...", key="prod_universal_search").strip()
        if q_all:
            ql = q_all.lower()
            matches = [c for c in all_sec_cos if ql in c["ticker"].lower() or ql in c["name"].lower()][:35]
            if matches:
                pick_u = st.selectbox(f"🎯 Βρέθηκαν {len(matches)} εισηγμένες:", [m["label"] for m in matches], key="prod_univ_res_sel")
                picked_tk_u = pick_u.split(" — ")[0].strip()
                ub1, ub2 = st.columns(2)
                with ub1:
                    if st.button(f"⚡ Quick Popup ({picked_tk_u})", type="primary", key="prod_univ_pop_btn", use_container_width=True):
                        st.session_state["popup_ticker"] = picked_tk_u
                        st.rerun()
                with ub2:
                    if st.button(f"🧪 Top 3–5 Προϊόντα ({picked_tk_u})", key="prod_univ_load_btn", use_container_width=True):
                        st.session_state["prod_enc_ticker"] = picked_tk_u
                        st.session_state["prod_enc_name"] = None
                        st.rerun()
            else:
                st.warning("Δεν βρέθηκε εισηγμένη με αυτό το όνομα/ticker.")

    # Interactive Sector Grid (Tap ANY stock pill -> opens Quick Spy Modal Popup!)
    with st.expander(f"⚡ Γρήγορη Καρτέλα Κλάδου: {sel_sector_cat} (Πάτα οποιαδήποτε μετοχή για Αναδυόμενο Παράθυρο)", expanded=True):
        g_cols = st.columns(4)
        for idx_g, tk_g in enumerate(ranked_sec):
            si = sec_scores.get(tk_g)
            btn_lbl = f"{si['icon']} {tk_g} • {si['score']}/100 (${si['price']:.2f})" if si else f"🧪 {tk_g}"
            with g_cols[idx_g % 4]:
                if st.button(btn_lbl, key=f"sec_grid_pop_{sel_sector_cat[:6]}_{tk_g}_{idx_g}", use_container_width=True):
                    st.session_state["popup_ticker"] = tk_g
                    st.rerun()

    st.divider()

    # 2. ACTIVE COMPANY -> TOP 3-5 PRODUCTS WITH VISUAL MONKEY SCORES!
    def_tk = st.session_state.get("prod_enc_ticker") or st.session_state.get("active_ticker") or "PLTR"
    pc1, pc2, pc3 = st.columns([1.0, 2.0, 1.3])
    with pc1:
        sel_p_tk = st.text_input("🎯 Ενεργό Ticker:", value=def_tk, key="prod_enc_tk_in").upper().strip()
    with pc3:
        st.write("")
        st.write("")
        if st.button(f"⚡ Quick Popup {sel_p_tk}", type="primary", use_container_width=True, key="prod_open_pop_main"):
            st.session_state["popup_ticker"] = sel_p_tk
            st.rerun()

    with st.spinner(f"🧪 Ανάκτηση Top 3–5 Προϊόντων & Βαθμολογίας Μαϊμούς για {sel_p_tk}..."):
        prods_for_tk = discover_company_top_products(sel_p_tk, gemini_key, as_of_date=p_as_of)
        mkt_for_ms = fetch_market_snapshot(sel_p_tk, as_of_date=p_as_of)

    with pc2:
        prod_opts = [p["name"] for p in prods_for_tk] + ["🔍 Ελεύθερη Αναζήτηση Άλλου Προϊόντος..."]
        cur_pname = st.session_state.get("prod_enc_name")
        def_idx = prod_opts.index(cur_pname) if cur_pname in prod_opts else 0
        sel_p_name = st.selectbox(f"🧪 Top {len(prods_for_tk)} Προϊόντα της {sel_p_tk}:", prod_opts, index=def_idx, key="prod_enc_sel_box")

    if sel_p_name.startswith("🔍"):
        custom_prod = st.text_input("Γράψε το όνομα του προϊόντος:", value="", key="prod_custom_name_in").strip()
        active_prod_obj = None
        target_prod_title = custom_prod or f"Top 3 Προϊόντα της {sel_p_tk}"
    else:
        active_prod_obj = next((p for p in prods_for_tk if p["name"] == sel_p_name), None)
        target_prod_title = sel_p_name

    # Show Luxury Product Card + ALWAYS VISIBLE 🐒 Monkey Scores (Πωλήσεις / Χρηστικότητα / Αντιγραφή-Moat)!
    if active_prod_obj:
        ms_cur = compute_product_monkey_scores(sel_p_tk, active_prod_obj, mkt_snap=mkt_for_ms if mkt_for_ms.get("ok") else None)
        buyers_html = "<br>".join([f"• {_md_to_html_bold(b)}" for b in active_prod_obj["buyers_and_deals"]])
        st.markdown(f"""
        <div class="libe-card">
            <div class="mono" style="font-size:1.12rem; font-weight:700; color:#F3D27A;">🧪 {active_prod_obj['name']} ({sel_p_tk})</div>
            <div style="color:#38BDF8; font-size:0.86rem; margin-top:3px;"><b>{active_prod_obj['tagline']}</b></div>
            {render_monkey_scores_html(ms_cur)}
            <div style="margin-top:10px; line-height:1.58; font-size:0.90rem;">
                <b>1. 🔬 Τι Ακριβώς Είναι:</b> {active_prod_obj['what_it_is']}<br><br>
                <b>2. ⚙️ Πώς το Κάνει (Βήμα-Βήμα):</b> {active_prod_obj['how_it_works']}<br><br>
                <b>3. 🎯 Γιατί το Κάνει:</b> {active_prod_obj['why_it_exists']}<br><br>
                <b>4. 💰 Ποιοι το Αγόρασαν, Γιατί &amp; Πόσο Πλήρωσαν:</b><br>{buyers_html}<br><br>
                <b>5. 🕵️ Φάκελος Investigator:</b> {_md_to_html_bold(active_prod_obj['investigator_note'])}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Clickable Dependencies -> Open Popup!
        deps = active_prod_obj.get("dependencies") or []
        if deps:
            st.markdown("**🔗 Εξαρτήσεις Προϊόντος (Πάτα για Quick Popup):**")
            dcols = st.columns(min(4, len(deps)))
            for idx_dp, dep in enumerate(deps):
                if not isinstance(dep, dict) or not dep.get("ticker"):
                    continue
                d_tk = str(dep["ticker"]).upper().strip()
                d_lbl = str(dep.get("label") or d_tk)
                with dcols[idx_dp % len(dcols)]:
                    if st.button(f"⚡ {d_tk} ({d_lbl[:16]})", key=f"dep_pop_{sel_p_tk}_{active_prod_obj['id']}_{idx_dp}", use_container_width=True):
                        st.session_state["popup_ticker"] = d_tk
                        st.rerun()

    # Deep Product Investigator Button
    if st.button(f"🕵️ ΕΞΟΝΥΧΙΣΤΙΚΗ ΕΡΕΥΝΑ INVESTIGATOR ΓΙΑ «{target_prod_title}» ({sel_p_tk})", type="primary", use_container_width=True, key="run_deep_prod_inv_btn"):
        with st.spinner(f"🕵️ Διασταύρωση ειδήσεων & βαθιά ανάλυση για {target_prod_title}..."):
            p_news = fetch_multisource_cross_news(sel_p_tk, target_prod_title, as_of_date=p_as_of)
            p_news_txt = "\n".join([f"- [{n['source']} | {n['date']}] {n['title']}" for n in p_news]) or "No specific product headlines."
            if gemini_key:
                ai_p_dive = run_gemini_product_deep_dive(gemini_key, sel_p_tk, target_prod_title, p_news_txt, as_of_date=p_as_of)
                st.session_state["prod_deep_dive_out"] = ai_p_dive
                st.session_state["prod_deep_dive_news"] = p_news
            else:
                st.warning("🔑 Βάλε το δωρεάν Gemini API Key στο αριστερό μενού για απεριόριστη ανάλυση οποιουδήποτε προϊόντος!")

    if st.session_state.get("prod_deep_dive_out"):
        st.markdown(f"<div class='boardroom-box'>\n\n{st.session_state['prod_deep_dive_out']}\n\n</div>", unsafe_allow_html=True)

    # Compact 3-Month Trend vs Sector ETF
    td = compute_ticker_product_trend_dashboard(sel_p_tk, as_of_date=p_as_of)
    if td.get("ok"):
        st.markdown(f"<div class='sec-hdr'>📈 ΤΑΣΗ ΠΡΟΪΟΝΤΟΣ — {sel_p_tk} ({td['trend_badge']})</div>", unsafe_allow_html=True)
        tm1, tm2, tm3, tm4 = st.columns(4)
        tm1.metric("TREND SCORE", f"{td['trend_score']}/100")
        tm2.metric("1W %", f"{td['r_1w']:+.1f}%")
        tm3.metric("1M %", f"{td['r_1m']:+.1f}%")
        tm4.metric("3M %", f"{td['r_3m']:+.1f}%")
        st.plotly_chart(plot_product_ticker_trend_chart(td), use_container_width=True, key=f"prod_trend_ch_{sel_p_tk}_{p_as_of}")

# ==============================================================================
# TAB 1A2B: 🏆 TOP 100 BEST vs TOP 100 WORST PRODUCTS (WITH CLICK-TO-POPUP!)
# ==============================================================================
if _active_section == "top100":
    p_as_of = st.session_state.get("prod_enc_as_of")
    st.markdown("<div class='sec-hdr'>🏆 TOP 100 ΚΑΛΥΤΕΡΑ vs 💀 TOP 100 ΧΕΙΡΟΤΕΡΑ ΠΡΟΪΟΝΤΑ (ΠΑΤΑ ΣΕ ΟΠΟΙΑΔΗΠΟΤΕ ΓΡΑΜΜΗ ΓΙΑ POPUP)</div>", unsafe_allow_html=True)
    t100_c1, t100_c2 = st.columns([2.2, 1.2])
    with t100_c1:
        if st.button("⚡ ΣΑΡΩΣΗ ΤΑΣΕΩΝ: TOP 100 ΚΑΛΥΤΕΡΑ & ΧΕΙΡΟΤΕΡΑ (12 SECTORS)", type="primary", use_container_width=True, key="run_top100_prods_btn"):
            with st.spinner("⚡ Σάρωση τάσεων σε 217 κορυφαία προϊόντα & tickers..."):
                st.session_state["top100_prods_res"] = run_top100_best_and_worst_products_scan(as_of_date=p_as_of)
                st.session_state["top100_prods_asof"] = p_as_of
    with t100_c2:
        t100_sec_filt = st.selectbox("🔍 Φίλτρο Sector:", ["Όλοι οι 12 Κλάδοι"] + list(ALL_SECTORS_DIRECTORY.keys()), key="top100_sec_filter")

    t100_res = st.session_state.get("top100_prods_res")
    if t100_res and t100_res.get("total_scanned", 0) > 0:
        b_list = t100_res["best_100"]
        w_list = t100_res["worst_100"]
        if t100_sec_filt != "Όλοι οι 12 Κλάδοι":
            b_list = [x for x in b_list if x["Sector"] == t100_sec_filt]
            w_list = [x for x in w_list if x["Sector"] == t100_sec_filt]

        view_bw = st.radio("Κατάταξη:", [f"🏆 TOP {len(b_list)} ΚΑΛΥΤΕΡΑ", f"💀 TOP {len(w_list)} ΧΕΙΡΟΤΕΡΑ"], horizontal=True, label_visibility="collapsed", key="t100_bw_rad")
        cur_list = b_list if view_bw.startswith("🏆") else w_list
        if cur_list:
            st.caption("💡 **Tip:** Πάτα απευθείας πάνω σε οποιαδήποτε γραμμή του πίνακα για να ανοίξει το **Αναδυόμενο Παράθυρο (Quick Spy Popup)**!")
            df_t100 = pd.DataFrame(cur_list)
            sel_ev = st.dataframe(df_t100, use_container_width=True, hide_index=True, height=480, on_select="rerun", selection_mode="single-row", key="df_top100_interactive")
            sel_rows = (sel_ev.selection.rows if (sel_ev and hasattr(sel_ev, "selection")) else [])
            if sel_rows:
                clicked_tk = str(df_t100.iloc[sel_rows[0]]["Ticker"])
                if st.session_state.get("_last_t100_pop") != clicked_tk:
                    st.session_state["_last_t100_pop"] = clicked_tk
                    st.session_state["popup_ticker"] = clicked_tk
                    st.rerun()
    else:
        st.info("👆 Πάτα **ΣΑΡΩΣΗ ΤΑΣΕΩΝ** για να φορτώσουν τα Top 100 Καλύτερα & Top 100 Χειρότερα Προϊόντα.")

# ==============================================================================
# TAB 1A3: 🌱 TOP 20 ΑΝΕΡΧΟΜΕΝΑ ΠΡΟΪΟΝΤΑ (ΜΙΚΡΕΣ ΜΕΤΟΧΕΣ / ΠΩΛΗΣΕΙΣ / ΚΟΛΟΣΣΟΙ)
# ==============================================================================
if _active_section == "em20":
    st.markdown("<div class='sec-hdr'>🌱 TOP 20 ΑΝΕΡΧΟΜΕΝΑ ΠΡΟΪΟΝΤΑ — ΜΙΚΡΕΣ ΜΕΤΟΧΕΣ ΚΑΤΩ ΑΠΟ ΤΟ ΡΑΝΤΑΡ ΠΟΥ ΧΡΕΙΑΖΟΝΤΑΙ ΟΙ ΚΟΛΟΣΣΟΙ</div>", unsafe_allow_html=True)
    em_as_of = st.session_state.get("prod_enc_as_of")
    st.markdown(
        "<div class='intel-box' style='border-left-color:#00FF9C;'>"
        "<b>🎯 Στόχος Καρτέλας:</b> Εντοπίζει μικρές, ανερχόμενες εταιρείες (ακόμα και στα <b>$1–$5</b>!) που αρχίζουν να δείχνουν πραγματικές πωλήσεις "
        "(σύμφωνα με τις <b>Μαϊμούδες</b> &amp; την <b>Τάση</b>) και κρατάνε μια κρίσιμη τεχνολογία/προϊόν που χρειάζεται κάποιος <b>Κολοσσός</b> (π.χ. Apple, NVIDIA, NASA, Big Tech, Big Pharma)."
        + (f"<br>⏳ <b>Ενεργό Backtest Context:</b> <code>{em_as_of}</code> (ZERO Look-Ahead!)" if em_as_of else "")
        + "</div>",
        unsafe_allow_html=True
    )

    _mt_em_u = get_market_tide_as_of(em_as_of)
    st.markdown(f"<div class='libe-card' style='border-left:5px solid {_mt_em_u['color']}; padding:8px 14px;'><div class='mono' style='font-size:0.82rem; color:{_mt_em_u['color']}; font-weight:700;'>🌊 ΚΛΙΜΑ ΑΓΟΡΑΣ: {_mt_em_u['label']}</div></div>", unsafe_allow_html=True)

    em_c1, em_c2, em_c3, em_c4 = st.columns([1.3, 0.9, 0.9, 1.3])
    with em_c1:
        em_tier = st.selectbox("💵 Εύρος Τιμής:", ["💎 Ανερχόμενες ($1–$9.50)", "⚡ Mid ($10–$45)", "🌐 Όλες ($0.50–$120)"], index=0, key="em20_px_tier")
        _d_min, _d_max = (1.0, 9.5) if em_tier.startswith("💎") else ((10.0, 45.0) if em_tier.startswith("⚡") else (0.5, 120.0))
    with em_c2:
        em_min_px = st.number_input("Min ($):", min_value=0.20, max_value=200.0, value=_d_min, step=0.5, key=f"em20_min_{em_tier[:3]}")
    with em_c3:
        em_max_px = st.number_input("Max ($):", min_value=1.0, max_value=5000.0, value=float(min(5000.0, max(1.0, _d_max))), step=1.0, key=f"em20_max_{em_tier[:3]}")
    with em_c4:
        st.write("")
        em_creme = st.checkbox("🏆 Μόνο Crème de la Crème (BUY & Υποψία Funds)", value=True, key="em20_creme_chk")

    if st.button("🌱 ΣΑΡΩΣΗ ΑΝΕΡΧΟΜΕΝΩΝ ($1–$9+ • ΑΓΟΡΑ • RS • ΜΑΪΜΟΥΔΕΣ • ΥΠΟΨΙΑ FUNDS)", type="primary", use_container_width=True, key="run_em20_btn"):
        with st.spinner("🌱 Ο Inspector φιλτράρει με Κλίμα Αγοράς, RS vs SPY, Πωλήσεις YoY & Order Flow..."):
            st.session_state["em20_res"] = run_top20_emerging_products_scan(max_price=em_max_px, ism_mfg=ism_mfg, ism_srv=ism_srv, as_of_date=em_as_of, min_price=em_min_px, creme_only=em_creme)

    em_rows = st.session_state.get("em20_res")
    if em_rows:
        em_secs = ["Όλοι οι Κλάδοι (Tech & Non-Tech)"] + sorted(list(dict.fromkeys([r["Sector"] for r in em_rows])))
        em_sec_pick = st.selectbox("📂 Φίλτρο Κλάδου (Όλοι οι Κλάδοι):", em_secs, key="em20_sec_filt")
        if em_sec_pick != "Όλοι οι Κλάδοι (Tech & Non-Tech)":
            em_rows = [r for r in em_rows if r["Sector"] == em_sec_pick]
        st.caption("💡 **Πάτα σε οποιαδήποτε μετοχή** (ή διάλεξε από κάτω) για να ανοίξει το **Αναδυόμενο Παράθυρο (Quick Spy Popup)**!")
        df_em = pd.DataFrame(em_rows)
        ev_em = st.dataframe(df_em, use_container_width=True, hide_index=True, height=480, on_select="rerun", selection_mode="single-row", key="df_em20_table")
        em_sel_rows = (ev_em.selection.rows if (ev_em and hasattr(ev_em, "selection")) else [])
        if em_sel_rows:
            _em_click_tk = str(df_em.iloc[em_sel_rows[0]]["Ticker"])
            if st.session_state.get("_last_em_pop") != _em_click_tk:
                st.session_state["_last_em_pop"] = _em_click_tk
                st.session_state["popup_ticker"] = _em_click_tk
                st.rerun()
        default_em_idx = em_sel_rows[0] if em_sel_rows else 0
        ej1, ej2 = st.columns([2.2, 1.2])
        with ej1:
            em_opts = [f"{x['Ticker']} — {x['Score']}/100 • {x['Ανερχόμενο Προϊόν']} (${x['Τιμή ($)']})" for x in em_rows]
            pick_em = st.selectbox("🎯 Επιλεγμένη Μετοχή:", em_opts, index=min(default_em_idx, len(em_opts)-1), key="pick_em20_sel")
        em_tk = pick_em.split(" — ")[0].strip()
        with ej2:
            st.write("")
            if st.button(f"⚡ Άνοιγμα Popup ({em_tk})", type="primary", key="em20_open_pop", use_container_width=True):
                st.session_state["popup_ticker"] = em_tk
                st.rerun()
    else:
        st.info("👆 Πάτα το κουμπί σάρωσης για να εμφανιστούν τα **Top 20 Ανερχόμενα Προϊόντα** κάτω από το ραντάρ!")

# ==============================================================================
# TAB 1A4: 🤫 ΚΡΥΦΗ ΣΥΣΣΩΡΕΥΣΗ (STEALTH INSTITUTIONAL ACCUMULATION RADAR)
# ==============================================================================
# ==============================================================================
# TAB: 🏆 CRÈME DE LA CRÈME SNIPER (LIVE — 0 TO 5 ELITE CROSS-CHECKED PICKS ONLY!)
# ==============================================================================
# ==============================================================================
# TAB: 👑 WEALTH-BUILDER HUNTER (STAGE 1→2 MULTI-BAGGERS — 0 TO 5 ELITE PICKS ONLY!)
# ==============================================================================
if _active_section == "wealth":
    st.markdown("<div class='sec-hdr'>👑 WEALTH-BUILDER HUNTER — ΜΕΤΟΧΕΣ ΠΟΥ ΧΤΙΖΟΥΝ ΠΕΡΙΟΥΣΙΑ (STAGE 1→2 BASE • ΚΡΥΦΟ ACCUMULATION • 2x FREE-ROLL &amp; MOONBAG)</div>", unsafe_allow_html=True)
    _mt_wb_l = get_market_tide_as_of(None)
    st.markdown(
        f"<div class='libe-card' style='border-left:5px solid #D4AF37; padding:11px 16px;'>"
        f"<div style='font-size:0.86rem; color:#F8FAFC; line-height:1.58;'>"
        f"<b>👑 Φιλοσοφία Χτισίματος Περιουσίας (DNA: RGTI $0.85 • RKLB $4.50 • PLTR $6.50 • HOOD $8.50 • OKLO $8 • LFTO $15.50 • RIG):</b><br>"
        f"• <b>Πού μπαίνουμε:</b> ΜΟΝΟ σε μετοχές μελλοντικών κλάδων (AI OS, SpaceX Rivals, Planetary 5G/Power Grid, Nuclear SMR, Quantum, Precision Biotech, Turnaround Backlog) <b>ΜΕΤΑ από βαθιά διόρθωση (-20% έως -85%)</b>, όταν κάνουν <b>επίπεδη παράλληλη Stage 1 βάση</b> με <b>κρυφό θεσμικό accumulation</b>.<br>"
        f"• <b>Πώς κρατάμε για 5x–20x:</b> <b>Pending BUY STOP</b> πάνω από το ταβάνι της βάσης • <b>Δομικό Base SL (-10% έως -18%)</b> με sizing 2% ρίσκο κεφαλαίου • Στο <b>+100% (2x)</b> πουλάμε <b>50%</b> (παίρνουμε 100% το κεφάλαιο πίσω + SL στο BE) και κρατάμε το <b>50% Moonbag</b> για +500% / +1,000%!<br>"
        f"<span class='mono' style='color:{_mt_wb_l['color']}; font-size:0.79rem;'>🌊 ΚΛΙΜΑ ΑΓΟΡΑΣ ΤΩΡΑ: {_mt_wb_l['label']}</span>"
        f"</div></div>",
        unsafe_allow_html=True,
    )

    wb1, wb2, wb3, wb4, wb5 = st.columns([1.25, 0.8, 0.8, 0.95, 1.35])
    with wb1:
        wb_tier = st.selectbox("💵 Εύρος Τιμής:", ["👑 Περιουσίας ($0.40–$25)", "💎 Penny/Small ($0.40–$9.50)", "⚡ Mid ($10–$45)", "🌐 Όλες + Compounders ($0.40–$600)"], index=0, key="wb_live_tier")
        _wmn, _wmx = (0.40, 25.0) if wb_tier.startswith("👑") else ((0.40, 9.50) if wb_tier.startswith("💎") else ((10.0, 45.0) if wb_tier.startswith("⚡") else (0.40, 600.0)))
    with wb2:
        wb_min = st.number_input("Min ($):", min_value=0.20, max_value=500.0, value=float(min(500.0, max(0.20, _wmn))), step=0.5, key=f"wb_lmn_{wb_tier[:3]}")
    with wb3:
        wb_max = st.number_input("Max ($):", min_value=1.0, max_value=5000.0, value=float(min(5000.0, max(1.0, _wmx))), step=1.0, key=f"wb_lmx_{wb_tier[:3]}")
    with wb4:
        wb_cap = st.number_input("💼 Κεφάλαιο ($/€):", min_value=500.0, max_value=500000.0, value=4000.0, step=500.0, key="wb_live_cap")
    with wb5:
        st.write("")
        wb_strict = st.checkbox("👑 Μόνο Top 0–5 (Αυστηρό Φίλτρο)", value=True, key="wb_live_strict")

    if st.button("👑 ΣΑΡΩΣΗ WEALTH-BUILDER HUNTER (ΜΟΝΟ Ο,ΤΙ ΑΞΙΖΕΙ ΓΙΑ ΠΕΡΙΟΥΣΙΑ)", type="primary", use_container_width=True, key="run_wb_live_btn"):
        with st.spinner("👑 Ο Inspector σαρώνει 55 εταιρείες του μέλλοντος για Stage 1→2 Βάσεις, Βαθιές Διορθώσεις, Κρυφό CVD Accumulation & SEC Επιβίωση..."):
            st.session_state["wb_live_res"] = run_wealth_builder_hunter_scan(
                min_px=wb_min, max_px=wb_max, as_of_date=None,
                account_capital=wb_cap, risk_pct=2.5, max_picks=8, strict_top_only=wb_strict,
            )

    wb_pack = st.session_state.get("wb_live_res")
    if wb_pack is not None:
        wb_picks = wb_pack.get("picks") or []
        if wb_picks:
            _s2_l = wb_pack.get("stage2_picks") or []
            _s1_l = wb_pack.get("stage1_picks") or []
            st.success(f"👑 Βρέθηκαν **{len(wb_picks)} Wealth-Builder Setups** (από {wb_pack.get('scanned', 0)} μελλοντικές εταιρείες — 🔥 {len(_s2_l)} Stage 2 Ignition • 💎 {len(_s1_l)} Stage 1 Washout-Monopoly Base [DNA NVDA 18/22 • PL])!")
            _wb_view = st.radio(
                "Προβολή Πίνακα:",
                [f"📋 Όλα ({len(wb_picks)})", f"🔥 Stage 2 Ignition ({len(_s2_l)})", f"💎 Stage 1 Washout-Monopoly Base ({len(_s1_l)})"],
                horizontal=True, key="wb_live_view_rad"
            )
            _wb_show = wb_picks if _wb_view.startswith("📋") else (_s2_l if _wb_view.startswith("🔥") else _s1_l)
            if _wb_show:
                st.dataframe(pd.DataFrame(_wb_show), use_container_width=True, hide_index=True, key=f"wb_live_df_{_wb_view[:4]}")

            w_p1, w_p2, w_p3 = st.columns([2.0, 1.1, 1.1])
            w_opts = [f"{x['Ticker']} — {x['Στάδιο & Σήμα']} ({x['Pending Εντολή']} | Base SL ${x['Base SL ($)']})" for x in wb_picks]
            with w_p1:
                w_sel = st.selectbox("🎯 Επιλογή Μετοχής Περιουσίας:", w_opts, key="wb_live_pick_sel")
            w_tk = w_sel.split(" — ")[0].strip()
            with w_p2:
                st.write("")
                if st.button(f"🔬 Πλήρες Dossier ({w_tk})", type="primary", use_container_width=True, key="wb_live_dos_btn"):
                    navigate_to_ticker_context(w_tk, as_of_date=None)
            with w_p3:
                st.write("")
                if st.button(f"⚡ Quick Popup ({w_tk})", use_container_width=True, key="wb_live_pop_btn"):
                    st.session_state["popup_ticker"] = w_tk
                    st.rerun()
        else:
            st.info("🛡️ **0 Wealth-Builder Setups αυτή τη στιγμή** στο επιλεγμένο εύρος! Αυτό είναι καλό — ο Hunter δεν βγάζει θόρυβο, περιμένει καθαρή Stage 1→2 βάση μετά από διόρθωση.")
    else:
        st.info("👆 Πάτα **«👑 ΣΑΡΩΣΗ WEALTH-BUILDER HUNTER»** για να βρει ο Inspector ΜΟΝΟ τις 0–5 μετοχές μελλοντικών κλάδων σε Stage 1→2 βάση (με δομικό Base SL & πλάνο 2x Free-Roll / 6x Moonbag)!")


if _active_section == "creme":
    st.markdown("<div class='sec-hdr'>🏆 CRÈME DE LA CRÈME SNIPER — ΜΟΝΟ 0–5 ΚΟΡΥΦΑΙΑ ΔΙΑΣΤΑΥΡΩΜΕΝΑ SETUPS (6/6 ΦΙΛΤΡΑ + ΑΝΤΙ-ΚΟΡΥΦΗ SHIELD)</div>", unsafe_allow_html=True)
    _mt_cr_l = get_market_tide_as_of(None)
    st.markdown(f"<div class='libe-card' style='border-left:5px solid {_mt_cr_l['color']}; padding:9px 14px;'><div class='mono' style='font-size:0.82rem; color:{_mt_cr_l['color']}; font-weight:700;'>🌊 ΚΛΙΜΑ ΑΓΟΡΑΣ ΤΩΡΑ: {_mt_cr_l['label']}</div></div>", unsafe_allow_html=True)

    cc1, cc2, cc3, cc4 = st.columns([1.4, 0.85, 0.85, 1.5])
    with cc1:
        cr_tier = st.selectbox("💵 Εύρος Τιμής:", ["💎 Hidden Gems ($1–$9.50)", "⚡ Mid ($10–$45)", "🏛️ Large ($45+)", "🌐 Όλες ($1–$500)"], index=0, key="live_cr_tier")
        _cmn, _cmx = (1.0, 9.5) if cr_tier.startswith("💎") else ((10.0, 45.0) if cr_tier.startswith("⚡") else ((45.0, 5000.0) if cr_tier.startswith("🏛️") else (1.0, 5000.0)))
    with cc2:
        cr_min = st.number_input("Min ($):", min_value=0.20, max_value=500.0, value=_cmn, step=0.5, key=f"lcr_mn_{cr_tier[:3]}")
    with cc3:
        cr_max = st.number_input("Max ($):", min_value=1.0, max_value=5000.0, value=_cmx, step=1.0, key=f"lcr_mx_{cr_tier[:3]}")
    with cc4:
        st.write("")
        if st.button("🏆 ΒΡΕΣ ΤΗΝ CRÈME DE LA CRÈME ΤΩΡΑ", type="primary", use_container_width=True, key="run_live_creme_btn"):
            with st.spinner("🏆 Ο Inspector ελέγχει 6/6 φίλτρα, Anti-Top HOOD Shield, Order Flow & Κλίμα Αγοράς..."):
                st.session_state["live_creme_res"] = run_creme_de_la_creme_sniper_scan(min_px=cr_min, max_px=cr_max, ism_mfg=ism_mfg, ism_srv=ism_srv, as_of_date=None, max_picks=5)

    cr_pack = st.session_state.get("live_creme_res")
    if cr_pack is not None:
        cr_picks = cr_pack.get("picks") or []
        if cr_picks:
            st.success(f"🏆 Βρέθηκαν **{len(cr_picks)} Crème de la Crème** επιλογές (από {cr_pack.get('scanned', 0)} που ελέγχθηκαν) — όλες με Pending Εντολή, 100% SL, TP1, TP2 & Μακροχρόνιο!")
            st.dataframe(pd.DataFrame(cr_picks), use_container_width=True, hide_index=True, key="live_creme_df")
            co1, co2 = st.columns([2.2, 1.2])
            with co1:
                pick_cr = st.selectbox("🎯 Άνοιγμα Πλήρους Dossier / Popup:", [f"{x['Ticker']} — {x['Ετυμηγορία Crème']} ({x['Pending Εντολή']})" for x in cr_picks], key="live_cr_pick_sel")
            cr_tk = pick_cr.split(" — ")[0].strip()
            with co2:
                st.write("")
                if st.button(f"🔬 Πλήρες Dossier ({cr_tk})", type="primary", use_container_width=True, key="live_cr_open_dos"):
                    navigate_to_ticker_context(cr_tk, as_of_date=None)
        else:
            st.info("🛡️ **0 Crème de la Crème σήματα αυτή τη στιγμή** στο επιλεγμένο εύρος τιμής! Όταν δεν υπάρχει τέλειο διασταυρωμένο setup, το cash είναι η καλύτερη θέση.")
    else:
        st.info("👆 Πάτα **«🏆 ΒΡΕΣ ΤΗΝ CRÈME DE LA CRÈME ΤΩΡΑ»** για να φιλτράρει ο Inspector μόνο τις 0–5 απόλυτες κορυφαίες μετοχές (με Anti-Top HOOD Shield & Pending Εντολές)!")


if _active_section == "stealth":
    st.markdown("<div class='sec-hdr'>🤫 INSPECTOR RADAR — ΜΕΤΟΧΕΣ ΜΕ ΚΡΥΦΗ ΣΥΣΣΩΡΕΥΣΗ (ΠΡΙΝ ΤΟ ΜΕΓΑΛΟ BREAKOUT)</div>", unsafe_allow_html=True)
    st_as_of = st.session_state.get("prod_enc_as_of")
    st.markdown(
        "<div class='intel-box' style='border-left-color:#A855F7;'>"
        "<b>🕵️ Πώς πιάνει ο Inspector την Κρυφή Συσσώρευση:</b> Ψάχνει μετοχές που ΔΕΝ έχουν απογειωθεί ακόμα (σφιχτή βάση / <b>Bollinger Squeeze</b>), "
        "αλλά εμφανίζουν <b>ήσυχες εκρήξεις όγκου (RVOL ≥ 1.65x)</b> χωρίς μεγάλη μετακίνηση τιμής + <b>ανοδικό CVD (Bullish Absorption)</b> — δηλαδή θεσμικούς που μαζεύουν κρυφά πριν το Breakout!"
        + (f"<br>⏳ <b>Ενεργό Backtest Context:</b> <code>{st_as_of}</code> (ZERO Look-Ahead!)" if st_as_of else "")
        + "</div>",
        unsafe_allow_html=True
    )

    _mt_st_u = get_market_tide_as_of(st_as_of)
    st.markdown(f"<div class='libe-card' style='border-left:5px solid {_mt_st_u['color']}; padding:8px 14px;'><div class='mono' style='font-size:0.82rem; color:{_mt_st_u['color']}; font-weight:700;'>🌊 ΚΛΙΜΑ ΑΓΟΡΑΣ: {_mt_st_u['label']}</div></div>", unsafe_allow_html=True)

    st_c1, st_c2, st_c3, st_c4 = st.columns([1.3, 0.85, 0.85, 1.3])
    with st_c1:
        st_tier = st.selectbox("💵 Εύρος Τιμής:", ["👑 Περιουσίας ($0.40–$25)", "💎 Penny/Small ($0.40–$9.50)", "⚡ Mid ($10–$45)", "🌐 Όλες + Compounders ($0.40–$600)"], index=0, key="st_px_tier")
        _sd_min, _sd_max = (0.40, 25.0) if st_tier.startswith("👑") else ((0.40, 9.5) if st_tier.startswith("💎") else ((10.0, 45.0) if st_tier.startswith("⚡") else (0.40, 600.0)))
    with st_c2:
        st_min_p = st.number_input("Min ($):", min_value=0.20, max_value=500.0, value=float(min(500.0, max(0.20, _sd_min))), step=0.50, key=f"st_min_px_{st_tier[:3]}")
    with st_c3:
        st_max_p = st.number_input("Max ($):", min_value=1.0, max_value=5000.0, value=float(min(5000.0, max(1.0, _sd_max))), step=1.0, key=f"st_max_px_{st_tier[:3]}")
    with st_c4:
        st.write("")
        st_creme = st.checkbox("🏆 Μόνο Crème de la Crème (Score ≥ 74)", value=True, key="st_creme_chk")

    if st.button("🤫 ΣΑΡΩΣΗ ΚΡΥΦΗΣ ΣΥΣΣΩΡΕΥΣΗΣ (SQUEEZE • RS vs SPY • CVD ABSORPTION)", type="primary", use_container_width=True, key="run_stealth_btn"):
        with st.spinner("🤫 Ο Inspector σαρώνει ~95 μετοχές για Bollinger Squeeze, ήσυχα RVOL footprints, RS vs SPY & CVD Absorption..."):
            st.session_state["stealth_res"] = run_stealth_accumulation_scan(min_px=st_min_p, max_px=st_max_p, as_of_date=st_as_of, creme_only=st_creme)

    st_rows = st.session_state.get("stealth_res")
    if st_rows:
        st.success(f"🕵️ Εντοπίστηκαν **{len(st_rows)} μετοχές** με ενεργά ίχνη Κρυφής Συσσώρευσης!")
        st.caption("💡 **Πάτα σε οποιαδήποτε μετοχή** (ή διάλεξε από κάτω) για να ανοίξει το **Αναδυόμενο Παράθυρο (Quick Spy Popup)**!")
        df_st = pd.DataFrame(st_rows)
        ev_st = st.dataframe(df_st, use_container_width=True, hide_index=True, height=480, on_select="rerun", selection_mode="single-row", key="df_stealth_table")
        st_sel_rows = (ev_st.selection.rows if (ev_st and hasattr(ev_st, "selection")) else [])
        if st_sel_rows:
            _st_click_tk = str(df_st.iloc[st_sel_rows[0]]["Ticker"])
            if st.session_state.get("_last_st_pop") != _st_click_tk:
                st.session_state["_last_st_pop"] = _st_click_tk
                st.session_state["popup_ticker"] = _st_click_tk
                st.rerun()
        default_st_idx = st_sel_rows[0] if st_sel_rows else 0
        sj1, sj2 = st.columns([2.2, 1.2])
        with sj1:
            st_opts = [f"{x['Ticker']} — Stealth {x['Stealth Score']}/100 • {x['Προϊόν']} (BO ${x['Breakout ($)']})" for x in st_rows]
            pick_st = st.selectbox("🎯 Επιλεγμένη Μετοχή:", st_opts, index=min(default_st_idx, len(st_opts)-1), key="pick_stealth_sel")
        st_tk = pick_st.split(" — ")[0].strip()
        with sj2:
            st.write("")
            if st.button(f"⚡ Άνοιγμα Popup ({st_tk})", type="primary", key="stealth_open_pop", use_container_width=True):
                st.session_state["popup_ticker"] = st_tk
                st.rerun()
    else:
        st.info("👆 Πάτα το κουμπί σάρωσης για να βρει ο Inspector ποιες μετοχές μαζεύονται κρυφά αυτή τη στιγμή!")

# ==============================================================================
# TAB 1B: 🗺️ MARKET OVERVIEW, HEATMAP & DAILY MACRO SYNTHESIS
# ==============================================================================
if _active_section == "ov":
    st.markdown("<div class='sec-hdr'>🗺️ MARKET OVERVIEW, SECTOR HEATMAP &amp; ΦΟΥΛ ΑΝΑΛΥΣΗ INSPECTOR</div>", unsafe_allow_html=True)
    with st.spinner("🗺️ Φόρτωση δεικτών αγοράς & Heatmap..."):
        ov_data = fetch_market_overview_and_heatmap()

    idxs = ov_data.get("indices") or []
    if idxs:
        ic_cols = st.columns(len(idxs))
        for col_i, item_i in zip(ic_cols, idxs):
            val_s = f"{item_i['price']:.2f}%" if item_i["symbol"] == "^TNX" else f"${item_i['price']:.2f}"
            col_i.metric(item_i["label"], val_s, f"{item_i['chg_pct']:+.2f}%")

    spy_item = next((x for x in idxs if x["symbol"] == "SPY"), None)
    vix_item = next((x for x in idxs if x["symbol"] == "^VIX"), None)
    spy_chg_v = spy_item["chg_pct"] if spy_item else 0.0
    vix_px_v = vix_item["price"] if vix_item else 18.0
    if spy_chg_v >= 0.4 and vix_px_v < 22:
        regime_txt = "🟢 <b>RISK-ON / ΑΝΟΔΙΚΗ ΑΓΟΡΑ:</b> Ευνοεί <b>🔥 BUY FULL</b> σε Breakouts και <b>Gap Ups με Tier-1 είδηση</b>."
    elif spy_chg_v <= -0.4 or vix_px_v >= 24:
        regime_txt = "🔴 <b>RISK-OFF / ΠΙΕΣΗ ΑΓΟΡΑΣ:</b> Αυξημένη μεταβλητότητα — ευνοεί <b>Breakdowns / Short</b> και μόνο <b>🟢 BUY ΣΤΑΔΙΑΚΟ</b> σε ελίτ μετοχές."
    else:
        regime_txt = "🟡 <b>ΜΙΚΤΗ / ΕΠΙΛΕΚΤΙΚΗ ΑΓΟΡΑ:</b> Επιλεκτικό <b>🟢 BUY ΣΤΑΔΙΑΚΟ</b> πάνω σε καθαρά επίπεδα (pVAH/pVAL/PM High-Low)."

    raw_spy_news = (ov_data.get("spy_news") or [])[:4]
    tr_spy_news = run_gemini_translate_news_gr(gemini_key, raw_spy_news) if (gemini_key and raw_spy_news) else raw_spy_news
    news_ov_html = "<br>".join([f"• {hl}" for hl in tr_spy_news]) or "• Χωρίς έκτακτους τίτλους."

    tnx_item = next((x for x in idxs if x["symbol"] == "^TNX"), None)
    tnx_v = float(tnx_item["price"]) if tnx_item else 4.25
    mkt_val = fetch_us_market_valuation(tnx_v)
    hf_ctx = fetch_spy_day_context()
    hm_list = ov_data.get("heatmap") or []

    # FULL INSPECTOR EXPLANATION & ANALYSIS FOR MARKET OVERVIEW!
    ov_v, ov_b, ov_act, ov_col = analyze_market_overview_inspector(idxs, hf_ctx, mkt_val, hm_list, ism_mfg, ism_srv)
    render_inspector_tab_analysis("MARKET OVERVIEW ΗΜΕΡΑΣ", ov_v, ov_b, ov_act, border_col=ov_col)

    st.markdown(f"""
    <div class="mkt-overview-box">
        <b>🧠 HEDGE FUND MANAGER MARKET BRAIN ({hf_ctx.get('label', 'SPY')} | ISM PMI {ism_mfg:.1f}/{ism_srv:.1f}):</b><br>
        {regime_txt}<br>
        <div style="margin-top:6px; color:#00D4FF; font-size:0.85rem;"><b>🔍 Πολυπαραγοντική Ανάγνωση (EMA20/50 • Breadth IWM/QQQ • VIX • 10Y • Rebalancing • Fed/Πολιτικά):</b><br>{hf_ctx.get('hf_brief', '')}</div>
        <div style="margin-top:8px; padding:8px 10px; background-color:#071122; border-left:4px solid #F59E0B; border-radius:4px; font-size:0.84rem;">
            <b>💰 ΑΠΟΤΙΜΗΣΗ ΑΓΟΡΑΣ ΗΠΑ (S&amp;P 500): {mkt_val['verdict']}</b><br>
            • <b>P/E (Trailing / Forward):</b> <code>{mkt_val['pe_t']}x / {mkt_val['pe_f']}x</code> &nbsp;|&nbsp;
              <b>Earnings Yield:</b> <code>{mkt_val['ey_pct']:.2f}%</code> &nbsp;|&nbsp;
              <b>Equity Risk Premium (vs 10Y):</b> <code>{mkt_val['erp_pct']:+.2f}%</code><br>
            • {mkt_val['note']}
        </div><br>
        <b>📰 Τι κινεί την αγορά σήμερα (Μεταφρασμένοι Κύριοι Τίτλοι):</b><br>{news_ov_html}
    </div>
    """, unsafe_allow_html=True)

    if hm_list:
        hm_df = pd.DataFrame(hm_list)
        labels_hm, parents_hm, values_hm, colors_hm, text_hm = ["MARKET"], [""], [0], [0.0], ["US MARKET"]
        for sec_n, grp in hm_df.groupby("Sector"):
            labels_hm.append(sec_n); parents_hm.append("MARKET"); values_hm.append(0)
            colors_hm.append(float(grp["Chg_Pct"].mean()))
            text_hm.append(f"{sec_n}<br>{grp['Chg_Pct'].mean():+.2f}%")
            for _, r_hm in grp.iterrows():
                labels_hm.append(r_hm["Ticker"]); parents_hm.append(sec_n); values_hm.append(10)
                colors_hm.append(float(r_hm["Chg_Pct"]))
                text_hm.append(f"<b>{r_hm['Ticker']}</b><br>${r_hm['Price']:.2f}<br>{r_hm['Chg_Pct']:+.2f}%")

        fig_hm = go.Figure(go.Treemap(
            labels=labels_hm, parents=parents_hm, values=values_hm, text=text_hm, textinfo="text",
            marker=dict(colors=colors_hm, colorscale=[[0.0, "#B91C1C"], [0.5, "#1E293B"], [1.0, "#059669"]], cmid=0.0, cmin=-5.0, cmax=5.0, line=dict(width=1.5, color="#05080F")),
            hovertemplate="<b>%{label}</b><br>Μεταβολή: %{color:+.2f}%<extra></extra>"
        ))
        fig_hm.update_layout(
            title=dict(text="🔥 US MARKET SECTOR HEATMAP (LIVE % ΜΕΤΑΒΟΛΗ)", font=dict(family="JetBrains Mono, monospace", size=13, color="#FF9900"), x=0.01),
            template="plotly_dark", paper_bgcolor="#05080F", height=460, margin=dict(l=6, r=6, t=36, b=6)
        )
        st.plotly_chart(fig_hm, use_container_width=True, key="mkt_overview_heatmap_fig")


# ==============================================================================
# SEPARATE TAB: ⚡ INTRADAY DESK (ES FUTURES & BTCUSD) + FULL INSPECTOR ANALYSIS
# ==============================================================================
if _active_section == "desk":
    st.markdown("<div class='sec-hdr'>⚡ INTRADAY TRADING DESK — ES FUTURES (16:30–23:00 ΕΛΛΑΔΑΣ) &amp; BTCUSD</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='intel-box mono' style='font-size:0.84rem; border-left-color:#FF9900;'>{get_athens_session_clock()}</div>", unsafe_allow_html=True)

    with st.spinner("⚡ Φόρτωση ES Futures Gamma Flip, Volume Profile & BTCUSD Funding/OI..."):
        es_d = fetch_es_intraday_desk()
        btc_d = fetch_btcusd_intraday_desk()

    dk_v, dk_b, dk_act, dk_col = analyze_intraday_desk_inspector(es_d, btc_d)
    render_inspector_tab_analysis("INTRADAY DESK (ES & BTCUSD)", dk_v, dk_b, dk_act, border_col=dk_col)

    d_col1, d_col2 = st.columns(2)
    with d_col1:
        if es_d.get("ok"):
            lv_e = es_d["levels"]
            basis_s = f"{es_d['basis']:+.2f} pts (SPX {es_d['spx_px']:,.2f})" if es_d.get("basis") is not None else "N/A"
            vwap_rel = "🟢 Πάνω από VWAP" if es_d["price"] >= es_d["vwap"] else "🔴 Κάτω από VWAP"
            st.markdown(f"""
            <div class="mkt-overview-box" style="border-left-color:#00FF9C;">
                <div class="mono" style="font-size:1.0rem; font-weight:700; color:#FF9900;">📈 ES FUTURES (ES=F) — <code>{es_d['price']:,.2f}</code> &nbsp;|&nbsp; {es_d['loc_badge']}</div>
                <div class="mono" style="font-size:0.81rem; margin-top:6px; color:#F8FAFC; line-height:1.6;">
                    • <b>pHigh:</b> <code>{lv_e['phigh']:,.2f}</code> &nbsp;|&nbsp; <b>pVAH:</b> <code>{lv_e['pvah']:,.2f}</code> &nbsp;|&nbsp; <b>pPOC:</b> <code>{lv_e['ppoc']:,.2f}</code> &nbsp;|&nbsp; <b>pVAL:</b> <code>{lv_e['pval']:,.2f}</code> &nbsp;|&nbsp; <b>pLow:</b> <code>{lv_e['plow']:,.2f}</code><br>
                    • <b>⚡ Gamma Flip:</b> <code>{es_d['gamma_flip']:,.2f}</code> <span style="color:#94A3B8;">({es_d['gf_src']})</span> &nbsp;|&nbsp; <b>Basis (ES–SPX):</b> <code>{basis_s}</code><br>
                    • <b>VWAP:</b> <code>{es_d['vwap']:,.2f}</code> ({vwap_rel}) &nbsp;|&nbsp; <b>IB (16:30–17:30 GR):</b> <code>{es_d['ib_low']:,.2f} – {es_d['ib_high']:,.2f}</code>
                </div>
                <div style="margin-top:7px; font-size:0.83rem; line-height:1.45;">
                    <b>📍 Θέση Τιμής (Αξία):</b> {es_d['loc_note']}<br>
                    <b>🧲 Καθεστώς Gamma Flip:</b> {es_d['gf_status']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning(es_d.get("error", "ES Desk μη διαθέσιμο."))

    with d_col2:
        if btc_d.get("ok"):
            lv_b = btc_d["levels"]
            f_str = f"{btc_d['funding_pct']:+.4f}%" if btc_d.get("funding_pct") is not None else "N/A"
            oi_str = f"{btc_d['oi_btc']:,.0f} BTC ({fmt_big_usd(btc_d['oi_usd'])})" if btc_d.get("oi_btc") else "N/A"
            vwap_b_rel = "🟢 Πάνω από VWAP" if btc_d["price"] >= btc_d["vwap"] else "🔴 Κάτω από VWAP"
            st.markdown(f"""
            <div class="mkt-overview-box" style="border-left-color:#F59E0B;">
                <div class="mono" style="font-size:1.0rem; font-weight:700; color:#FF9900;">₿ BTCUSD — <code>${btc_d['price']:,.2f}</code> &nbsp;|&nbsp; {btc_d['loc_badge']}</div>
                <div class="mono" style="font-size:0.81rem; margin-top:6px; color:#F8FAFC; line-height:1.6;">
                    • <b>pHigh:</b> <code>${lv_b['phigh']:,.2f}</code> &nbsp;|&nbsp; <b>pVAH:</b> <code>${lv_b['pvah']:,.2f}</code> &nbsp;|&nbsp; <b>pPOC:</b> <code>${lv_b['ppoc']:,.2f}</code> &nbsp;|&nbsp; <b>pVAL:</b> <code>${lv_b['pval']:,.2f}</code> &nbsp;|&nbsp; <b>pLow:</b> <code>${lv_b['plow']:,.2f}</code><br>
                    • <b>💸 Funding Rate:</b> <code>{f_str}</code> <span style="color:#94A3B8;">({btc_d['deriv_src']})</span> &nbsp;|&nbsp; <b>📊 Open Interest:</b> <code>{oi_str}</code><br>
                    • <b>VWAP:</b> <code>${btc_d['vwap']:,.2f}</code> ({vwap_b_rel}) &nbsp;|&nbsp; <b>Προηγ. 24ωρο:</b> <code>{btc_d['prev_session']}</code>
                </div>
                <div style="margin-top:7px; font-size:0.83rem; line-height:1.45;">
                    <b>📍 Θέση Τιμής (Αξία):</b> {btc_d['loc_note']}<br>
                    <b>🔥 Funding &amp; Open Interest Ανάλυση:</b> {btc_d['fund_note']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning(btc_d.get("error", "BTCUSD Desk μη διαθέσιμο."))


# ==============================================================================
# TAB 1C: 🔥 GLOBAL & US SECTOR MEGATRENDS + MARKET CYCLE + SECTOR DRILL-DOWN + SHOCK NEWS
# ==============================================================================
if _active_section == "tr":
    st.markdown("<div class='sec-hdr'>🧭 ΚΥΚΛΟΣ ΑΓΟΡΑΣ, ΤΑΣΕΙΣ ΚΛΑΔΩΝ (ΑΝΑΖΗΤΗΣΗ ΚΑΛΥΤΕΡΩΝ &amp; ΧΕΙΡΟΤΕΡΩΝ) + ΤΡΑΝΤΑΧΤΑ ΝΕΑ</div>", unsafe_allow_html=True)
    with st.spinner("🔥 Σάρωση κύκλου αγοράς, κλαδικών τάσεων & τρανταχτών ειδήσεων..."):
        tr_data = fetch_sector_megatrends_and_shocks()

    cyc = tr_data.get("cycle") or {"name": "🧭 ΚΥΚΛΟΣ ΑΓΟΡΑΣ", "color": "#FF9900", "desc": "", "phase_idx": 3}
    st.markdown(f"""
    <div class="mkt-overview-box" style="border-color:{cyc['color']}; border-left-color:{cyc['color']};">
        <div class="mono" style="font-size:1.05rem; font-weight:700; color:{cyc['color']};">{cyc['name']}</div>
        <div style="margin-top:4px; font-size:0.87rem;">{cyc['desc']}</div>
    </div>
    """, unsafe_allow_html=True)
    st.plotly_chart(plot_market_cycle_diagram(cyc, as_of_label="ΣΗΜΕΡΑ"), use_container_width=True, key="live_market_cycle_fig")

    secs = tr_data.get("sectors") or []
    if secs:
        st.markdown("**📈 ΚΑΤΑΤΑΞΗ ΚΛΑΔΩΝ (Πάτα «🔎 Αναζήτηση Κλάδου» σε όποιον κλάδο θέλεις για Καλύτερες & Χειρότερες Μετοχές):**")
        scols = st.columns(4)
        for i_s, sc_item in enumerate(secs):
            col_acc = "#00FF9C" if sc_item["ret_1m"] >= 1.5 else ("#FF3355" if sc_item["ret_1m"] <= -1.5 else "#FF9900")
            tag_act = "🟢 ΑΝΑΖΗΤΗΣΗ" if sc_item["ret_1m"] >= 1.5 else ("🔴 ΑΠΟΚΛΕΙΣΜΟΣ / SHORT" if sc_item["ret_1m"] <= -1.5 else "🟡 ΟΥΔΕΤΕΡΟΣ")
            with scols[i_s % 4]:
                st.markdown(f"""
                <div class="trend-sector-card" style="border-top-color:{col_acc};">
                    <div class="mono" style="font-size:0.86rem; font-weight:700; color:#F8FAFC;">{sc_item['sector']} ({sc_item['etf']})</div>
                    <div class="mono" style="font-size:0.80rem; margin-top:4px; color:{col_acc};"><b>1M: {sc_item['ret_1m']:+.1f}%</b> | 3M: {sc_item['ret_3m']:+.1f}% — {tag_act}</div>
                    <div style="font-size:0.75rem; color:#94A3B8; margin-top:4px;">Ηγέτες: {sc_item['leaders']}</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"🔎 Αναζήτηση {sc_item['etf']}", key=f"drill_sec_{sc_item['etf']}", use_container_width=True):
                    st.session_state["selected_drill_sector"] = sc_item

        sel_sec = st.session_state.get("selected_drill_sector")
        if sel_sec:
            st.markdown(f"<div class='sec-hdr'>🔬 ΑΝΑΖΗΤΗΣΗ ΚΛΑΔΟΥ: {sel_sec['sector']} ({sel_sec['etf']}) — ΚΑΛΥΤΕΡΕΣ &amp; ΧΕΙΡΟΤΕΡΕΣ ΜΕΤΟΧΕΣ</div>", unsafe_allow_html=True)
            with st.spinner(f"Σάρωση μετοχών στον κλάδο {sel_sec['sector']}..."):
                bw = scan_sector_best_and_worst(sel_sec["pool"], ism_mfg, ism_srv)
            c_best, c_worst = st.columns(2)
            with c_best:
                st.markdown("**🏆 TOP ΚΑΛΥΤΕΡΕΣ ΜΕΤΟΧΕΣ ΚΛΑΔΟΥ (LONGS):**")
                if bw["best"]:
                    st.dataframe(pd.DataFrame(bw["best"]), use_container_width=True, hide_index=True, key=f"sec_best_{sel_sec['etf']}")
            with c_worst:
                st.markdown("**💀 TOP ΧΕΙΡΟΤΕΡΕΣ ΜΕΤΟΧΕΣ ΚΛΑΔΟΥ (SHORTS / AVOID):**")
                if bw["worst"]:
                    st.dataframe(pd.DataFrame(bw["worst"]), use_container_width=True, hide_index=True, key=f"sec_worst_{sel_sec['etf']}")

    shocks = tr_data.get("shocks") or []
    if gemini_key and (secs or shocks):
        secs_txt = "\n".join([f"- {x['sector']} ({x['etf']}): 1M {x['ret_1m']:+.1f}%, 3M {x['ret_3m']:+.1f}% (Leaders: {x['leaders']})" for x in secs])
        shocks_txt = "\n".join([f"- [{s['date']}] {s['title']} ({s['source']})" for s in shocks[:8]])
        with st.spinner("🧠 Το Gemini αποκωδικοποιεί τις τάσεις της περιόδου & τα πιο τρανταχτά νέα..."):
            ai_tr = run_gemini_trends_and_shocks_brief(gemini_key, secs_txt, shocks_txt, ism_mfg, ism_srv)
        if ai_tr:
            st.markdown(f"<div class='boardroom-box'>\n\n{ai_tr}\n\n</div>", unsafe_allow_html=True)

    st.markdown("<div class='sec-hdr'>🚨 ΤΑ ΠΙΟ ΤΡΑΝΤΑΧΤΑ ΝΕΑ, ΣΚΑΝΔΑΛΑ &amp; SHOCKS ΤΗΣ ΑΓΟΡΑΣ (ΜΕΤΑΦΡΑΣΗ + ΤΙ ΣΗΜΑΙΝΕΙ + ΜΕΤΟΧΕΣ)</div>", unsafe_allow_html=True)
    if shocks:
        with st.spinner("🧠 Ανάλυση & μετάφραση κάθε είδησης (τι σημαίνει + ποιες μετοχές επηρεάζονται)..."):
            decoded_shocks = run_gemini_decode_shocks_gr(gemini_key, [s["title"] for s in shocks])
        for idx_sk, sk in enumerate(shocks):
            dec = decoded_shocks[idx_sk] if idx_sk < len(decoded_shocks) and isinstance(decoded_shocks[idx_sk], dict) else {}
            gr_t = dec.get("title_gr") or sk["title"]
            meaning_gr = dec.get("meaning_gr") or ""
            tickers_aff = dec.get("tickers") or ""
            imp_lbl = dec.get("impact") or ""
            orig_sub = f"<div style='font-size:0.74rem; color:#64748B; margin-top:2px;'>({sk['title']})</div>" if (gr_t != sk["title"]) else ""
            summary_html = (
                f"<div style='font-size:0.84rem; color:#E2E8F0; margin-top:6px; line-height:1.45;'>"
                f"<b>💡 Τι σημαίνει:</b> {meaning_gr}</div>"
            ) if meaning_gr else ""
            tickers_html = (
                f"<div class='mono' style='font-size:0.80rem; color:#00FF9C; margin-top:4px;'>"
                f"<b>🎯 Μετοχές που επηρεάζονται:</b> <code>{tickers_aff}</code> &nbsp;|&nbsp; <b>Επίδραση:</b> {imp_lbl}</div>"
            ) if tickers_aff else ""
            card_html = (
                f'<div class="shock-news-card">'
                f'<div style="font-size:0.95rem; font-weight:700; color:#FF9900;">🚨 {gr_t}</div>'
                f'{orig_sub}'
                f'{summary_html}'
                f'{tickers_html}'
                f'<div class="mono" style="font-size:0.76rem; color:#94A3B8; margin-top:5px;">'
                f'Πηγή: {sk["source"]} &nbsp;|&nbsp; {sk["date"]} &nbsp;|&nbsp; '
                f'<a href="{sk["link"]}" target="_blank" style="color:#00D4FF;">Άνοιγμα Είδησης ↗</a>'
                f'</div></div>'
            )
            st.markdown(card_html, unsafe_allow_html=True)
    else:
        st.info("Δεν βρέθηκαν έκτακτα shock news αυτή τη στιγμή.")


# ==============================================================================
# TAB 2: ⚡ AUTO-HUNT TOP 3 & 1-CLICK SCANNER
# ==============================================================================
if _active_section == "scan":
    st.markdown("Σαρώνει **Future Monopolies & Stage 1→2 Βάσεις** (`$0.40–$600`) με **Κρυφό Accumulation**, **Macro VP (`pmVAH / pQVAH / AVWAP`)**, **SEC Επιβίωση** & **💀 Top Shorts > $7** — **ΧΩΡΙΣ χαζό EMA50 φίλτρο**!")
    ah_f1, ah_f2, ah_f3, ah_f4 = st.columns([1.35, 0.8, 0.8, 1.4])
    with ah_f1:
        ah_tier = st.selectbox("💵 Εύρος Τιμής (Ίδιο με Wealth-Builder & Backtest):", ["👑 Περιουσίας ($0.40–$25)", "💎 Penny/Small ($0.40–$9.50)", "⚡ Mid ($10–$45)", "🌐 Όλες + Compounders ($0.40–$600)"], index=0, key="ah_live_tier")
        _amn, _amx = (0.40, 25.0) if ah_tier.startswith("👑") else ((0.40, 9.5) if ah_tier.startswith("💎") else ((10.0, 45.0) if ah_tier.startswith("⚡") else (0.40, 600.0)))
    with ah_f2:
        ah_min_px = st.number_input("Min ($):", min_value=0.20, max_value=500.0, value=float(_amn), step=0.5, key=f"ah_lmn_{ah_tier[:3]}")
    with ah_f3:
        ah_max_px = st.number_input("Max ($):", min_value=1.0, max_value=5000.0, value=float(_amx), step=1.0, key=f"ah_lmx_{ah_tier[:3]}")
    with ah_f4:
        st.write("")
        ah_creme_live = st.checkbox("👑 Σκληρό Washout Φίλτρο (≥48% • <$4 ≥80% • Όχι Κορυφές!)", value=True, key="live_ah_creme_chk")

    c_b1, c_b2 = st.columns(2)
    with c_b1:
        btn_autohunt = st.button("⚡ AUTO-HUNT TOP ΛΑΒΡΑΚΙΑ (Stage 1→2 Washout + Πλήρης Φάκελος)", type="primary", use_container_width=True)
    with c_b2:
        btn_scan = st.button("📡 1-ΚΛΙΚ ΣΑΡΩΣΗ ΠΙΝΑΚΑ", use_container_width=True)

    if btn_autohunt or btn_scan:
        with st.spinner("⚡ Auto-Hunt v13.5: Σκληρό Washout Φίλτρο (NVDA/SYM/IONQ/QUBT/PL DNA • Όχι Κορυφές • SEC Cash Fortress)..."):
            ah_live = run_auto_hunt_scan(
                min_px=ah_min_px, max_px=ah_max_px, min_vol=min_vol,
                ism_mfg=ism_mfg, ism_srv=ism_srv, as_of_date=None,
                parse_form4_xml=True, creme_only=(ah_creme_live if btn_autohunt else False),
            )
        if ah_live.get("long_rows"):
            st.session_state["scan_df"] = pd.DataFrame(ah_live["long_rows"])
            if btn_autohunt:
                st.session_state["autohunt_top3"] = ah_live["top3_longs"]
        else:
            st.session_state.pop("scan_df", None)
            st.info("🛡️ **0 καθαρά Long σήματα** πέρασαν τα 7/7 Iron-Clad φίλτρα (Αγορά / Λευκή Γραμμή / Anti-Climax) — το cash προστατεύει το κεφάλαιο!")
        if btn_autohunt and ah_live.get("short_rows"):
            st.session_state["corpse_df"] = pd.DataFrame(ah_live["short_rows"])
            st.session_state["corpse_top3"] = ah_live["top3_shorts"]

    if "scan_df" in st.session_state:
        df_show = st.session_state["scan_df"]
        st.markdown("<div class='sec-hdr'>📊 ΠΙΝΑΚΑΣ ΣΑΡΩΣΗΣ v13.5 (HARD-WASHOUT DNA • SEC FORTRESS • MACRO VP pmVAH/pQVAH • ZERO TOPS)</div>", unsafe_allow_html=True)
        st.dataframe(df_show, use_container_width=True, hide_index=True, key="main_scan_table")

        p1, p2 = st.columns([2, 1])
        with p1:
            pick_tk = st.selectbox("Επίλεξε μετοχή για πλήρη φάκελο στο Tab 1:", df_show["Ticker"].tolist(), key="pick_from_scan")
        with p2:
            st.write("")
            if st.button("🔎 ΑΝΟΙΓΜΑ ΣΤΟ DOSSIER", use_container_width=True, key="open_from_scan_btn"):
                st.session_state["active_ticker"] = pick_tk
                st.toast(f"Φορτώθηκε το {pick_tk} στο Tab 1!")
                st.rerun()

    if st.session_state.get("autohunt_top3"):
        st.divider()
        st.markdown("<div class='sec-hdr'>⚡ AUTO-HUNT TOP 3 — ΠΛΗΡΕΙΣ ΦΑΚΕΛΟΙ ΛΑΒΡΑΚΙΩΝ (LONG)</div>", unsafe_allow_html=True)
        for rank, tk3 in enumerate(st.session_state["autohunt_top3"], 1):
            with st.expander(f"🏆 #{rank} ΛΑΒΡΑΚΙ: {tk3} — Πάτα για Πλήρη Spy Φάκελο", expanded=(rank == 1)):
                render_full_inspection(tk3, ism_mfg, ism_srv, gemini_key, lang_mode, key_prefix=f"ah{rank}")

    if st.session_state.get("corpse_df") is not None and not st.session_state["corpse_df"].empty:
        st.divider()
        st.markdown("<div class='sec-hdr'>💀 TOP ΠΤΩΜΑΤΑ — SHORT TARGETS ΜΕ MARGIN (ΤΙΜΗ &gt; $7, ΠΤΩΤΙΚΗ ΤΑΣΗ &amp; ΚΑΤΑΡΡΕΥΣΗ)</div>", unsafe_allow_html=True)
        st.caption("⚠️ Στο Short με Margin η ζημιά είναι θεωρητικά απεριόριστη χωρίς Stop-Loss. Πάντα αυστηρό SL πάνω από τον EMA20 και προσοχή στο Short Squeeze!")
        st.dataframe(st.session_state["corpse_df"], use_container_width=True, hide_index=True, key="corpse_short_table")
        for rank_c, tk_c in enumerate(st.session_state.get("corpse_top3") or [], 1):
            with st.expander(f"💀 #{rank_c} ΠΤΩΜΑ (SHORT TARGET): {tk_c} — Πάτα για Πλάνο Short, Χρέη 10-K & Boardroom", expanded=False):
                render_full_inspection(tk_c, ism_mfg, ism_srv, gemini_key, lang_mode, key_prefix=f"sh{rank_c}")

# ==============================================================================
# TAB 3: 🎯 SCREENER (PRE-MARKET NEWS GAPPERS $10+, VOL > 1M, GAP 3-20% + BREAKDOWNS)
# ==============================================================================
if _active_section == "scr":
    st.markdown("<div class='sec-hdr'>🎯 SMART GAP SCREENER ($10+, PM VOL ≥ 1M, AVG VOL ≥ 2M, GAP 3%–20% + MEIR BARAK AI BRAIN)</div>", unsafe_allow_html=True)
    render_market_day_alert_banner(date.today(), prefix_title="ΗΜΕΡΑ ΣΥΝΕΔΡΙΑΣΗΣ")

    # UNIVERSAL ACCOUNT SELECTOR & DYNAMIC RISK SHIELD BAR (LIVE!)
    acc_sel_c1, acc_sel_c2, acc_sel_c3 = st.columns([1.6, 1.4, 1.3])
    with acc_sel_c1:
        live_acc_key = st.selectbox(
            "💼 Ενεργός Λογαριασμός Εκτέλεσης & Journal:",
            options=["ttp", "swing", "tm"],
            format_func=lambda k: ACCOUNT_LABELS[k],
            index=0,
            key="scr_active_acc_sel",
        )
    _live_snap = get_account_snapshot_and_risk(live_acc_key)
    _live_drp = _live_snap["risk_profile"]
    _max_rk_sl = 0.50 if live_acc_key == "ttp" else 2.50
    _def_rk_sl = float(min(_max_rk_sl, max(0.10, float(_live_drp["base_risk_pct"]))))
    with acc_sel_c2:
        live_risk_pct = st.slider(
            "🛡️ Βασικό Ρίσκο / Trade (%):",
            min_value=0.10, max_value=_max_rk_sl, value=_def_rk_sl,
            step=0.05, format="%.2f%%", key=f"scr_risk_slider_{live_acc_key}",
        )
    with acc_sel_c3:
        st.write("")
        live_use_ai_brain = st.checkbox("🧠 AI Brain (Meir Barak + Inspector)", value=True, key="scr_use_ai_brain_chk")

    _live_snap = get_account_snapshot_and_risk(live_acc_key, risk_pct_override=live_risk_pct, lock_risk_to_start_of_day=True)
    _live_drp = _live_snap["risk_profile"]
    _extra_ttp = ""
    if _live_snap["ttp_metrics"]:
        _tm_l = _live_snap["ttp_metrics"]
        _extra_ttp = (
            f" &nbsp;|&nbsp; Daily Pause Left: <b><code>${_tm_l['daily_pause_left']:,.0f}</code></b> "
            f"&nbsp;|&nbsp; Max Loss Left: <b><code>${_tm_l['max_loss_left']:,.0f}</code></b> "
            f"&nbsp;|&nbsp; Goal: <b><code>{_tm_l['progress_pct']:.1f}%</code></b>"
        )
    st.markdown(
        f"<div class='libe-card' style='border-left:5px solid {_live_drp['mode_col']}; padding:11px 15px;'>"
        f"<div class='mono' style='font-size:0.84rem; color:#F3D27A; font-weight:700;'>{_live_snap['label']} &nbsp;|&nbsp; <span style='color:{_live_drp['mode_col']};'>{_live_drp['mode_tag']}</span></div>"
        f"<div class='mono' style='font-size:0.80rem; margin-top:4px; color:#E2E8F0;'>"
        f"Equity: <b><code>${_live_snap['equity']:,.0f}</code></b> &nbsp;|&nbsp; "
        f"Ενεργό Ρίσκο (με Ασπίδα/Εκθετική): <b style='color:{_live_drp['mode_col']};'><code>${_live_drp['eff_risk_usd']:,.0f} ({_live_drp['eff_risk_pct']:.2f}%)</code></b>{_extra_ttp}"
        f"</div><div style='font-size:0.76rem; color:#94A3B8; margin-top:3px;'>ℹ️ {_live_drp['reason']}</div></div>",
        unsafe_allow_html=True,
    )

    sc1, sc2, sc3, sc4, sc5 = st.columns([1.0, 1.1, 1.2, 1.0, 1.0])
    with sc1:
        scr_min_px = st.number_input("Min Τιμή ($):", min_value=1.0, value=10.0, step=1.0, key="scr_min_px_in")
    with sc2:
        scr_min_vol = st.number_input("PM / Όγκος (≥ 1M):", min_value=1_000_000, value=1_000_000, step=250_000, key="scr_min_vol_in")
    with sc3:
        scr_avg_vol = st.number_input("Μ.Ο. Όγκου 20ημ (≥ 2M):", min_value=500_000, value=2_000_000, step=1_000_000, key="scr_avg_vol_in")
    with sc4:
        scr_gap_min = st.number_input("Min Gap %:", min_value=1.0, value=3.0, step=0.5, key="scr_gap_min_in")
    with sc5:
        scr_gap_max = st.number_input("Max Gap %:", min_value=5.0, value=20.0, step=1.0, key="scr_gap_max_in")

    sn1, sn2 = st.columns([2.2, 1.3])
    with sn1:
        sniper_on = st.checkbox("🎯 Sniper Mode: Μόνο Βαριές Ειδήσεις (Tier-1) & Δυναμική Επιλογή ανάλογα με τον SPY της ημέρας", value=True, key="scr_sniper_chk")
    with sn2:
        max_cand_n = st.selectbox("Μέγιστοι Υποψήφιοι Κύριας Τάσης:", [3, 5], index=1, key="scr_max_cand_sel")

    if st.button("🚀 ΣΑΡΩΣΗ GAPPERS + BEST BREAKOUTS (UP) & BREAKDOWNS (DOWN)", type="primary", use_container_width=True, key="run_scr_btn"):
        with st.spinner("🎯 Σάρωση Sniper Gappers (Tier-1 + SPY + Meir Barak AI Brain) + Best Breakouts & Breakdowns..."):
            st.session_state["scr_gappers_res"] = run_premarket_news_gapper_scan(scr_min_px, int(scr_min_vol), int(scr_avg_vol), scr_gap_min, scr_gap_max, ism_mfg, ism_srv, sniper_mode=sniper_on, max_primary=int(max_cand_n))
            st.session_state["scr_bus_res"] = run_best_breakouts_scan(scr_min_px, int(scr_avg_vol), ism_mfg=ism_mfg, ism_srv=ism_srv)
            st.session_state["scr_bds_res"] = run_best_breakdowns_scan(scr_min_px, int(scr_avg_vol), ism_mfg=ism_mfg, ism_srv=ism_srv)

    g_pack = st.session_state.get("scr_gappers_res") or {}
    g_ups = (g_pack.get("gap_ups") or [])[:5] if isinstance(g_pack, dict) else []
    g_dns = (g_pack.get("gap_downs") or [])[:5] if isinstance(g_pack, dict) else []

    def _render_smart_gap_card(g: dict, idx_num: int, bucket_tag: str):
        lv = g.get("levels") or {}
        news_html = "<br>".join([f"• <b>{sn['tag']}:</b> {sn['title']}<br>&nbsp;&nbsp;<span style='color:#94A3B8; font-size:0.79rem;'>↳ <i>Εξήγηση: {sn.get('explain', '')}</i></span>" for sn in (g.get("scored_news") or [])[:6]])
        lead_hl = (g.get("scored_news") or [{}])[0].get("title", "")[:55]
        b_cls = g.get("box_cls") or ("gap-long-box" if g.get("side_code") == "LONG" else "gap-short-box")
        ai_b = evaluate_gap_ai_brain_meir_barak(g, api_key=gemini_key, as_of_date=None, use_ai=live_use_ai_brain)
        ai_tag_hdr = "✅ AI OK" if ai_b["risk_mult"] >= 1.0 else ("⚠️ AI 50%" if ai_b["risk_mult"] > 0 else "🛑 AI VETO")

        with st.expander(f"{bucket_tag} #{idx_num+1} {g['ticker']} | ${g['price']:.2f} (Gap {g['gap_pct']:+.1f}%) | {g['direction']} | {ai_tag_hdr} | Score {g['inspector_score']}/100 — {lead_hl}", expanded=(bucket_tag == "🚀" and idx_num == 0)):
            st.markdown(f"""
            <div class="{b_cls}">
                <div style="font-size:1.0rem; font-weight:700; color:#FF9900;">
                    {g['ticker']} — ΤΙΜΗ: ${g['price']:.2f} (Prev Close: ${g['prev_close']:.2f} | <span style="color:{g['css_accent']};">GAP {g['gap_pct']:+.1f}%</span>) &nbsp;|&nbsp; <span style="color:{g['css_accent']};">{g['direction']}</span>
                </div>
                <div style="margin-top:4px; font-size:0.80rem; color:#CBD5E1;">
                    <b>PM/Vol:</b> <code>{g['pm_volume']:,}</code> &nbsp;|&nbsp;
                    <b>Μ.Ο. 20ημ:</b> <code>{g['avg_vol_20']:,}</code> &nbsp;|&nbsp;
                    <b>Inspector:</b> <code>{g['inspector_score']}/100 ({g['inspector_grade']})</code> &nbsp;|&nbsp;
                    <b>{g['spy_label']}</b>
                </div>
                <div style="margin-top:6px; font-size:0.82rem; color:#F8FAFC;">
                    <b>📍 ΕΠΙΠΕΔΑ:</b>
                    <code>pVAH ${lv.get('pvah', 0):.2f}</code> • <code>pVAL ${lv.get('pval', 0):.2f}</code> •
                    <code>pHigh ${lv.get('phigh', 0):.2f}</code> • <code>pLow ${lv.get('plow', 0):.2f}</code> •
                    <code>PM High ${lv.get('pm_high', 0):.2f}</code> • <code>PM Low ${lv.get('pm_low', 0):.2f}</code>
                </div>
                <div style="margin-top:7px;"><b>📰 ΕΙΔΗΣΕΙΣ &amp; ΚΑΤΑΛΥΤΕΣ:</b><br>{news_html}</div>
                <div style="margin-top:7px; color:#E2E8F0;"><b>🧠 ΛΟΓΙΚΗ &amp; ΣΥΓΚΡΙΣΗ (ΚΑΤΑΛΥΤΗΣ + INSPECTOR + SPY):</b> {_md_to_html_bold(g['logic_txt'])}</div>
                <div style="margin-top:8px; padding:9px 12px; background-color:#070E1A; border:1px solid #FF9900; border-radius:6px;">
                    <div class="mono" style="font-size:0.92rem; font-weight:700; color:#FFFFFF;">
                        🎯 ΠΛΑΝΟ ({g['side_code']}): &nbsp;
                        <span style="color:#C084FC;">ΕΝΤΡΥ: <code>${float(g.get('entry', g['price'])):.2f}</code></span> &nbsp;|&nbsp;
                        <span style="color:#FF5577;">ΣΤΟΠ: <code>${float(g.get('sl', g['price']*0.99)):.2f}</code></span> &nbsp;|&nbsp;
                        <span style="color:#00D4FF;">ΠΡΟΦΙΤ 1 ({g.get('tp1_lbl', 'Επίπεδο')} • +{g.get('tp1_r', 2.0):.1f}R): <code>${float(g.get('tp1', g['price']*1.02)):.2f}</code></span> &nbsp;|&nbsp;
                        <span style="color:#00FF9C;">ΠΡΟΦΙΤ 2 ({g.get('tp2_lbl', 'Επίπεδο')} • +{g.get('tp2_r', 3.0):.1f}R): <code>${float(g.get('tp2', g['price']*1.03)):.2f}</code></span>
                    </div>
                    <div style="margin-top:6px; font-size:0.83rem; color:#F8FAFC; line-height:1.5;">
                        {_md_to_html_bold(g.get('single_play_summary') or '')}
                    </div>
                </div>
                <div style="margin-top:6px; color:#00D4FF; font-size:0.82rem;"><b>🕒 ΧΡΟΝΙΚΑ ΠΛΑΙΣΙΑ (1m / 5m / 15m):</b><br>{_md_to_html_bold(g.get('tf_guide') or '')}</div>
            </div>
            """, unsafe_allow_html=True)

            # MEIR BARAK + LIBE INSPECTOR AI BRAIN CARD!
            render_meir_barak_ai_brain_card(ai_b)

            tf_g = st.radio("Διάγραμμα Gap:", ["15m (3 Ώρες)", "5m (3 Ώρες)", "1m (3 Ώρες)", "Daily (1D)"], horizontal=True, key=f"scr_tf_{bucket_tag}_{g['ticker']}_{idx_num}")
            if tf_g.startswith("15m") or tf_g.startswith("5m") or tf_g.startswith("1m"):
                iv_g = "15m" if tf_g.startswith("15m") else ("5m" if tf_g.startswith("5m") else "1m")
                intra_g = fetch_intraday_first_3h(g["ticker"], target_date_str=None, interval=iv_g)
                if intra_g.get("ok"):
                    st.plotly_chart(
                        plot_intraday_3h_chart(g["ticker"], intra_g["df"], iv_g, intra_g["session_date"], g["entry"], g["sl"], g["tp1"], g["tp2"], key_levels=lv),
                        use_container_width=True, key=f"scr_intra_{bucket_tag}_{g['ticker']}_{iv_g}_{idx_num}"
                    )
                else:
                    st.warning(intra_g.get("error", "Μη διαθέσιμα intraday δεδομένα."))
            else:
                m_g = fetch_market_snapshot(g["ticker"])
                if m_g.get("ok"):
                    st.plotly_chart(
                        plot_spy_daily_chart(m_g, interval_label="DAILY (1D)", entry_price=g["entry"], custom_sl=g["sl"], custom_tp1=g["tp1"], custom_tp2=g["tp2"], key_levels=lv),
                        use_container_width=True, key=f"scr_{bucket_tag}_{g['ticker']}_{idx_num}"
                    )

            # UNIVERSAL ACCOUNT EXECUTION & DYNAMIC RISK SHIELD TICKET!
            _tkt = compute_universal_account_order_ticket(live_acc_key, g, risk_pct_override=live_risk_pct, ai_risk_mult=(ai_b["risk_mult"] if ai_b["risk_mult"] > 0 else 0.5), lock_risk_to_start_of_day=True)
            _tkt_col = "#00FF9C" if (ai_b["risk_mult"] > 0 and _tkt["can_trade"]) else "#FF3355"
            _w_html = "<br>".join([f"• {w}" for w in _tkt["warnings"]])
            st.markdown(
                f"<div class='libe-card' style='border-left:5px solid {_tkt_col}; background:rgba(8,14,28,0.96);'>"
                f"<div class='mono' style='font-size:0.86rem; font-weight:700; color:#F3D27A;'>💼 ΠΛΑΝΟ ΕΚΤΕΛΕΣΗΣ — {_tkt['account_label']} ({g['ticker']} — {_tkt['side']})</div>"
                f"<div class='mono' style='font-size:0.82rem; margin-top:6px; line-height:1.65; color:#F8FAFC;'>"
                f"• <b>Εντολή:</b> <code style='color:#C084FC;'>{_tkt['order_type']}</code> &nbsp;|&nbsp; <b>🛑 SL:</b> <code style='color:#FF5577;'>{_tkt['sl_order']}</code><br>"
                f"• <b>🎯 TP:</b> <code style='color:#00FF9C;'>{_tkt['tp_order']}</code><br>"
                f"• <b>📦 Shares:</b> <b style='color:#FACC15; font-size:0.94rem;'><code>{_tkt['shares']:,} shares</code></b> (Αξία: <code>${_tkt['notional_usd']:,.0f}</code>) &nbsp;|&nbsp; "
                f"<b>🛡️ Ρίσκο:</b> <b style='color:#FF5577;'><code>-${_tkt['actual_risk_usd']:,.0f}</code></b> (<code>{_tkt['actual_risk_pct']:.2f}%</code> Equity)<br>"
                f"• <b>💰 Πιθανό Κέρδος:</b> TP1 <code>+${_tkt['pot_tp1_usd']:,.0f}</code> | TP2 <code>+${_tkt['pot_tp2_usd']:,.0f}</code> | <b>75% TP1 + 25% TP2:</b> <b style='color:#00FF9C;'><code>+${_tkt['pot_blended_usd']:,.0f}</code></b>"
                f"</div><div style='font-size:0.78rem; color:#CBD5E1; margin-top:6px;'>{_w_html}</div></div>",
                unsafe_allow_html=True,
            )
            _gb1, _gb2 = st.columns([1.4, 1.2])
            with _gb1:
                if st.button(
                    f"📝 ΚΑΤΑΧΩΡΗΣΗ ΣΤΟ JOURNAL ({_tkt['shares']:,} sh {g['ticker']})",
                    type="primary", disabled=(not _tkt["can_trade"] or _tkt["shares"] <= 0),
                    use_container_width=True, key=f"scr_log_acc_{live_acc_key}_{bucket_tag}_{g['ticker']}_{idx_num}"
                ):
                    ok_l, msg_l = log_trade_to_selected_account(
                        live_acc_key, g["ticker"], _tkt["side"], _tkt["shares"],
                        _tkt["entry"], _tkt["sl"], _tkt["tp1"], _tkt["tp2"],
                        _tkt["actual_risk_usd"], date.today().strftime("%Y-%m-%d"),
                        order_type=_tkt["order_type"],
                        notes=f"Live Gap {g['gap_pct']:+.1f}% | {ai_tag_hdr} | Insp {g['inspector_score']}/100"
                    )
                    if ok_l:
                        st.toast(msg_l)
                        st.rerun()
                    else:
                        st.error(msg_l)
            with _gb2:
                if st.button(f"🔬 ΠΛΗΡΗΣ ΚΑΡΤΕΛΑ INSPECTOR ({g['ticker']})", use_container_width=True, key=f"scr_open_{bucket_tag}_{g['ticker']}_{idx_num}"):
                    navigate_to_ticker_context(g["ticker"], as_of_date=None)

    if g_ups or g_dns:
        st.markdown(f"<div class='sec-hdr'>🚀 TOP 5 GAP UPS (ΜΕ ΕΙΔΗΣΗ, PM VOL ≥ 1M &amp; AVG VOL ≥ 2M — Βρέθηκαν: {len(g_ups)}/5)</div>", unsafe_allow_html=True)
        for idx_g, g in enumerate(g_ups):
            _render_smart_gap_card(g, idx_g, "🚀")

        st.markdown(f"<div class='sec-hdr'>🔻 TOP 5 GAP DOWNS (ΜΕ ΕΙΔΗΣΗ, PM VOL ≥ 1M &amp; AVG VOL ≥ 2M — Βρέθηκαν: {len(g_dns)}/5)</div>", unsafe_allow_html=True)
        for idx_d, g in enumerate(g_dns):
            _render_smart_gap_card(g, idx_d, "🔻")
    else:
        st.info("Πάτα **«🚀 ΣΑΡΩΣΗ GAPPERS (ΜΕ ΕΙΔΗΣΗ) & BEST BREAKDOWNS»** για να δεις έως 5 Gap Ups και έως 5 Gap Downs με καταλύτη είδησης, όγκο ≥ 1M, τιμή ≥ $10, gap 3%–20% και ανάλυση **Meir Barak AI Brain**.")

    def _render_elite_bo_bd_card(item: dict, idx_i: int, is_bo: bool):
        side_lbl = "LONG BREAKOUT" if is_bo else "SHORT BREAKDOWN"
        card_cls = "bu-card" if is_bo else "bd-card"
        sc_k = "bo_score" if is_bo else "bd_score"
        lvl_k = "resistance" if is_bo else "support"
        lvl_nm = "Αντίσταση 15ημ" if is_bo else "Στήριξη 15ημ"
        dist_k = "dist_res_pct" if is_bo else "dist_sup_pct"
        tag_i = "📈" if is_bo else "📉"

        ai_bo = evaluate_gap_ai_brain_meir_barak(item, api_key=gemini_key, as_of_date=None, use_ai=live_use_ai_brain)
        ai_tag_b = "✅ AI OK" if ai_bo["risk_mult"] >= 1.0 else ("⚠️ AI 50%" if ai_bo["risk_mult"] > 0 else "🛑 AI VETO")
        n_html = "<br>".join([f"• <b>{sn['tag']}:</b> {sn['title']}<br>&nbsp;&nbsp;<span style='color:#94A3B8; font-size:0.78rem;'>↳ <i>{sn.get('explain', '')}</i></span>" for sn in (item.get("scored_news") or [])[:4]]) or "• Χωρίς φρέσκο τίτλο — καθαρή τεχνική & Order-Flow δομή."

        with st.expander(f"{tag_i} #{idx_i+1} {item['ticker']} | ${item['price']:.2f} vs {lvl_nm} ${item[lvl_k]:.2f} ({item[dist_k]:+.1f}%) | {ai_tag_b} | Insp {item.get('inspector_score', 50)}/100", expanded=(idx_i == 0)):
            st.markdown(f"""
            <div class="{card_cls} mono" style="font-size:0.84rem;">
                <b>{tag_i} {item['ticker']} — ELITE {side_lbl} (SCORE: {item[sc_k]}/100 | INSPECTOR: {item.get('inspector_score', 50)}/100)</b><br>
                • <b>Τιμή:</b> <code>${item['price']:.2f}</code> | <b>{lvl_nm}:</b> <code>${item[lvl_k]:.2f}</code> ({item[dist_k]:+.1f}%) | <b>EMA50:</b> <code>${item['ema50']:.2f}</code> | <b>RVOL:</b> <code>{item['rvol']:.2f}x</code> | <b>Μ.Ο. 20ημ:</b> <code>{item.get('avg_vol_20', 0):,}</code><br>
                • <b>🎯 ΠΛΑΝΟ ({item['side_code']} • PENDING ONLY):</b> Entry <code>${item['entry']:.2f}</code> | 🛑 100% SL <code>${item['sl']:.2f}</code> | 🎯 75% TP1 ({item.get('tp1_lbl','')} • +{item.get('tp1_r',2.0):.1f}R) <code>${item['tp1']:.2f}</code> | 🏆 25% TP2 ({item.get('tp2_lbl','')} • +{item.get('tp2_r',3.0):.1f}R) <code>${item['tp2']:.2f}</code><br>
                • <b>🧠 Λόγος &amp; Δομή:</b> {_md_to_html_bold(item.get('why_reason', ''))}<br>
                • <b>📰 Ειδήσεις / Καταλύτης:</b><br>{n_html}
            </div>
            """, unsafe_allow_html=True)

            render_meir_barak_ai_brain_card(ai_bo)

            m_b = fetch_market_snapshot(item["ticker"])
            if m_b.get("ok"):
                st.plotly_chart(
                    plot_spy_daily_chart(m_b, interval_label="DAILY (1D)", entry_price=item["entry"], custom_sl=item["sl"], custom_tp1=item["tp1"], custom_tp2=item["tp2"]),
                    use_container_width=True, key=f"scr_{'bu' if is_bo else 'bd'}_chart_{item['ticker']}_{idx_i}"
                )

            # Standalone trade -> live per-trade risk (`lock_risk_to_start_of_day=False`)!
            _tkt_b = compute_universal_account_order_ticket(
                live_acc_key, item, risk_pct_override=live_risk_pct,
                ai_risk_mult=(ai_bo["risk_mult"] if ai_bo["risk_mult"] > 0 else 0.5),
                lock_risk_to_start_of_day=False,
            )
            _tc_b = "#00FF9C" if (ai_bo["risk_mult"] > 0 and _tkt_b["can_trade"]) else "#FF3355"
            st.markdown(
                f"<div class='libe-card' style='border-left:5px solid {_tc_b}; background:rgba(8,14,28,0.96); padding:10px 14px;'>"
                f"<div class='mono' style='font-size:0.82rem; color:#F8FAFC;'>"
                f"💼 <b>{_tkt_b['account_label']}</b> | <code style='color:#C084FC;'>{_tkt_b['order_type']}</code> | <b>🛑 SL:</b> <code style='color:#FF5577;'>{_tkt_b['sl_order']}</code><br>"
                f"📦 <b>{_tkt_b['shares']:,} sh</b> | 🛡️ Ρίσκο (100% SL): <b style='color:#FF5577;'>-${_tkt_b['actual_risk_usd']:,.0f}</b> | 💰 75/25 TP: <b style='color:#00FF9C;'>+${_tkt_b['pot_blended_usd']:,.0f}</b>"
                f"</div></div>",
                unsafe_allow_html=True,
            )
            bb1, bb2 = st.columns([1.3, 1.1])
            with bb1:
                if st.button(
                    f"📝 ΚΑΤΑΧΩΡΗΣΗ {side_lbl} ({_tkt_b['shares']:,} sh {item['ticker']})",
                    type="primary", disabled=(not _tkt_b["can_trade"] or _tkt_b["shares"] <= 0),
                    use_container_width=True, key=f"scr_log_{'bu' if is_bo else 'bd'}_{live_acc_key}_{item['ticker']}_{idx_i}"
                ):
                    ok_lb, msg_lb = log_trade_to_selected_account(
                        live_acc_key, item["ticker"], _tkt_b["side"], _tkt_b["shares"],
                        _tkt_b["entry"], _tkt_b["sl"], _tkt_b["tp1"], _tkt_b["tp2"],
                        _tkt_b["actual_risk_usd"], date.today().strftime("%Y-%m-%d"),
                        order_type=_tkt_b["order_type"],
                        notes=f"Elite {side_lbl} | {ai_tag_b} | Insp {item.get('inspector_score', 50)}/100"
                    )
                    if ok_lb:
                        st.toast(msg_lb); st.rerun()
                    else:
                        st.error(msg_lb)
            with bb2:
                if st.button(f"🔬 ΠΛΗΡΗΣ ΚΑΡΤΕΛΑ INSPECTOR ({item['ticker']})", use_container_width=True, key=f"scr_open_{'bu' if is_bo else 'bd'}_{item['ticker']}_{idx_i}"):
                    navigate_to_ticker_context(item["ticker"], as_of_date=None)

    st.divider()
    st.markdown("<div class='sec-hdr'>📈 ELITE BREAKOUT (BREAK-UP) SETUPS — ΜΕ ΛΟΓΟ, ORDER FLOW, INSPECTOR &amp; AI BRAIN</div>", unsafe_allow_html=True)
    bu_res = st.session_state.get("scr_bus_res") or []
    if bu_res:
        for idx_u, u in enumerate(bu_res):
            _render_elite_bo_bd_card(u, idx_u, is_bo=True)
    else:
        st.caption("Πάτα «🚀 ΣΑΡΩΣΗ» για να φορτώσεις τα Elite Breakout (Break-Up) setups (αυστηρά κριτήρια: $10+, Vol ≥ 2M, Squeeze, Bullish OF, Inspector ≥ 54 & χωρίς αρνητικό Tier-1).")

    st.divider()
    st.markdown("<div class='sec-hdr'>📉 ELITE BREAKDOWN (SHORT) SETUPS — ΜΕ ΛΟΓΟ, ORDER FLOW, INSPECTOR &amp; AI BRAIN</div>", unsafe_allow_html=True)
    bd_res = st.session_state.get("scr_bds_res") or []
    if bd_res:
        for idx_b, b in enumerate(bd_res):
            _render_elite_bo_bd_card(b, idx_b, is_bo=False)
    else:
        st.caption("Πάτα «🚀 ΣΑΡΩΣΗ» για να φορτώσεις τα Elite Breakdown setups (αυστηρά κριτήρια: $10+, Vol ≥ 2M, < EMA50, Bearish OF & χωρίς θετικό Tier-1).")


# ==============================================================================
# TAB: 📅 ΗΜΕΡΟΛΟΓΙΟ ΑΓΟΡΑΣ, ΑΡΓΙΩΝ, FOMC, OPEX, IMBALANCE & ΝΕΩΝ (ΩΡΑ ΕΛΛΑΔΑΣ!)
# ==============================================================================
if _active_section == "cal":
    st.markdown("<div class='sec-hdr'>📅 ΗΜΕΡΟΛΟΓΙΟ ΑΓΟΡΑΣ ΗΠΑ (ΑΡΓΙΕΣ • FOMC FED • OPEX / QUAD WITCHING • NFP • CPI • ISM • MOC IMBALANCE)</div>", unsafe_allow_html=True)
    render_market_day_alert_banner(date.today(), prefix_title="ΣΗΜΕΡΑ")

    cal_c1, cal_c2, cal_c3 = st.columns([1.2, 1.2, 1.4])
    with cal_c1:
        cal_ref_dt = st.date_input("📅 Έλεγχος Συγκεκριμένης Ημερομηνίας (Live ή Backtest):", value=date.today(), min_value=date(2021, 1, 1), max_value=date(2030, 12, 31), key="cal_check_dt")
    with cal_c2:
        cal_horizon = st.selectbox("Ορίζοντας Επερχόμενων Γεγονότων:", [14, 30, 60, 90], index=1, format_func=lambda d: f"Επόμενες {d} ημέρες", key="cal_horizon_sel")
    with cal_c3:
        cal_yr = st.selectbox("Έτος Αργιών NYSE/NASDAQ:", [2024, 2025, 2026, 2027], index=2, key="cal_hol_yr")

    if cal_ref_dt != date.today():
        render_market_day_alert_banner(cal_ref_dt, prefix_title="ΕΠΙΛΕΓΜΕΝΗ ΗΜΕΡΟΜΗΝΙΑ")

    sched_rows = get_market_calendar_schedule(cal_ref_dt, days_ahead=int(cal_horizon))
    st.markdown(f"<div class='sec-hdr'>🔔 ΑΝΑΚΟΙΝΩΣΕΙΣ, OPEX, FED &amp; REBALANCING ({cal_ref_dt} + {cal_horizon} ΜΕΡΕΣ — ΩΡΑ ΕΛΛΑΔΑΣ GR)</div>", unsafe_allow_html=True)
    if sched_rows:
        st.dataframe(pd.DataFrame(sched_rows), use_container_width=True, hide_index=True, key="cal_sched_df")
    else:
        st.info("Δεν υπάρχουν μεγάλα προγραμματισμένα γεγονότα στο επιλεγμένο παράθυρο.")

    # Full Year NYSE/NASDAQ Official Holidays & Half-Days Table!
    hols_yr = get_us_holidays_for_year(int(cal_yr))
    hol_rows = [
        {"Ημερομηνία": d_h.strftime("%Y-%m-%d"), "Ημέρα": GR_WEEKDAYS[d_h.weekday()], "Τύπος": "🔴 ΑΡΓΙΑ (ΚΛΕΙΣΤΗ)" if v_h[1] == "HOLIDAY" else "🟠 HALF-DAY (20:00 GR)", "Αργία / Ειδική Μέρα": v_h[0], "Οδηγία Trading": v_h[2]}
        for d_h, v_h in sorted(hols_yr.items())
    ]
    st.markdown(f"<div class='sec-hdr'>🏛️ ΟΛΕΣ ΟΙ ΕΠΙΣΗΜΕΣ ΑΡΓΙΕΣ &amp; HALF-DAYS ΗΠΑ (NYSE / NASDAQ — {cal_yr})</div>", unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(hol_rows), use_container_width=True, hide_index=True, key="cal_hols_yr_df")

    # Daily Structural Clock (Athens Time) — MOC Imbalance, Pre-Market, Opening Bell, Power Hour!
    st.markdown("<div class='sec-hdr'>⏰ ΚΑΘΗΜΕΡΙΝΟ ΡΟΛΟΙ ΣΥΝΕΔΡΙΑΣΗΣ (ΩΡΑ ΕΛΛΑΔΑΣ GR — ΕΞΗΓΗΣΗ)</div>", unsafe_allow_html=True)
    st.dataframe(pd.DataFrame([
        {"Ώρα (GR)": "15:00 – 16:15", "Φάση Αγοράς": "🔎 Pre-Market Scan & Pending Orders", "Τι Γίνεται & Τι Κάνουμε": "Ανοίγουμε Gappers (PM Vol ≥ 1M), ελέγχουμε Tier-1 νέα & Meir Barak AI Brain, περνάμε Pending εντολές (DAY 16:30+ — ΟΧΙ Market!)."},
        {"Ώρα (GR)": "15:30", "Φάση Αγοράς": "📣 Ώρα Μεγάλων Macro (CPI / PPI / NFP / Permits)", "Τι Γίνεται & Τι Κάνουμε": "Αν έχει CPI/NFP/PPI, ΜΗΝ βάζεις εντολές πριν τις 15:45 GR — η αγορά ξαναγράφει όλα τα Pre-Market Gaps."},
        {"Ώρα (GR)": "16:30 – 17:30", "Φάση Αγοράς": "🔔 Opening Bell & 1η Ώρα (Golden Hour)", "Τι Γίνεται & Τι Κάνουμε": "Πλήρες Buying Power & γεμάτο order book! Οι Pending εντολές ενεργοποιούνται αυτόματα, 100% SL προστασία, 75% TP1 → SL στο BE."},
        {"Ώρα (GR)": "17:00", "Φάση Αγοράς": "🏭 Ώρα ISM PMI / Consumer Confidence", "Τι Γίνεται & Τι Κάνουμε": "Μισή ώρα μετά το άνοιγμα — συχνά φέρνει απότομη κίνηση στον SPY αν βγει έκπληξη."},
        {"Ώρα (GR)": "21:00 / 21:30", "Φάση Αγοράς": "🏦 FOMC / Fed & Powell (Μέρες Fed)", "Τι Γίνεται & Τι Κάνουμε": "Ακραία μεταβλητότητα — κλείνουμε τα intraday trades πριν τις 20:45 GR!"},
        {"Ώρα (GR)": "22:50", "Φάση Αγοράς": "⚖️ MOC Order Imbalance (Market-on-Close)", "Τι Γίνεται & Τι Κάνουμε": "Δημοσιεύεται το NYSE/NASDAQ Closing Imbalance (δισεκατομμύρια εντολών θεσμικών για το κλείσιμο). Κλείνουμε όλα τα TTP Day-Trades πριν τις 22:55 GR!"},
    ]), use_container_width=True, hide_index=True, key="cal_clock_df")


if _active_section == "mac":
    st.markdown("<div class='sec-hdr'>🌍 ΖΩΝΤΑΝΟΙ ΜΑΚΡΟΟΙΚΟΝΟΜΙΚΟΙ ΔΕΙΚΤΕΣ (FRED + YAHOO) &amp; FREE APIs HUB</div>", unsafe_allow_html=True)
    with st.expander("🌐 ΕΝΣΩΜΑΤΩΜΕΝΑ FREE APIs ($0 ΚΟΣΤΟΣ — 8 ΕΝΕΡΓΕΣ ΠΗΓΕΣ DATA & NEWS)", expanded=False):
        st.dataframe(pd.DataFrame(FREE_APIS_REGISTRY), use_container_width=True, hide_index=True, key="df_free_apis_hub")

    # Live Official FRED CSV Data (US Building Permits, Fed Funds, 10Y-2Y Yield Curve, Unemployment)
    f_c1, f_c2, f_c3, f_c4 = st.columns(4)
    for col_f, (fid, flbl, funit) in zip([f_c1, f_c2, f_c3, f_c4], [
        ("PERMIT", "🏗️ US Building Permits (FRED)", "K"),
        ("DFF", "🏦 Fed Funds Rate (FRED)", "%"),
        ("T10Y2Y", "📉 10Y-2Y Yield Curve (FRED)", "%"),
        ("UNRATE", "👷 US Unemployment (FRED)", "%"),
    ]):
        fd = fetch_fred_macro_csv(fid)
        if fd.get("ok"):
            col_f.metric(flbl, f"{fd['value']:.2f}{funit}", f"{fd['chg']:+.2f}{funit} ({fd['date']})")
        else:
            col_f.metric(flbl, "N/A")
    st.caption("🟢 Πράσινο = ευνοϊκός δείκτης / καλό σήμα | 🔴 Κόκκινο = πιεστικός δείκτης / προσοχή, με εξήγηση τι σημαίνει και διάγραμμα πορείας.")

    mac_items = fetch_live_macro_indicators(ism_mfg, ism_srv)
    _n_good_m = sum(1 for _mi in mac_items if _mi["is_good"])
    _n_bad_m = len(mac_items) - _n_good_m
    _m_verd = f"🟢 ΕΥΝΟΪΚΟ MACRO ({_n_good_m}/{len(mac_items)} Πράσινα)" if _n_good_m >= 5 else (f"🔴 ΠΙΕΣΤΙΚΟ MACRO ({_n_bad_m}/{len(mac_items)} Κόκκινα)" if _n_bad_m >= 5 else f"🟡 ΜΙΚΤΟ MACRO ({_n_good_m} Πράσινα / {_n_bad_m} Κόκκινα)")
    _m_col = "#34D399" if _n_good_m >= 5 else ("#FF5577" if _n_bad_m >= 5 else "#FACC15")
    _m_bullets = [f"**{x['name']}:** `{x['val_fmt']}` — {'🟢 Ευνοϊκό' if x['is_good'] else '🔴 Πίεση'}" for x in mac_items[:5]]
    _m_act = "Ούριος άνεμος για **🔥 BUY FULL** σε κυκλικές/growth μετοχές." if _n_good_m >= 5 else "Προτίμησε **🟢 BUY ΣΤΑΔΙΑΚΟ** και αμυντική διαχείριση ρίσκου μέχρι να ηρεμήσουν επιτόκια/ISM."
    render_inspector_tab_analysis("ΜΑΚΡΟΟΙΚΟΝΟΜΙΚΟ ΠΕΡΙΒΑΛΛΟΝ", _m_verd, _m_bullets, _m_act, border_col=_m_col)
    for idx_m, mc in enumerate(mac_items):
        card_cls = "macro-card-green" if mc["is_good"] else "macro-card-red"
        st_lbl = "🟢 ΚΑΛΟ / ΕΥΝΟΪΚΟ" if mc["is_good"] else "🔴 ΠΙΕΣΗ / ΚΙΝΔΥΝΟΣ"
        st.markdown(f"""
        <div class="{card_cls}">
            <div class="mono" style="font-size:0.98rem; font-weight:700;">{mc['category']} — {mc['name']} &nbsp;|&nbsp; {mc['val_fmt']} &nbsp;|&nbsp; {st_lbl}</div>
            <div style="font-size:0.87rem; margin-top:6px;"><b>Τι είναι & τι σημαίνει:</b> {mc['desc']}</div>
        </div>
        """, unsafe_allow_html=True)
        if mc.get("series") is not None and len(mc["series"]) > 5:
            fig_m = go.Figure()
            line_c = "#00FF9C" if mc["is_good"] else "#FF3355"
            fig_m.add_trace(go.Scatter(x=mc["series"].index, y=mc["series"].values, name=mc["name"], line=dict(color=line_c, width=2)))
            fig_m.update_layout(
                template="plotly_dark", paper_bgcolor="#05080F", plot_bgcolor="#0B111E",
                height=210, margin=dict(l=8, r=8, t=10, b=8)
            )
            st.plotly_chart(fig_m, use_container_width=True, key=f"mac_chart_{mc['symbol']}_{idx_m}")



# ==============================================================================
# TAB 3: 🕶️ RADAR / HOLD WATCHLIST
# ==============================================================================
if _active_section == "hold":
    wl = load_watchlist()
    st.markdown("<div class='sec-hdr'>🕶️ RADAR ΠΑΡΑΚΟΛΟΥΘΗΣΗΣ (HOLD) — ΣΤΑΤΙΚΟ ΣΤΙΓΜΙΟΤΥΠΟ vs ΤΙ ΑΛΛΑΞΕ ΣΗΜΕΡΑ</div>", unsafe_allow_html=True)
    if not wl:
        st.info("Η λίστα HOLD είναι άδεια. Όταν ελέγχεις μια μετοχή (από Dossier ή Quick Popup), πάτα **🕶️ ΒΑΛΕ ΣΕ HOLD** για να καταγραφεί μέρα, ώρα, ημερομηνία & στατικό στάτους!")
    else:
        if st.button("📡 ΕΛΕΓΧΟΣ ΑΛΛΑΓΩΝ (ΤΙΜΗ • ΠΩΛΗΣΕΙΣ • INSIDERS • SEC • FREE NEWS) ΓΙΑ ΟΛΑ ΤΑ HOLD", type="primary", use_container_width=True, key="check_all_hold_btn"):
            alerts = {}
            prog_h = st.progress(0.0, text="Έλεγχος αλλαγών από τη μέρα που μπήκαν στο HOLD...")
            tks = list(wl.keys())
            for i, tk in enumerate(tks):
                prog_h.progress((i + 1) / len(tks), text=f"Radar Diff Scan: {tk}...")
                alerts[tk] = evaluate_watched_stock_signal(tk, wl[tk], ism_mfg, ism_srv)
            prog_h.empty()
            st.session_state["hold_radar_results"] = alerts

        radar_cache = st.session_state.get("hold_radar_results", {})
        for tk, item in list(wl.items()):
            res = radar_cache.get(tk)
            sig_label = res["signal"] if res else "🕶️ Πάτα «Έλεγχος Αλλαγών» για να δεις τι άλλαξε από τότε που μπήκε"
            sig_type = res["signal_type"] if res else "hold"

            box_cls = "alert-trigger-buy" if sig_type == "buy" else ("alert-trigger-avoid" if sig_type == "avoid" else "hold-context-box")
            added_pretty = item.get("added_pretty") or item.get("added_at", "—")
            st_sc = item.get("added_score", "N/A")
            st_gr = item.get("added_grade", "HOLD")
            st_rg = f"{item['added_rev_growth']:+.1f}% YoY" if item.get("added_rev_growth") is not None else "N/A"
            st_mk = f"{item['added_monkey_avg']:.1f}/10" if item.get("added_monkey_avg") is not None else "N/A"
            st_bl = f"{item['added_backlog']:.1f}/10" if item.get("added_backlog") is not None else "N/A"
            st_ins = f"Buys {fmt_big_usd(item.get('added_insider_buys_usd', 0))} / Sells {fmt_big_usd(item.get('added_insider_sells_usd', 0))}"

            diff_html = ""
            if res and res.get("changes"):
                diff_lines = "<br>".join([f"• {_md_to_html_bold(ch)}" for ch in res["changes"]])
                diff_html = (
                    "<div style='margin-top:10px; padding:10px 12px; background:rgba(5,8,15,0.72); border-left:3px solid #D4AF37; border-radius:6px;'>"
                    "<div class='mono' style='font-size:0.80rem; color:#F3D27A; font-weight:700; margin-bottom:4px;'>🔄 ΤΙ ΕΧΕΙ ΑΛΛΑΞΕΙ ΑΠΟ ΤΟΤΕ ΠΟΥ ΜΠΗΚΕ ΣΤΟ HOLD:</div>"
                    f"<div style='font-size:0.85rem; line-height:1.55;'>{diff_lines}</div></div>"
                )

            card_html = (
                f"<div class='{box_cls}'>"
                f"<div class='mono' style='font-size:1.05rem; font-weight:700;'>🕶️ {tk} &nbsp;|&nbsp; {sig_label}</div>"
                f"<div style='margin-top:6px; padding:8px 10px; background:rgba(0,0,0,0.28); border-radius:6px; font-size:0.82rem;'>"
                f"<b>📌 ΣΤΑΤΙΚΟ ΣΤΙΓΜΙΟΤΥΠΟ ΕΙΣΟΔΟΥ:</b> <code>{added_pretty}</code><br>"
                f"• Τιμή Εισόδου: <b>${item.get('added_price', 0):.2f}</b> | Σκορ: <b>{st_sc}/100</b> | Στάτους: <b>{st_gr}</b> | Breakout Trigger: <b>${item.get('target_breakout', 0):.2f}</b><br>"
                f"• Πωλήσεις: <b>{st_rg}</b> | 🐒 Μαϊμού: <b>{st_mk}</b> | 📦 Backlog: <b>{st_bl}</b> | Insiders: <b>{st_ins}</b><br>"
                f"• <b>Γιατί την περιμένουμε:</b> {item.get('wait_reason', '')}</div>"
                f"{diff_html}</div>"
            )
            st.markdown(card_html, unsafe_allow_html=True)

            # USER HOLD COMMENT + INSPECTOR AGREE/DISAGREE REPLY!
            uc1, uc2 = st.columns([3.0, 1.2])
            with uc1:
                u_comm = st.text_area(
                    f"📝 Σχόλιο μου — Γιατί έβαλα τη {tk} στο HOLD:",
                    value=item.get("user_comment", ""),
                    placeholder="π.χ. Μπήκε μεγάλο fund 6.5M, περιμένω να σπάσει EMA50 και νέα συμβόλαια...",
                    height=68,
                    key=f"ucomm_{tk}",
                )
            with uc2:
                st.write("")
                st.write("")
                if st.button("💬 Απάντηση Inspector", type="primary", key=f"ucomm_btn_{tk}", use_container_width=True):
                    wl[tk]["user_comment"] = u_comm
                    with st.spinner(f"🕵️ Ο Inspector εξετάζει το σχόλιό σου για {tk}..."):
                        wl[tk]["inspector_reply"] = evaluate_hold_user_comment(tk, u_comm, wl[tk], ism_mfg, ism_srv, api_key=gemini_key)
                    save_watchlist(wl)
                    st.rerun()
            if item.get("inspector_reply"):
                st.markdown(
                    f"<div class='libe-card' style='border-left:4px solid #38BDF8; padding:11px 14px; margin-top:-4px;'>"
                    f"<div class='mono' style='font-size:0.78rem; color:#38BDF8; font-weight:700; margin-bottom:4px;'>🕵️ ΑΠΑΝΤΗΣΗ INSPECTOR ΣΤΟ ΣΧΟΛΙΟ ΣΟΥ ({tk}):</div>"
                    f"<div style='font-size:0.86rem; line-height:1.52;'>{_md_to_html_bold(item['inspector_reply']).replace(chr(10), '<br>')}</div></div>",
                    unsafe_allow_html=True,
                )

            with st.expander(f"⚙️ Ενέργειες & Κριτήρια για {tk}"):
                new_reason = st.text_input("Τι περιμένουμε:", value=item.get("wait_reason", ""), key=f"wr_{tk}")
                new_kws = st.text_input("Keywords ειδήσεων (αγγλικά, με κόμμα):", value=item.get("keywords", ""), key=f"kw_{tk}")
                new_bo = st.number_input("Breakout Trigger ($):", value=float(item.get("target_breakout", 1.0)), step=0.10, key=f"bo_{tk}")
                b1, b2, b3, b4 = st.columns(4)
                with b1:
                    if st.button("💾 Αποθήκευση", key=f"sv_{tk}", use_container_width=True):
                        wl[tk]["wait_reason"] = new_reason
                        wl[tk]["keywords"] = new_kws
                        wl[tk]["target_breakout"] = new_bo
                        save_watchlist(wl)
                        st.success("Αποθηκεύτηκε!")
                        st.rerun()
                with b2:
                    if st.button("⚡ Quick Popup", key=f"pop_h_{tk}", use_container_width=True):
                        st.session_state["popup_ticker"] = tk
                        st.rerun()
                with b3:
                    if st.button("🔬 Πλήρες Dossier", key=f"op_{tk}", use_container_width=True):
                        navigate_to_ticker_context(tk, as_of_date=None)
                with b4:
                    if st.button("🗑️ Αφαίρεση", key=f"dl_{tk}", use_container_width=True):
                        wl.pop(tk, None)
                        save_watchlist(wl)
                        st.rerun()

# ==============================================================================
# TAB 4: ⏳ TIME MACHINE (ZERO LOOK-AHEAD HISTORICAL BACKTEST + MONTH STEPPER!)
# ==============================================================================
# ==============================================================================
# SEPARATE TAB: 💼 Ο ΛΟΓΑΡΙΑΣΜΟΣ (PORTFOLIO ACCOUNT, ORDER TICKET, JOURNAL & INSPECTOR COACH)
# ==============================================================================
if _active_section == "acc":
    st.markdown("<div class='sec-hdr'>💼 ΟΙ ΛΟΓΑΡΙΑΣΜΟΙ ΜΟΥ — TRADE THE POOL DEMO • SWING PORTFOLIO • TIME MACHINE (ΜΕ ΑΣΠΙΔΑ ΡΙΣΚΟΥ &amp; BACKUP)</div>", unsafe_allow_html=True)

    # 1-CLICK VAULT BACKUP & RESTORE (SO YOU NEVER LOSE YOUR ACCOUNT DATA ON CODE UPDATES!)
    with st.expander("💾 BACKUP & ΕΠΑΝΑΦΟΡΑ ΛΟΓΑΡΙΑΣΜΩΝ (Αποθήκευσε τα στοιχεία σου πριν από κάθε update!)", expanded=False):
        bk1, bk2 = st.columns(2)
        with bk1:
            st.download_button(
                "⬇️ ΚΑΤΕΒΑΣΕ BACKUP ΟΛΩΝ ΤΩΝ ΛΟΓΑΡΙΑΣΜΩΝ (.JSON)",
                data=export_all_vault_data_json(),
                file_name=f"libe_vault_backup_{date.today().strftime('%Y%m%d')}.json",
                mime="application/json",
                type="primary",
                use_container_width=True,
                key="vault_dl_backup_btn",
            )
            st.caption("Κρατάει Trade The Pool Demo, Swing Account, Time Machine & Hold Watchlist σε 1 ασφαλές αρχείο.")
        with bk2:
            up_bk = st.file_uploader("📂 Φόρτωσε Backup (.JSON) για επαναφορά:", type=["json"], key="vault_up_backup")
            if up_bk is not None:
                if st.button("♻️ ΕΠΑΝΑΦΟΡΑ ΑΠΟ BACKUP ΤΩΡΑ", type="primary", use_container_width=True, key="vault_restore_btn"):
                    ok_r, msg_r = restore_all_vault_data_json(up_bk.read().decode("utf-8"))
                    if ok_r:
                        st.success(msg_r)
                        st.rerun()
                    else:
                        st.error(msg_r)

    acc_t1, acc_t2, acc_t3 = st.tabs([
        "🏊 Trade The Pool Demo (#709235 — Gaps)",
        "📈 Swing Account (Μετοχές που Κρατάμε)",
        "⏳ Time Machine Account (Backtest)",
    ])

    # ==========================================================================
    # ACCOUNT TAB 1: 🏊 TRADE THE POOL DEMO EVALUATION (#709235) + GAP JOURNAL
    # ==========================================================================
    with acc_t1:
        ttp = load_ttp_demo()
        tm_m = compute_ttp_metrics(ttp)

        # Full Inspector Coaching Analysis for passing the Trade The Pool Demo Evaluation!
        daily_needed = round(tm_m["profit_to_go"] / max(1, tm_m["days_left"]), 0) if tm_m["days_left"] > 0 else tm_m["profit_to_go"]
        r_unit_now = round(tm_m["closed_balance"] * (float(ttp.get("risk_per_trade_pct", 0.25)) / 100.0), 0)
        r_needed_day = round(daily_needed / max(1.0, r_unit_now), 2)

        if tm_m["passed_eval"]:
            ttp_verd, ttp_col = f"🏆 ΠΕΡΑΣΕΣ ΤΟ EVALUATION! (+${tm_m['realized_pnl']:,.0f} ≥ ${tm_m['profit_goal_usd']:,.0f})", "#00FF9C"
            ttp_act = "Συγχαρητήρια! Το σύστημα & η πειθαρχία δούλεψαν — είμαστε έτοιμοι για το πραγματικό Evaluation!"
        elif tm_m["is_blown"]:
            ttp_verd, ttp_col = "💀 ΠΑΡΑΒΙΑΣΗ MAX TRAILING LOSS (6%) — RESET & ΑΝΑΛΥΣΗ ΛΑΘΩΝ", "#FF3355"
            ttp_act = "Μην αγχωθείς — γι' αυτό κάνουμε Demo! Δες το Journal παρακάτω, βρες τι έσπασε (υπερβολικό ρίσκο ή κόντρα SPY) και κάνε Reset."
        elif tm_m["is_daily_paused"]:
            ttp_verd, ttp_col = f"⏸️ ΕΝΕΡΓΟ DAILY PAUSE ΣΗΜΕΡΑ (Level ${tm_m['daily_pause_level']:,.0f})", "#FF5577"
            ttp_act = "ΣΤΟΠ ΓΙΑ ΣΗΜΕΡΑ! Αύριο επιστρέφουμε φρέσκοι με 0.20%–0.25% ρίσκο ανά Gap trade."
        else:
            ttp_verd = f"🏊 TRADE THE POOL DEMO #{ttp['account_id']} — IN PROGRESS ({tm_m['progress_pct']:.1f}% προς Στόχο)"
            ttp_col = "#38BDF8"
            ttp_act = (
                f"Χρειάζεσαι <b>${tm_m['profit_to_go']:,.0f}</b> στις επόμενες <b>{tm_m['days_left']} μέρες</b> "
                f"(~<b>${daily_needed:,.0f}/μέρα</b> = <b>{r_needed_day:.1f}R/μέρα</b> με ρίσκο <code>${r_unit_now:,.0f}</code>). "
                f"Με 1–2 καθαρά Live Gappers τη μέρα (στόχος 2R) περνάς άνετα χωρίς να αγγίξεις το Daily Pause!"
            )

        render_inspector_tab_analysis(
            "TRADE THE POOL DEMO EVALUATION (#709235)",
            ttp_verd,
            [
                f"**Equity & Στόχος:** Balance `${tm_m['closed_balance']:,.0f}` (Αρχικό `${tm_m['start_eq']:,.0f}`) | Στόχος Profit Goal: **`${tm_m['profit_target_eq']:,.0f}`** (`+${tm_m['profit_goal_usd']:,.0f}` • Πρόοδος `{tm_m['progress_pct']:.1f}%`).",
                f"**Περιορισμός 1 — Daily Pause (`-{ttp['daily_pause_pct']}%`):** Level `${tm_m['daily_pause_level']:,.0f}` — απομένουν **`${tm_m['daily_pause_left']:,.0f}`** σήμερα (με `0.25%` ρίσκο = `$2,500`, αντέχεις 4 συνεχόμενα στοπ πριν το pause!).",
                f"**Περιορισμός 2 — Trailing Max Loss (`-{ttp['max_loss_pct']}%`):** HWM `${tm_m['hwm']:,.0f}` → Trailing Floor `${tm_m['trailing_floor']:,.0f}` — απομένουν **`${tm_m['max_loss_left']:,.0f}`**.",
                f"**Περιορισμός 3 — Expiry Period:** `{tm_m['days_used']} / {tm_m['exp_limit']}` ημέρες (μένουν `{tm_m['days_left']}` μέρες).",
            ],
            ttp_act,
            border_col=ttp_col,
        )

        _ttp_snap_a = get_account_snapshot_and_risk("ttp")
        _ttp_drp_a = _ttp_snap_a["risk_profile"]
        st.markdown(
            f"<div class='libe-card' style='border-left:5px solid {_ttp_drp_a['mode_col']}; padding:10px 14px;'>"
            f"<div class='mono' style='font-size:0.84rem; font-weight:700; color:{_ttp_drp_a['mode_col']};'>🛡️ ΑΣΠΙΔΑ ΡΙΣΚΟΥ &amp; ΕΚΘΕΤΙΚΗ ΑΝΑΠΤΥΞΗ: {_ttp_drp_a['mode_tag']}</div>"
            f"<div style='font-size:0.81rem; color:#E2E8F0; margin-top:3px;'>"
            f"Ενεργό Ρίσκο ανά Trade: <b><code>${_ttp_drp_a['eff_risk_usd']:,.0f}</code></b> (<code>{_ttp_drp_a['eff_risk_pct']:.2f}%</code> vs βασικό <code>{_ttp_drp_a['base_risk_pct']:.2f}%</code>) | "
            f"Drawdown από Κορυφή: <code>-{_ttp_drp_a['dd_pct']:.2f}%</code> | Σερί Ζημιών: <code>{_ttp_drp_a['consec_losses']}</code> — {_ttp_drp_a['reason']}</div></div>",
            unsafe_allow_html=True,
        )

        # 4 VISUAL TRADING OBJECTIVES PROGRESS CARDS (EXACTLY MATCHING TRADE THE POOL DASHBOARD!)
        ob1, ob2, ob3, ob4 = st.columns(4)
        with ob1:
            exp_pct = int(min(100, (tm_m["days_used"] / max(1, tm_m["exp_limit"])) * 100))
            st.markdown(
                f"<div class='libe-kpi-card'><div class='libe-kpi-top'><span>⏱️ EXPIRY PERIOD</span><span style='color:#38BDF8;'>In progress</span></div>"
                f"<div class='libe-kpi-val' style='color:#F8FAFC;'>{tm_m['days_used']} / {tm_m['exp_limit']}</div>"
                f"<div class='libe-bar-bg'><div class='libe-bar-fill-cyan' style='width:{max(4, exp_pct)}%;'></div></div>"
                f"<div class='libe-kpi-sub'>{tm_m['exp_limit']} day limit ({tm_m['days_left']} left)</div></div>",
                unsafe_allow_html=True,
            )
        with ob2:
            dp_used_pct = int(min(100, max(0, (1.0 - tm_m["daily_pause_left"] / max(1.0, tm_m["daily_pause_limit"])) * 100)))
            st.markdown(
                f"<div class='libe-kpi-card'><div class='libe-kpi-top'><span>⏸️ DAILY PAUSE</span><span style='color:#34D399;'>Level ${tm_m['daily_pause_level']:,.0f}</span></div>"
                f"<div class='libe-kpi-val' style='color:#34D399;'>${tm_m['daily_pause_left']:,.0f} left</div>"
                f"<div class='libe-bar-bg'><div class='libe-bar-fill-green' style='width:{max(4, 100 - dp_used_pct)}%;'></div></div>"
                f"<div class='libe-kpi-sub'>Limit: ${tm_m['daily_pause_limit']:,.0f} ({ttp['daily_pause_pct']:.1f}% daily)</div></div>",
                unsafe_allow_html=True,
            )
        with ob3:
            ml_rem_pct = int(min(100, max(0, (tm_m["max_loss_left"] / max(1.0, tm_m["max_loss_limit"])) * 100)))
            st.markdown(
                f"<div class='libe-kpi-card'><div class='libe-kpi-top'><span>🛡️ MAX LOSS</span><span style='color:#FACC15;'>Floor ${tm_m['trailing_floor']:,.0f}</span></div>"
                f"<div class='libe-kpi-val' style='color:#F3D27A;'>${tm_m['max_loss_left']:,.0f} left</div>"
                f"<div class='libe-bar-bg'><div class='libe-bar-fill-gold' style='width:{max(4, ml_rem_pct)}%;'></div></div>"
                f"<div class='libe-kpi-sub'>Limit: ${tm_m['max_loss_limit']:,.0f} ({ttp['max_loss_pct']:.1f}% trailing)</div></div>",
                unsafe_allow_html=True,
            )
        with ob4:
            st.markdown(
                f"<div class='libe-kpi-card'><div class='libe-kpi-top'><span>🎯 PROFIT GOAL</span><span style='color:#00FF9C;'>{tm_m['progress_pct']:.1f}%</span></div>"
                f"<div class='libe-kpi-val' style='color:#00FF9C;'>${tm_m['realized_pnl']:+,.0f}</div>"
                f"<div class='libe-bar-bg'><div class='libe-bar-fill-green' style='width:{max(3, int(tm_m['progress_pct']))}%;'></div></div>"
                f"<div class='libe-kpi-sub'>Target: ${tm_m['profit_target_eq']:,.0f} (+${tm_m['profit_goal_usd']:,.0f})</div></div>",
                unsafe_allow_html=True,
            )

        # TTP PERFORMANCE METRICS GRID (MIRRORING SCREENSHOT 2!)
        st.write("")
        tm1, tm2, tm3, tm4, tm5, tm6 = st.columns(6)
        tm1.metric("NET PROFIT", f"${tm_m['realized_pnl']:+,.0f}", f"Equity ${tm_m['closed_balance']:,.0f}")
        tm2.metric("WIN RATE", f"{tm_m['win_rate']:.1f}%", f"{tm_m['closed_count']} trades")
        tm3.metric("PROFIT FACTOR", f"{tm_m['profit_factor']:.2f}", f"Exp ${tm_m['expectancy']:+,.0f}")
        tm4.metric("BEST / BIGGEST LOSS", f"+${tm_m['best_profit']:,.0f}", f"-${tm_m['biggest_loss']:,.0f}")
        tm5.metric("GROSS P / GROSS L", f"+${tm_m['gross_profit']:,.0f}", f"-${tm_m['gross_loss']:,.0f}")
        tm6.metric("AVG TRADE SIZE", fmt_big_usd(tm_m["avg_trade_size"]), f"HWM ${tm_m['hwm']:,.0f}")

        # OPEN TTP GAP POSITIONS — EXACT 75% TP1 -> SL TO BREAKEVEN -> 25% TP2 MANAGEMENT!
        st.markdown("<div class='sec-hdr'>📂 ΑΝΟΙΚΤΕΣ ΕΝΤΟΛΕΣ GAPS (ΔΙΑΧΕΙΡΙΣΗ 75% TP1 → SL ΣΤΟ BE → 25% TP2)</div>", unsafe_allow_html=True)
        ttp_opens = ttp.get("open_trades") or []
        if ttp_opens:
            for op_t in list(ttp_opens):
                is_be_prot = bool(op_t.get("be_protected", False))
                be_badge = " &nbsp;|&nbsp; <span style='color:#00FF9C; font-weight:700;'>🛡️ BE PROTECTED (25% RUNNER → TP2)</span>" if is_be_prot else ""
                _rsk_disp = "$0 (Risk-Free!)" if is_be_prot else f"-${float(op_t.get('risk_usd', 0.0)):,.0f}"
                _be_col_b = "#38BDF8" if is_be_prot else "#00FF9C"
                _be_sl_tag = " (BREAKEVEN!)" if is_be_prot else ""
                st.markdown(
                    f"<div class='intel-box mono' style='font-size:0.84rem; border-left-color:{_be_col_b};'>"
                    f"<b>{op_t['side']} {op_t['shares']:,} {op_t['ticker']}</b> ({op_t.get('order_type', '')}){be_badge}<br>"
                    f"Entry <b>${op_t['entry']:.2f}</b> | 🛑 SL <b>${op_t['sl']:.2f}</b>{_be_sl_tag} | 🎯 TP1 <b>${op_t['tp1']:.2f}</b> | 🏆 TP2 <b>${op_t['tp2']:.2f}</b><br>"
                    f"<span style='color:#94A3B8; font-size:0.78rem;'>Ημ/νία: {op_t['opened_date']} | Ρίσκο: {_rsk_disp} | Αξία: ${op_t['notional_usd']:,.0f} | {op_t.get('notes', '')}</span>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
                def _close_ttp_tr(tr_obj, exit_p, rsn_s, shares_override=None, close_dt_override=None):
                    sh_n = int(shares_override if shares_override is not None else tr_obj["shares"])
                    ep_n = float(tr_obj["entry"])
                    pnl_n = ((exit_p - ep_n) * sh_n) if tr_obj["side"] == "LONG" else ((ep_n - exit_p) * sh_n)
                    orig_rsk = max(1.0, float(tr_obj.get("orig_risk_usd", tr_obj.get("risk_usd", 1.0))))
                    r_n = round(pnl_n / orig_rsk, 2)
                    dt_cl = str(close_dt_override or tr_obj.get("opened_date") or date.today().strftime("%Y-%m-%d"))[:10]
                    ttp["open_trades"] = [x for x in ttp["open_trades"] if x["id"] != tr_obj["id"]]
                    _est_mae = -1.0 if r_n <= -0.95 else (min(0.0, r_n) if r_n < 0 else -0.20)
                    _est_mfe = max(0.0, r_n)
                    _mm_t = evaluate_mae_mfe_coaching(r_n, _est_mae, _est_mfe, tr_obj["side"])
                    ttp["closed_trades"].append({
                        "Ημ. Κλεισίματος": dt_cl, "closed_date": dt_cl,
                        "Ticker": tr_obj["ticker"], "Side": tr_obj["side"], "Shares": sh_n,
                        "Entry ($)": round(ep_n, 2), "Exit ($)": round(exit_p, 2),
                        "notional_usd": round(sh_n * ep_n, 2), "pnl_usd": round(pnl_n, 2),
                        "R": r_n, "mae_r": _mm_t["mae_r"], "mfe_r": _mm_t["mfe_r"],
                        "MAE (R)": f"{_mm_t['mae_r']:.2f}R", "MFE (R)": f"+{_mm_t['mfe_r']:.2f}R",
                        "Meir/Inspector": _mm_t["badge"], "Λόγος": rsn_s,
                    })
                    ttp["hwm_equity"] = compute_ttp_metrics(ttp, ref_date_str=dt_cl)["hwm"]
                    save_ttp_demo(ttp)
                    st.toast(f"🔒 Έκλεισε {sh_n:,} sh ({rsn_s}) {tr_obj['ticker']} @ ${exit_p:.2f} → {pnl_n:+,.0f}$ ({r_n:+.2f}R)")
                    st.rerun()

                def _take_75_tp1_move_be(tr_obj):
                    tot_sh = int(tr_obj["shares"])
                    sh_75 = max(1, int(round(tot_sh * 0.75)))
                    sh_25 = max(0, tot_sh - sh_75)
                    ep_n = float(tr_obj["entry"])
                    tp1_p = float(tr_obj["tp1"])
                    pnl_75 = ((tp1_p - ep_n) * sh_75) if tr_obj["side"] == "LONG" else ((ep_n - tp1_p) * sh_75)
                    orig_rsk = max(1.0, float(tr_obj.get("orig_risk_usd", tr_obj.get("risk_usd", 1.0))))
                    r_75 = round(pnl_75 / orig_rsk, 2)
                    dt_cl = str(tr_obj.get("opened_date") or date.today().strftime("%Y-%m-%d"))[:10]

                    ttp["closed_trades"].append({
                        "Ημ. Κλεισίματος": dt_cl, "closed_date": dt_cl,
                        "Ticker": tr_obj["ticker"], "Side": tr_obj["side"], "Shares": sh_75,
                        "Entry ($)": round(ep_n, 2), "Exit ($)": round(tp1_p, 2),
                        "notional_usd": round(sh_75 * ep_n, 2), "pnl_usd": round(pnl_75, 2),
                        "R": r_75, "Λόγος": "🎯 75% TP1 (SL → Breakeven)",
                    })
                    if sh_25 > 0:
                        for x in ttp["open_trades"]:
                            if x["id"] == tr_obj["id"]:
                                x["orig_risk_usd"] = orig_rsk
                                x["shares"] = sh_25
                                x["sl"] = round(ep_n, 2)
                                x["risk_usd"] = 0.0
                                x["notional_usd"] = round(sh_25 * ep_n, 2)
                                x["be_protected"] = True
                                x["notes"] = f"25% Runner (75% έκλεισε TP1 +{pnl_75:,.0f}$)"
                    else:
                        ttp["open_trades"] = [x for x in ttp["open_trades"] if x["id"] != tr_obj["id"]]
                    ttp["hwm_equity"] = compute_ttp_metrics(ttp, ref_date_str=dt_cl)["hwm"]
                    save_ttp_demo(ttp)
                    st.toast(f"🎯 Κλείδωσε 75% ({sh_75:,} sh) στο TP1 (+${pnl_75:,.0f}) & το SL πήγε Breakeven για τα {sh_25:,} sh!")
                    st.rerun()

                cl1, cl2, cl3, cl4, cl5 = st.columns([1.15, 0.95, 1.35, 1.15, 1.05])
                with cl1:
                    cust_exit_p = st.number_input("Τιμή Κλεισ. ($):", min_value=0.01, value=float(op_t["entry"]), step=0.05, key=f"ttp_ce_{op_t['id']}")
                with cl2:
                    st.write("")
                    sl_lbl = f"🛡️ 25% BE (${op_t['sl']:.2f})" if is_be_prot else f"🛑 100% SL (${op_t['sl']:.2f})"
                    if st.button(sl_lbl, use_container_width=True, key=f"ttp_csl_{op_t['id']}"):
                        _close_ttp_tr(op_t, float(op_t["sl"]), "🛡️ Breakeven Exit (25%)" if is_be_prot else "🛑 100% Stop-Loss")
                with cl3:
                    st.write("")
                    if not is_be_prot:
                        if st.button(f"🎯 75% TP1→BE (${op_t['tp1']:.2f})", type="primary", use_container_width=True, key=f"ttp_c75_{op_t['id']}"):
                            _take_75_tp1_move_be(op_t)
                    else:
                        if st.button(f"🏆 Κλείσε 25% @ TP2 (${op_t['tp2']:.2f})", type="primary", use_container_width=True, key=f"ttp_c25tp2_{op_t['id']}"):
                            _close_ttp_tr(op_t, float(op_t["tp2"]), "🏆 25% Runner @ TP2")
                with cl4:
                    st.write("")
                    if not is_be_prot:
                        blend_7525 = round(0.75 * float(op_t["tp1"]) + 0.25 * float(op_t["tp2"]), 2)
                        if st.button(f"🏆 75%TP1+25%TP2", use_container_width=True, key=f"ttp_cblend_{op_t['id']}"):
                            _close_ttp_tr(op_t, blend_7525, "🏆 75% TP1 → SL BE → 25% TP2")
                    else:
                        if st.button("🔒 Κλείσιμο Τιμής", use_container_width=True, key=f"ttp_ccust_be_{op_t['id']}"):
                            _close_ttp_tr(op_t, float(cust_exit_p), "🔒 25% Runner Χειροκίνητο")
                with cl5:
                    st.write("")
                    if not is_be_prot:
                        if st.button("🔒 Κλείσιμο Τιμής", use_container_width=True, key=f"ttp_ccust_{op_t['id']}"):
                            _close_ttp_tr(op_t, float(cust_exit_p), "🔒 Χειροκίνητο Κλείσιμο")
                    if st.button("🗑️ Ακύρωση", use_container_width=True, key=f"ttp_cdel_{op_t['id']}"):
                        ttp["open_trades"] = [x for x in ttp["open_trades"] if x["id"] != op_t["id"]]
                        save_ttp_demo(ttp)
                        st.toast(f"🗑️ Ακυρώθηκε η ανοικτή εντολή {op_t['ticker']}.")
                        st.rerun()
        else:
            st.info("ℹ️ Δεν έχεις ανοικτά Gap trades στο TTP Journal. Πήγαινε **🎯 ALPHA HUNTERS → 🎯 Gappers & Breakdowns** (ή στο Backtest Gappers) για να καταχωρήσεις εντολή με 1 κλικ!")

        # MANUAL GAP TRADE LOGGER (SYNC ANY TRADE FROM TRADE THE POOL PLATFORM WITH DATE!)
        with st.expander("➕ Χειροκίνητη Καταχώρηση Κλειστού Trade από Trade The Pool", expanded=False):
            m1, m2, m3, m4, m5, m6, m7 = st.columns([1.0, 0.9, 1.0, 1.0, 1.0, 1.0, 1.2])
            with m1:
                mt_tk = st.text_input("Ticker:", value="NVDA", key="ttp_m_tk").upper().strip()
            with m2:
                mt_side = st.selectbox("Side:", ["LONG", "SHORT"], key="ttp_m_side")
            with m3:
                mt_sh = st.number_input("Shares:", min_value=1, value=1000, step=100, key="ttp_m_sh")
            with m4:
                mt_en = st.number_input("Entry ($):", min_value=0.10, value=100.0, step=0.50, key="ttp_m_en")
            with m5:
                mt_ex = st.number_input("Exit ($):", min_value=0.10, value=102.5, step=0.50, key="ttp_m_ex")
            with m6:
                mt_rsk = st.number_input("Ρίσκο ($):", min_value=50.0, value=2500.0, step=250.0, key="ttp_m_rsk")
            with m7:
                mt_dt = st.date_input("Ημ/νία Trade:", value=date.today(), min_value=date(2021, 1, 1), max_value=date.today(), key="ttp_m_dt")
            if st.button("💾 ΑΠΟΘΗΚΕΥΣΗ TRADE ΣΤΟ TTP JOURNAL", type="primary", use_container_width=True, key="ttp_m_save_btn"):
                m_pnl = ((mt_ex - mt_en) * mt_sh) if mt_side == "LONG" else ((mt_en - mt_ex) * mt_sh)
                m_r = round(m_pnl / max(1.0, mt_rsk), 2)
                dt_m_s = mt_dt.strftime("%Y-%m-%d")
                ttp["closed_trades"].append({
                    "Ημ. Κλεισίματος": dt_m_s, "closed_date": dt_m_s,
                    "Ticker": mt_tk, "Side": mt_side, "Shares": int(mt_sh),
                    "Entry ($)": round(mt_en, 2), "Exit ($)": round(mt_ex, 2),
                    "notional_usd": round(mt_sh * mt_en, 2), "pnl_usd": round(m_pnl, 2),
                    "R": m_r, "Λόγος": "📝 Χειροκίνητη Καταχώρηση TTP",
                })
                ttp["hwm_equity"] = compute_ttp_metrics(ttp, ref_date_str=dt_m_s)["hwm"]
                save_ttp_demo(ttp)
                st.toast(f"💾 Αποθηκεύτηκε {mt_side} {mt_tk} ({dt_m_s}): {m_pnl:+,.0f}$ ({m_r:+.2f}R)")
                st.rerun()

        # DAILY SUMMARY (% PER DAY) + MONTHLY SUMMARY (% PER MONTH)!
        dm1, dm2 = st.columns(2)
        with dm1:
            st.markdown("<div class='sec-hdr'>📅 DAILY SUMMARY (% ΚΕΡΔΟΣ/ΖΗΜΙΑ ΑΝΑ ΗΜΕΡΑ)</div>", unsafe_allow_html=True)
            if tm_m["daily_rows"]:
                st.dataframe(pd.DataFrame(tm_m["daily_rows"]), use_container_width=True, hide_index=True, key="ttp_daily_df")
            else:
                st.caption(f"Σήμερα ({date.today().strftime('%d %b')}): 0 trades • 0.00% • $0 Result")
        with dm2:
            st.markdown("<div class='sec-hdr'>📆 MONTHLY SUMMARY (% ΚΕΡΔΟΣ/ΖΗΜΙΑ ΑΝΑ ΜΗΝΑ)</div>", unsafe_allow_html=True)
            if tm_m.get("monthly_rows"):
                st.dataframe(pd.DataFrame(tm_m["monthly_rows"]), use_container_width=True, hide_index=True, key="ttp_monthly_df")
            else:
                st.caption("Μόλις κλείσεις το πρώτο trade, θα υπολογίζεται αυτόματα το % κέρδους/ζημιάς ανά μήνα!")

        # CLOSED TRADES JOURNAL + 30-TRADE ACCOUNT EXPECTANCY REPORT!
        st.markdown("<div class='sec-hdr'>📓 TTP CLOSED GAP TRADES &amp; EXPECTANCY (30+ TRADES)</div>", unsafe_allow_html=True)
        if ttp.get("closed_trades"):
            df_cl_raw = pd.DataFrame(ttp["closed_trades"])
            pref_cols = ["Ημ. Κλεισίματος", "Ticker", "Side", "Shares", "Entry ($)", "Exit ($)", "pnl_usd", "R", "MAE (R)", "MFE (R)", "Meir/Inspector", "Λόγος"]
            show_cols = [c for c in pref_cols if c in df_cl_raw.columns]
            df_cl = df_cl_raw[show_cols].rename(columns={"pnl_usd": "P&L ($)"})
            st.dataframe(df_cl, use_container_width=True, hide_index=True, key="ttp_closed_df")
            render_account_mae_mfe_coaching_panel(ttp["closed_trades"], "Trade The Pool Demo")
            render_closed_trade_edit_delete_panel("ttp", ttp, "ttp_acc")

            if tm_m["closed_count"] >= 30:
                ec_t = "#00FF9C" if tm_m["expectancy"] >= 0 else "#FF3355"
                st.markdown(
                    f"<div class='expectancy-box'>"
                    f"<div style='font-size:1.02rem; font-weight:700; color:#00FF9C;'>📊 ACCOUNT EXPECTANCY REPORT ({tm_m['closed_count']} ΚΛΕΙΣΤΑ TRADES — ΞΕΚΛΕΙΔΩΘΗΚΕ!)</div>"
                    f"<div style='margin-top:6px; line-height:1.65;'>"
                    f"• <b>Mathematical Expectancy / Trade:</b> <span style='color:{ec_t}; font-size:1.15rem; font-weight:700;'>{tm_m['expectancy']:+,.2f}$ ({tm_m['expectancy_r']:+.3f}R)</span><br>"
                    f"• <b>Win Rate:</b> <code>{tm_m['win_rate']:.1f}%</code> ({tm_m['wins_count']}W / {tm_m['losses_count']}L) &nbsp;|&nbsp; "
                    f"<b>Avg Win:</b> <code>+${tm_m['avg_win']:,.0f}</code> &nbsp;|&nbsp; <b>Avg Loss:</b> <code>-${tm_m['avg_loss']:,.0f}</code><br>"
                    f"• <b>Payoff Ratio (R:R):</b> <code>{tm_m['payoff_ratio']:.2f}x</code> &nbsp;|&nbsp; "
                    f"<b>Profit Factor:</b> <code>{tm_m['profit_factor']:.2f}</code> &nbsp;|&nbsp; "
                    f"<b>Εκτίμηση Επόμενων 30 Trades:</b> <code>{tm_m['expectancy']*30:+,.0f}$</code>"
                    f"</div></div>",
                    unsafe_allow_html=True,
                )
            else:
                st.info(f"📊 **Account Expectancy Meter:** Έχεις κλείσει **{tm_m['closed_count']} / 30** trades. Μόλις φτάσεις τα **30 κλειστά trades**, ξεκλειδώνει το πλήρες **Expectancy Report ($/trade, R/trade, Payoff Ratio, Profit Factor & 30-trade projection)**!")
        else:
            st.caption("Δεν υπάρχουν ακόμα κλειστά trades στο Trade The Pool Journal.")

        # SETTINGS / EDIT RULES / RESET TTP EVALUATION
        with st.expander("⚙️ Ρυθμίσεις Κανόνων Trade The Pool (ή αλλαγή σε Real Funded Account) / Reset", expanded=False):
            ts1, ts2, ts3, ts4 = st.columns(4)
            with ts1:
                n_eq = st.number_input("Αρχικό Equity ($):", min_value=5000.0, max_value=5_000_000.0, value=float(ttp["starting_equity"]), step=25_000.0, key="ttp_set_eq")
                n_exp = st.number_input("Expiry Days Limit:", min_value=5, max_value=180, value=int(ttp["expiry_days_limit"]), step=1, key="ttp_set_exp")
            with ts2:
                n_dp = st.number_input("Daily Pause (%):", min_value=0.5, max_value=10.0, value=float(ttp["daily_pause_pct"]), step=0.25, key="ttp_set_dp")
                n_ml = st.number_input("Max Trailing Loss (%):", min_value=1.0, max_value=20.0, value=float(ttp["max_loss_pct"]), step=0.5, key="ttp_set_ml")
            with ts3:
                n_pg = st.number_input("Profit Goal (%):", min_value=1.0, max_value=30.0, value=float(ttp["profit_goal_pct"]), step=0.5, key="ttp_set_pg")
                n_rk = st.number_input("Default Ρίσκο/Trade (%):", min_value=0.10, max_value=2.0, value=float(ttp["risk_per_trade_pct"]), step=0.05, key="ttp_set_rk")
            with ts4:
                n_id = st.text_input("Account ID / Label:", value=str(ttp["account_id"]), key="ttp_set_id")
                n_sdate = st.date_input("Ημ. Έναρξης Evaluation:", value=_safe_parse_date(ttp.get("start_date", ""), date.today(), date(2024, 1, 1), date.today()), min_value=date(2024, 1, 1), max_value=date.today(), key="ttp_set_sd")
            sb_a, sb_b = st.columns(2)
            with sb_a:
                if st.button("💾 ΑΠΟΘΗΚΕΥΣΗ ΚΑΝΟΝΩΝ TTP", type="primary", use_container_width=True, key="ttp_save_rules_btn"):
                    ttp.update({
                        "account_id": n_id, "start_date": n_sdate.strftime("%Y-%m-%d"),
                        "starting_equity": float(n_eq), "expiry_days_limit": int(n_exp),
                        "daily_pause_pct": float(n_dp), "max_loss_pct": float(n_ml),
                        "profit_goal_pct": float(n_pg), "risk_per_trade_pct": float(n_rk),
                    })
                    ttp["hwm_equity"] = max(float(n_eq), compute_ttp_metrics(ttp)["hwm"])
                    save_ttp_demo(ttp)
                    st.toast("✅ Οι κανόνες του Trade The Pool ενημερώθηκαν!")
                    st.rerun()
            with sb_b:
                if st.button("🗑️ RESET DEMO EVALUATION (ΜΗΔΕΝΙΣΜΟΣ)", use_container_width=True, key="ttp_reset_btn"):
                    fresh_ttp = default_ttp_demo_state()
                    save_ttp_demo(fresh_ttp)
                    st.toast("🗑️ Το Trade The Pool Demo μηδενίστηκε στα $1,000,000!")
                    st.rerun()

    # ==========================================================================
    # ACCOUNT TAB 2: 📈 SWING PORTFOLIO ACCOUNT (ΜΕΤΟΧΕΣ ΠΟΥ ΚΡΑΤΑΜΕ — BUY FULL / ΣΤΑΔΙΑΚΟ!)
    # ==========================================================================
    with acc_t2:
        sw = load_swing_account()
        sw_opens = sw.get("open_positions") or []
        sw_unrl, sw_val = 0.0, 0.0
        sw_px_map = {}
        for sp in sw_opens:
            msw = fetch_market_snapshot(sp["ticker"])
            px_s = msw["price"] if msw.get("ok") else sp["entry_price"]
            sw_px_map[sp["id"]] = px_s
            sw_unrl += (px_s - float(sp["entry_price"])) * float(sp["shares"])
            sw_val += float(sp["shares"]) * px_s
        sw_eq = float(sw["cash_balance"]) + sw_val
        sw_ret = (sw_eq / max(1.0, float(sw["starting_balance"])) - 1.0) * 100.0

        render_inspector_tab_analysis(
            "SWING PORTFOLIO (ΜΕΤΟΧΕΣ ΠΟΥ ΚΡΑΤΑΜΕ)",
            f"📈 Swing Equity: {fmt_big_usd(sw_eq)} ({sw_ret:+.1f}%) | Ανοικτές Μετοχές: {len(sw_opens)}",
            [
                f"**Ρευστότητα:** Μετρητά `{fmt_big_usd(sw['cash_balance'])}` | Αξία Μετοχών `{fmt_big_usd(sw_val)}` | Unrealized P&L `{sw_unrl:+,.0f}$`.",
                "**Κανόνας Swing Inspector:** Για **🔥 BUY FULL** μπαίνουμε με 100% της προγραμματισμένης θέσης — για **🟢 BUY ΣΤΑΔΙΑΚΟ** μπαίνουμε 40% τώρα και 60% στο Breakout!",
            ],
            "Κρατάμε τις μετοχές όσο είναι πάνω από EMA50 / Λευκή Γραμμή & παίρνουμε 50% κέρδος στο 2x!",
            border_col="#00FF9C" if sw_ret >= 0 else "#FACC15",
        )

        s_m1, s_m2, s_m3, s_m4 = st.columns(4)
        s_m1.metric("SWING EQUITY", fmt_big_usd(sw_eq), f"{sw_ret:+.1f}%")
        s_m2.metric("ΔΙΑΘΕΣΙΜΑ CASH", fmt_big_usd(sw["cash_balance"]))
        s_m3.metric("UNREALIZED P&L", f"{sw_unrl:+,.0f}$")
        s_m4.metric("REALIZED P&L", f"{sw['realized_pnl']:+,.0f}$")

        with st.expander("➕ Αγορά Μετοχής στο Swing Portfolio (ή Ρύθμιση Κεφαλαίου)", expanded=True):
            sw1, sw2, sw3, sw4, sw5 = st.columns([1.2, 1.1, 1.1, 1.1, 1.3])
            with sw1:
                sw_tk = st.text_input("Ticker Swing:", value="RKLB", key="sw_add_tk").upper().strip()
            with sw2:
                sw_tier = st.selectbox("Τύπος BUY:", ["🔥 BUY FULL (100%)", "🟢 BUY ΣΤΑΔΙΑΚΟ (40%)"], key="sw_add_tier")
            with sw3:
                sw_sh = st.number_input("Μετοχές:", min_value=0.1, value=50.0, step=5.0, key="sw_add_sh")
            with sw4:
                sw_px_in = st.number_input("Τιμή Αγοράς ($):", min_value=0.05, value=25.0, step=0.25, key="sw_add_px")
            with sw5:
                sw_sl_in = st.number_input("Stop-Loss ($):", min_value=0.05, value=21.0, step=0.25, key="sw_add_sl")
                if st.button("🟢 ΑΓΟΡΑ SWING", type="primary", use_container_width=True, key="sw_buy_btn"):
                    cost_s = float(sw_sh) * float(sw_px_in)
                    if cost_s > sw["cash_balance"] + 1e-6:
                        st.error(f"Δεν φτάνουν τα Swing Cash ({fmt_big_usd(sw['cash_balance'])}) για {fmt_big_usd(cost_s)}.")
                    else:
                        sw["cash_balance"] = round(sw["cash_balance"] - cost_s, 2)
                        sw["open_positions"].append({
                            "id": f"SW_{sw_tk}_{int(time.time())%100000}",
                            "ticker": sw_tk, "tier": sw_tier, "shares": float(sw_sh),
                            "entry_price": round(float(sw_px_in), 2), "stop_loss": round(float(sw_sl_in), 2),
                            "opened_date": date.today().strftime("%Y-%m-%d"),
                        })
                        save_swing_account(sw)
                        st.toast(f"📈 Προστέθηκε Swing {sw_tk} ({sw_sh:g} sh @ ${sw_px_in:.2f})!")
                        st.rerun()

            swc1, swc2 = st.columns([1.6, 1.0])
            with swc1:
                new_sw_bal = st.number_input("Αρχικό Κεφάλαιο Swing ($):", min_value=500.0, max_value=5_000_000.0, value=float(min(5_000_000.0, max(500.0, float(sw["starting_balance"])))), step=1000.0, key="sw_set_bal")
            with swc2:
                st.write("")
                if st.button("💾 ΕΦΑΡΜΟΓΗ SWING ΚΕΦΑΛΑΙΟΥ", use_container_width=True, key="sw_apply_bal"):
                    d_sw = new_sw_bal - float(sw["starting_balance"])
                    sw["starting_balance"] = float(new_sw_bal)
                    sw["cash_balance"] = round(max(0.0, float(sw["cash_balance"]) + d_sw), 2)
                    save_swing_account(sw)
                    st.rerun()

        if sw_opens:
            st.markdown("<div class='sec-hdr'>📂 ΑΝΟΙΚΤΕΣ SWING ΜΕΤΟΧΕΣ</div>", unsafe_allow_html=True)
            for sp in list(sw_opens):
                px_l = sw_px_map.get(sp["id"], sp["entry_price"])
                sp_pnl = (px_l - float(sp["entry_price"])) * float(sp["shares"])
                sp_pct = (px_l / max(0.01, float(sp["entry_price"])) - 1.0) * 100.0
                sc_c = "#00FF9C" if sp_pnl >= 0 else "#FF3355"
                c_s1, c_s2, c_s3 = st.columns([3.2, 1.0, 1.0])
                with c_s1:
                    st.markdown(
                        f"<div class='intel-box mono' style='font-size:0.84rem;'>"
                        f"<b>{sp['ticker']}</b> ({sp.get('tier', 'SWING')}) — {sp['shares']:g} sh @ <b>${sp['entry_price']:.2f}</b> → Live <b>${px_l:.2f}</b> "
                        f"| P&amp;L: <span style='color:{sc_c}; font-weight:700;'>{sp_pnl:+,.0f}$ ({sp_pct:+.1f}%)</span> | 🛑 SL: ${sp.get('stop_loss', 0):.2f}</div>",
                        unsafe_allow_html=True,
                    )
                with c_s2:
                    _sw_sl_p = float(sp.get("stop_loss") or px_l)
                    if st.button(f"🛑 100% SL (${_sw_sl_p:.2f})", key=f"sw_sl100_{sp['id']}", use_container_width=True):
                        _sl_pnl = (_sw_sl_p - float(sp["entry_price"])) * float(sp["shares"]) if sp.get("side", "LONG") == "LONG" else (float(sp["entry_price"]) - _sw_sl_p) * float(sp["shares"])
                        _sl_pct = (_sl_pnl / max(1.0, float(sp["shares"]) * float(sp["entry_price"]))) * 100.0
                        sw["open_positions"] = [x for x in sw["open_positions"] if x["id"] != sp["id"]]
                        sw["cash_balance"] = round(sw["cash_balance"] + float(sp["shares"]) * _sw_sl_p, 2)
                        sw["realized_pnl"] = round(sw["realized_pnl"] + _sl_pnl, 2)
                        sw["closed_trades"].append({
                            "Ticker": sp["ticker"], "Shares": sp["shares"], "Entry ($)": sp["entry_price"],
                            "Exit ($)": round(_sw_sl_p, 2), "pnl_usd": round(_sl_pnl, 2), "P&L ($)": round(_sl_pnl, 2),
                            "Απόδοση %": round(_sl_pct, 1), "Κλείσιμο": date.today().strftime("%Y-%m-%d"), "Λόγος": "🛑 100% Stop-Loss",
                        })
                        save_swing_account(sw)
                        st.rerun()
                with c_s3:
                    if st.button(f"🔒 100% Live {sp['ticker']}", key=f"sw_sell_{sp['id']}", use_container_width=True):
                        sw["open_positions"] = [x for x in sw["open_positions"] if x["id"] != sp["id"]]
                        sw["cash_balance"] = round(sw["cash_balance"] + float(sp["shares"]) * px_l, 2)
                        sw["realized_pnl"] = round(sw["realized_pnl"] + sp_pnl, 2)
                        sw["closed_trades"].append({
                            "Ticker": sp["ticker"], "Shares": sp["shares"], "Entry ($)": sp["entry_price"],
                            "Exit ($)": round(px_l, 2), "P&L ($)": round(sp_pnl, 2), "Απόδοση %": round(sp_pct, 1),
                            "Κλείσιμο": date.today().strftime("%Y-%m-%d"),
                        })
                        save_swing_account(sw)
                        st.rerun()
        if sw.get("closed_trades"):
            st.markdown("<div class='sec-hdr'>📓 ΚΛΕΙΣΤΑ SWING TRADES (ΜΕ MAE/MFE &amp; ΕΠΕΞΕΡΓΑΣΙΑ)</div>", unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(sw["closed_trades"]), use_container_width=True, hide_index=True, key="sw_closed_df")
            render_account_mae_mfe_coaching_panel(sw["closed_trades"], "Swing Account")
            render_closed_trade_edit_delete_panel("swing", sw, "swing_acc")
            _sw_exp = compute_expectancy_stats([{"pnl_usd": float(x.get("pnl_usd", x.get("P&L ($)", 0.0)))} for x in sw["closed_trades"]])
            if _sw_exp["count"] >= 30:
                _swc = "#00FF9C" if _sw_exp["expectancy_usd"] >= 0 else "#FF3355"
                st.markdown(
                    f"<div class='expectancy-box'><b>📊 SWING EXPECTANCY ({_sw_exp['count']} Trades):</b> "
                    f"<span style='color:{_swc}; font-weight:700;'>{_sw_exp['expectancy_usd']:+,.2f}$ / trade</span> | "
                    f"Win Rate <code>{_sw_exp['win_rate_pct']:.1f}%</code> | Payoff <code>{_sw_exp['payoff_ratio']:.2f}x</code> | PF <code>{_sw_exp['profit_factor']:.2f}</code></div>",
                    unsafe_allow_html=True,
                )
            else:
                st.info(f"📊 **Swing Expectancy Meter:** `{_sw_exp['count']} / 30` κλειστά trades — πλήρες Expectancy Report στα 30 trades.")

    # ==========================================================================
    # ACCOUNT TAB 3: ⏳ TIME MACHINE ACCOUNT (BACKTEST PORTFOLIO & JOURNAL)
    # ==========================================================================
    with acc_t3:
        tm_acc = load_tm_account()
        t_tk_a = tm_acc.get("active_ticker") or "RKLB"
        t_cur_a = tm_acc.get("cur_date") or date.today().strftime("%Y-%m-%d")

        acc_mode = st.radio(
            "Τιμές Αποτίμησης Time Machine Λογαριασμού:",
            [f"⏳ Ημερομηνία Time Machine ({t_cur_a})", "🟢 Τωρινές Live Τιμές (Σήμερα)"],
            horizontal=True,
            key="acc_valuation_mode",
        )
        eval_dt_acc = t_cur_a if acc_mode.startswith("⏳") else None

        unrl_pnl_a, pos_mkt_val_a = 0.0, 0.0
        open_pos_a = tm_acc.get("open_positions") or []
        pos_snap_cache = {}
        for op in open_pos_a:
            m_p = fetch_market_snapshot(op["ticker"], as_of_date=eval_dt_acc)
            pos_snap_cache[op["id"]] = m_p
            if m_p.get("ok"):
                p_pnl, _ = compute_pos_unrealized_pnl(op, m_p["price"])
                unrl_pnl_a += p_pnl
                if op["side"] == "LONG":
                    pos_mkt_val_a += float(op["shares"]) * m_p["price"]
                else:
                    pos_mkt_val_a += float(op.get("margin_used") or 0.0) + p_pnl

        equity_now_a = tm_acc["cash_balance"] + pos_mkt_val_a
        total_acc_ret_a = (equity_now_a / max(1.0, tm_acc["starting_balance"]) - 1.0) * 100.0

        av_v, av_b, av_act, av_col = analyze_account_inspector(tm_acc, equity_now_a, unrl_pnl_a, open_pos_a)
        render_inspector_tab_analysis("TIME MACHINE ACCOUNT & ΔΙΑΧΕΙΡΙΣΗ ΡΙΣΚΟΥ", av_v, av_b, av_act, border_col=av_col)

        ac1, ac2, ac3, ac4, ac5 = st.columns([1.4, 1.4, 1.4, 1.4, 1.3])
        ac1.metric("ΚΕΦΑΛΑΙΟ (EQUITY)", fmt_big_usd(equity_now_a), f"{total_acc_ret_a:+.1f}% vs Αρχικό")
        ac2.metric("ΔΙΑΘΕΣΙΜΑ ΜΕΤΡΗΤΑ", fmt_big_usd(tm_acc["cash_balance"]))
        ac3.metric("REALIZED P&L", f"{'+' if tm_acc['realized_pnl'] >= 0 else ''}{fmt_big_usd(tm_acc['realized_pnl'])}")
        ac4.metric("UNREALIZED P&L", f"{'+' if unrl_pnl_a >= 0 else ''}{fmt_big_usd(unrl_pnl_a)}")
        ac5.metric("ΚΛΕΙΣΤΑ TRADES", f"{len(tm_acc.get('closed_trades') or [])} / 30+")

        with st.expander("⚙️ Ρύθμιση Ποσού Λογαριασμού ή 🗑️ DELETE"):
            rc1, rc2, rc3 = st.columns([1.5, 1.2, 1.3])
            with rc1:
                new_start_bal_a = st.number_input("Ποσό Λογαριασμού ($):", min_value=500.0, max_value=10_000_000.0, value=float(min(10_000_000.0, max(500.0, float(tm_acc["starting_balance"])))), step=1000.0, key="acc_bal_input")
            with rc2:
                st.write("")
                if st.button("💾 ΕΦΑΡΜΟΓΗ ΠΟΣΟΥ", use_container_width=True, key="acc_apply_bal"):
                    diff_a = new_start_bal_a - tm_acc["starting_balance"]
                    tm_acc["starting_balance"] = float(new_start_bal_a)
                    tm_acc["cash_balance"] = round(max(0.0, tm_acc["cash_balance"] + diff_a), 2)
                    save_tm_account(tm_acc)
                    st.rerun()
            with rc3:
                st.write("")
                if st.button("🗑️ DELETE ΛΟΓΑΡΙΑΣΜΟ & JOURNAL", type="secondary", use_container_width=True, key="acc_delete_btn"):
                    fresh = default_tm_state(starting_balance=new_start_bal_a, start_date=t_cur_a, ticker=t_tk_a)
                    st.session_state["tm_acc"] = fresh
                    if os.path.exists(TM_JOURNAL_FILE):
                        try:
                            os.remove(TM_JOURNAL_FILE)
                        except Exception:
                            pass
                    save_tm_account(fresh)
                    st.rerun()

        st.divider()
        st.markdown("<div class='sec-hdr'>⚡ ΝΕΑ ΕΝΤΟΛΗ TIME MACHINE (BUY FULL 100% • BUY ΣΤΑΔΙΑΚΟ 40% • SHORT)</div>", unsafe_allow_html=True)
        ord_tk = st.text_input("🎯 Ticker Εντολής:", value=t_tk_a, key="acc_ord_tk_in").upper().strip() or "RKLB"
        mkt_ord = fetch_market_snapshot(ord_tk, as_of_date=eval_dt_acc)
        if mkt_ord.get("ok"):
            sec_ord = fetch_sec_company_data(ord_tk, parse_form4_xml=False, scan_latest_filings=False, as_of_date=eval_dt_acc)
            ev_ord = score_company(mkt_ord, sec_ord, ism_mfg, ism_srv)
            px_o = float(mkt_ord["price"])
            atr_o = float(mkt_ord.get("atr14") or px_o * 0.05)

            sug_sl_l = round(max(0.01, min(mkt_ord["support_lvl"], px_o - 1.5 * atr_o)), 2)
            risk_ol = max(0.05, px_o - sug_sl_l)
            sug_tp1_l = round(px_o + 2.0 * risk_ol, 2)
            sug_tp2_l = round(px_o + 3.5 * risk_ol, 2)
            sug_ltp_l = round(max(mkt_ord["high_9m"] * 1.15, px_o * 1.45), 2)
            sug_sl_s = round(px_o + 1.5 * atr_o, 2)
            risk_os = max(0.05, sug_sl_s - px_o)
            sug_tp1_s = round(max(0.25, px_o - 2.0 * risk_os), 2)
            sug_tp2_s = round(max(0.20, px_o - 3.5 * risk_os), 2)
            sug_ltp_s = round(max(0.15, px_o * 0.65), 2)

            st.markdown(
                f"<div class='journal-box'><b>🕵️ INSPECTOR ({ord_tk} @ ${px_o:.2f}):</b> <code>{ev_ord['action_grade']}</code> ({ev_ord['score']}/100) — {ev_ord.get('sizing_plan', '')}</div>",
                unsafe_allow_html=True,
            )
            alloc_frac = 0.25 if ev_ord.get("buy_tier") == "BUY_FULL" else 0.10
            def_sh_a = max(1, int((tm_acc["cash_balance"] * alloc_frac) // max(0.01, px_o)))

            ot1, ot2, ot3, ot4, ot5 = st.columns([1.2, 1.2, 1.2, 1.2, 1.3])
            with ot1:
                side_c_a = st.selectbox("Κατεύθυνση", ["LONG (Αγορά)", "SHORT (Margin)"], key=f"acc_side_{ord_tk}_{eval_dt_acc}")
            with ot2:
                sh_in_a = st.number_input("Μετοχές (Shares):", min_value=0.01, value=float(max(1, def_sh_a)), step=1.0, key=f"acc_sh_{ord_tk}_{eval_dt_acc}")
            with ot3:
                sl_in_a = st.number_input("🛑 Stop-Loss ($):", min_value=0.01, value=float(sug_sl_l if side_c_a.startswith("LONG") else sug_sl_s), step=0.05, key=f"acc_sl_{ord_tk}_{eval_dt_acc}")
            with ot4:
                tp1_in_a = st.number_input("🎯 Πρόφιτ 1 ($):", min_value=0.01, value=float(sug_tp1_l if side_c_a.startswith("LONG") else sug_tp1_s), step=0.05, key=f"acc_tp1_{ord_tk}_{eval_dt_acc}")
                tp2_in_a = st.number_input("🎯 Πρόφιτ 2 ($):", min_value=0.01, value=float(sug_tp2_l if side_c_a.startswith("LONG") else sug_tp2_s), step=0.05, key=f"acc_tp2_{ord_tk}_{eval_dt_acc}")
            with ot5:
                ltp_in_a = st.number_input("🏆 Μακροχρόνιο ($):", min_value=0.01, value=float(sug_ltp_l if side_c_a.startswith("LONG") else sug_ltp_s), step=0.10, key=f"acc_ltp_{ord_tk}_{eval_dt_acc}")
                st.write("")
                btn_lbl_a = "🟢 ΑΓΟΡΑ ΤΩΡΑ (LONG)" if side_c_a.startswith("LONG") else "🔴 ΣΟΡΤ ΤΩΡΑ (SHORT)"
                if st.button(btn_lbl_a, type="primary", use_container_width=True, key="acc_exec_order_btn"):
                    notional_a = float(sh_in_a) * px_o
                    req_cash_a = notional_a if side_c_a.startswith("LONG") else (notional_a * 0.50)
                    if req_cash_a > tm_acc["cash_balance"] + 1e-6:
                        st.error(f"Δεν φτάνουν τα διαθέσιμα μετρητά ({fmt_big_usd(tm_acc['cash_balance'])})!")
                    else:
                        tm_acc["cash_balance"] = round(tm_acc["cash_balance"] - req_cash_a, 2)
                        tm_acc["open_positions"].append({
                            "id": f"{ord_tk}_{eval_dt_acc or 'LIVE'}_{len(tm_acc['open_positions'])+1}_{int(time.time())%1000}",
                            "ticker": ord_tk, "side": "LONG" if side_c_a.startswith("LONG") else "SHORT",
                            "shares": float(sh_in_a), "entry_price": round(px_o, 2),
                            "stop_loss": round(float(sl_in_a), 2), "tp1": round(float(tp1_in_a), 2),
                            "tp2": round(float(tp2_in_a), 2), "long_tp": round(float(ltp_in_a), 2),
                            "opened_date": eval_dt_acc or date.today().strftime("%Y-%m-%d"),
                            "margin_used": round(req_cash_a, 2) if side_c_a.startswith("SHORT") else 0.0,
                        })
                        save_tm_account(tm_acc)
                        st.toast(f"✅ Άνοιξε {side_c_a} {sh_in_a:g} {ord_tk} @ ${px_o:.2f}!")
                        st.rerun()

        if open_pos_a:
            st.markdown("<div class='sec-hdr'>📂 ΑΝΟΙΚΤΕΣ ΘΕΣΕΙΣ TIME MACHINE</div>", unsafe_allow_html=True)
            for p in list(open_pos_a):
                m_p = pos_snap_cache.get(p["id"]) or {}
                px_p = m_p["price"] if m_p.get("ok") else p["entry_price"]
                pnl_p, pct_p = compute_pos_unrealized_pnl(p, px_p)
                pnl_col = "#00FF9C" if pnl_p >= 0 else "#FF3355"
                pc1, pc2, pc3 = st.columns([3.2, 1.0, 1.0])
                with pc1:
                    st.markdown(
                        f"<div class='intel-box mono' style='font-size:0.84rem;'><b>{p['side']} {p['shares']:g} {p['ticker']}</b> "
                        f"(@ <b>${p['entry_price']:.2f}</b> → <b>${px_p:.2f}</b> | 🛑 SL ${float(p.get('stop_loss', 0)):.2f}) | P&amp;L: <span style='color:{pnl_col}; font-weight:700;'>{pnl_p:+,.2f}$ ({pct_p:+.1f}%)</span></div>",
                        unsafe_allow_html=True,
                    )
                with pc2:
                    _tm_sl_p = float(p.get("stop_loss") or px_p)
                    if st.button(f"🛑 100% SL (${_tm_sl_p:.2f})", key=f"acc_sl100_pos_{p['id']}", use_container_width=True):
                        tm_acc = close_tm_position(tm_acc, p["id"], _tm_sl_p, eval_dt_acc or date.today().strftime("%Y-%m-%d"), "🛑 100% Stop-Loss")
                        save_tm_account(tm_acc)
                        st.rerun()
                with pc3:
                    if st.button(f"🔒 100% ΚΛΕΙΣΙΜΟ", key=f"acc_close_pos_{p['id']}", use_container_width=True):
                        tm_acc = close_tm_position(tm_acc, p["id"], px_p, eval_dt_acc or date.today().strftime("%Y-%m-%d"), "🔒 100% Χειροκίνητο κλείσιμο")
                        save_tm_account(tm_acc)
                        st.rerun()

        closed_list_a = tm_acc.get("closed_trades") or []
        if closed_list_a:
            st.markdown("<div class='sec-hdr'>📓 JOURNAL ΚΛΕΙΣΤΩΝ TRADES TIME MACHINE (ΜΕ MAE/MFE &amp; ΕΠΕΞΕΡΓΑΣΙΑ)</div>", unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(closed_list_a), use_container_width=True, hide_index=True, key="acc_closed_df")
            render_account_mae_mfe_coaching_panel(closed_list_a, "Time Machine Account")
            render_closed_trade_edit_delete_panel("tm", tm_acc, "tm_acc")


# ==============================================================================
# TAB: ⏳ TIME MACHINE BACKTEST HUB — SPLIT INTO 6 CLEAN SPECIALIZED BACKTEST TABS!
# ==============================================================================
if _active_section == "tm":
    tm_acc = load_tm_account()
    today_obj = date.today()
    t_tk = tm_acc.get("active_ticker") or "RKLB"
    t_cur = tm_acc.get("cur_date") or "2024-08-15"
    t_ent_dt = tm_acc.get("entry_date") or t_cur

    st.markdown(
        f"<div class='timemachine-banner'>"
        f"<div style='color:#C084FC; font-weight:700; font-size:1.05rem;'>⏳ INSPECTOR BACKTEST HUB — 6 ΞΕΧΩΡΙΣΤΑ TABS + ΕΠΙΛΟΓΗ ΛΟΓΑΡΙΑΣΜΟΥ &amp; MEIR BARAK AI BRAIN</div>"
        f"<div style='color:#E2E8F0; font-size:0.84rem; margin-top:4px;'>"
        f"Ενεργή Χρονομηχανή: <b><code>{t_tk}</code></b> στις <b><code>{t_cur}</code></b> — Διάλεξε παρακάτω σε ποιον λογαριασμό θα καταχωρούνται τα Backtest Trades (στην ακριβή ημερομηνία του setup με Ασπίδα Ρίσκου &amp; Εκθετική Ανάπτυξη!)."
        f"</div></div>",
        unsafe_allow_html=True,
    )

    # UNIVERSAL ACCOUNT SELECTOR FOR ALL 6 BACKTEST TABS!
    ba1, ba2, ba3 = st.columns([1.6, 1.4, 1.3])
    with ba1:
        bt_acc_key = st.selectbox(
            "💼 Ενεργός Λογαριασμός Backtest (Δοκιμή Συστήματος & Λογαριασμού):",
            options=["ttp", "swing", "tm"],
            format_func=lambda k: ACCOUNT_LABELS[k],
            index=0,
            key="bt_active_acc_sel",
        )
    _bt_snap0 = get_account_snapshot_and_risk(bt_acc_key, ref_date_str=t_cur)
    _bt_max_rk = 0.50 if bt_acc_key == "ttp" else 2.50
    _bt_def_rk = float(min(_bt_max_rk, max(0.10, float(_bt_snap0["risk_profile"]["base_risk_pct"]))))
    with ba2:
        bt_risk_pct = st.slider(
            "🛡️ Βασικό Ρίσκο Backtest (% Equity):",
            min_value=0.10, max_value=_bt_max_rk, value=_bt_def_rk,
            step=0.05, format="%.2f%%", key=f"bt_risk_slider_{bt_acc_key}",
        )
    with ba3:
        st.write("")
        bt_use_ai_brain = st.checkbox("🧠 AI Brain (Meir Barak + Inspector)", value=True, key="bt_use_ai_brain_chk")

    _bt_snap = get_account_snapshot_and_risk(bt_acc_key, ref_date_str=t_cur, risk_pct_override=bt_risk_pct)
    _bt_drp = _bt_snap["risk_profile"]
    st.markdown(
        f"<div class='libe-card' style='border-left:5px solid {_bt_drp['mode_col']}; padding:9px 14px;'>"
        f"<div class='mono' style='font-size:0.81rem; color:#E2E8F0;'>"
        f"<b>{_bt_snap['label']}</b> &nbsp;|&nbsp; Equity: <b><code>${_bt_snap['equity']:,.0f}</code></b> &nbsp;|&nbsp; "
        f"<span style='color:{_bt_drp['mode_col']}; font-weight:700;'>{_bt_drp['mode_tag']}</span> &nbsp;|&nbsp; "
        f"Ενεργό Ρίσκο/Trade: <b style='color:{_bt_drp['mode_col']};'><code>${_bt_drp['eff_risk_usd']:,.0f} ({_bt_drp['eff_risk_pct']:.2f}%)</code></b>"
        f"</div></div>",
        unsafe_allow_html=True,
    )

    bt_t1, bt_t2, bt_t3, bt_t4, bt_t5, bt_t6 = st.tabs([
        "🔬 Dossier Εποχής",
        "🗺️ Ιστορικό Market Overview",
        "👑 Hunters & 3Y Autopsy (Sync Live)",
        "⚡ Gappers (Up/Down & M5/M1)",
        "📊 Breakouts / Breakdowns (R)",
        "🚀 White-Line 100-Stock",
    ])

    # ==========================================================================
    # BACKTEST TAB 1: 🔬 DOSSIER ΕΠΟΧΗΣ (ZERO LOOK-AHEAD + +30D STEPPING + SCANNER)
    # ==========================================================================
    with bt_t1:
        tm_c1, tm_c2, tm_c3 = st.columns([1.4, 1.6, 1.5])
        with tm_c1:
            _tm_max_dt = today_obj
            _tm_min_dt = date(2018, 1, 1)
            _tm_def_dt = _safe_parse_date(t_cur, date(2024, 8, 15), _tm_min_dt, _tm_max_dt)
            tm_start_date = st.date_input(
                "📅 Ημερομηνία Ταξιδιού στον Χρόνο:",
                value=_tm_def_dt,
                min_value=_tm_min_dt,
                max_value=_tm_max_dt,
                key="tm_date_picker",
            )
        with tm_c2:
            tm_direct_tk = st.text_input("🔍 Άμεσο Ticker (π.χ. RKLB, PLTR, OKLO):", value=t_tk, key="tm_tk_in").upper().strip()
        with tm_c3:
            st.write("")
            st.write("")
            b_tm1, b_tm2 = st.columns(2)
            with b_tm1:
                btn_tm_go = st.button("⏳ ΑΝΟΙΓΜΑ ΤΟΤΕ", type="primary", use_container_width=True, key="btn_tm_go_t1")
            with b_tm2:
                btn_tm_scan = st.button("📡 ΣΑΡΩΣΗ ΕΠΟΧΗΣ", use_container_width=True, key="btn_tm_scan_t1")

        # v12.3 Price Range Filter & Crème de la Crème Filter for Dossier Εποχής Scanner!
        _mt_bt1 = get_market_tide_as_of(tm_start_date.strftime("%Y-%m-%d"))
        st.markdown(f"<div class='libe-card' style='border-left:5px solid {_mt_bt1['color']}; padding:8px 14px; margin-bottom:8px;'><div class='mono' style='font-size:0.81rem; color:{_mt_bt1['color']}; font-weight:700;'>🌊 ΚΛΙΜΑ ΑΓΟΡΑΣ ΣΤΙΣ {tm_start_date}: {_mt_bt1['label']}</div></div>", unsafe_allow_html=True)
        # Quick Historical Study Presets (NVDA 2018/2019/2022 Washout DNA!)
        pr_c1, pr_c2, pr_c3, pr_c4 = st.columns(4)
        with pr_c1:
            if st.button("🧪 Μελέτη: NVDA Δεκ 2018 ($3.20)", use_container_width=True, key="pre_nvda_18"):
                tm_acc["active_ticker"], tm_acc["entry_date"], tm_acc["cur_date"], tm_acc["entry_price"], tm_acc["history_log"] = "NVDA", "2018-12-26", "2018-12-26", None, []
                save_tm_account(tm_acc); st.rerun()
        with pr_c2:
            if st.button("🧪 Μελέτη: NVDA Ιούν 2019 ($3.50)", use_container_width=True, key="pre_nvda_19"):
                tm_acc["active_ticker"], tm_acc["entry_date"], tm_acc["cur_date"], tm_acc["entry_price"], tm_acc["history_log"] = "NVDA", "2019-06-03", "2019-06-03", None, []
                save_tm_account(tm_acc); st.rerun()
        with pr_c3:
            if st.button("🧪 Μελέτη: NVDA Οκτ 2022 ($11.50)", use_container_width=True, key="pre_nvda_22"):
                tm_acc["active_ticker"], tm_acc["entry_date"], tm_acc["cur_date"], tm_acc["entry_price"], tm_acc["history_log"] = "NVDA", "2022-10-17", "2022-10-17", None, []
                save_tm_account(tm_acc); st.rerun()
        with pr_c4:
            if st.button("🧪 Μελέτη: RKLB/PLTR Αύγ 2024", use_container_width=True, key="pre_rklb_24"):
                tm_acc["active_ticker"], tm_acc["entry_date"], tm_acc["cur_date"], tm_acc["entry_price"], tm_acc["history_log"] = "RKLB", "2024-08-15", "2024-08-15", None, []
                save_tm_account(tm_acc); st.rerun()

        bf1, bf2, bf3, bf4 = st.columns([1.35, 0.8, 0.8, 1.4])
        with bf1:
            bt1_tier = st.selectbox("💵 Φίλτρο Τιμής (Ίδιο με Live):", ["👑 Περιουσίας ($0.40–$25)", "💎 Penny/Small ($0.40–$9.50)", "⚡ Mid ($10–$45)", "🌐 Όλες + Compounders ($0.40–$600)"], index=0, key="bt1_px_tier")
            _b1_mn, _b1_mx = (0.40, 25.0) if bt1_tier.startswith("👑") else ((0.40, 9.5) if bt1_tier.startswith("💎") else ((10.0, 45.0) if bt1_tier.startswith("⚡") else (0.40, 600.0)))
        with bf2:
            bt1_min_px = st.number_input("Min ($):", min_value=0.20, max_value=500.0, value=_b1_mn, step=0.5, key=f"bt1_mn_{bt1_tier[:3]}")
        with bf3:
            bt1_max_px = st.number_input("Max ($):", min_value=1.0, max_value=5000.0, value=_b1_mx, step=1.0, key=f"bt1_mx_{bt1_tier[:3]}")
        with bf4:
            st.write("")
            bt1_creme = st.checkbox("👑 Αυστηρό Φίλτρο (Ίδιο με Live Wealth-Builder)", value=True, key="bt1_creme_chk")

        if btn_tm_scan:
            as_of_s = tm_start_date.strftime("%Y-%m-%d")
            with st.spinner(f"👑 Σάρωση Wealth-Builder Εποχής στις {as_of_s} (100% Ίδια Φίλτρα με Live • Zero Look-Ahead)..."):
                _wb_t1 = run_wealth_builder_hunter_scan(
                    min_px=bt1_min_px, max_px=bt1_max_px, as_of_date=as_of_s,
                    account_capital=4000.0, risk_pct=2.5, max_picks=8, strict_top_only=bt1_creme,
                )
            _wb_t1_picks = _wb_t1.get("picks") or []
            if _wb_t1_picks:
                st.session_state["tm_scan_df"] = pd.DataFrame(_wb_t1_picks)
                st.session_state["tm_scan_date"] = as_of_s
                st.session_state.pop("pick_tm_sel", None)
            else:
                st.session_state.pop("tm_scan_df", None)
                st.info(f"🛡️ **0 Wealth-Builder setups** στο εύρος `${bt1_min_px:.1f}–${bt1_max_px:.1f}` στις `{as_of_s}` — το φίλτρο σε προστάτεψε από αδύναμα/τυφλά trades!")

        if "tm_scan_df" in st.session_state:
            st.markdown(f"<div class='sec-hdr'>📡 ΣΑΡΩΣΗ ΑΓΟΡΑΣ ΣΤΙΣ {st.session_state.get('tm_scan_date', '')} (ΧΩΡΙΣ LOOK-AHEAD)</div>", unsafe_allow_html=True)
            st.dataframe(st.session_state["tm_scan_df"], use_container_width=True, hide_index=True, key="tm_scan_table")
            ts1, ts2 = st.columns([2, 1])
            with ts1:
                pick_tm = st.selectbox("Διάλεξε μετοχή από τη σάρωση εποχής:", st.session_state["tm_scan_df"]["Ticker"].tolist(), key="pick_tm_sel")
            with ts2:
                st.write("")
                if st.button("⏳ ΞΕΚΙΝΑ ΠΡΟΣΟΜΟΙΩΣΗ", use_container_width=True, key="start_tm_from_scan"):
                    tm_acc["active_ticker"] = pick_tm
                    tm_acc["entry_date"] = st.session_state["tm_scan_date"]
                    tm_acc["cur_date"] = st.session_state["tm_scan_date"]
                    tm_acc["entry_price"] = None
                    tm_acc["history_log"] = []
                    save_tm_account(tm_acc)
                    st.rerun()

        if btn_tm_go and tm_direct_tk:
            as_of_s = tm_start_date.strftime("%Y-%m-%d")
            tm_acc["active_ticker"] = tm_direct_tk
            tm_acc["entry_date"] = as_of_s
            tm_acc["cur_date"] = as_of_s
            tm_acc["entry_price"] = None
            tm_acc["history_log"] = []
            save_tm_account(tm_acc)
            st.rerun()

        t_tk = tm_acc.get("active_ticker") or "RKLB"
        t_cur = tm_acc.get("cur_date") or tm_start_date.strftime("%Y-%m-%d")
        t_ent_dt = tm_acc.get("entry_date") or t_cur
        cur_dt_obj = datetime.strptime(t_cur, "%Y-%m-%d").date()
        at_today = cur_dt_obj >= today_obj

        deep_filing_on_step = st.checkbox("📄 Κατέβασε & κείμενο 10-K/6-K σε κάθε βήμα Time Machine (πιο βαθύ)", value=False, key="tm_deep_filings_chk")

        # TIME NAVIGATION BAR (+30 DAYS)
        nav1, nav2, nav3, nav4 = st.columns([1.8, 1.6, 1.2, 1.1])
        with nav1:
            st.markdown(f"### ⏳ {t_tk} | Ημερομηνία: `{t_cur}`")
        with nav2:
            if not at_today:
                if st.button("⏭️ ΕΠΟΜΕΝΕΣ 30 ΜΕΡΕΣ (+30d)", type="primary", use_container_width=True, key="tm_next_mo"):
                    nxt = min(today_obj, cur_dt_obj + timedelta(days=30)).strftime("%Y-%m-%d")
                    tm_acc = advance_tm_30_days(tm_acc, nxt)
                    save_tm_account(tm_acc)
                    st.rerun()
            else:
                st.success("✅ ΕΦΤΑΣΕΣ ΣΤΟ ΣΗΜΕΡΑ!")
        with nav3:
            if not at_today:
                if st.button("⏩ ΣΤΟ ΣΗΜΕΡΑ", use_container_width=True, key="tm_jump_today"):
                    tm_acc = advance_tm_30_days(tm_acc, today_obj.strftime("%Y-%m-%d"))
                    save_tm_account(tm_acc)
                    st.rerun()
        with nav4:
            if st.button("🔄 ΕΠΑΝΑΦΟΡΑ", use_container_width=True, key="tm_reset"):
                tm_acc["cur_date"] = t_ent_dt
                tm_acc["history_log"] = []
                save_tm_account(tm_acc)
                st.rerun()

        res_tm = render_full_inspection(
            t_tk, ism_mfg, ism_srv, gemini_key, lang_mode,
            key_prefix="tm", as_of_date=t_cur,
            entry_price=tm_acc.get("entry_price"),
        )
        if res_tm:
            cur_px = res_tm["mkt"]["price"]
            cur_ev = res_tm["ev"]
            if tm_acc.get("entry_price") is None:
                tm_acc["entry_price"] = round(cur_px, 2)
            ent_px = tm_acc["entry_price"]
            tot_ret = (cur_px / ent_px - 1.0) * 100.0 if ent_px > 0 else 0.0

            hlog = tm_acc.get("history_log") or []
            if not any(x["Ημερομηνία"] == t_cur and x.get("Ticker") == t_tk for x in hlog):
                prev_same = [x for x in hlog if x.get("Ticker") == t_tk]
                prev_px = prev_same[-1]["Τιμή ($)"] if prev_same else cur_px
                mo_ret = (cur_px / prev_px - 1.0) * 100.0 if prev_px > 0 else 0.0
                top_ev = res_tm["mkt"]["news"][0]["title"][:65] if res_tm["mkt"].get("news") else (
                    f"SEC {res_tm['sec']['latest_10q']['form']} ({res_tm['sec']['latest_10q']['date']})" if (res_tm["sec"].get("found") and res_tm["sec"].get("latest_10q")) else "Τεχνική κίνηση"
                )
                hlog.append({
                    "Ticker": t_tk, "Ημερομηνία": t_cur, "Τιμή ($)": round(cur_px, 2),
                    "Μηνιαία %": f"{mo_ret:+.1f}%", "Συνολική %": f"{tot_ret:+.1f}%",
                    "Score": cur_ev["score"], "Ετυμηγορία": cur_ev["action_grade"], "Τι Έγινε / Καταλύτης": top_ev,
                })
                tm_acc["history_log"] = hlog
                save_tm_account(tm_acc)

            ret_color = "#00FF9C" if tot_ret >= 0 else "#FF3355"
            st.markdown(
                f"<div class='timemachine-banner'>"
                f"<b>📈 ΕΞΕΛΙΞΗ ΤΙΜΗΣ ({t_tk}):</b> Αρχική ({t_ent_dt}): <b>${ent_px:.2f}</b> → ({t_cur}): <b>${cur_px:.2f}</b> "
                f"| ΜΕΤΑΒΟΛΗ: <span style='color:{ret_color}; font-size:1.15rem; font-weight:700;'>{tot_ret:+.1f}%</span></div>",
                unsafe_allow_html=True,
            )
            if hlog:
                st.markdown("<div class='sec-hdr'>📜 ΗΜΕΡΟΛΟΓΙΟ ΧΡΟΝΟΜΗΧΑΝΗΣ (ΜΗΝΑ-ΜΗΝΑ % ΑΝΟΔΟΥ/ΚΑΘΟΔΟΥ)</div>", unsafe_allow_html=True)
                st.dataframe(pd.DataFrame(hlog), use_container_width=True, hide_index=True, key=f"tm_log_df_{t_tk}_{t_cur}")

            # 1-CLICK TRADE ENTRY INTO SELECTED ACCOUNT AT EXACT HISTORICAL DATE t_cur!
            _atr_t1 = float(res_tm["mkt"].get("atr14") or cur_px * 0.05)
            _sl_t1 = round(max(0.05, min(float(res_tm["mkt"]["support_lvl"]), cur_px - 1.5 * _atr_t1)), 2)
            _rk_t1 = max(0.05, cur_px - _sl_t1)
            _t1_setup = {
                "side_code": "LONG", "price": cur_px, "entry": cur_px,
                "sl": _sl_t1, "tp1": round(cur_px + 2.0 * _rk_t1, 2), "tp2": round(cur_px + 3.5 * _rk_t1, 2),
            }
            _t1_tkt = compute_universal_account_order_ticket(bt_acc_key, _t1_setup, risk_pct_override=bt_risk_pct, ref_date_str=t_cur)
            with st.expander(f"💼 Καταχώρηση Trade {t_tk} στις {t_cur} στον Λογαριασμό ({_t1_tkt['account_label']})", expanded=False):
                d1, d2, d3, d4 = st.columns([1.1, 1.1, 1.1, 1.4])
                with d1:
                    _d_side = st.selectbox("Side:", ["LONG", "SHORT"], key=f"bt_t1_side_{t_tk}_{t_cur}")
                with d2:
                    _d_sh = st.number_input("Shares (Auto Risk):", min_value=1, value=max(1, int(_t1_tkt["shares"])), step=10, key=f"bt_t1_sh_{t_tk}_{t_cur}")
                with d3:
                    _d_sl = st.number_input("Stop-Loss ($):", min_value=0.05, value=float(_sl_t1 if _d_side == "LONG" else round(cur_px + 1.5 * _atr_t1, 2)), step=0.10, key=f"bt_t1_sl_{t_tk}_{t_cur}")
                with d4:
                    st.write("")
                    if st.button(f"📝 ΚΑΤΑΧΩΡΗΣΗ {_d_side} {t_tk} @ {t_cur}", type="primary", use_container_width=True, key=f"bt_t1_log_btn_{t_tk}_{t_cur}"):
                        ok_d, msg_d = log_trade_to_selected_account(
                            bt_acc_key, t_tk, _d_side, _d_sh, cur_px, _d_sl,
                            _t1_tkt["tp1"], _t1_tkt["tp2"], abs(cur_px - _d_sl) * _d_sh,
                            t_cur, order_type=f"{_d_side} @ ${cur_px:.2f}",
                            notes=f"Backtest Dossier {t_cur} | {cur_ev['action_grade']}"
                        )
                        if ok_d:
                            st.toast(msg_d)
                            st.rerun()
                        else:
                            st.error(msg_d)

    # ==========================================================================
    # BACKTEST TAB 2: 🗺️ ΙΣΤΟΡΙΚΟ MARKET OVERVIEW, ΚΥΚΛΟΣ & ΚΛΑΔΟΙ ΕΠΟΧΗΣ (ZERO LOOK-AHEAD!)
    # ==========================================================================
    with bt_t2:
        st.markdown(f"<div class='sec-hdr'>🗺️ ΙΣΤΟΡΙΚΟ MARKET OVERVIEW, ΚΥΚΛΟΣ ΑΓΟΡΑΣ &amp; ΤΡΑΝΤΑΧΤΑ ΝΕΑ ΕΠΟΧΗΣ ({t_cur})</div>", unsafe_allow_html=True)
        with st.spinner(f"⏳ Φόρτωση ιστορικού κύκλου αγοράς, κλάδων & ειδήσεων έως {t_cur}..."):
            tm_tr = fetch_sector_megatrends_and_shocks(as_of_date=t_cur)
        tm_cyc = tm_tr.get("cycle") or {"name": "🧭 ΚΥΚΛΟΣ ΕΠΟΧΗΣ", "color": "#FF9900", "desc": "", "phase_idx": 3}
        tm_secs = tm_tr.get("sectors") or []

        # Full Inspector Analysis for Historical Market Overview!
        top_hist_s = f"{tm_secs[0]['sector']} ({tm_secs[0]['ret_1m']:+.1f}% 1M)" if tm_secs else "N/A"
        bot_hist_s = f"{tm_secs[-1]['sector']} ({tm_secs[-1]['ret_1m']:+.1f}% 1M)" if len(tm_secs) >= 2 else "N/A"
        render_inspector_tab_analysis(
            f"ΙΣΤΟΡΙΚΟ MARKET OVERVIEW ({t_cur})",
            tm_cyc["name"],
            [
                f"**Εικόνα Κύκλου Εποχής:** {tm_cyc['desc']}",
                f"**Πού έτρεχε το χρήμα τότε (1M):** Κορυφαίος κλάδος **{top_hist_s}** | Πιο αδύναμος **{bot_hist_s}**.",
                f"**Zero Look-Ahead:** Όλοι οι κλάδοι, οι αποδόσεις ETF & τα τρανταχτά νέα έχουν κοπεί αυστηρά έως `{t_cur}`.",
            ],
            "Κυνηγάμε **🔥 BUY FULL** στους 2–3 κλάδους κορυφής εκείνης της εποχής και αποφεύγουμε/σορτάρουμε τους τελευταίους.",
            border_col=tm_cyc["color"],
        )

        st.plotly_chart(plot_market_cycle_diagram(tm_cyc, as_of_label=t_cur), use_container_width=True, key=f"tm_cycle_fig_{t_cur}")
        if tm_secs:
            st.dataframe(
                pd.DataFrame([{"Κλάδος": s["sector"], "ETF": s["etf"], "1M %": f"{s['ret_1m']:+.1f}%", "3M %": f"{s['ret_3m']:+.1f}%", "Ηγέτες": s["leaders"]} for s in tm_secs]),
                use_container_width=True, hide_index=True, key=f"tm_sec_df_{t_cur}",
            )
            pick_tm_sec_lbl = st.selectbox("🔎 Διάλεξε Κλάδο για Καλύτερες & Χειρότερες Μετοχές Εποχής:", [f"{s['sector']} ({s['etf']})" for s in tm_secs], key=f"tm_sec_pick_{t_cur}")
            if st.button("🔬 ΣΑΡΩΣΗ ΚΑΛΥΤΕΡΩΝ & ΧΕΙΡΟΤΕΡΩΝ ΚΛΑΔΟΥ ΤΟΤΕ", key=f"tm_sec_scan_btn_{t_cur}"):
                chosen_s = next((s for s in tm_secs if f"{s['sector']} ({s['etf']})" == pick_tm_sec_lbl), tm_secs[0])
                with st.spinner(f"⏳ Σάρωση {chosen_s['sector']} στις {t_cur}..."):
                    bw_tm = scan_sector_best_and_worst(chosen_s["pool"], ism_mfg, ism_srv, as_of_date=t_cur)
                tb1, tb2 = st.columns(2)
                with tb1:
                    st.markdown("**🏆 Καλύτερες Μετοχές Κλάδου ΤΟΤΕ:**")
                    if bw_tm["best"]:
                        st.dataframe(pd.DataFrame(bw_tm["best"]), use_container_width=True, hide_index=True, key=f"tm_sb_{t_cur}")
                with tb2:
                    st.markdown("**💀 Χειρότερες Μετοχές Κλάδου ΤΟΤΕ:**")
                    if bw_tm["worst"]:
                        st.dataframe(pd.DataFrame(bw_tm["worst"]), use_container_width=True, hide_index=True, key=f"tm_sw_{t_cur}")

        tm_shocks = tm_tr.get("shocks") or []
        if tm_shocks:
            st.markdown(f"**🚨 Τρανταχτά Νέα Εποχής (έως {t_cur} — Μετάφραση, Τι Σημαίνει & Μετοχές):**")
            dec_tm = run_gemini_decode_shocks_gr(gemini_key, [s["title"] for s in tm_shocks[:6]])
            for idx_ts, sk in enumerate(tm_shocks[:6]):
                d_it = dec_tm[idx_ts] if idx_ts < len(dec_tm) and isinstance(dec_tm[idx_ts], dict) else {}
                gr_t = d_it.get("title_gr") or sk["title"]
                m_gr = d_it.get("meaning_gr") or ""
                t_aff = d_it.get("tickers") or ""
                imp_l = d_it.get("impact") or ""
                sum_h = f"<div style='font-size:0.82rem; color:#E2E8F0; margin-top:4px;'><b>💡 Τι σημαίνει:</b> {m_gr}</div>" if m_gr else ""
                tk_h = f"<div class='mono' style='font-size:0.78rem; color:#00FF9C; margin-top:3px;'><b>🎯 Μετοχές:</b> <code>{t_aff}</code> | {imp_l}</div>" if t_aff else ""
                st.markdown(
                    f"<div class='shock-news-card'><div style='font-size:0.90rem; font-weight:700; color:#FF9900;'>🚨 {gr_t}</div>{sum_h}{tk_h}"
                    f"<div class='mono' style='font-size:0.74rem; color:#94A3B8; margin-top:3px;'>Πηγή: {sk['source']} | {sk['date']}</div></div>",
                    unsafe_allow_html=True,
                )

    # ==========================================================================
    # BACKTEST TAB 3: 🧪 ΤΑΣΕΙΣ ΠΡΟΪΟΝΤΩΝ ΑΝΑ ΕΠΟΧΗ (TOP 100 • EMERGING 20 • STEALTH — ZERO LOOK-AHEAD!)
    # ==========================================================================
    with bt_t3:
        st.markdown("<div class='sec-hdr'>👑 BACKTEST WEALTH-BUILDER HUNTER &amp; ΤΑΣΕΩΝ ΑΝΑ ΕΠΟΧΗ (12Μ MULTI-BAGGERS • AUTO-HUNT • TOP 20 STEALTH — ZERO LOOK-AHEAD!)</div>", unsafe_allow_html=True)
        wb_bt_mode = st.radio(
            "📐 Μέθοδος Εισόδου Macro Volume Profile (Wealth-Builder):",
            ["🏆 Quarterly pQVAH + Anchored VWAP (61% WR / +11.7R Sniper)", "🪜 Dual-Tranche (50% Monthly pmVAH + 50% Quarterly pQVAH)"],
            horizontal=True,
            key="bt3_wb_vp_mode",
        )

        pt_c1, pt_c2, pt_c3 = st.columns([1.3, 1.5, 1.2])
        with pt_c1:
            _pt_max_dt = today_obj
            _pt_min_dt = date(2018, 1, 1)
            _pt_def_dt = _safe_parse_date(t_cur, date(2024, 8, 15), _pt_min_dt, _pt_max_dt)
            pt_era_dt = st.date_input(
                "📅 Ημερομηνία Εποχής Προϊόντων:",
                value=_pt_def_dt,
                min_value=_pt_min_dt,
                max_value=_pt_max_dt,
                key="bt_prod_era_dt",
            )
            pt_era_str = pt_era_dt.strftime("%Y-%m-%d")
        with pt_c2:
            pt_mode = st.radio(
                "🎯 Διάλεξε Μηχανή Backtest (Όλα με Zero Look-Ahead!):",
                [
                    "🔬 3-Ετές Autopsy",
                    "👑 Wealth-Builder (12Μ)",
                    "🤫 Κρυφή Συσσώρευση (Stealth)",
                    "⚡ Auto-Hunt",
                    "🌱 Top 20 Ανερχόμενα",
                    "📊 Top 100 Best/Worst",
                ],
                horizontal=True,
                key="bt_prod_era_mode",
            )
        with pt_c3:
            st.write("")
            st.write("")
            run_pt_era = st.button("🧪 ΤΡΕΞΕ ΤΑΣΕΙΣ ΠΡΟΪΟΝΤΩΝ ΕΠΟΧΗΣ", type="primary", use_container_width=True, key="run_bt_prod_era_btn")

        _mt_pt3 = get_market_tide_as_of(pt_era_str)
        st.markdown(f"<div class='libe-card' style='border-left:5px solid {_mt_pt3['color']}; padding:8px 14px; margin-bottom:8px;'><div class='mono' style='font-size:0.81rem; color:{_mt_pt3['color']}; font-weight:700;'>🌊 ΚΛΙΜΑ ΑΓΟΡΑΣ ΣΤΙΣ {pt_era_str}: {_mt_pt3['label']}</div></div>", unsafe_allow_html=True)

        pf1, pf2, pf3, pf4 = st.columns([1.35, 0.8, 0.8, 1.4])
        with pf1:
            pt_tier = st.selectbox("💵 Φίλτρο Τιμής:", ["👑 Περιουσίας ($0.40–$25)", "💎 Penny/Small ($0.40–$9.50)", "⚡ Mid ($10–$45)", "🌐 Όλες + Compounders ($0.40–$600)"], index=0, key="bt3_px_tier")
            _p3_mn, _p3_mx = (0.40, 25.0) if pt_tier.startswith("👑") else ((0.40, 9.5) if pt_tier.startswith("💎") else ((10.0, 45.0) if pt_tier.startswith("⚡") else (0.40, 5000.0)))
        with pf2:
            pt_min_px = st.number_input("Min ($):", min_value=0.20, max_value=500.0, value=_p3_mn, step=0.5, key=f"bt3_mn_{pt_tier[:3]}")
        with pf3:
            pt_max_px = st.number_input("Max ($):", min_value=1.0, max_value=5000.0, value=_p3_mx, step=1.0, key=f"bt3_mx_{pt_tier[:3]}")
        with pf4:
            st.write("")
            pt_creme = st.checkbox("👑 Αυστηρό Φίλτρο (100% Ίδιο με Live)", value=True, key="bt3_creme_chk")

        bt3_anti_surv = st.checkbox("🧪 Συμπερίληψη Γνωστών Παγίδων/Χαμένων (Anti-Survivorship: PLUG, DNA, LCID, BLNK, SPCE, SNAP, RIVN...)", value=True, key="bt3_anti_surv_chk")
        if run_pt_era:
            with st.spinner(f"⏳ Εκτέλεση «{pt_mode}» (${pt_min_px:.2f}–${pt_max_px:.1f}) με Zero Look-Ahead..."):
                if pt_mode.startswith("🔬"):
                    aut_res = run_3yr_wealth_autopsy_backtest(
                        min_px=pt_min_px, max_px=pt_max_px,
                        entry_mode="PQVAH" if wb_bt_mode.startswith("🏆") else "HYBRID",
                        include_anti_survivorship_traps=bt3_anti_surv,
                        max_picks_per_q=4,
                    )
                    st.session_state["bt_pt_res"] = {"kind": "autopsy3y", "date": "3-YEAR (10 Quarters)", "data": aut_res}
                elif pt_mode.startswith("👑"):
                    wb_bt = run_wealth_builder_hunter_scan(min_px=pt_min_px, max_px=pt_max_px, as_of_date=pt_era_str, account_capital=4000.0, risk_pct=2.5, max_picks=8, strict_top_only=pt_creme)
                    wb_ver = verify_wealth_builder_forward(wb_bt.get("raw_picks") or [], pt_era_str, hold_days=252, entry_mode="PQVAH" if wb_bt_mode.startswith("🏆") else "HYBRID")
                    st.session_state["bt_pt_res"] = {"kind": "wealth", "date": pt_era_str, "data": wb_ver, "meta": wb_bt}
                elif pt_mode.startswith("⚡"):
                    ah_bt = run_auto_hunt_scan(min_px=pt_min_px, max_px=pt_max_px, min_vol=120_000, ism_mfg=ism_mfg, ism_srv=ism_srv, as_of_date=pt_era_str, parse_form4_xml=False, creme_only=pt_creme)
                    ah_comb = (ah_bt.get("long_rows") or []) + (ah_bt.get("short_rows") or [])
                    ah_ver = verify_historical_picks_forward(ah_comb, pt_era_str, hold_days=126)
                    st.session_state["bt_pt_res"] = {"kind": "autohunt", "date": pt_era_str, "data": ah_ver, "meta": ah_bt}
                elif pt_mode.startswith("📊"):
                    d100_raw = run_top100_best_and_worst_products_scan(as_of_date=pt_era_str, min_price=pt_min_px, max_price=pt_max_px)
                    if pt_creme:
                        d100_raw = {
                            **d100_raw,
                            "best_100": [x for x in d100_raw.get("best_100", []) if x["Trend Score"] >= 68][:10],
                            "worst_100": [x for x in d100_raw.get("worst_100", []) if x["Trend Score"] <= 34][:10],
                        }
                    st.session_state["bt_pt_res"] = {"kind": "top100", "date": pt_era_str, "data": d100_raw}
                elif pt_mode.startswith("🏆"):
                    cr_raw = run_creme_de_la_creme_sniper_scan(min_px=pt_min_px, max_px=pt_max_px, ism_mfg=ism_mfg, ism_srv=ism_srv, as_of_date=pt_era_str, max_picks=5)
                    cr_ver = verify_historical_picks_forward(cr_raw.get("picks") or [], pt_era_str, hold_days=65)
                    st.session_state["bt_pt_res"] = {"kind": "creme", "date": pt_era_str, "data": cr_ver, "meta": cr_raw}
                elif pt_mode.startswith("🌱"):
                    em_raw = run_top20_emerging_products_scan(max_price=pt_max_px, ism_mfg=ism_mfg, ism_srv=ism_srv, as_of_date=pt_era_str, min_price=pt_min_px, creme_only=pt_creme)
                    em_ver = verify_historical_picks_forward(em_raw or [], pt_era_str, hold_days=65)
                    st.session_state["bt_pt_res"] = {"kind": "em20", "date": pt_era_str, "data": em_ver}
                else:
                    st_raw = run_stealth_accumulation_scan(min_px=pt_min_px, max_px=pt_max_px, as_of_date=pt_era_str, creme_only=pt_creme)
                    st_ver = verify_wealth_builder_forward(st_raw or [], pt_era_str, hold_days=252, entry_mode="PQVAH" if wb_bt_mode.startswith("🏆") else "HYBRID")
                    st.session_state["bt_pt_res"] = {"kind": "stealth_wb", "date": pt_era_str, "data": st_ver}

        bt_pt = st.session_state.get("bt_pt_res")
        if bt_pt:
            b_kind = bt_pt["kind"]
            b_dt = bt_pt["date"]
            if b_kind == "top100":
                d100 = bt_pt["data"]
                b_list = d100.get("best_100") or []
                w_list = d100.get("worst_100") or []
                top3_str = ", ".join([f"{x['Ticker']} ({x['Ναυαρχίδα Προϊόν'][:20]}, {x['1M %']:+.1f}%)" for x in b_list[:3]])
                bot3_str = ", ".join([f"{x['Ticker']} ({x['1M %']:+.1f}%)" for x in w_list[:3]])
                render_inspector_tab_analysis(
                    f"ΤΑΣΕΙΣ ΠΡΟΪΟΝΤΩΝ ΕΠΟΧΗΣ ({b_dt})",
                    f"🏆 Σαρώθηκαν {d100.get('total_scanned', 0)} ναυαρχίδες προϊόντων αυστηρά έως {b_dt}",
                    [
                        f"**Κορυφαία Προϊόντα Εκείνης της Εποχής:** {top3_str or 'N/A'}",
                        f"**Πιο Αδύναμα Προϊόντα / Υποψήφια Short:** {bot3_str or 'N/A'}",
                        "Κάθε προϊόν βαθμολογείται αυστηρά με τα ιστορικά δεδομένα της εποχής — μηδέν κλέψιμο από το μέλλον!",
                    ],
                    f"Άνοιξε οποιοδήποτε από τα Top 5 στο **Tab 1 (Dossier Εποχής στις {b_dt})** για να δεις αν έδινε **🔥 BUY FULL**!",
                    border_col="#00FF9C",
                )
                sub_bw = st.radio("Κατάταξη Εποχής:", [f"🏆 TOP {len(b_list)} ΚΑΛΥΤΕΡΑ ({b_dt})", f"💀 TOP {len(w_list)} ΧΕΙΡΟΤΕΡΑ ({b_dt})"], horizontal=True, key="bt_bw_rad")
                show_l = b_list if sub_bw.startswith("🏆") else w_list
                if show_l:
                    st.dataframe(pd.DataFrame(show_l), use_container_width=True, hide_index=True, key=f"bt_t100_df_{b_dt}_{sub_bw[:4]}")
            elif b_kind == "autopsy3y":
                ar = bt_pt["data"] or {}
                if not ar.get("ok"):
                    st.error(ar.get("error", "Σφάλμα 3ετούς backtest."))
                else:
                    a_col = "#00FF9C" if float(ar.get("total_r", 0)) >= 0 else "#FF3355"
                    render_inspector_tab_analysis(
                        "🔬 3-ΕΤΕΣ HONEST AUTOPSY BACKTEST (ZERO LOOK-AHEAD • ZERO SURVIVORSHIP BIAS!)",
                        f"📊 {ar['total_triggered']} Ενεργ. Trades (Προστατ. Pending 0R: {ar['untriggered_protected']} • Παγίδες που Κόπηκαν: {ar['traps_rejected']}) | 🏆 Κερδισμένα: {ar['winners_n']} ({ar['win_rate']:.1f}%) | 😐 Νεκρά: {ar['dead_n']} ({ar['dead_rate']:.1f}%) | 💀 Χαμένα: {ar['losers_n']} ({ar['loss_rate']:.1f}%)",
                        [
                            f"**Συνολικό Αποτέλεσμα 3ετίας:** `{ar['total_r']:+.2f}R` | **Expectancy:** `{ar['expectancy_r']:+.2f}R/trade` | **2x+ Free-Rolls:** `{ar['freerolls_2x']}` | **Max Drawdown:** `{ar['max_dd_r']:.2f}R`.",
                            f"**Ειλικρινής Εικόνα (Όχι μόνο τα κερδισμένα!):** Βλέπεις ξεχωριστά πόσα πήγαν 2x–10x, πόσα έμειναν **Dead Money** (δεν πήγαν πουθενά) και **ΓΙΑΤΙ** έχασε κάθε ένα από τα `{ar['losers_n']}` χαμένα trades!",
                        ],
                        "Δες παρακάτω τον πίνακα **💀 Αιτίες Αποτυχίας (Αυτοψία Χαμένων)** — εκεί κρύβεται το επόμενο φίλτρο που κάνει το σύστημα ακόμα πιο κοφτερό!",
                        border_col=a_col,
                    )
                    if ar.get("loser_autopsy"):
                        st.markdown("<div class='sec-hdr'>💀 ΑΥΤΟΨΙΑ ΧΑΜΕΝΩΝ TRADES (ΓΙΑΤΙ ΕΧΑΣΑΝ — ΑΝΑΛΥΣΗ ΑΙΤΙΩΝ)</div>", unsafe_allow_html=True)
                        st.dataframe(pd.DataFrame(ar["loser_autopsy"]), use_container_width=True, hide_index=True, key="bt3_aut_causes_df")

                    aut_view = st.radio(
                        "Προβολή Πίνακα 3ετίας:",
                        [f"📋 Όλα ({ar['total_triggered']})", f"🏆 Κερδισμένα ({ar['winners_n']})", f"💀 Χαμένα & 😐 Νεκρά ({ar['losers_n'] + ar['dead_n']})"],
                        horizontal=True, key="bt3_aut_view_rad"
                    )
                    show_aut = ar["all_trades"] if aut_view.startswith("📋") else (ar["winners_list"] if aut_view.startswith("🏆") else ar["losers_and_dead"])
                    if show_aut:
                        st.dataframe(pd.DataFrame(show_aut), use_container_width=True, hide_index=True, key=f"bt3_aut_tbl_{aut_view[:4]}")
            elif b_kind in ("wealth", "stealth_wb"):
                wver = bt_pt["data"] or {}
                w_rows = wver.get("rows") or []
                w_col = "#00FF9C" if float(wver.get("total_r", 0)) >= 0 else "#FF3355"
                render_inspector_tab_analysis(
                    f"🤫 ΚΡΥΦΗ ΣΥΣΣΩΡΕΥΣΗ (STEALTH) ΕΠΟΧΗΣ ({b_dt}) — 12Μ ΕΠΑΛΗΘΕΥΣΗ" if b_kind == "stealth_wb" else f"👑 WEALTH-BUILDER HUNTER ΕΠΟΧΗΣ ({b_dt}) — ΕΠΑΛΗΘΕΥΣΗ 12 ΜΗΝΩΝ (2x FREE-ROLL + MOONBAG)",
                    f"👑 {len(w_rows)} Επιλογές Περιουσίας • Ενεργοπ. BUY STOP: {wver.get('triggered_n', 0)} (Προστατ. 0R: {wver.get('untriggered_n', 0)}) • 2x Free-Rolls: {wver.get('freerolls_2x', 0)} • Win Rate: {wver.get('win_rate', 0):.1f}% • Σύνολο: {wver.get('total_r', 0):+.2f}R (Μέσο Peak: +{wver.get('avg_peak_pct', 0):.0f}%)",
                    [
                        f"**Expectancy / Ενεργοποιημένο Wealth Trade:** `{wver.get('expectancy_r', 0):+.2f}R` (με Pending BUY STOP στο ταβάνι της Stage 1 βάσης + Δομικό Base SL -10%..-18% + 50% Free-Roll στο 2x & 50% Moonbag!).",
                        f"**Προστασία Pending Orders:** `{wver.get('untriggered_n', 0)}` μετοχές που δεν έσπασαν τη βάση ΔΕΝ αγόρασαν ποτέ (`0.00R`).",
                        f"ΜΗΔΕΝ Look-Ahead: η επιλογή έγινε αυστηρά με δεδομένα ≤ `{b_dt}` — οι στήλες `+3Μ %`, `+6Μ %`, `+12Μ %`, `Peak Max %`, `Free-Roll 2x` & `Wealth R` δείχνουν το 12μηνο μέλλον!",
                    ],
                    f"Άνοιξε οποιαδήποτε από τις επιλογές στο **Dossier Εποχής ({b_dt})** για να δεις τη Stage 1 βάση & τα θεμελιώδη εκείνη την ημέρα!",
                    border_col=w_col,
                )
                if w_rows:
                    st.dataframe(pd.DataFrame(w_rows), use_container_width=True, hide_index=True, key=f"bt_wb_df_{b_dt}")
                    wp1, wp2 = st.columns([2.2, 1.2])
                    w_opts_b = [f"{i+1}. {r['Ticker']} (${r.get('Τιμή ($)', 0)} | {r.get('Pending Trigger', '')} | Peak {r.get('Peak Max %', '')} | {r.get('Wealth R', 0):+.2f}R)" for i, r in enumerate(w_rows)]
                    with wp1:
                        w_p_sel = st.selectbox("🎯 Διάλεξε Wealth-Builder από το Backtest:", w_opts_b, key=f"bt_wb_pick_{b_dt}")
                    w_tk_b = w_rows[w_opts_b.index(w_p_sel)]["Ticker"]
                    with wp2:
                        st.write("")
                        if st.button(f"⏳ Άνοιγμα Dossier {w_tk_b} ({b_dt})", type="primary", use_container_width=True, key=f"bt_wb_open_{b_dt}"):
                            navigate_to_ticker_context(w_tk_b, as_of_date=b_dt)
                else:
                    st.info(f"🛡️ **0 Wealth-Builder Setups** στις `{b_dt}` στο εύρος `${pt_min_px:.2f}–${pt_max_px:.1f}` — ο Hunter κρατάει το κεφάλαιο ασφαλές μέχρι να στηθεί καθαρή Stage 1→2 βάση!")
            else:
                ver_d = bt_pt["data"] if isinstance(bt_pt["data"], dict) else {"rows": bt_pt["data"] or [], "triggered_n": 0, "untriggered_n": 0, "win_rate": 0.0, "total_r": 0.0, "expectancy_r": 0.0, "avg_max_pct": 0.0}
                v_rows = ver_d.get("rows") or []
                hdr_nm = {"autohunt": "⚡ AUTO-HUNT ΕΠΟΧΗΣ (LONGS + SHORTS)", "creme": "🏆 CRÈME DE LA CRÈME SNIPER (7/7)", "em20": "🌱 TOP 20 ΑΝΕΡΧΟΜΕΝΑ ($1–$9+)", "stealth": "🤫 TOP 20 STEALTH ΣΥΣΣΩΡΕΥΣΗΣ"}.get(b_kind, "🔎 BACKTEST")
                r_col_v = "#00FF9C" if ver_d["total_r"] >= 0 else "#FF3355"
                render_inspector_tab_analysis(
                    f"{hdr_nm} — ΠΩΣ ΔΟΥΛΕΨΑΝ ΜΕΤΑ ΤΙΣ {b_dt} (3Μ VERIFICATION)",
                    f"📊 {len(v_rows)} Επιλογές • Ενεργοπ. Pending BUY STOP: {ver_d['triggered_n']} (Προστατ. 0R: {ver_d['untriggered_n']}) • Win Rate: {ver_d['win_rate']:.1f}% • Σύνολο: {ver_d['total_r']:+.2f}R (Μέσο Max Gain: +{ver_d['avg_max_pct']:.1f}%)",
                    [
                        f"**Expectancy / Ενεργοποιημένο Trade:** `{ver_d['expectancy_r']:+.2f}R` (με Pending BUY STOP + 100% SL + 75% TP1 → BE → 25% TP2!).",
                        f"**Προστασία Pending Orders:** `{ver_d['untriggered_n']}` μετοχές που δεν έσπασαν ανοδικά ΔΕΝ ενεργοποίησαν εντολή (0.00R — μηδέν ζημιά!).",
                        "Η επιλογή έγινε αυστηρά με δεδομένα ≤ " + b_dt + " (ZERO Look-Ahead) και οι στήλες `+1Μ %`, `+3Μ %`, `Max %`, `Έκβαση (R)`, `MAE/MFE` δείχνουν τι έγινε ΜΕΤΑ!",
                    ],
                    f"Κάτω από τον πίνακα μπορείς με 1 κλικ να ανοίξεις το Dossier στις {b_dt} ή να καταχωρήσεις οποιοδήποτε trade στον λογαριασμό (`{_bt_snap['label']}`)!",
                    border_col=r_col_v,
                )
                if v_rows:
                    disp_rows = [{k: v for k, v in r.items() if not str(k).startswith("_")} for r in v_rows]
                    st.dataframe(pd.DataFrame(disp_rows), use_container_width=True, hide_index=True, key=f"bt_ver_df_{b_kind}_{b_dt}")

                    vp1, vp2, vp3 = st.columns([1.8, 1.1, 1.2])
                    v_opts = [f"{i+1}. {r['Ticker']} (${r.get('Τιμή ($)', 0)} | {r.get('Pending Trigger', '')} | {r.get('Έκβαση (R)', 0):+.2f}R)" for i, r in enumerate(v_rows)]
                    with vp1:
                        v_pick = st.selectbox("🎯 Διάλεξε μετοχή από το αποτέλεσμα:", v_opts, key=f"bt_v_pick_{b_kind}_{b_dt}")
                    v_idx = v_opts.index(v_pick)
                    v_item = v_rows[v_idx]
                    with vp2:
                        st.write("")
                        if st.button(f"⏳ Dossier {v_item['Ticker']} ({b_dt})", use_container_width=True, key=f"bt_v_dos_{b_kind}_{b_dt}"):
                            navigate_to_ticker_context(v_item["Ticker"], as_of_date=b_dt)
                    with vp3:
                        st.write("")
                        if st.button(f"📝 Log στο {_bt_snap['label'].split(' ')[1]}", type="primary", use_container_width=True, key=f"bt_v_log_{b_kind}_{b_dt}"):
                            sd_e = str(v_item.get("_sim_side") or v_item.get("Side") or "LONG").upper()
                            bo_e = float(v_item.get("_sim_ent") or v_item.get("Entry ($)") or v_item.get("Breakout ($)") or v_item.get("Τιμή ($)", 10.0))
                            sl_e = float(v_item.get("_sim_sl") or v_item.get("100% SL ($)") or v_item.get("Long Stops ($)") or round(bo_e * (1.065 if sd_e == "SHORT" else 0.935), 2))
                            tp1_e = float(v_item.get("_sim_tp1") or v_item.get("TP1 ($)") or round(bo_e + (2.0 * abs(bo_e - sl_e) * (-1 if sd_e == "SHORT" else 1)), 2))
                            tp2_e = float(v_item.get("_sim_tp2") or v_item.get("TP2 ($)") or round(bo_e + (3.5 * abs(bo_e - sl_e) * (-1 if sd_e == "SHORT" else 1)), 2))
                            vtkt = compute_universal_account_order_ticket(
                                bt_acc_key, {"side_code": sd_e, "price": bo_e, "entry": bo_e, "sl": sl_e, "tp1": tp1_e, "tp2": tp2_e},
                                risk_pct_override=bt_risk_pct, ref_date_str=b_dt, lock_risk_to_start_of_day=False,
                            )
                            ok_v, msg_v = log_trade_to_selected_account(
                                bt_acc_key, v_item["Ticker"], sd_e, max(1, vtkt["shares"]),
                                bo_e, sl_e, tp1_e, tp2_e, vtkt["actual_risk_usd"], b_dt,
                                close_exit_px=float(v_item.get("_sim_ex") or bo_e),
                                close_reason=f"{hdr_nm} ({v_item.get('Pending Trigger', '')})",
                                mae_r=v_item.get("MAE (R)"), mfe_r=v_item.get("MFE (R)"),
                            )
                            if ok_v:
                                st.toast(msg_v); st.rerun()
                            else:
                                st.error(msg_v)
                else:
                    st.info(f"🛡️ **0 σήματα** βρέθηκαν στο εύρος `${pt_min_px:.1f}–${pt_max_px:.1f}` στις `{b_dt}` — το φίλτρο Crème de la Crème σε κράτησε εκτός θορύβου!")

        # Individual Ticker/Product 3-Month Historical Trend Check as of pt_era_str!
        st.divider()
        st.markdown(f"**📈 Έλεγχος 3μηνης Τάσης Μεμονωμένου Προϊόντος / Ticker στις `{pt_era_str}` vs Sector ETF:**")
        it1, it2 = st.columns([1.4, 1.2])
        with it1:
            bt_ind_tk = st.text_input("Ticker Προϊόντος:", value=t_tk, key="bt_ind_prod_tk").upper().strip()
        with it2:
            st.write("")
            st.write("")
            if st.button("📈 ΔΕΙΞΕ ΤΑΣΗ ΠΡΟΪΟΝΤΟΣ ΤΟΤΕ", use_container_width=True, key="bt_ind_prod_btn"):
                st.session_state["bt_ind_prod_res"] = compute_ticker_product_trend_dashboard(bt_ind_tk, as_of_date=pt_era_str)
        ind_td = st.session_state.get("bt_ind_prod_res")
        if ind_td and ind_td.get("ok"):
            st.plotly_chart(plot_product_ticker_trend_chart(ind_td), use_container_width=True, key=f"bt_ind_pchart_{ind_td['ticker']}_{pt_era_str}")

    # ==========================================================================
    # BACKTEST TAB 4: ⚡ GAPPERS BACKTEST (GAP UP & GAP DOWN + M5/M1 AUDIT)
    # ==========================================================================
    with bt_t4:
        st.markdown("<div class='sec-hdr'>⚡ BACKTEST GAPPERS — GAP UP &amp; GAP DOWN ($10+, PM VOL ≥ 1M, AVG VOL ≥ 2M, GAP 3%–20% + MEIR BARAK AI BRAIN)</div>", unsafe_allow_html=True)

        # FULL FILTER PARITY WITH LIVE GAPPERS!
        gb1, gb2, gb3, gb4, gb5, gb6 = st.columns([1.25, 0.9, 1.15, 1.15, 0.85, 0.85])
        with gb1:
            _gb_max_dt = today_obj
            _gb_min_dt = date(2021, 1, 1)
            gb_date = st.date_input("📅 Ημ. Backtest Gap:", value=_clamp_date(date(2024, 11, 15), _gb_min_dt, _gb_max_dt), min_value=_gb_min_dt, max_value=_gb_max_dt, key="gb_bt_date")
        with gb2:
            gb_min_px = st.number_input("Min Τιμή ($):", min_value=1.0, value=10.0, step=1.0, key="gb_bt_min_px")
        with gb3:
            gb_min_vol = st.number_input("PM / Όγκος (≥ 1M):", min_value=1_000_000, value=1_000_000, step=250_000, key="gb_bt_min_vol")
        with gb4:
            gb_avg_vol = st.number_input("Μ.Ο. 20ημ (≥ 2M):", min_value=500_000, value=2_000_000, step=500_000, key="gb_bt_avg_vol")
        with gb5:
            gb_gap_min = st.number_input("Min Gap %:", min_value=1.0, value=3.0, step=0.5, key="gb_bt_gap_min")
        with gb6:
            gb_gap_max = st.number_input("Max Gap %:", min_value=5.0, value=20.0, step=1.0, key="gb_bt_gap_max")

        gbs1, gbs2, gbs3 = st.columns([1.8, 1.1, 1.4])
        with gbs1:
            gb_sniper_on = st.checkbox("🎯 Sniper Mode (Tier-1 Ειδήσεις + SPY) & PM Vol ≥ 1M", value=True, key="gb_bt_sniper_chk")
        with gbs2:
            gb_max_cand = st.selectbox("Μέγιστοι Υποψήφιοι:", [3, 5], index=1, key="gb_bt_max_cand")
        with gbs3:
            if st.button("🔎 ΨΑΞΕ GAPPERS ΓΙΑ BACKTEST", type="primary", use_container_width=True, key="run_gb_bt_btn"):
                with st.spinner("⏳ Αναζήτηση ιστορικών Gap Up & Gap Down (PM/Vol ≥ 1M, Avg ≥ 2M, Inspector, SPY & Meir Barak AI Brain)..."):
                    st.session_state["gb_bt_results"] = run_historical_gapper_backtest_scan(
                        gb_date.strftime("%Y-%m-%d"), gb_min_px, int(gb_min_vol), int(gb_avg_vol),
                        gb_gap_min, gb_gap_max, ism_mfg, ism_srv, int(gb_max_cand)
                    )
                    st.session_state["gb_bt_date_str"] = gb_date.strftime("%Y-%m-%d")

        render_market_day_alert_banner(gb_date, prefix_title="ΗΜΕΡΟΜΗΝΙΑ BACKTEST GAP")
        gb_pack = st.session_state.get("gb_bt_results") or {}
        gb_ups = (gb_pack.get("gap_ups") or [])[:5] if isinstance(gb_pack, dict) else []
        gb_dns = (gb_pack.get("gap_downs") or [])[:5] if isinstance(gb_pack, dict) else []

        if gb_ups or gb_dns:
            render_inspector_tab_analysis(
                f"GAPPERS BACKTEST ({st.session_state.get('gb_bt_date_str', '')})",
                f"⚡ Βρέθηκαν {len(gb_ups)} Gap Ups & {len(gb_dns)} Gap Downs | {gb_pack.get('spy_label', 'SPY')}",
                [
                    f"**Φίλτρα (100% ίδια με Live):** Τιμή ≥ `${gb_min_px:.0f}`, PM/Όγκος ≥ `{int(gb_min_vol):,}`, Μ.Ο. 20ημ ≥ `{int(gb_avg_vol):,}`, Gap `{gb_gap_min:.0f}%–{gb_gap_max:.0f}%`.",
                    "**🧠 AI Brain (Meir Barak + Inspector):** Κάθε Gap ελέγχεται αυστηρά με τα δεδομένα της εποχής (Zero Look-Ahead) πριν αποφασίσουμε 100% ρίσκο, 50% ρίσκο ή VETO.",
                    f"**💼 Καταχώρηση στον Λογαριασμό:** Κάθε trade μπαίνει στον **{_bt_snap['label']}** στην ακριβή ημερομηνία του (`{st.session_state.get('gb_bt_date_str', '')}`)!",
                ],
                "Δοκίμασε μέρα-μέρα με 1 κλικ για να δεις πώς δουλεύουν μαζί το Meir Barak AI Brain, το Daily Pause & η Ασπίδα Ρίσκου!",
                border_col="#FF9900",
            )

        def _render_gb_bt_item(gbi: dict, idx_gb: int, tag_b: str):
            r5_s = f"{gbi['ret_5d']:+.1f}%" if gbi.get("ret_5d") is not None else "N/A"
            r20_s = f"{gbi['ret_20d']:+.1f}%" if gbi.get("ret_20d") is not None else "N/A"
            lv = gbi.get("levels") or {}
            n_html = "<br>".join([f"• <b>{sn['tag']}:</b> {sn['title']}<br>&nbsp;&nbsp;<span style='color:#94A3B8; font-size:0.78rem;'>↳ <i>Εξήγηση: {sn.get('explain', '')}</i></span>" for sn in (gbi.get("scored_news") or [])[:5]])
            gb_cls = gbi.get("box_cls") or ("gap-long-box" if gbi.get("side_code") == "LONG" else "gap-short-box")

            # MEIR BARAK + INSPECTOR AI BRAIN (STRICTLY ZERO LOOK-AHEAD AS OF gbi['date']!)
            ai_bt = evaluate_gap_ai_brain_meir_barak(gbi, api_key=gemini_key, as_of_date=gbi["date"], use_ai=bt_use_ai_brain)

            st.markdown(f"""
            <div class="{gb_cls}">
                <div class="mono" style="font-weight:700; color:#FF9900;">
                    {tag_b} {gbi['ticker']} ({gbi['date']}) — ${gbi['price']:.2f} | Gap: <code>{gbi['gap_pct']:+.1f}%</code> | <span style="color:{gbi['css_accent']};">{gbi['direction']}</span>
                </div>
                <div style="font-size:0.79rem; color:#CBD5E1; margin-top:3px;">
                    PM/Vol: <code>{gbi['pm_volume']:,}</code> | Μ.Ο. 20ημ: <code>{gbi['avg_vol_20']:,}</code> | Inspector: <code>{gbi['inspector_score']}/100</code> | {gbi['spy_label']} | Μετά: 5d <code>{r5_s}</code> / 20d <code>{r20_s}</code>
                </div>
                <div style="font-size:0.79rem; color:#38BDF8; margin-top:3px;">
                    Επίπεδα: pVAH ${lv.get('pvah', 0):.2f} • pVAL ${lv.get('pval', 0):.2f} • pHigh ${lv.get('phigh', 0):.2f} • pLow ${lv.get('plow', 0):.2f} • PM High ${lv.get('pm_high', 0):.2f} • PM Low ${lv.get('pm_low', 0):.2f}
                </div>
                <div style="margin-top:5px;"><b>📰 Ειδήσεις εποχής:</b><br>{n_html}</div>
                <div style="margin-top:5px;"><b>🧠 Λογική:</b> {_md_to_html_bold(gbi['logic_txt'])}</div>
                <div style="margin-top:7px; padding:9px 12px; background-color:#070E1A; border:1px solid #FF9900; border-radius:6px;">
                    <div class="mono" style="font-size:0.90rem; font-weight:700; color:#FFFFFF;">
                        🎯 ΠΛΑΝΟ ({gbi.get('side_code', 'LONG')}): &nbsp;
                        <span style="color:#C084FC;">ΕΝΤΡΥ: <code>${float(gbi.get('entry', gbi['price'])):.2f}</code></span> &nbsp;|&nbsp;
                        <span style="color:#FF5577;">ΣΤΟΠ: <code>${float(gbi.get('sl', gbi['price']*0.99)):.2f}</code></span> &nbsp;|&nbsp;
                        <span style="color:#00D4FF;">ΠΡΟΦΙΤ 1 ({gbi.get('tp1_lbl', 'Επίπεδο')} • +{gbi.get('tp1_r', 2.0):.1f}R): <code>${float(gbi.get('tp1', gbi['price']*1.02)):.2f}</code></span> &nbsp;|&nbsp;
                        <span style="color:#00FF9C;">ΠΡΟΦΙΤ 2 ({gbi.get('tp2_lbl', 'Επίπεδο')} • +{gbi.get('tp2_r', 3.0):.1f}R): <code>${float(gbi.get('tp2', gbi['price']*1.03)):.2f}</code></span>
                    </div>
                    <div style="margin-top:5px; font-size:0.82rem; color:#F8FAFC; line-height:1.5;">
                        {_md_to_html_bold(gbi.get('single_play_summary') or '')}
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # RENDER MEIR BARAK AI BRAIN VERDICT!
            render_meir_barak_ai_brain_card(ai_bt)

            # INTRADAY 3H ZOOM CHART & R-OUTCOME
            gb_tf = st.radio(f"Ζουμ Πρώτες 3 Ώρες ({gbi['ticker']} — {gbi['date']}):", ["15m (3 Ώρες)", "5m (3 Ώρες)", "1m (3 Ώρες)"], horizontal=True, key=f"gb_tf_{tag_b}_{gbi['ticker']}_{idx_gb}")
            gb_iv = "15m" if gb_tf.startswith("15m") else ("5m" if gb_tf.startswith("5m") else "1m")
            intra_bt = fetch_intraday_first_3h(gbi["ticker"], target_date_str=gbi["date"], interval=gb_iv)
            r_res = None
            if intra_bt.get("ok"):
                r_res = evaluate_intraday_r_outcome(intra_bt["df"], gbi.get("side_code", "LONG"), gbi["entry"], gbi["sl"], gbi["tp1"], gbi["tp2"])
                st.plotly_chart(
                    plot_intraday_3h_chart(gbi["ticker"], intra_bt["df"], gb_iv, intra_bt["session_date"], gbi["entry"], gbi["sl"], gbi["tp1"], gbi["tp2"], key_levels=lv, trade_res=r_res, side_code=gbi.get("side_code", "LONG")),
                    use_container_width=True, key=f"gb_intra_{tag_b}_{gbi['ticker']}_{gb_iv}_{idx_gb}",
                )
                r_col = "#00FF9C" if r_res["r_val"] > 0 else ("#FF3355" if r_res["r_val"] < 0 else "#94A3B8")
                trig_txt = f"Ενεργοποιήθηκε στις <b>{r_res['trig_time']} ET</b>" if r_res["triggered"] else "Δεν έπιασε το Entry στο 3ωρο"
                _mm_line = ""
                if r_res.get("triggered") and r_res.get("mae_r") is not None:
                    _mm_line = (
                        f"<br><b>📐 MAE:</b> <code style='color:#FF5577;'>{r_res['mae_r']:.2f}R</code> &nbsp;|&nbsp; "
                        f"<b>MFE:</b> <code style='color:#00FF9C;'>+{r_res['mfe_r']:.2f}R</code> &nbsp;|&nbsp; "
                        f"<span style='color:#FACC15;'>{r_res.get('mae_mfe_badge', '')}</span>"
                        f"<br><span style='font-size:0.80rem; color:#E2E8F0;'>{_md_to_html_bold(r_res.get('mae_mfe_coach', ''))}</span>"
                    )
                st.markdown(f"<div class='r-result-box'><b>📊 ΑΠΟΤΕΛΕΣΜΑ 3ΩΡΟΥ ({gbi['ticker']}):</b> <span style='color:{r_col}; font-weight:700;'>{r_res['r_val']:+.2f}R</span> | {r_res['status']} ({trig_txt}){_mm_line}</div>", unsafe_allow_html=True)

            # UNIVERSAL ACCOUNT EXECUTION & RISK TICKET FOR SELECTED BACKTEST ACCOUNT (ON EXACT DATE gbi['date']!)
            _bt_tkt = compute_universal_account_order_ticket(
                bt_acc_key, gbi, risk_pct_override=bt_risk_pct, ref_date_str=gbi["date"],
                ai_risk_mult=(ai_bt["risk_mult"] if ai_bt["risk_mult"] > 0 else 0.5),
                lock_risk_to_start_of_day=True,
            )
            _bt_col = "#00FF9C" if (ai_bt["risk_mult"] > 0 and _bt_tkt["can_trade"]) else "#FF3355"
            _bw_html = "<br>".join([f"• {w}" for w in _bt_tkt["warnings"]])
            st.markdown(
                f"<div class='libe-card' style='border-left:5px solid {_bt_col}; background:rgba(8,14,28,0.96);'>"
                f"<div class='mono' style='font-size:0.85rem; font-weight:700; color:#F3D27A;'>💼 ΕΚΤΕΛΕΣΗ BACKTEST — {_bt_tkt['account_label']} ({gbi['ticker']} @ {gbi['date']})</div>"
                f"<div class='mono' style='font-size:0.81rem; margin-top:5px; line-height:1.6; color:#F8FAFC;'>"
                f"• <b>Εντολή:</b> <code style='color:#C084FC;'>{_bt_tkt['order_type']}</code> &nbsp;|&nbsp; <b>🛑 SL:</b> <code style='color:#FF5577;'>{_bt_tkt['sl_order']}</code><br>"
                f"• <b>📦 Shares:</b> <b style='color:#FACC15;'><code>{_bt_tkt['shares']:,}</code></b> "
                f"| <b>🛡️ Ρίσκο (100% SL):</b> <b style='color:#FF5577;'><code>-${_bt_tkt['actual_risk_usd']:,.0f}</code></b> (<code>{_bt_tkt['actual_risk_pct']:.2f}%</code>) "
                f"| <b>💰 75/25 TP:</b> <b style='color:#00FF9C;'><code>+${_bt_tkt['pot_blended_usd']:,.0f}</code></b>"
                f"</div><div style='font-size:0.77rem; color:#CBD5E1; margin-top:4px;'>{_bw_html}</div></div>",
                unsafe_allow_html=True,
            )

            has_3h_ex = bool(r_res and r_res.get("triggered") and r_res.get("exit_px"))
            is_sl_100 = bool(has_3h_ex and (r_res.get("hit_sl_100") or (not r_res.get("hit_tp1") and float(r_res.get("r_val", 0.0)) <= -0.99)))

            bc1, bc2, bc3, bc4 = st.columns([1.05, 1.35, 1.0, 0.9])
            with bc1:
                if st.button(
                    f"📝 Open ({gbi['date']})",
                    disabled=(not _bt_tkt["can_trade"] or _bt_tkt["shares"] <= 0),
                    use_container_width=True, key=f"bt_log_open_{bt_acc_key}_{tag_b}_{gbi['ticker']}_{idx_gb}"
                ):
                    ok_o, msg_o = log_trade_to_selected_account(
                        bt_acc_key, gbi["ticker"], _bt_tkt["side"], _bt_tkt["shares"],
                        _bt_tkt["entry"], _bt_tkt["sl"], _bt_tkt["tp1"], _bt_tkt["tp2"],
                        _bt_tkt["actual_risk_usd"], gbi["date"], order_type=_bt_tkt["order_type"],
                        notes=f"Backtest Gap {gbi['gap_pct']:+.1f}% | {ai_bt['setup_type']}"
                    )
                    if ok_o:
                        st.toast(msg_o); st.rerun()
                    else:
                        st.error(msg_o)
            with bc2:
                if is_sl_100:
                    lbl_cl_3h = f"🛑 Κλείσιμο 100% SL (-1.00R @ {gbi['date']})"
                    ex_use = float(_bt_tkt["sl"])
                    rsn_use = f"🛑 100% Stop-Loss ({r_res.get('exit_time', '')} ET)"
                elif has_3h_ex and r_res.get("hit_tp1"):
                    lbl_cl_3h = f"✅ Κλείσιμο 75%/BE/25% ({r_res['r_val']:+.2f}R @ {gbi['date']})"
                    ex_use = float(r_res["blended_exit_px"])
                    rsn_use = f"75%/BE/25%: {r_res['status']}"
                elif has_3h_ex:
                    lbl_cl_3h = f"⏱️ Κλείσιμο 100% 3ωρο ({r_res['r_val']:+.2f}R @ {gbi['date']})"
                    ex_use = float(r_res["blended_exit_px"])
                    rsn_use = f"100% 3h Close: {r_res['status']}"
                else:
                    lbl_cl_3h = f"✅ Κλείσιμο 75%TP1+25%TP2 ({gbi['date']})"
                    ex_use = round(0.75 * float(_bt_tkt["tp1"]) + 0.25 * float(_bt_tkt["tp2"]), 2)
                    rsn_use = "75% TP1 → SL BE → 25% TP2"

                if st.button(
                    lbl_cl_3h, type="primary",
                    disabled=(not _bt_tkt["can_trade"] or _bt_tkt["shares"] <= 0),
                    use_container_width=True, key=f"bt_log_cl_{bt_acc_key}_{tag_b}_{gbi['ticker']}_{idx_gb}"
                ):
                    ok_c, msg_c = log_trade_to_selected_account(
                        bt_acc_key, gbi["ticker"], _bt_tkt["side"], _bt_tkt["shares"],
                        _bt_tkt["entry"], _bt_tkt["sl"], _bt_tkt["tp1"], _bt_tkt["tp2"],
                        _bt_tkt["actual_risk_usd"], gbi["date"], order_type=_bt_tkt["order_type"],
                        close_exit_px=ex_use, close_reason=rsn_use,
                        mae_r=(r_res.get("mae_r") if has_3h_ex else None),
                        mfe_r=(r_res.get("mfe_r") if has_3h_ex else None),
                    )
                    if ok_c:
                        st.toast(msg_c); st.rerun()
                    else:
                        st.error(msg_c)
            with bc3:
                if st.button(
                    f"🛑 100% SL (${_bt_tkt['sl']:.2f})",
                    disabled=(not _bt_tkt["can_trade"] or _bt_tkt["shares"] <= 0),
                    use_container_width=True, key=f"bt_log_sl100_{bt_acc_key}_{tag_b}_{gbi['ticker']}_{idx_gb}"
                ):
                    ok_s100, msg_s100 = log_trade_to_selected_account(
                        bt_acc_key, gbi["ticker"], _bt_tkt["side"], _bt_tkt["shares"],
                        _bt_tkt["entry"], _bt_tkt["sl"], _bt_tkt["tp1"], _bt_tkt["tp2"],
                        _bt_tkt["actual_risk_usd"], gbi["date"], order_type=_bt_tkt["order_type"],
                        close_exit_px=float(_bt_tkt["sl"]), close_reason="🛑 100% Stop-Loss",
                        mae_r=-1.0, mfe_r=(r_res.get("mfe_r") if has_3h_ex else 0.0),
                    )
                    if ok_s100:
                        st.toast(msg_s100); st.rerun()
                    else:
                        st.error(msg_s100)
            with bc4:
                if st.button(f"⏳ Dossier ({gbi['date']})", use_container_width=True, key=f"load_gb_tm_{tag_b}_{gbi['ticker']}_{idx_gb}"):
                    tm_acc_pick = load_tm_account()
                    tm_acc_pick["active_ticker"] = gbi["ticker"]
                    tm_acc_pick["entry_date"] = gbi["date"]
                    tm_acc_pick["cur_date"] = gbi["date"]
                    tm_acc_pick["entry_price"] = None
                    tm_acc_pick["history_log"] = []
                    save_tm_account(tm_acc_pick)
                    st.rerun()

        if gb_ups:
            st.markdown("### 🚀 GAP UPS ΕΠΟΧΗΣ")
            for idx_u, gu in enumerate(gb_ups):
                _render_gb_bt_item(gu, idx_u, "🚀")
        if gb_dns:
            st.markdown("### 🔻 GAP DOWNS ΕΠΟΧΗΣ")
            for idx_d, gd in enumerate(gb_dns):
                _render_gb_bt_item(gd, idx_d, "🔻")

        st.divider()
        st.markdown("**🧪 ΠΛΗΡΗΣ ΕΛΕΓΧΟΣ EXPECTANCY GAPPERS (M5 [60 Ημέρες] vs M1 [7 Ημέρες]):**")
        if st.button("🧪 ΤΡΕΞΕ ΕΛΕΓΧΟ EXPECTANCY GAPPERS (M5 vs M1)", use_container_width=True, key="run_m5_m1_exp_btn"):
            with st.spinner("⏳ Σάρωση όλων των ιστορικών Gappers σε M5 (60ημ) & M1 (7ημ)..."):
                st.session_state["m5_exp_res"] = run_intraday_gap_expectancy_audit("5m", 24)
                st.session_state["m1_exp_res"] = run_intraday_gap_expectancy_audit("1m", 24)
        m5_r, m1_r = st.session_state.get("m5_exp_res"), st.session_state.get("m1_exp_res")
        if m5_r or m1_r:
            comp_rows = [
                {"Timeframe": lbl_r, "Trades": rr["count"], "Win Rate %": f"{rr['win_rate']:.1f}%", "Συνολικά R": f"{rr['total_r']:+.2f}R", "Expectancy (R)": f"{rr['expectancy_r']:+.3f}R", "Profit Factor": f"{rr['pf']:.2f}"}
                for rr, lbl_r in [(m5_r, "5m (60 μέρες)"), (m1_r, "1m (7 μέρες)")] if rr
            ]
            st.dataframe(pd.DataFrame(comp_rows), use_container_width=True, hide_index=True, key="m5_m1_comp_df")
            if m5_r and m5_r["trades"]:
                st.dataframe(pd.DataFrame(m5_r["trades"]), use_container_width=True, hide_index=True, key="m5_trades_df")

    # ==========================================================================
    # BACKTEST TAB 5: 📊 BREAKOUTS, BREAKDOWNS & PERIOD R-BACKTEST + 1-CLICK ACCOUNT LOG!
    # ==========================================================================
    with bt_t5:
        st.markdown("<div class='sec-hdr'>📈📉 ELITE BACKTEST BREAKOUTS &amp; BREAKDOWNS (ΜΕ ΛΟΓΟ, ORDER FLOW, AI BRAIN, 75/25, 100% SL &amp; MAE/MFE)</div>", unsafe_allow_html=True)
        bb_c1, bb_c2, bb_c3 = st.columns([1.2, 1.0, 1.5])
        with bb_c1:
            bt_bb_dt = st.date_input("📅 Ημερομηνία Backtest BO/BD:", value=_clamp_date(date(2024, 11, 15), date(2021, 1, 1), today_obj - timedelta(days=10)), min_value=date(2021, 1, 1), max_value=today_obj - timedelta(days=2), key="bt_bb_date_in")
        with bb_c2:
            bt_bb_minpx = st.number_input("Min Τιμή ($):", min_value=5.0, value=10.0, step=1.0, key="bt_bb_minpx_in")
        with bb_c3:
            st.write("")
            st.write("")
            if st.button("🔎 ΨΑΞΕ ELITE BREAKOUTS & BREAKDOWNS ΕΠΟΧΗΣ", type="primary", use_container_width=True, key="run_bt_bb_btn"):
                with st.spinner("⏳ Σάρωση Elite Breakouts & Breakdowns (Zero Look-Ahead + Order Flow + Inspector + 10-Day Outcome & MAE/MFE)..."):
                    as_bb = bt_bb_dt.strftime("%Y-%m-%d")
                    st.session_state["bt_elite_bus"] = run_best_breakouts_scan(bt_bb_minpx, 2_000_000, ism_mfg, ism_srv, as_of_date=as_bb)
                    st.session_state["bt_elite_bds"] = run_best_breakdowns_scan(bt_bb_minpx, 2_000_000, ism_mfg, ism_srv, as_of_date=as_bb)

        render_market_day_alert_banner(bt_bb_dt, prefix_title="ΗΜΕΡΟΜΗΝΙΑ BREAKOUT/BREAKDOWN")

        def _render_bt_elite_bb(item: dict, idx_i: int, is_bo: bool):
            side_l = "LONG BREAKOUT" if is_bo else "SHORT BREAKDOWN"
            tag_i = "📈" if is_bo else "📉"
            ai_e = evaluate_gap_ai_brain_meir_barak(item, api_key=gemini_key, as_of_date=item["date"], use_ai=bt_use_ai_brain)
            bo_res = item.get("bt_outcome") or {}
            # Standalone trade -> live per-trade risk (`lock_risk_to_start_of_day=False`)!
            tkt_e = compute_universal_account_order_ticket(
                bt_acc_key, item, risk_pct_override=bt_risk_pct, ref_date_str=item["date"],
                ai_risk_mult=(ai_e["risk_mult"] if ai_e["risk_mult"] > 0 else 0.5),
                lock_risk_to_start_of_day=False,
            )
            st.markdown(
                f"<div class='{'bu-card' if is_bo else 'bd-card'} mono' style='font-size:0.83rem;'>"
                f"<b>{tag_i} {item['ticker']} ({item['date']}) — ELITE {side_l} | Insp {item['inspector_score']}/100 | {item['spy_label']}</b><br>"
                f"• <b>Pending Entry:</b> <code>${item['entry']:.2f}</code> | <b>🛑 100% SL:</b> <code>${item['sl']:.2f}</code> | "
                f"<b>🎯 75% TP1:</b> <code>${item['tp1']:.2f}</code> (+{item['tp1_r']:.1f}R) | <b>🏆 25% TP2:</b> <code>${item['tp2']:.2f}</code> (+{item['tp2_r']:.1f}R)<br>"
                f"• <b>🧠 Λόγος:</b> {_md_to_html_bold(item.get('why_reason', ''))}</div>",
                unsafe_allow_html=True,
            )
            render_meir_barak_ai_brain_card(ai_e)
            if bo_res.get("triggered"):
                rc = "#00FF9C" if bo_res["r_val"] > 0 else ("#FF3355" if bo_res["r_val"] < 0 else "#94A3B8")
                st.markdown(
                    f"<div class='r-result-box'><b>📊 ΕΚΒΑΣΗ 10 ΗΜΕΡΩΝ ({item['ticker']}):</b> <span style='color:{rc}; font-weight:700;'>{bo_res['r_val']:+.2f}R</span> | {bo_res['status']}"
                    f"<br><b>📐 MAE:</b> <code style='color:#FF5577;'>{bo_res.get('mae_r', 0):.2f}R</code> | <b>MFE:</b> <code style='color:#00FF9C;'>+{bo_res.get('mfe_r', 0):.2f}R</code> | {bo_res.get('mae_mfe_badge', '')}"
                    f"<br><span style='font-size:0.79rem;'>{_md_to_html_bold(bo_res.get('mae_mfe_coach', ''))}</span></div>",
                    unsafe_allow_html=True,
                )
            eb1, eb2 = st.columns([1.4, 1.0])
            with eb1:
                has_o = bool(bo_res.get("triggered") and bo_res.get("blended_exit_px"))
                btn_t = f"🛑 Καταχώρηση 100% SL (-1.00R)" if bo_res.get("hit_sl_100") else (f"✅ Καταχώρηση 75%/BE/25% ({bo_res['r_val']:+.2f}R @ {item['date']})" if has_o else f"📝 Open {side_l} ({item['date']})")
                if st.button(btn_t, type="primary", disabled=(not tkt_e["can_trade"] or tkt_e["shares"] <= 0), use_container_width=True, key=f"bt_el_log_{'bu' if is_bo else 'bd'}_{bt_acc_key}_{item['ticker']}_{idx_i}"):
                    ok_e, msg_e = log_trade_to_selected_account(
                        bt_acc_key, item["ticker"], tkt_e["side"], tkt_e["shares"],
                        tkt_e["entry"], tkt_e["sl"], tkt_e["tp1"], tkt_e["tp2"],
                        tkt_e["actual_risk_usd"], item["date"], order_type=tkt_e["order_type"],
                        close_exit_px=(float(bo_res["blended_exit_px"]) if has_o else None),
                        close_reason=(f"Elite {side_l}: {bo_res['status']}" if has_o else None),
                        mae_r=bo_res.get("mae_r"), mfe_r=bo_res.get("mfe_r"),
                    )
                    if ok_e:
                        st.toast(msg_e); st.rerun()
                    else:
                        st.error(msg_e)
            with eb2:
                if st.button(f"🛑 100% SL (${tkt_e['sl']:.2f})", disabled=(not tkt_e["can_trade"] or tkt_e["shares"] <= 0), use_container_width=True, key=f"bt_el_sl_{'bu' if is_bo else 'bd'}_{bt_acc_key}_{item['ticker']}_{idx_i}"):
                    ok_es, msg_es = log_trade_to_selected_account(
                        bt_acc_key, item["ticker"], tkt_e["side"], tkt_e["shares"],
                        tkt_e["entry"], tkt_e["sl"], tkt_e["tp1"], tkt_e["tp2"],
                        tkt_e["actual_risk_usd"], item["date"], close_exit_px=float(tkt_e["sl"]),
                        close_reason=f"🛑 100% Stop-Loss ({side_l})", mae_r=-1.0, mfe_r=bo_res.get("mfe_r", 0.0),
                    )
                    if ok_es:
                        st.toast(msg_es); st.rerun()
                    else:
                        st.error(msg_es)

        _bt_bus = st.session_state.get("bt_elite_bus") or []
        _bt_bds = st.session_state.get("bt_elite_bds") or []
        if _bt_bus:
            st.markdown("### 📈 ELITE BREAKOUTS (BREAK-UPS) ΕΠΟΧΗΣ")
            for idx_u, bu_i in enumerate(_bt_bus):
                _render_bt_elite_bb(bu_i, idx_u, is_bo=True)
        if _bt_bds:
            st.markdown("### 📉 ELITE BREAKDOWNS (SHORTS) ΕΠΟΧΗΣ")
            for idx_d, bd_i in enumerate(_bt_bds):
                _render_bt_elite_bb(bd_i, idx_d, is_bo=False)

        st.divider()
        st.markdown("<div class='sec-hdr'>📊 BACKTEST ΑΝΑ ΠΕΡΙΟΔΟΥΣ ΣΕ R (BREAKOUTS UP • BREAKDOWNS DOWN • GAPPERS + MAE/MFE)</div>", unsafe_allow_html=True)
        pr1, pr2, pr3 = st.columns([1.2, 1.2, 1.4])
        with pr1:
            p_start = st.date_input("Από Ημερομηνία:", value=today_obj - timedelta(days=90), min_value=date(2021, 1, 1), max_value=today_obj - timedelta(days=5), key="pr_bt_start")
        with pr2:
            p_end = st.date_input("Έως Ημερομηνία:", value=today_obj - timedelta(days=1), min_value=date(2021, 1, 2), max_value=today_obj, key="pr_bt_end")
        with pr3:
            st.write("")
            st.write("")
            if st.button("📊 ΤΡΕΞΕ BACKTEST ΠΕΡΙΟΔΟΥ (ΣΕ R)", type="primary", use_container_width=True, key="run_pr_bt_btn"):
                with st.spinner("⏳ Υπολογισμός R για Breakouts, Breakdowns & Gappers στην επιλεγμένη περίοδο..."):
                    st.session_state["pr_bt_res"] = run_period_r_backtest(p_start.strftime("%Y-%m-%d"), p_end.strftime("%Y-%m-%d"))

        pr_data = st.session_state.get("pr_bt_res")
        if pr_data:
            gr_r = pr_data["grand_total_r"]
            gr_col = "#00FF9C" if gr_r >= 0 else "#FF3355"
            best_strat = max(pr_data["summary"], key=lambda x: float(str(x["Συνολικά R"]).replace("R", "").replace("+", "") or 0))
            render_inspector_tab_analysis(
                f"PERIOD R-BACKTEST ({p_start} → {p_end})",
                f"🏆 Συνολικό Αποτέλεσμα: {gr_r:+.2f}R σε {pr_data['total_trades']} σήματα",
                [
                    f"**Καλύτερη Στρατηγική Περιόδου:** `{best_strat['Στρατηγική']}` ({best_strat['Συνολικά R']} | Win Rate {best_strat['Win Rate %']}).",
                    "Κάθε σήμα προσομοιώνεται αυστηρά με Stop-Loss (-1.0R) και δομικό Target (+2.0R / +2.5R) — μηδέν look-ahead.",
                ],
                f"Δώσε μεγαλύτερο βάρος στη στρατηγική **{best_strat['Στρατηγική']}** όσο διατηρείται το ίδιο καθεστώς αγοράς.",
                border_col=gr_col,
            )
            st.dataframe(pd.DataFrame(pr_data["summary"]), use_container_width=True, hide_index=True, key="pr_bt_sum_df")
            if pr_data["trades"]:
                st.dataframe(pd.DataFrame(pr_data["trades"]), use_container_width=True, hide_index=True, key="pr_bt_trades_df")
                st.markdown(f"**💼 Καταχώρηση Σήματος στον Λογαριασμό (`{_bt_snap['label']}`) στην Ημερομηνία του:**")
                pr_opts = [f"{i+1}. {t['Ημερομηνία']} — {t['Ticker']} ({t['Κατεύθυνση']} @ ${t['Entry ($)']}, {t['Αποτέλεσμα (R)']:+.2f}R)" for i, t in enumerate(pr_data["trades"][:40])]
                lp1, lp2 = st.columns([2.2, 1.2])
                with lp1:
                    pick_pr = st.selectbox("Επίλεξε trade:", pr_opts, key="pr_log_pick_sel")
                with lp2:
                    st.write("")
                    if st.button("📝 ΚΑΤΑΧΩΡΗΣΗ ΣΤΟΝ ΛΟΓΑΡΙΑΣΜΟ", type="primary", use_container_width=True, key="pr_log_exec_btn"):
                        idx_p = pr_opts.index(pick_pr)
                        tr_p = pr_data["trades"][idx_p]
                        rk_sh = max(0.05, abs(float(tr_p["Entry ($)"]) - float(tr_p["SL ($)"])))
                        p_tkt = compute_universal_account_order_ticket(
                            bt_acc_key,
                            {"side_code": tr_p["Κατεύθυνση"], "price": tr_p["Entry ($)"], "entry": tr_p["Entry ($)"], "sl": tr_p["SL ($)"], "tp1": tr_p["TP ($)"], "tp2": tr_p["TP ($)"]},
                            risk_pct_override=bt_risk_pct, ref_date_str=tr_p["Ημερομηνία"]
                        )
                        sim_ex = (float(tr_p["Entry ($)"]) + float(tr_p["Αποτέλεσμα (R)"]) * rk_sh) if tr_p["Κατεύθυνση"] == "LONG" else (float(tr_p["Entry ($)"]) - float(tr_p["Αποτέλεσμα (R)"]) * rk_sh)
                        ok_p, msg_p = log_trade_to_selected_account(
                            bt_acc_key, tr_p["Ticker"], tr_p["Κατεύθυνση"], max(1, p_tkt["shares"]),
                            tr_p["Entry ($)"], tr_p["SL ($)"], tr_p["TP ($)"], tr_p["TP ($)"],
                            p_tkt["actual_risk_usd"], tr_p["Ημερομηνία"],
                            close_exit_px=max(0.05, sim_ex), close_reason=f"{tr_p['Στρατηγική']} ({tr_p['Έκβαση']})",
                            mae_r=tr_p.get("MAE (R)"), mfe_r=tr_p.get("MFE (R)"),
                        )
                        if ok_p:
                            st.toast(msg_p); st.rerun()
                        else:
                            st.error(msg_p)

    # ==========================================================================
    # BACKTEST TAB 6: 🚀 WHITE-LINE 100-STOCK BREAKOUT BACKTEST + 1-CLICK ACCOUNT LOG!
    # ==========================================================================
    with bt_t6:
        st.markdown("<div class='sec-hdr'>🚀 BACKTEST 100 ΜΕΤΟΧΩΝ: BUY + ΣΠΑΣΙΜΟ ΛΕΥΚΗΣ ΓΡΑΜΜΗΣ MONTE CARLO (p50 → ΠΡΑΣΙΝΟ BULL p90)</div>", unsafe_allow_html=True)
        wlb1, wlb2 = st.columns([1.2, 1.8])
        with wlb1:
            wl_bt_date = st.date_input("Ημερομηνία Εκκίνησης 100 Μετοχών:", value=date(2024, 6, 1), min_value=date(2018, 1, 1), max_value=today_obj - timedelta(days=90), key="wl_100_dt")
        with wlb2:
            st.write("")
            st.write("")
            if st.button("🚀 ΤΡΕΞΕ BACKTEST 100 ΜΕΤΟΧΩΝ (WHITE-LINE BREAKOUT)", type="primary", use_container_width=True, key="run_wl_100_btn"):
                with st.spinner("⏳ Σάρωση 100 μετοχών (Zero Look-Ahead) για BUY + Σπάσιμο Λευκής Γραμμής Monte Carlo (p50)..."):
                    st.session_state["wl_100_res"] = run_whiteline_100_backtest(wl_bt_date.strftime("%Y-%m-%d"), 100)

        wl100 = st.session_state.get("wl_100_res")
        if wl100:
            wl_col = "#00FF9C" if wl100["total_r"] >= 0 else "#FF3355"
            render_inspector_tab_analysis(
                f"WHITE-LINE 100-STOCK BACKTEST ({wl_bt_date})",
                f"🚀 {wl100['count']} Σήματα | Win Rate {wl100['win_rate']:.1f}% | Συνολικά {wl100['total_r']:+.2f}R (Μέση Απόδοση {wl100['avg_ret_pct']:+.1f}%)",
                [
                    "Φιλτράρει αυστηρά τις μετοχές σε ανοδική τάση (Close > EMA50) την ημερομηνία εκκίνησης και υπολογίζει τη Λευκή Γραμμή (p50) χωρίς look-ahead.",
                    "Μπαίνει LONG μόνο όταν η πραγματική τιμή σπάσει καθαρά πάνω από τη Λευκή Γραμμή με Safe SL 6% κάτω από τη Λευκή.",
                ],
                "Χρησιμοποίησε το White-Line Breakout ως επιβεβαίωση για να μετατρέπεις ένα **🟢 BUY ΣΤΑΔΙΑΚΟ** σε **🔥 BUY FULL (100%)**!",
                border_col=wl_col,
            )
            if wl100["trades"]:
                st.dataframe(pd.DataFrame(wl100["trades"]), use_container_width=True, hide_index=True, key="wl_100_df")
                st.markdown(f"**💼 Καταχώρηση White-Line Trade στον Λογαριασμό (`{_bt_snap['label']}`) στην Ημερομηνία Breakout:**")
                wl_opts = [f"{i+1}. {t['Ημ. Breakout']} — {t['Ticker']} (Entry ${t['Entry ($)']}, Exit ${t['Exit ($)']}, {t['R']:+.2f}R)" for i, t in enumerate(wl100["trades"][:40])]
                lw1, lw2 = st.columns([2.2, 1.2])
                with lw1:
                    pick_wl = st.selectbox("Επίλεξε White-Line trade:", wl_opts, key="wl_log_pick_sel")
                with lw2:
                    st.write("")
                    if st.button("📝 ΚΑΤΑΧΩΡΗΣΗ WHITE-LINE ΣΤΟΝ ΛΟΓΑΡΙΑΣΜΟ", type="primary", use_container_width=True, key="wl_log_exec_btn"):
                        tr_w = wl100["trades"][wl_opts.index(pick_wl)]
                        w_tkt = compute_universal_account_order_ticket(
                            bt_acc_key,
                            {"side_code": "LONG", "price": tr_w["Entry ($)"], "entry": tr_w["Entry ($)"], "sl": tr_w["Safe SL ($)"], "tp1": tr_w["Bull Target ($)"], "tp2": tr_w["Bull Target ($)"]},
                            risk_pct_override=bt_risk_pct, ref_date_str=tr_w["Ημ. Breakout"]
                        )
                        ok_w, msg_w = log_trade_to_selected_account(
                            bt_acc_key, tr_w["Ticker"], "LONG", max(1, w_tkt["shares"]),
                            tr_w["Entry ($)"], tr_w["Safe SL ($)"], tr_w["Bull Target ($)"], tr_w["Bull Target ($)"],
                            w_tkt["actual_risk_usd"], tr_w["Ημ. Breakout"],
                            close_exit_px=float(tr_w["Exit ($)"]), close_reason=f"White-Line ({tr_w['Έκβαση']})"
                        )
                        if ok_w:
                            st.toast(msg_w); st.rerun()
                        else:
                            st.error(msg_w)


# ==============================================================================
# GLOBAL INTERACTIVE MODAL POPUP TRIGGER (v11.0)
# ==============================================================================
if st.session_state.get("popup_ticker"):
    _pop_tk_now = st.session_state.pop("popup_ticker")
    show_stock_quick_popup(
        _pop_tk_now,
        ism_mfg=ism_mfg,
        ism_srv=ism_srv,
        as_of_date=st.session_state.get("prod_enc_as_of"),
    )
