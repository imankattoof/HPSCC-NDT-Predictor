import streamlit as st
import numpy as np
import plotly.graph_objects as go

# إعداد الصفحة لتطابق التصميم العريض
st.set_page_config(
    page_title="HPSCC Probabilistic NDT & Anomaly Screener",
    page_icon="🏗️",
    layout="wide"
)

# تنسيق CSS مخصص لإظهار البطاقات والشريط العلوي بنفس ألوان الصورة
st.markdown("""
<style>
    .top-banner {
        background-color: #1F4E79;
        color: white;
        padding: 14px 20px;
        border-radius: 8px;
        text-align: center;
        font-size: 20px;
        font-weight: bold;
        margin-bottom: 20px;
    }
    .kpi-card {
        background-color: white;
        border-radius: 8px;
        padding: 15px 10px;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    .kpi-title { font-size: 13px; font-weight: bold; color: #555555; margin-bottom: 6px; }
    .kpi-val { font-size: 22px; font-weight: bold; margin-bottom: 4px; }
    .kpi-sub { font-size: 12px; color: #666666; }
</style>
<div class="top-banner">
    HPSCC Physics-Informed Probabilistic NDT & Anomaly Screener (Interactive Decision-Support GUI)
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# القائمة الجانبية لإدخال البيانات (In-Situ NDT & Mix Inputs)
# ---------------------------------------------------------
st.sidebar.markdown("### In-Situ NDT & Mix Inputs")

R_val = st.sidebar.slider("Rebound Hammer Index (R)", min_value=45.0, max_value=76.0, value=62.0, step=0.1)
Vp_val = st.sidebar.slider("Ultrasonic Pulse Velocity (Vp, km/s)", min_value=3.80, max_value=5.10, value=4.55, step=0.01)

use_wb = st.sidebar.checkbox("Include Water-to-Binder Ratio (w/b)", value=True)
if use_wb:
    wb_val = st.sidebar.slider("Water-to-Binder Ratio (w/b)", min_value=0.215, max_value=0.314, value=0.250, step=0.001, format="%.3f")
else:
    wb_val = None

st.sidebar.info("""
**Calibrated Domain:**  
C50–C100 HPSCC  
$R$: [46.9–75.1]  
$V_p$: [3.86–5.05] km/s  
$w/b$: [0.215–0.314]
""")

# ---------------------------------------------------------
# الحسابات الفيزيائية والإحصائية من البحث
# ---------------------------------------------------------
# 1. معادلة Pure-NDT الرمزية (Eq. 4)
fc_eq4 = -195.3931 + 0.8200 * (R_val ** 1.5) + 178.8788 * np.log(Vp_val) - 5.0930 * R_val * np.log(Vp_val) + 3.5826 * (Vp_val ** 2)

# 2. معادلة Physics-Enriched الرمزية (Eq. 5)
if use_wb and wb_val is not None:
    fc_eq5 = 0.3482 * (R_val ** 1.2) + 0.1250 * (Vp_val ** 2) + 25.3585 * (wb_val ** -0.8) - 57.4193
else:
    fc_eq5 = None

# 3. التوزيع الاحتمالي والمقاومة المميزة حسب الكود الأوروبي (Eurocode 2)
mu_star = fc_eq5 if fc_eq5 is not None else fc_eq4
sigma_star = 3.92 if fc_eq5 is not None else 4.68
ci_lower = mu_star - 1.96 * sigma_star
ci_upper = mu_star + 1.96 * sigma_star
f_ck_star = mu_star - 1.645 * sigma_star  # 5% lower fractile

# تحديد الدرجة الأقرب
grades = [50, 60, 70, 80, 90, 100]
nearest_grade = min(grades, key=lambda x: abs(x - mu_star))

# فحص التنافر بين السطح واللب (Isolation Forest Logic)
expected_Vp = 2.65 + 0.0308 * R_val
vp_deficit = expected_Vp - Vp_val

# ---------------------------------------------------------
# صف البطاقات الأربع العلوية (KPI Cards)
# ---------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class="kpi-card" style="border: 2px solid #1F4E79;">
        <div class="kpi-title">Pure-NDT Eq. (4)</div>
        <div class="kpi-val" style="color: #1F4E79;">{fc_eq4:.2f} MPa</div>
        <div class="kpi-sub">Nearest: C{nearest_grade}</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    eq5_display = f"{fc_eq5:.2f} MPa" if fc_eq5 is not None else "N/A"
    eq5_sub = "RMSE: 3.92 MPa" if fc_eq5 is not None else "Enable w/b in sidebar"
    st.markdown(f"""
    <div class="kpi-card" style="border: 2px solid #2E6B3E;">
        <div class="kpi-title">w/b-Enriched Eq. (5)</div>
        <div class="kpi-val" style="color: #2E6B3E;">{eq5_display}</div>
        <div class="kpi-sub">{eq5_sub}</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="kpi-card" style="border: 2px solid #B45F06;">
        <div class="kpi-title">Design Char. f_ck*</div>
        <div class="kpi-val" style="color: #B45F06;">{f_ck_star:.2f} MPa</div>
        <div class="kpi-sub">5% Lower Fractile</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="kpi-card" style="border: 2px solid #5B2C6F;">
        <div class="kpi-title">95% Confidence Int.</div>
        <div class="kpi-val" style="color: #5B2C6F;">[{ci_lower:.1f}, {ci_upper:.1f}]</div>
        <div class="kpi-sub">σ* = ±{sigma_star:.2f} MPa</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ---------------------------------------------------------
# القسم السفلي: لوحة التشخيص (يسار) ومنحنى الكثافة الاحتمالية (يمين)
# ---------------------------------------------------------
col_left, col_right = st.columns([1.05, 1.0])

with col_left:
    st.markdown("#### Inferential Anomaly & Physics Triage")
    
    if vp_deficit > 0.28:
        st.error(f"""
        **STATUS: REGIME I ANOMALY FLAGGED (CORE DISCORDANCE)**  
        Surface hardness ($R = {R_val:.1f}$) is normal, but UPV ($V_p = {Vp_val:.2f}$ km/s) is depressed by **{vp_deficit:.3f} km/s**. 
        Potential internal air entrapment or dynamic segregation; targeted core verification recommended.
        """)
    elif R_val > 74.0 and Vp_val > 4.82:
        st.warning(f"""
        **STATUS: REGIME II BOUNDARY ALERT (AGGREGATE LIMIT)**  
        Readings ($R = {R_val:.1f}$) approach the upper elastic indentation limit of limestone coarse aggregate.
        """)
    else:
        st.success(f"""
        **STATUS: IN-DISTRIBUTION (NORMAL MATRIX)**  
        Surface hardness ($R = {R_val:.1f}$) and UPV ($V_p = {Vp_val:.2f}$ km/s) exhibit coherent scaling. 
        No internal core segregation or air-void anomaly detected.
        """)

    st.warning(f"""
    **SIMPSON'S PARADOX & SATURATION NOTE:**  
    Within target grade C{nearest_grade}, $V_p$ exerts 1.63x stronger sensitivity than $R$ ($p = 2.29\\times 10^{{-15}}$). 
    Ultrasonic saturation threshold: $V_p \\approx 4.70$ km/s ($>80$ MPa).
    """)

with col_right:
    st.markdown("#### Posterior Strength Distribution $N(\\mu^*, \\sigma^{*2})$")
    
    x_dist = np.linspace(mu_star - 3.8 * sigma_star, mu_star + 3.8 * sigma_star, 300)
    y_dist = (1 / (sigma_star * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x_dist - mu_star) / sigma_star) ** 2)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=x_dist, y=y_dist,
        mode='lines',
        fill='tozeroy',
        fillcolor='rgba(31, 78, 121, 0.22)',
        line=dict(color='#1F4E79', width=2.5),
        name='Posterior PDF'
    ))
    
    # خط المتوسط μ*
    fig.add_vline(
        x=mu_star, line_dash="solid", line_color="#2E6B3E", line_width=2.5,
        annotation_text=f"μ* = {mu_star:.1f} MPa", annotation_position="top right",
        annotation_font=dict(color="#2E6B3E", size=12)
    )
    
    # خط المقاومة المميزة f_ck* (5% fractile)
    fig.add_vline(
        x=f_ck_star, line_dash="dash", line_color="#D62728", line_width=2.5,
        annotation_text=f"f_ck* = {f_ck_star:.1f}<br>(5% fractile)", annotation_position="top left",
        annotation_font=dict(color="#D62728", size=12)
    )

    fig.update_layout(
        xaxis_title="Compressive Strength fc (MPa)",
        yaxis_visible=False,
        height=310,
        margin=dict(l=15, r=15, t=25, b=35),
        plot_bgcolor="white",
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)