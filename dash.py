import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import smtplib
import random
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import io
import plotly.express as px
import plotly.graph_objects as go
import os
import base64
import json
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
import time
import qr_generator
from ml_prediction import get_ml_prediction, train_model_if_needed
import threading

# Train the ML model in background if it doesn't exist
threading.Thread(target=train_model_if_needed, daemon=True).start()

matplotlib.rcParams['font.family'] = 'DejaVu Sans'

st.set_page_config(page_title="Luxora | Smart Waste", page_icon="🌿", layout="wide")


# ===================================================================
#  LOGO HELPER
# ===================================================================
def get_logo_base64():
    try:
        with open("logo.jpg", "rb") as f:
            return base64.b64encode(f.read()).decode()
    except:
        return ""

logo_b64 = get_logo_base64()
logo_html = f'<img src="data:image/jpeg;base64,{logo_b64}" style="height:52px;width:52px;object-fit:contain;border-radius:50%;border:2px solid #27a85f"/>' if logo_b64 else '<div style="width:52px;height:52px;background:linear-gradient(135deg,#27a85f,#1a7a45);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:1.6rem">🌿</div>'

# ===================================================================
#  STYLES — Green Nature Theme
# ===================================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;0,9..40,800&family=DM+Mono:wght@400;500;700&display=swap');

:root {
  --bg-base:      #f5fbf7;
  --bg-card:      #ffffff;
  --bg-card2:     #eef7f2;
  --border:       #cce8d7;
  --border-glow:  #27a85f;
  --green-bright: #27a85f;
  --green-light:  #4cbd7f;
  --green-neon:   #0e9f6e;
  --green-pale:   #e6f5ec;
  --yellow:       #d97706;
  --orange:       #ea580c;
  --red:          #dc2626;
  --text-main:    #0f2d1c;
  --text-muted:   #4a8a62;
  --text-dim:     #a3c4b0;
}

html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
    background: var(--bg-base) !important;
    color: var(--text-main) !important;
    font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed; top:0; left:0; right:0; bottom:0;
    background-image: radial-gradient(circle, #27a85f12 1px, transparent 1px);
    background-size: 26px 26px;
    pointer-events: none; z-index: 0;
}
[data-testid="stHeader"] { background: transparent !important; }
.block-container { padding: 1.5rem 2.5rem 3rem !important; max-width: 1440px !important; }
#MainMenu, footer, header { visibility: hidden; }
hr { border-color: var(--border) !important; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--bg-card) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text-main) !important; }

/* Forms */
[data-testid="stForm"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 16px !important;
    padding: 1.5rem !important;
}
input[type="text"], input[type="password"] {
    background: var(--bg-base) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text-main) !important;
}
label { color: var(--text-muted) !important; font-size: 0.85rem !important; }

/* Submit button */
[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(135deg, #27a85f, #1a7a45) !important;
    color: #fff !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 10px !important;
    font-size: 1rem !important;
    box-shadow: 0 4px 16px rgba(39,168,95,0.35) !important;
}

/* Tabs */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: var(--bg-card) !important;
    border-radius: 12px !important;
    padding: 4px !important;
    border: 1px solid var(--border) !important;
    gap: 2px !important;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    color: var(--text-muted) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    border-radius: 8px !important;
    font-size: 0.82rem !important;
}
[data-testid="stTabs"] [aria-selected="true"] {
    background: linear-gradient(135deg, #e6f5ec, #d0eddb) !important;
    color: #1a7a45 !important;
}

/* Expander */
[data-testid="stExpander"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
}

/* Dataframe */
[data-testid="stDataFrame"] { border: 1px solid var(--border) !important; border-radius: 10px !important; }

/* Metrics */
[data-testid="stMetric"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 1rem !important;
}
[data-testid="stMetricValue"] { color: var(--green-bright) !important; }

/* Checkbox */
[data-testid="stCheckbox"] label { color: var(--text-muted) !important; }

/* Selectbox */
[data-testid="stSelectbox"] > div { background: var(--bg-card) !important; border: 1px solid var(--border) !important; border-radius: 8px !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: var(--bg-base); }
::-webkit-scrollbar-thumb { background: #a8d5b8; border-radius: 3px; }

/* Animations */
@keyframes pulse-green { 0%,100%{box-shadow:0 0 0 0 rgba(39,168,95,0.5)} 70%{box-shadow:0 0 0 7px rgba(39,168,95,0)} }
@keyframes fadeUp { from{opacity:0;transform:translateY(12px)} to{opacity:1;transform:translateY(0)} }
@keyframes glow-border { 0%,100%{border-color:#cce8d7} 50%{border-color:#27a85f} }

.card-anim { animation: fadeUp 0.4s ease both; }
</style>
""", unsafe_allow_html=True)


# ===================================================================
#  LOAD DATA
# ===================================================================


@st.cache_data(ttl=5, show_spinner=False)  # show_spinner=False عشان ميبقاش في تحميل باين
def load_data():
    df = pd.read_csv('data.csv', encoding='utf-8-sig')
    df['Timestamp'] = pd.to_datetime(df['Timestamp'], format='mixed', errors='coerce')
    return df

df = load_data()
latest_readings = df.sort_values('Timestamp').groupby('Bin_ID').last().reset_index()

BIN_COORDS = {
    "BIN-01": {"lat": 30.0626, "lng": 31.2497, "name": "مدخل الحي"},
    "BIN-02": {"lat": 30.0618, "lng": 31.2510, "name": "الشارع الرئيسي"},
    "BIN-03": {"lat": 30.0635, "lng": 31.2520, "name": "حديقة الحي"},
    "BIN-04": {"lat": 30.0610, "lng": 31.2505, "name": "بجوار المسجد"},
    "BIN-05": {"lat": 30.0642, "lng": 31.2488, "name": "أمام السوبرماركت"},
    "BIN-06": {"lat": 30.0605, "lng": 31.2530, "name": "الشارع الخلفي"},
    "BIN-07": {"lat": 30.0650, "lng": 31.2515, "name": "عند المدرسة"},
}

latest_readings['lat'] = latest_readings['Bin_ID'].map(lambda x: BIN_COORDS[x]['lat'])
latest_readings['lng'] = latest_readings['Bin_ID'].map(lambda x: BIN_COORDS[x]['lng'])
latest_readings['bin_name'] = latest_readings['Bin_ID'].map(lambda x: BIN_COORDS[x]['name'])
latest_readings['bin_name'] = latest_readings['bin_name'].fillna(latest_readings['Bin_ID'])

total_bins = len(latest_readings)
full_bins = len(latest_readings[latest_readings['Fill_Level'] >= 80])
avg_fill_all = latest_readings['Fill_Level'].mean()

critical_bin_id = 'BIN-01'
critical_time_left = 999
critical_fill = 0
critical_speed = 0

for _, row in latest_readings.iterrows():
    b_id = row['Bin_ID']
    b_fill = row['Fill_Level']
    
    hrs = get_ml_prediction(b_id, b_fill)
    if hrs is None: hrs = 99
        
    if hrs < critical_time_left:
        critical_time_left = hrs
        critical_bin_id = b_id
        critical_fill = b_fill

crit_data = df[df['Bin_ID'] == critical_bin_id].copy()
if len(crit_data) > 1:
    critical_speed = crit_data['Fill_Level'].iloc[-1] - crit_data['Fill_Level'].iloc[-2]

last_fill_bin01 = critical_fill
time_left_bin01 = critical_time_left if critical_time_left != 999 else None
speed_bin01 = critical_speed
critical_bin_name = BIN_COORDS.get(critical_bin_id, {}).get('name', critical_bin_id)

# ===================================================================
#  HEADER
# ===================================================================
now_str = datetime.now().strftime("%Y-%m-%d  %H:%M:%S")

st.markdown(f"""
<div class="card-anim" style="
  display:flex;align-items:center;justify-content:space-between;
  padding:1rem 1.5rem;
  background:linear-gradient(135deg, #ffffff 0%, #f0faf4 50%, #ffffff 100%);
  border:1.5px solid #a8d5b8;
  border-radius:18px;
  margin-bottom:1.5rem;
  box-shadow: 0 4px 24px rgba(39,168,95,0.12), inset 0 1px 0 rgba(255,255,255,0.8);
">
  <div style="display:flex;align-items:center;gap:16px">
    {logo_html}
    <div>
      <div style="font-family:'DM Mono',monospace;font-size:1.5rem;font-weight:700;
                  background:linear-gradient(135deg,#1a7a45,#27a85f);
                  -webkit-background-clip:text;-webkit-text-fill-color:transparent;
                  letter-spacing:5px">LUXORA</div>
      <div style="font-size:0.65rem;color:#4a8a62;letter-spacing:2.5px;margin-top:2px">
        SMART WASTE MANAGEMENT SYSTEM — حي النرجس
      </div>
    </div>
  </div>

  <div style="display:flex;align-items:center;gap:20px">
    <!-- Live indicator -->
    <div style="display:flex;align-items:center;gap:8px;
                background:#e6f5ec;border:1.5px solid #a8d5b8;
                border-radius:24px;padding:8px 18px;
                box-shadow:0 0 20px rgba(64,240,122,0.1)">
      <div style="width:9px;height:9px;background:#27a85f;border-radius:50%;
                  animation:pulse-green 1.8s infinite"></div>
      <span style="font-family:'DM Mono',monospace;font-size:0.7rem;color:#1a7a45;font-weight:600">LIVE</span>
    </div>
    <!-- Time -->
    <div style="text-align:right">
      <div style="font-family:'DM Mono',monospace;font-size:0.72rem;color:#27a85f">{now_str}</div>
      <div style="font-size:0.6rem;color:#7aad90;letter-spacing:1px">AUTO-REFRESH: 5s</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ===================================================================
#  KPI CARDS
# ===================================================================
#  TABS
# ===================================================================
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "🟢 مراقبة مباشرة",
    "🗺️ الخريطة الذكية",
    "📊 التحليلات",
    "🤖 توقعات AI",
    "📧 نظام التنبيه",
    "📋 سجل الأحداث",
    "🎁 نظام المكافآت"
])

# =================== TAB 1: Real-Time ===================
with tab1:
    # ===================================================================
    def fill_color(f):
        if f >= 80: return "#dc2626"
        if f >= 50: return "#d97706"
        return "#27a85f"

    fc = fill_color(last_fill_bin01)
    def format_time(hrs):
        if hrs is None: return "مستقر"
        if hrs == 0: return "فوري 🚨"
        if hrs < 1:
            return f"{int(hrs * 60)}m"
        return f"{hrs:.1f}h"
    time_str_kpi = format_time(time_left_bin01)

    green_pct = len(latest_readings[latest_readings['Fill_Level'] < 50]) / total_bins * 100

    st.markdown(f"""
    <div class="card-anim" style="display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;margin-bottom:1.5rem">

      <!-- Card 1 -->
      <div style="background:#ffffff;
                  border:1px solid #cce8d7;border-top:3px solid {fc};
                  border-radius:16px;padding:1.4rem 1.5rem;
                  box-shadow:0 2px 12px rgba(39,168,95,0.08),0 1px 4px rgba(0,0,0,0.04)">
        <div style="font-family:'DM Mono',monospace;font-size:0.58rem;
                    color:#4a8a62;letter-spacing:2px;margin-bottom:8px">
          {critical_bin_id} — {critical_bin_name}
        </div>
        <div style="font-family:'DM Mono',monospace;font-size:2.4rem;
                    font-weight:700;color:{fc};line-height:1">{last_fill_bin01:.1f}%</div>
        <div style="margin:10px 0 4px;height:6px;background:#e6f5ec;border-radius:3px;overflow:hidden">
          <div style="height:100%;width:{min(last_fill_bin01,100)}%;
                      background:linear-gradient(90deg,#4cbd7f,{fc});border-radius:3px;
                      box-shadow:none"></div>
        </div>
        <div style="display:flex;justify-content:space-between">
          <div style="font-size:0.65rem;color:#4a8a62">السلة الأقرب للامتلاء</div>
          <div style="font-size:0.65rem;color:{fc};font-weight:600">
            {'🔴 خطر' if last_fill_bin01>=80 else '🟡 متوسط' if last_fill_bin01>=50 else '🟢 طبيعي'}
          </div>
        </div>
      </div>

      <!-- Card 2 -->
      <div style="background:#ffffff;
                  border:1px solid #cce8d7;border-top:3px solid #e74c3c;
                  border-radius:16px;padding:1.4rem 1.5rem;
                  box-shadow:0 2px 12px rgba(39,168,95,0.08),0 1px 4px rgba(0,0,0,0.04)">
        <div style="font-family:'DM Mono',monospace;font-size:0.58rem;
                    color:#4a8a62;letter-spacing:2px;margin-bottom:8px">
          سلال تحتاج جمع
        </div>
        <div style="font-family:'DM Mono',monospace;font-size:2.4rem;
                    font-weight:700;color:#e74c3c;line-height:1">{full_bins}<span style="font-size:1rem;color:#4a8a62"> / {total_bins}</span></div>
        <div style="margin:14px 0 4px;height:6px;background:#e6f5ec;border-radius:3px;overflow:hidden">
          <div style="height:100%;width:{full_bins/total_bins*100}%;
                      background:#e74c3c;border-radius:3px;box-shadow:none"></div>
        </div>
        <div style="font-size:0.65rem;color:#4a8a62">امتلاء ≥ 80%</div>
      </div>

      <!-- Card 3 -->
      <div style="background:#ffffff;
                  border:1px solid #cce8d7;border-top:3px solid #52b788;
                  border-radius:16px;padding:1.4rem 1.5rem;
                  box-shadow:0 2px 12px rgba(39,168,95,0.08),0 1px 4px rgba(0,0,0,0.04)">
        <div style="font-family:'DM Mono',monospace;font-size:0.58rem;
                    color:#4a8a62;letter-spacing:2px;margin-bottom:8px">
          متوسط الامتلاء الكلي
        </div>
        <div style="font-family:'DM Mono',monospace;font-size:2.4rem;
                    font-weight:700;color:#27a85f;line-height:1">{avg_fill_all:.1f}%</div>
        <div style="margin:10px 0 4px;height:6px;background:#e6f5ec;border-radius:3px;overflow:hidden">
          <div style="height:100%;width:{min(avg_fill_all,100)}%;
                      background:linear-gradient(90deg,#27a85f,#4cbd7f);border-radius:3px;
                      box-shadow:none"></div>
        </div>
        <div style="font-size:0.65rem;color:#4a8a62">لجميع السلال الـ{total_bins}</div>
      </div>

      <!-- Card 4 -->
      <div style="background:#ffffff;
                  border:1px solid #cce8d7;border-top:3px solid #74c69d;
                  border-radius:16px;padding:1.4rem 1.5rem;
                  box-shadow:0 2px 12px rgba(39,168,95,0.08),0 1px 4px rgba(0,0,0,0.04)">
        <div style="font-family:'DM Mono',monospace;font-size:0.58rem;
                    color:#4a8a62;letter-spacing:2px;margin-bottom:8px">
          كفاءة النظام
        </div>
        <div style="font-family:'DM Mono',monospace;font-size:2.4rem;
                    font-weight:700;color:#1a7a45;line-height:1">{round((len(latest_readings[latest_readings['Fill_Level'] < 80]) / total_bins) * 100)}%</div>
        <div style="margin:14px 0 4px;height:6px;background:#e6f5ec;border-radius:3px;overflow:hidden">
          <div style="height:100%;width:{round((len(latest_readings[latest_readings['Fill_Level'] < 80]) / total_bins) * 100)}%;
                      background:#74c69d;border-radius:3px;box-shadow:none"></div>
        </div>
        <div style="font-size:0.65rem;color:#4a8a62">نسبة السلال المستقرة (<80%)</div>
      </div>

    </div>
    """, unsafe_allow_html=True)

    # ===================================================================
    #  AI BANNER
    # ===================================================================
    if time_left_bin01 is not None:
        if time_left_bin01 == 0:
            bc, ic, bm = "#dc2626", "🚨", f"تحذير عاجل! {critical_bin_id} ممتلئة الآن (تجاوزت 80%) — يرجى التفريغ فوراً!"
        else:
            if time_left_bin01 < 1:
                banner_time = f"{int(time_left_bin01 * 60)} دقيقة"
            else:
                banner_time = f"{time_left_bin01:.1f} ساعة"
                
            if time_left_bin01 < 3:
                bc, ic, bm = "#dc2626", "🚨", f"تحذير عاجل! {critical_bin_id} ستمتلئ خلال {banner_time} — يرجى التدخل فوراً"
            elif time_left_bin01 < 6:
                bc, ic, bm = "#d97706", "⚠️", f"تنبيه: {critical_bin_id} ستمتلئ خلال {banner_time} (معدل {speed_bin01:.1f}%/قراءة)"
            else:
                bc, ic, bm = "#27a85f", "🌿", f"الوضع طبيعي — متوقع امتلاء {critical_bin_id} بعد {banner_time}"
    else:
        bc, ic, bm = "#0e9f6e", "✅", "جميع السلال في حالة مستقرة — لا يوجد تدخل مطلوب"

    st.markdown(f"""
    <div style="background:{bc}10;border:1.5px solid {bc}44;border-left:5px solid {bc};border-right:none;
                border-radius:14px;padding:1rem 1.5rem;margin-bottom:1.5rem;
                display:flex;align-items:center;gap:14px;
                box-shadow:0 4px 20px {bc}15">
      <div style="font-size:1.8rem;flex-shrink:0">{ic}</div>
      <div>
        <div style="font-family:'DM Mono',monospace;font-size:0.58rem;
                    color:{bc};letter-spacing:2.5px;margin-bottom:3px">
          LUXORA AI PREDICTION ENGINE
        </div>
        <div style="font-size:0.95rem;font-weight:600;color:#0f2d1c">{bm}</div>
      </div>
      <div style="margin-left:auto;text-align:right;flex-shrink:0">
        <div style="font-family:'DM Mono',monospace;font-size:0.6rem;color:#7aad90">{now_str}</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='font-family:DM Mono,monospace;font-size:0.58rem;color:#4a8a62;letter-spacing:3px;margin:1rem 0 1.2rem'>// حالة السلال — تحديث مباشر</div>", unsafe_allow_html=True)

    cols = st.columns(4)
    for idx, row in latest_readings.iterrows():
        bin_id = row['Bin_ID']
        fill = row['Fill_Level']
        waste = row['Waste_Type']
        name = row['bin_name']

        if fill >= 80:
            sc, st_text, icon = "#dc2626", "ممتلئة", "🔴"
        elif fill >= 50:
            sc, st_text, icon = "#d97706", "متوسطة", "🟡"
        else:
            sc, st_text, icon = "#27a85f", "متاحة", "🟢"

        num = int(bin_id.split('-')[1]) - 1
        with cols[num % 4]:
            st.markdown(f"""
            <div style="background:#ffffff;
                        border:1px solid #cce8d7;border-top:3px solid {sc};
                        border-radius:14px;padding:1.1rem 1.2rem;margin-bottom:1rem;
                        transition:all 0.2s;box-shadow:0 2px 12px rgba(39,168,95,0.08),0 1px 4px rgba(0,0,0,0.04)">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px">
                <div style="font-family:'DM Mono',monospace;font-size:0.68rem;color:#4a8a62">{bin_id}</div>
                <div style="font-size:0.7rem;font-weight:700;color:{sc}">{icon} {st_text}</div>
              </div>
              <div style="font-size:0.9rem;font-weight:700;color:#0f2d1c;margin-bottom:10px">{name}</div>
              <div style="font-family:'DM Mono',monospace;font-size:2rem;font-weight:700;color:{sc};
                          margin-bottom:8px;text-shadow:0 0 20px {sc}55">{fill:.1f}%</div>
              <div style="height:8px;background:#e6f5ec;border-radius:4px;overflow:hidden;margin-bottom:8px;
                          border:1px solid #cce8d7">
                <div style="height:100%;width:{min(fill,100)}%;
                            background:linear-gradient(90deg,#4cbd7f,{sc});border-radius:4px;
                            box-shadow:none"></div>
              </div>
              <div style="display:flex;justify-content:space-between;align-items:center">
                <div style="font-size:0.68rem;color:#4a8a62;
                            background:#e6f5ec;padding:2px 8px;border-radius:6px;
                            border:1px solid #a8d5b8">♻️ {waste}</div>
                <div style="font-size:0.62rem;color:#7aad90;font-family:DM Mono,monospace">
                  {datetime.now().strftime('%H:%M')}
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

    available = len(latest_readings[latest_readings['Fill_Level'] < 50])
    almost = len(latest_readings[(latest_readings['Fill_Level'] >= 50) & (latest_readings['Fill_Level'] < 80)])
    full = len(latest_readings[latest_readings['Fill_Level'] >= 80])

    st.markdown(f"""
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;margin-top:0.5rem">
      <div style="background:linear-gradient(135deg,#e6f5ec,#f0faf4);
                  border:1px solid #a8d5b8;border-radius:12px;padding:1rem;text-align:center">
        <div style="font-family:'DM Mono',monospace;font-size:2rem;font-weight:700;
                    color:#27a85f;">{available}</div>
        <div style="font-size:0.78rem;color:#4a8a62;margin-top:4px">🟢 سلال متاحة</div>
      </div>
      <div style="background:linear-gradient(135deg,#fff8e6,#fffbf0);
                  border:1px solid #f6cc7a;border-radius:12px;padding:1rem;text-align:center">
        <div style="font-family:'DM Mono',monospace;font-size:2rem;font-weight:700;
                    color:#f39c12;">{almost}</div>
        <div style="font-size:0.78rem;color:#4a8a62;margin-top:4px">🟡 تقترب من الامتلاء</div>
      </div>
      <div style="background:linear-gradient(135deg,#fff0f0,#fff5f5);
                  border:1px solid #f5a5a5;border-radius:12px;padding:1rem;text-align:center">
        <div style="font-family:'DM Mono',monospace;font-size:2rem;font-weight:700;
                    color:#e74c3c;">{full}</div>
        <div style="font-size:0.78rem;color:#4a8a62;margin-top:4px">🔴 تحتاج تفريغ فوري</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

# =================== TAB 2: Map ===================
with tab2:
    st.markdown("<div style='font-family:DM Mono,monospace;font-size:0.58rem;color:#4a8a62;letter-spacing:3px;margin:1rem 0'>// الخريطة الذكية وتحسين مسار الجمع</div>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        show_route = st.checkbox("🚛 عرض مسار الجمع المُحسَّن", value=True)
    with col2:
        avoid_traffic = st.checkbox("🚦 تجنب الازدحام (محاكاة)", value=False)
    with col3:
        bin_filter = st.selectbox("🗑️ تصفية السلال", ["الكل", "ممتلئة (≥80%)", "متوسطة (50-80%)", "متاحة (<50%)"])

    filtered_readings = latest_readings.copy()
    if bin_filter == "ممتلئة (≥80%)":
        filtered_readings = filtered_readings[filtered_readings['Fill_Level'] >= 80]
    elif bin_filter == "متوسطة (50-80%)":
        filtered_readings = filtered_readings[(filtered_readings['Fill_Level'] >= 50) & (filtered_readings['Fill_Level'] < 80)]
    elif bin_filter == "متاحة (<50%)":
        filtered_readings = filtered_readings[filtered_readings['Fill_Level'] < 50]

    if len(filtered_readings) == 0:
        st.warning(" لا توجد سلال مطابقة للتصفية يتم عرض جميع السلال")
        filtered_readings = latest_readings.copy()

    def optimize_route(bins_data, start_lat=30.0628, start_lon=31.2508):
        if len(bins_data) == 0:
            return [(start_lat, start_lon)], [], 0, 0
        route = []
        route_coords = [(start_lat, start_lon)]
        remaining = bins_data.copy()
        current_lat, current_lon = start_lat, start_lon
        while len(remaining) > 0:
            min_dist = float('inf')
            min_idx = -1
            for i, row in remaining.iterrows():
                dist = ((row['lat'] - current_lat) ** 2 + (row['lng'] - current_lon) ** 2) ** 0.5
                if avoid_traffic:
                    dist = dist * random.uniform(1.0, 1.5)
                if dist < min_dist:
                    min_dist = dist
                    min_idx = i
            if min_idx != -1:
                row = remaining.loc[min_idx]
                route.append(row['Bin_ID'])
                route_coords.append((row['lat'], row['lng']))
                current_lat, current_lon = row['lat'], row['lng']
                remaining = remaining.drop(min_idx)
        route_coords.append((start_lat, start_lon))
        total_distance = sum(
            ((route_coords[i+1][0]-route_coords[i][0])**2 + (route_coords[i+1][1]-route_coords[i][1])**2)**0.5 * 111
            for i in range(len(route_coords)-1)
        )
        return route_coords, route, total_distance, total_distance / 40 * 60

    route_coords, route, total_dist, est_time = optimize_route(filtered_readings)

    fig = go.Figure()
    for idx, row in filtered_readings.iterrows():
        fill = row['Fill_Level']
        if fill >= 80:
            color, size, status = "#dc2626", 28, "🔴 ممتلئة"
        elif fill >= 50:
            color, size, status = "#d97706", 22, "🟡 متوسطة"
        else:
            color, size, status = "#27a85f", 17, "🟢 متاحة"

        fig.add_trace(go.Scattermapbox(
            lat=[row['lat']], lon=[row['lng']],
            mode='markers+text',
            marker=go.scattermapbox.Marker(size=size, color=color, opacity=1),
            text=f"{row['Bin_ID']} {fill:.0f}%",
            textposition="top center",
            textfont=dict(size=11, color="#ffffff"),
            name=f"{row['Bin_ID']} ({status})",
            hovertemplate=(
                f"<b>{row['bin_name']}</b><br>"
                f"الامتلاء: <b>{fill:.1f}%</b><br>"
                f"النوع: {row['Waste_Type']}<br>"
                f"الحالة: {status}<extra></extra>"
            )
        ))

    if show_route and len(route_coords) > 1:
        lats = [c[0] for c in route_coords]
        lons = [c[1] for c in route_coords]
        fig.add_trace(go.Scattermapbox(
            lat=lats, lon=lons, mode='lines',
            line=dict(width=3, color='#27a85f'),
            name='مسار الجمع المُحسَّن',
            hovertemplate='<b>مسار الجمع</b><extra></extra>'
        ))
        fig.add_trace(go.Scattermapbox(
            lat=[30.0628], lon=[31.2508], mode='markers',
            marker=dict(size=16, color='#1a7a45'),
            name='نقطة الانطلاق',
            hovertemplate='<b>نقطة انطلاق السيارة</b><extra></extra>'
        ))

    fig.update_layout(
        mapbox=dict(style="carto-positron", center=dict(lat=30.0628, lon=31.2508), zoom=15.5),
        margin=dict(l=0, r=0, t=0, b=0),
        height=520,
        paper_bgcolor='#ffffff',
        plot_bgcolor="#fafafa",
        legend=dict(
            bgcolor="rgba(15,35,24,0.9)",
            font=dict(color="#d8f3dc", size=11),
            bordercolor="#2d6a4f",
            borderwidth=1
        )
    )
    st.plotly_chart(fig, use_container_width=True)

    if show_route and len(route) > 0:
        col1, col2, col3, col4 = st.columns(4)
        with col1: st.metric("🗑️ سلال للجمع", len(route))
        with col2: st.metric("📏 المسافة التقديرية", f"{total_dist:.1f} km")
        with col3: st.metric("⏱️ الوقت التقديري", f"{est_time:.0f} دقيقة")
        with col4: st.metric("🌿 وقود موفّر", f"{(len(route) * 0.5):.1f} L")

        route_text = ' → '.join([
            f'<span style="background:#e6f5ec;padding:3px 10px;border-radius:16px;font-size:0.78rem;color:#1a7a45">{b}</span>'
            for b in route
        ])
        st.markdown(f"""
        <div style="background:#ffffff;border:1px solid #cce8d7;border-radius:12px;padding:1rem 1.2rem;margin-top:0.5rem">
          <div style="font-weight:700;color:#27a85f;margin-bottom:10px;font-size:0.85rem">🚛 مسار الجمع الأمثل:</div>
          <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center">
            <span style="background:#d0eddb;padding:3px 10px;border-radius:16px;font-size:0.78rem;color:#1a7a45">🚚 الانطلاق</span>
            {route_text}
            <span style="background:#d0eddb;padding:3px 10px;border-radius:16px;font-size:0.78rem;color:#1a7a45">🏁 العودة</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

    urgent = latest_readings[latest_readings['Fill_Level'] >= 80]
    if len(urgent) > 0:
        st.markdown(f"""
        <div style="background:#fff0f0;border:1.5px solid #f5a5a5;border-radius:12px;
                    padding:1rem 1.2rem;margin-top:1rem">
          <div style="font-weight:700;color:#e74c3c;margin-bottom:10px;font-size:0.9rem">
            🚨 سلال عاجلة — {len(urgent)} سلة تحتاج تفريغ الآن
          </div>
        """, unsafe_allow_html=True)
        for _, row in urgent.iterrows():
            st.markdown(f"""
            <div style="display:flex;gap:12px;padding:8px 12px;
                        border-bottom:1px solid #cce8d7;align-items:center">
              <span style="font-family:'DM Mono',monospace;color:#e74c3c;font-size:0.8rem;min-width:70px">{row['Bin_ID']}</span>
              <span style="color:#0f2d1c;flex:1">{row['bin_name']}</span>
              <span style="font-family:'DM Mono',monospace;color:#e74c3c;font-weight:700">{row['Fill_Level']:.1f}%</span>
              <span style="font-size:0.72rem;color:#27a85f;margin-left:12px;
                           background:#e6f5ec;padding:2px 8px;border-radius:6px;color:#1a7a45">{row['Waste_Type']}</span>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

# =================== TAB 3: Analytics ===================
# =================== TAB 3: Analytics ===================
with tab3:
    st.markdown("<div style='font-family:DM Mono,monospace;font-size:0.58rem;color:#4a8a62;letter-spacing:3px;margin:1rem 0'>// لوحة التحليلات المتقدمة</div>", unsafe_allow_html=True)

    # ── Pre-compute analytics metrics ──
    df_clean = df[df['Waste_Type'] != 'Emptying'].copy()

    # ✅ حساب عدد عمليات التفريغ الحقيقية
    # كل تفريغة = أول صف من كل مجموعة Emptying متتالية لكل سلة (فجوة > 60 ثانية = حدث جديد)
    empty_rows = df[df['Waste_Type'] == 'Emptying'].copy().sort_values(['Bin_ID', 'Timestamp'])
    empty_rows['prev_time'] = empty_rows.groupby('Bin_ID')['Timestamp'].shift(1)
    empty_rows['time_gap'] = (empty_rows['Timestamp'] - empty_rows['prev_time']).dt.total_seconds()
    emptying_starts = empty_rows[(empty_rows['time_gap'].isna()) | (empty_rows['time_gap'] > 60)]
    actual_emptyings = max(len(emptying_starts), 1)

    # عدد الساعات الفعلية وتحويلها لأيام
    df['Date'] = df['Timestamp'].dt.date
    days_operating = df['Date'].nunique()
    days_operating = max(days_operating, 1)
    hours_operating = max((df['Timestamp'].max() - df['Timestamp'].min()).total_seconds() / 3600, 1)

    # عمليات الجمع per bin (مش إجمالي)
    emptyings_per_bin = emptying_starts.groupby('Bin_ID').size()
    avg_emptyings_per_bin = emptyings_per_bin.mean() if len(emptyings_per_bin) > 0 else 1
    # تحويل للمعدل اليومي لكل سلة
    collections_per_day = round(avg_emptyings_per_bin / (hours_operating / 24), 1)
    collections_per_day = min(collections_per_day, 99)  # cap معقول

    today = df['Date'].max()
    collections_today = len(emptying_starts[emptying_starts['Timestamp'].dt.date == today])

    # Bins needing collection
    now_ts = df['Timestamp'].max()
    hour_ago = now_ts - pd.Timedelta(hours=1)
    prev_hour_readings = df[df['Timestamp'] <= hour_ago].sort_values('Timestamp').groupby('Bin_ID').last().reset_index()
    prev_full = len(prev_hour_readings[prev_hour_readings['Fill_Level'] >= 80]) if len(prev_hour_readings) > 0 else 0

    avg_fill_all = latest_readings['Fill_Level'].mean()
    prev_avg = prev_hour_readings['Fill_Level'].mean() if len(prev_hour_readings) > 0 else avg_fill_all

    # ✅ الرحلات الموفرة — المنطق الصح المنطقي والواقعي:
    # النظام التقليدي يرسل السيارات لجميع السلال الـ 7 في كل جولة جمع
    # النظام الذكي يرسل السيارة فقط للسلة الممتلئة (فوق 80%)
    
    total_bins = max(len(latest_readings), 1)
    
    # رحلات النظام الذكي هي عدد المرات التي تم فيها التفريغ الفعلي
    smart_trips = actual_emptyings
    
    # في النظام التقليدي، لكي يتم تفريغ نفس السلال، كانت السيارات ستزور كل السلال في كل مرة
    traditional_trips = smart_trips * total_bins
    
    saved_trips = max(traditional_trips - smart_trips, 0)
    saved_pct = int((saved_trips / traditional_trips) * 100) if traditional_trips > 0 else 0

    cost_per_trip = 45  # تكلفة تقديرية لزيارة السلة الواحدة بالجنيه
    cost_saved = saved_trips * cost_per_trip

    bins_ok = len(latest_readings[latest_readings['Fill_Level'] < 80])
    efficiency_score = round((bins_ok / total_bins) * 100) if total_bins > 0 else 100
    
    total_readings = len(df_clean)
    if total_readings > 0:
        waste_counts = df_clean['Waste_Type'].value_counts()
        dominant_waste = waste_counts.index[0] if len(waste_counts) > 0 else "N/A"
        dominant_pct = int((waste_counts.iloc[0] / total_readings) * 100)
    else:
        dominant_waste = "N/A"
        dominant_pct = 0
    
    full_bins = len(latest_readings[latest_readings['Fill_Level'] >= 80])

    # ── KPI ROW 1 ──
    st.markdown("<div style='font-size:0.78rem;font-weight:700;color:#4a8a62;letter-spacing:2px;margin-bottom:10px'>▸ مؤشرات الأداء الرئيسية</div>", unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("🚛 متوسط جمع / سلة", f"{int(avg_emptyings_per_bin)}", delta=f"{actual_emptyings} رحلة إجمالاً")
    with col2:
        delta_full = full_bins - prev_full
        st.metric("⚠️ سلال تحتاج جمع", full_bins, delta=f"{'+' if delta_full > 0 else ''}{delta_full} منذ ساعة", delta_color="inverse")
    with col3:
        delta_avg = round(avg_fill_all - prev_avg, 1)
        st.metric("📈 متوسط الامتلاء", f"{avg_fill_all:.1f}%", delta=f"{'+' if delta_avg > 0 else ''}{delta_avg}% منذ ساعة", delta_color="inverse")
    with col4:
        st.metric("🚛 رحلات تم توفيرها", f"{saved_trips}", delta=f"-{saved_pct}% عن التقليدي")

    # ── KPI ROW 2 ──
    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    col5, col6, col7, col8 = st.columns(4)

    with col5:
        st.metric("⚡ كفاءة النظام", f"{efficiency_score}%", delta="✅ ممتاز" if efficiency_score >= 80 else "⚠️ يحتاج تحسين")
    with col6:
        st.metric("♻️ النفايات السائدة", dominant_waste, delta=f"{dominant_pct}% من الإجمالي")
    with col7:
        st.metric("💰 توفير تقديري", f"{cost_saved:,.0f} ج.م", delta=f"{saved_pct}% أقل من التقليدي")
    with col8:
        st.metric("📡 إجمالي القراءات", f"{total_readings:,}", delta=f"{days_operating} يوم تشغيل")

    st.markdown("<hr style='border-color:#cce8d7;margin:1.2rem 0'>", unsafe_allow_html=True)

    # ── CHART 1: Timeline ──
    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown("<div style='font-size:0.88rem;font-weight:700;color:#0f2d1c;margin-bottom:10px'>📈 مستوى الامتلاء عبر الزمن</div>", unsafe_allow_html=True)
        
        selected_bin_for_chart = st.selectbox(
            "اختر السلة لعرض بياناتها:",
            options=["جميع السلال"] + sorted(df_clean['Bin_ID'].unique()),
            key="bin_timeline_select"
        )
        
        palette = ['#27a85f', '#0e9f6e', '#4cbd7f', '#1a7a45', '#d97706', '#dc2626', '#7c3aed']
        timeline_fig = go.Figure()
        
        if selected_bin_for_chart == "جميع السلال":
            for i, bin_id in enumerate(sorted(df_clean['Bin_ID'].unique())):
                bin_data = df_clean[df_clean['Bin_ID'] == bin_id].tail(100)
                timeline_fig.add_trace(go.Scatter(
                    x=bin_data['Timestamp'], y=bin_data['Fill_Level'],
                    mode='lines+markers', name=bin_id,
                    line=dict(color=palette[i % len(palette)], width=2.5),
                    marker=dict(size=4, opacity=0.7),
                    hovertemplate=f"<b>{bin_id}</b><br>الامتلاء: %{{y:.1f}}%<br>الوقت: %{{x|%H:%M:%S}}<extra></extra>"
                ))
        else:
            bin_data = df_clean[df_clean['Bin_ID'] == selected_bin_for_chart].tail(150)
            bin_name = BIN_COORDS.get(selected_bin_for_chart, {}).get('name', selected_bin_for_chart)
            timeline_fig.add_trace(go.Scatter(
                x=bin_data['Timestamp'], y=bin_data['Fill_Level'],
                mode='lines+markers', name=selected_bin_for_chart,
                line=dict(color='#27a85f', width=3),
                marker=dict(size=6, color='#27a85f', symbol='circle'),
                hovertemplate=f"<b>{selected_bin_for_chart} - {bin_name}</b><br>الامتلاء: %{{y:.1f}}%<br>الوقت: %{{x|%H:%M:%S}}<extra></extra>"
            ))
        
        timeline_fig.add_hline(y=80, line_dash="dash", line_color='#dc2626', line_width=2,
                                annotation_text="⚠️ حد التنبيه 80%", annotation_font_color="#dc2626")
        timeline_fig.add_hrect(y0=50, y1=80, fillcolor="#d97706", opacity=0.08, line_width=0)
        timeline_fig.add_hrect(y0=0, y1=50, fillcolor="#27a85f", opacity=0.05, line_width=0)
        
        timeline_fig.update_layout(
            paper_bgcolor='#ffffff', plot_bgcolor='#fafafa',
            font=dict(color='#0f2d1c', family='DM Sans, sans-serif', size=11),
            xaxis=dict(gridcolor='#e6f5ec', title="الوقت", tickformat="%H:%M", tickangle=-45),
            yaxis=dict(gridcolor='#e6f5ec', range=[0, 105], ticksuffix='%', title="نسبة الامتلاء (%)"),
            legend=dict(bgcolor='rgba(255,255,255,0.95)', bordercolor='#cce8d7', borderwidth=1,
                       font=dict(size=10), orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
            margin=dict(t=50, b=50, l=40, r=40), height=380, hovermode='x unified'
        )
        st.plotly_chart(timeline_fig, use_container_width=True)

    # ── CHART 2: Donut ──
    with col2:
        st.markdown("<div style='font-size:0.88rem;font-weight:700;color:#0f2d1c;margin-bottom:10px'>🥧 توزيع أنواع النفايات</div>", unsafe_allow_html=True)
        waste_counts = df_clean['Waste_Type'].value_counts()
        donut_fig = go.Figure(go.Pie(
            labels=waste_counts.index, values=waste_counts.values, hole=0.55,
            marker=dict(colors=['#52b788', '#74c69d', '#b7e4c7'], line=dict(color='#cce8d7', width=3)),
            textinfo='label+percent', textfont=dict(color='#0f2d1c', size=11),
            hovertemplate="<b>%{label}</b><br>%{value} قراءة (%{percent})<extra></extra>"
        ))
        donut_fig.add_annotation(text=f"<b>{total_readings}</b><br><span style='font-size:10px'>قراءة</span>",
                                 x=0.5, y=0.5, showarrow=False, font=dict(size=14, color='#27a85f'))
        donut_fig.update_layout(paper_bgcolor='#ffffff', plot_bgcolor='#ffffff',
                               font=dict(color='#0f2d1c', family='Plus Jakarta Sans'),
                               margin=dict(t=10, b=10, l=10, r=10), height=300)
        st.plotly_chart(donut_fig, use_container_width=True)

    # ── CHART 3: Average per bin (Bar) ──
    st.markdown("<hr style='border-color:#cce8d7;margin:1rem 0'>", unsafe_allow_html=True)
    col3, col4 = st.columns([2, 2])

    with col3:
        st.markdown("<div style='font-size:0.88rem;font-weight:700;color:#0f2d1c;margin-bottom:10px'>🗑️ متوسط الامتلاء لكل سلة</div>", unsafe_allow_html=True)
        bin_avg = df_clean.groupby('Bin_ID')['Fill_Level'].mean().sort_values(ascending=True)
        bin_names_map = {k: v['name'] for k, v in BIN_COORDS.items()}
        bar_colors = ['#e74c3c' if v >= 80 else '#f39c12' if v >= 50 else '#52b788' for v in bin_avg.values]
        bar_fig = go.Figure(go.Bar(
            x=bin_avg.values, y=[f"{k}<br><span style='font-size:9px;color:#4a8a62'>{bin_names_map.get(k,'')}</span>" for k in bin_avg.index],
            orientation='h', marker=dict(color=bar_colors, line=dict(color='#ffffff', width=1)),
            text=[f"{v:.1f}%" for v in bin_avg.values], textposition='outside', textfont=dict(color='#0f2d1c', size=10),
            hovertemplate="<b>%{y}</b><br>متوسط الامتلاء: %{x:.1f}%<extra></extra>"
        ))
        bar_fig.add_vline(x=80, line_dash="dash", line_color='#dc2626', opacity=0.6)
        bar_fig.update_layout(paper_bgcolor='#ffffff', plot_bgcolor='#fafafa',
            font=dict(color='#0f2d1c', family='Plus Jakarta Sans', size=10),
            xaxis=dict(gridcolor='#e6f5ec', color='#4a8a62', range=[0, 115], ticksuffix='%'),
            yaxis=dict(color='#4a8a62', tickfont=dict(size=9)),
            margin=dict(t=10, b=10, l=10, r=40), height=300)
        st.plotly_chart(bar_fig, use_container_width=True)

    with col4:
        st.markdown("<div style='font-size:0.88rem;font-weight:700;color:#0f2d1c;margin-bottom:10px'>💰 تحليل التوفير المادي</div>", unsafe_allow_html=True)
        cost_before = traditional_trips * cost_per_trip
        cost_after = smart_trips * cost_per_trip
        saving_amount = cost_saved
        saving_pct = saved_pct
        
        cost_fig = go.Figure()
        cost_fig.add_trace(go.Bar(name='قبل Luxora', x=['قبل النظام'], y=[cost_before],
            marker=dict(color='#dc2626', line=dict(color='#b91c1c', width=1.5)),
            text=[f"{cost_before:,.0f} ج.م"], textposition='outside', textfont=dict(color='#dc2626', size=11)))
        cost_fig.add_trace(go.Bar(name='بعد Luxora', x=['بعد النظام'], y=[cost_after],
            marker=dict(color='#27a85f', line=dict(color='#2d6a4f', width=1.5)),
            text=[f"{cost_after:,.0f} ج.م"], textposition='outside', textfont=dict(color='#1a7a45', size=11)))
        cost_fig.add_annotation(x=0.5, y=max(cost_before, cost_after) * 1.15,
            text=f"<b>✅ توفير: {saving_amount:,.0f} ج.م ({saving_pct}%)</b>",
            showarrow=False, font=dict(color='#1a7a45', size=12), xref='paper')
        cost_fig.update_layout(paper_bgcolor='#ffffff', plot_bgcolor='#fafafa',
            font=dict(color='#0f2d1c', family='DM Sans'),
            yaxis=dict(gridcolor='#e6f5ec', title="التكلفة (ج.م)", tickformat=",.0f"),
            xaxis=dict(color='#4a8a62'), showlegend=False,
            margin=dict(t=50, b=20, l=10, r=10), height=300, bargap=0.4)
        st.plotly_chart(cost_fig, use_container_width=True)

# =================== TAB 4: Predictions ===================
with tab4:
    st.markdown("<div style='font-family:DM Mono,monospace;font-size:0.58rem;color:#4a8a62;letter-spacing:3px;margin:1rem 0'>// محرك توقعات AI</div>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:0.92rem;font-weight:700;color:#0f2d1c;margin-bottom:1rem'>🤖 توقع امتلاء كل سلة بناءً على معدل الاستهلاك الفعلي</div>", unsafe_allow_html=True)

    def get_bin_speed(bin_id):
        bin_data = df_clean[df_clean['Bin_ID'] == bin_id].sort_values('Timestamp')
        diffs = bin_data['Fill_Level'].diff()
        last_collection_idx = diffs[diffs < -30].last_valid_index()
        if last_collection_idx is not None:
            recent = bin_data.loc[last_collection_idx:]
        else:
            recent = bin_data.tail(50) # Use last 50 readings if no collection
            
        if len(recent) >= 2:
            time_diff = (recent['Timestamp'].iloc[-1] - recent['Timestamp'].iloc[0]).total_seconds() / 3600
            fill_diff = recent['Fill_Level'].iloc[-1] - recent['Fill_Level'].iloc[0]
            if time_diff > 0 and fill_diff > 0:
                return fill_diff / time_diff
        
        # Fallback to general average if we can't calculate
        return 2.5

    for _, row in latest_readings.iterrows():
        fill = row['Fill_Level']
        hrs = get_ml_prediction(row['Bin_ID'], fill)
        if hrs is None:
            speed = get_bin_speed(row['Bin_ID'])
            hours_left = (100 - fill) / speed if speed > 0 else 99
        else:
            hours_left = hrs
            
        if hours_left < 1:
            time_str = f"{int(hours_left * 60)} دقيقة"
        else:
            time_str = f"{hours_left:.1f} ساعة"
        
        if fill >= 80:
            sc = "#dc2626"; urgency = "فوري 🚨"; bg = "#fee2e2"
        elif fill >= 50:
            sc = "#d97706"; urgency = f"خلال {time_str} ⏱"; bg = "#fef3c7"
        else:
            sc = "#27a85f"; urgency = f"خلال {time_str} ✅"; bg = "#d1fae5"

        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:14px;padding:10px 14px;
                    border-bottom:1px solid #cce8d7;background:{bg};
                    border-radius:8px;margin-bottom:4px">
          <div style="font-family:'DM Mono',monospace;font-size:0.75rem;
                      color:#4a8a62;min-width:70px">{row['Bin_ID']}</div>
          <div style="flex:1;font-size:0.88rem;color:#0f2d1c;font-weight:500">{row['bin_name']}</div>
          <div style="width:160px;height:7px;background:#e6f5ec;border-radius:4px;overflow:hidden">
            <div style="height:100%;width:{min(fill,100)}%;background:linear-gradient(90deg,#2d6a4f,{sc});
                        border-radius:4px;box-shadow:none"></div>
          </div>
          <div style="font-family:'DM Mono',monospace;font-size:0.85rem;
                      color:{sc};font-weight:700;min-width:55px;text-align:right">{fill:.1f}%</div>
          <div style="font-family:'DM Mono',monospace;font-size:0.75rem;
                      color:{sc};min-width:100px;text-align:right">{urgency}</div>
        </div>
        """, unsafe_allow_html=True)

# =================== TAB 5: Alert System ===================
with tab5:
    st.markdown("<div style='font-family:DM Mono,monospace;font-size:0.58rem;color:#4a8a62;letter-spacing:3px;margin:1rem 0'>// نظام الإشعارات والتنبيهات</div>", unsafe_allow_html=True)

    def_sender, def_pass, def_admin = "", "", ""
    if os.path.exists("mail.txt"):
        try:
            with open("mail.txt", "r") as f:
                lines = f.read().splitlines()
                if len(lines) >= 3:
                    def_sender, def_pass, def_admin = lines[0], lines[1], lines[2]
        except:
            pass

    with st.form("email_form"):
        col1, col2 = st.columns(2)
        with col1:
            sender_email = st.text_input("📤 إيميل المُرسِل (Gmail)", value=def_sender, placeholder="your@gmail.com")
            sender_password = st.text_input("🔑 App Password", type="password", value=def_pass, placeholder="xxxx xxxx xxxx xxxx")
        with col2:
            admin_email = st.text_input("📥 إيميل الأدمن", value=def_admin, placeholder="admin@example.com")
            st.markdown(f"<br><div style='color:#4a8a62;font-size:0.8rem'>حد التنبيه: <b style='color:#f39c12'>80%</b></div>", unsafe_allow_html=True)

        if st.form_submit_button("📨 إرسال تنبيه يدوي الآن", use_container_width=True):
            if not sender_email or not sender_password or not admin_email:
                st.error("من فضلك ملّ كل الحقول!")
            else:
                with st.spinner("جاري الإرسال..."):
                    try:
                        msg = MIMEMultipart("alternative")
                        msg["Subject"] = f"🌿 تنبيه Luxora — BIN-01"
                        msg["From"] = sender_email
                        msg["To"] = admin_email
                        html = f"<h2 style='color:#2d6a4f'>تنبيه Luxora: نسبة الامتلاء {last_fill_bin01:.1f}%</h2>"
                        msg.attach(MIMEText(html, "html"))
                        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
                            server.login(sender_email, sender_password)
                            server.sendmail(sender_email, admin_email, msg.as_string())
                        st.success(f"✅ تم إرسال التنبيه إلى {admin_email}")
                    except Exception as e:
                        st.error(f"❌ فشل الإرسال: {e}")

# =================== TAB 6: Audit Log ===================
with tab6:
    st.markdown("<div style='font-family:DM Mono,monospace;font-size:0.58rem;color:#4a8a62;letter-spacing:3px;margin:1rem 0'>// سجل الأحداث والعمليات</div>", unsafe_allow_html=True)

    if os.path.exists("audit_log.csv"):
        audit_df = pd.read_csv('audit_log.csv', encoding='utf-8-sig')
        audit_sorted = audit_df.sort_values('Timestamp', ascending=False)

        actions = audit_df['Action'].unique()
        selected_action = st.selectbox("🔍 تصفية حسب النوع", ["الكل"] + list(actions))

        display_df = audit_sorted if selected_action == "الكل" else audit_sorted[audit_sorted['Action'] == selected_action]
        st.dataframe(display_df, use_container_width=True)

        csv_buffer = display_df.to_csv(index=False).encode('utf-8-sig')
        st.download_button("📥 تحميل سجل الأحداث", csv_buffer, "audit_log.csv", "text/csv")
    else:
        st.info("لا يوجد سجل أحداث بعد. قم بتشغيل المحاكي لإنشاء السجل.")

# =================== TAB 7: Reward System ===================
with tab7:
    st.markdown("<div style='font-family:DM Mono,monospace;font-size:0.58rem;color:#4a8a62;letter-spacing:3px;margin:1rem 0'>// نظام مكافآت النقاط الخضراء</div>", unsafe_allow_html=True)
    
    qr_file = "qr_rewards.csv"
    pts_file = "residents_points.csv"
    
    if os.path.exists(qr_file):
        qr_generator.check_expired() # Refresh expirations
        qr_df = pd.read_csv(qr_file, encoding='utf-8-sig', dtype={'Token': str})
    st.markdown("<div style='font-size:0.92rem;font-weight:700;color:#0f2d1c;margin-bottom:1rem;text-align:center'>🏆 لوحة الصدارة (Leaderboard)</div>", unsafe_allow_html=True)
    
    # جعل اللوحة في المنتصف وبحجم مناسب
    col_l1, col_l2, col_l3 = st.columns([1, 2, 1])
    with col_l2:
        if os.path.exists(pts_file):
            pts_df = pd.read_csv(pts_file, encoding='utf-8-sig')
            pts_df = pts_df.sort_values(by='Total_Points', ascending=False).reset_index(drop=True)
            
            if len(pts_df) > 0:
                for i, row in pts_df.head(5).iterrows():
                    medal = "🥇" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else "👤"
                    bg_color = "#fef3c7" if i == 0 else "#f3f4f6" if i == 1 else "#ffedd5" if i == 2 else "#ffffff"
                    st.markdown(f'''
                    <div style="display:flex; justify-content:space-between; align-items:center; 
                                background:{bg_color}; border:1px solid #cce8d7; border-radius:8px; 
                                padding:10px 15px; margin-bottom:8px;">
                        <div style="font-size:1.1rem; font-weight:bold; color:#0f2d1c;">
                            {medal} {row['Name']}
                        </div>
                        <div style="text-align:right;">
                            <span style="font-size:1.2rem; font-weight:800; color:#27a85f;">{row['Total_Points']}</span> 
                            <span style="font-size:0.7rem; color:#4a8a62;">نقطة</span>
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
            else:
                st.info("لا يوجد بيانات في لوحة الصدارة حتى الآن.")
        else:
            st.info("لا يوجد بيانات في لوحة الصدارة حتى الآن. كن أول من يجمع النقاط!")
            
    st.markdown("<hr style='border-color:#cce8d7;margin:1.5rem 0'>", unsafe_allow_html=True)
    
    if os.path.exists(qr_file):
        avail_df = qr_df[qr_df['Status'] == 'available']
        
        # 1. عرض أحدث 4 رموز متاحة
        st.markdown("<div style='font-size:0.92rem;font-weight:700;color:#0f2d1c;margin-bottom:1rem'>🎫 أحدث الرموز المتاحة للطباعة (آخر 4 رموز)</div>", unsafe_allow_html=True)
        
        if len(avail_df) > 0:
            try:
                avail_df['Generated_At'] = pd.to_datetime(avail_df['Generated_At'])
                recent_qrs = avail_df.sort_values(by='Generated_At', ascending=False).head(4)
            except:
                recent_qrs = avail_df.tail(4)
                
            qr_cols = st.columns(4)
            for i, (_, row) in enumerate(recent_qrs.iterrows()):
                token = row['Token']
                img_path = os.path.join("qr_codes", f"{token}.png")
                
                img_b64 = ""
                if os.path.exists(img_path):
                    with open(img_path, "rb") as img_f:
                        img_b64 = base64.b64encode(img_f.read()).decode()
                else:
                    img_b64 = qr_generator.get_qr_base64(token)
                    
                with qr_cols[i % 4]:
                    st.markdown(f'''
                    <div style="background:#ffffff; border:1px solid #cce8d7; border-radius:12px; padding:15px; text-align:center; margin-bottom:15px; box-shadow:0 4px 15px rgba(39,168,95,0.05)">
                        <img src="data:image/png;base64,{img_b64}" style="width:100px; height:100px; margin-bottom:10px; border-radius: 8px;" />
                        <div style="font-family:'DM Mono',monospace; font-size:1.1rem; font-weight:bold; color:#1a7a45; letter-spacing:1px;">{token}</div>
                        <div style="font-size:0.8rem; color:#4a8a62; margin-top:5px;">{row['Bin_Name']}</div>
                        <div style="font-size:0.9rem; font-weight:bold; color:#d97706; margin-top:3px;">{row['Points']} نقطة</div>
                        <a href="data:image/png;base64,{img_b64}" download="{token}.png" style="display:block; margin-top: 10px; background: #e6f5ec; color: #1a7a45; padding: 5px; border-radius: 6px; text-decoration: none; font-size: 0.8rem; font-weight: 600;">⬇️ تحميل PNG</a>
                    </div>
                    ''', unsafe_allow_html=True)
        else:
            st.info("لا توجد رموز متاحة حالياً.")
            
        # 2. لوحة تحكم الأدمن (عرض جميع الرموز)
        st.markdown("<br>", unsafe_allow_html=True)
        with st.expander("⚙️ لوحة تحكم الإدارة (سجل جميع الرموز)"):
            st.markdown("<div style='font-size:0.85rem;color:#4a8a62;margin-bottom:10px'>هذه اللوحة تعرض كافة الرموز التي تم توليدها، حالتها، واسم المستخدم الذي قام بصرفها.</div>", unsafe_allow_html=True)
            
            # فلترة الأعمدة المهمة للعرض
            display_cols = ['Token', 'Bin_Name', 'Points', 'Status', 'Claimed_By', 'Generated_At']
            admin_df = qr_df[display_cols].copy()
            
            st.dataframe(admin_df, use_container_width=True, hide_index=True)
            
    else:
        st.info("لم يتم إصدار أي رموز مكافآت بعد.")


# ===================================================================
#  FOOTER
# ===================================================================
st.markdown("""
<div style="border-top:1.5px solid #cce8d7;margin-top:2.5rem;padding-top:1rem;
            display:flex;align-items:center;justify-content:center;gap:16px">
  <div style="width:24px;height:24px;background:linear-gradient(135deg,#27a85f,#1a7a45);
              border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:0.8rem">🌿</div>
  <div style="font-family:'DM Mono',monospace;font-size:0.6rem;color:#7aad90;letter-spacing:2px">
    LUXORA SMART WASTE SYSTEM &nbsp;|&nbsp; v4.0 GREEN EDITION &nbsp;|&nbsp; 7 BINS ACTIVE &nbsp;|&nbsp; حي النرجس السكني
  </div>
</div>
""", unsafe_allow_html=True)

# ===================================================================
#  AUTO REFRESH — كل 5 ثواني
# ===================================================================
time.sleep(5)
st.cache_data.clear()
st.rerun()
