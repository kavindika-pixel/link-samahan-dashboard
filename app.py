import os
import base64
from PIL import Image
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# PAGE CONFIGURATION & VEDAHEAL BRAND PALETTE
# ==========================================
st.set_page_config(
    page_title="Ceylon VedaHeal | Supply Chain Control Tower",
    page_icon="🌿",
    layout="wide"
)

# Brand Colors extracted from Ceylon VedaHeal identity
BRAND_GREEN = "#2E9E47"
BRAND_DARK_GREEN = "#1B6B2F"
BRAND_GOLD = "#F4C430"
BRAND_AMBER = "#D99B00"
BRAND_RED = "#D93829"
BRAND_BROWN = "#4A3728"
BRAND_CREAM = "#FBF5D6"
VEDAHEAL_PALETTE = [BRAND_GREEN, BRAND_AMBER, BRAND_RED, BRAND_BROWN, "#7CB342", "#E67E22"]

# Custom CSS for Executive Cards, Brand Banner & High-Contrast VedaHeal Theme
st.markdown(f"""
<style>
    /* 0. Force Light Brand Canvas Across All Browser/OS Theme Settings */
    div[data-testid="stAppViewContainer"],
    section[data-testid="stMain"] {{
        background-color: #FFFDF7 !important;
        color: {BRAND_BROWN} !important;
    }}
    header[data-testid="stHeader"] {{
        background-color: rgba(255, 253, 247, 0.92) !important;
    }}
    div.block-container {{
        padding-top: 3.2rem !important;
        padding-bottom: 1.5rem !important;
    }}
    p, li, label, div[data-testid="stMarkdownContainer"] {{
        color: {BRAND_BROWN} !important;
    }}
    div[data-testid="stCaptionContainer"] p {{
        color: #6E5846 !important;
    }}

    /* 1. VedaHeal Navigation Bar (Sidebar) Background & Compact Spacing */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #FBF5D6 0%, #F5E29C 100%) !important;
        border-right: 2px solid #E5D283;
    }}
    section[data-testid="stSidebar"] div[data-testid="stSidebarHeader"] {{
        padding-top: 0.5rem;
        padding-bottom: 0rem;
        height: auto;
    }}
    section[data-testid="stSidebar"] div[data-testid="stSidebarUserContent"] {{
        padding-top: 0.2rem !important;
        padding-bottom: 0.8rem !important;
    }}
    section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {{
        gap: 0.45rem !important;
    }}
    section[data-testid="stSidebar"] hr {{
        margin: 0.35rem 0 !important;
        border-color: #DEC874;
    }}
    section[data-testid="stSidebar"] div[data-testid="stImage"] {{
        margin-top: -6px !important;
        margin-bottom: -6px !important;
        display: flex;
        justify-content: center;
    }}
    section[data-testid="stSidebar"] div[data-testid="stImage"] img {{
        border-radius: 10px;
    }}

    /* 1b. High-Contrast Date Input, Dropdowns & Green Filter Pills */
    div[data-baseweb="input"],
    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {{
        background-color: #FFFFFF !important;
        border-color: #DEC874 !important;
        color: {BRAND_BROWN} !important;
    }}
    div[data-baseweb="input"] input,
    div[data-baseweb="select"] input,
    div[data-baseweb="select"] span {{
        color: {BRAND_BROWN} !important;
        -webkit-text-fill-color: {BRAND_BROWN} !important;
    }}
    span[data-baseweb="tag"] {{
        background-color: {BRAND_GREEN} !important;
        color: #FFFFFF !important;
    }}
    span[data-baseweb="tag"] span,
    span[data-baseweb="tag"] svg {{
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
    }}

    /* 2. KPI Metric Card Styling (Visible Titles & Values in All Modes) */
    div[data-testid="stMetric"] {{
        background-color: #FFFFFF !important;
        border: 1px solid #EFE4B0;
        border-left: 5px solid {BRAND_GREEN};
        padding: 12px 14px;
        border-radius: 10px;
        box-shadow: 0 2px 6px rgba(74, 55, 40, 0.06);
        height: 118px !important;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }}
    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricLabel"] p,
    div[data-testid="stMetricLabel"] div {{
        color: {BRAND_BROWN} !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        opacity: 1 !important;
    }}
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] div {{
        color: {BRAND_DARK_GREEN} !important;
        font-weight: 700 !important;
        font-size: 1.45rem !important;
        line-height: 1.2 !important;
    }}

    /* 3. Branded Header Banner (Fixed Height to Match Hero Image) */
    .samahan-banner {{
        background: linear-gradient(135deg, #FFFDF5 0%, {BRAND_CREAM} 65%, #F8E596 100%);
        border: 1px solid #EBD88B;
        border-left: 8px solid {BRAND_GREEN};
        border-radius: 14px;
        padding: 14px 22px;
        height: 125px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        box-sizing: border-box;
    }}
    .link-badge {{
        display: inline-block;
        background-color: {BRAND_RED};
        color: #FFFFFF !important;
        font-weight: 800;
        padding: 4px 11px;
        border-radius: 50%;
        font-size: 0.95rem;
        margin-right: 6px;
        vertical-align: middle;
    }}
    .samahan-title {{
        color: {BRAND_GREEN} !important;
        font-size: 1.9rem;
        font-weight: 800;
        vertical-align: middle;
    }}
    .samahan-sub {{
        color: {BRAND_BROWN} !important;
        font-size: 0.98rem;
        margin-top: 6px;
    }}

    /* 4. Unified Section & Chart Titles Across All Pages */
    h1, h2 {{
        color: {BRAND_DARK_GREEN} !important;
    }}
    h3, h4 {{
        color: {BRAND_DARK_GREEN} !important;
        font-size: 1.15rem !important;
        font-weight: 700 !important;
        margin-top: 0.4rem !important;
        margin-bottom: 0.35rem !important;
        line-height: 1.3 !important;
    }}
</style>
""", unsafe_allow_html=True)

def find_image(base_name):
    for ext in [".png", ".jpg", ".png", ".webp"]:
        if os.path.exists(base_name + ext):
            return base_name + ext
    return None

def style_fig(fig, height=380):
    fig.update_layout(
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color=BRAND_BROWN),
        margin=dict(l=20, r=20, t=45, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    fig.update_xaxes(showgrid=False, linecolor="#E0D5A8", tickfont=dict(color=BRAND_BROWN), title_font=dict(color=BRAND_BROWN))
    fig.update_yaxes(gridcolor="#F3ECD2", linecolor="#E0D5A8", tickfont=dict(color=BRAND_BROWN), title_font=dict(color=BRAND_BROWN))
    return fig

# ==========================================
# LOAD DATA (CACHED)
# ==========================================
@st.cache_data
def load_data():
    sales = pd.read_csv("1_demand_sales.csv", parse_dates=["Date"])
    forecast = pd.read_csv("forecast_output.csv", parse_dates=["Date"])
    proc = pd.read_csv("2_procurement.csv", parse_dates=["Order_Date", "Delivery_Date"])
    mfg = pd.read_csv("3_manufacturing.csv", parse_dates=["Date"])
    inv = pd.read_csv("4_inventory.csv")
    dist = pd.read_csv("5_distribution.csv", parse_dates=["Dispatch_Date", "Expected_Delivery", "Actual_Delivery"])

    # Dynamically rebrand SKU names for the dummy brand without altering CSV files
    for df in (sales, forecast, inv):
        if "SKU" in df.columns:
            df["SKU"] = df["SKU"].astype(str).str.replace("Samahan_", "VedaHeal_", regex=False)

    # Precompute helpful analytical columns
    dist["Delay_Days"] = (dist["Actual_Delivery"] - dist["Expected_Delivery"]).dt.days
    dist["Transit_Days"] = (dist["Actual_Delivery"] - dist["Dispatch_Date"]).dt.days
    mfg["Shortfall_Units"] = (mfg["Planned_Units"] - mfg["Actual_Units"]).clip(lower=0)
    mfg["Achievement_Pct"] = (mfg["Actual_Units"] / mfg["Planned_Units"]) * 100
    return sales, forecast, proc, mfg, inv, dist

sales, forecast, proc, mfg, inv, dist = load_data()

# ==========================================
# SIDEBAR NAVIGATION & BRANDING
# ==========================================
logo_path = find_image("vedaheal_logo")
product_path = find_image("vedaheal_product")
hero_path = find_image("vedaheal_hero")

if logo_path:
    img = Image.open(logo_path).convert("RGBA")
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    st.sidebar.image(img, use_container_width=True)
else:
    st.sidebar.markdown(
        f'<div style="text-align:center; padding:10px 0;">'
        f'<span class="brand-badge">Ceylon</span>'
        f'<span style="color:{BRAND_GREEN}; font-size:1.6rem; font-weight:800;">VedaHeal</span>'
        f'<div style="color:{BRAND_BROWN}; font-size:0.8rem;">Ceylon Naturals</div></div>',
        unsafe_allow_html=True
    )

st.sidebar.divider()
page = st.sidebar.radio(
    "Supply Chain Functions",
    [
        "1. Executive Overview",
        "2. Demand & AI Forecasting",
        "3. Procurement & Herbs",
        "4. Manufacturing & Production",
        "5. Inventory & Warehousing",
        "6. Distribution & Logistics",
        "7. User Guide & Help"
    ]
)

st.sidebar.divider()
# ==========================================
# GLOBAL SIDEBAR FILTERS (Date, District, SKU)
# ==========================================
st.sidebar.markdown("### 🔍 Filters for All Pages")

# 1. Date Range Filter (Applies to Sales, Procurement, Manufacturing & Logistics)
min_date = sales["Date"].min().date()
max_date = sales["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Handle both single-date selection (mid-click) and full range safely
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_dt, end_dt = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
else:
    start_dt = pd.to_datetime(date_range[0] if isinstance(date_range, tuple) else date_range)
    end_dt = pd.to_datetime(max_date)

# 2. District / Location Filter
all_locs = sorted(sales["Location"].unique())
selected_locs = st.sidebar.multiselect("Filter Districts", all_locs, default=all_locs)

# 3. SKU Filter
all_skus = sorted(sales["SKU"].unique())
selected_skus = st.sidebar.multiselect("Filter SKUs", all_skus, default=all_skus)

# Apply Filters Across All Supply Chain Tables
sales = sales[
    (sales["Date"] >= start_dt) & (sales["Date"] <= end_dt) &
    (sales["Location"].isin(selected_locs)) & (sales["SKU"].isin(selected_skus))
]
forecast = forecast[
    (forecast["Location"].isin(selected_locs)) & (forecast["SKU"].isin(selected_skus))
]
proc = proc[(proc["Order_Date"] >= start_dt) & (proc["Order_Date"] <= end_dt)]
mfg = mfg[(mfg["Date"] >= start_dt) & (mfg["Date"] <= end_dt)]
inv = inv[
    (inv["Warehouse_Location"].isin(selected_locs)) & (inv["SKU"].isin(selected_skus))
]
dist = dist[
    (dist["Dispatch_Date"] >= start_dt) & (dist["Dispatch_Date"] <= end_dt) &
    (dist["Destination_District"].isin(selected_locs))
]

# Guardrail if user clears all filters
if sales.empty:
    st.warning("⚠️ No data matches your current filter selection. Please adjust the Date Range, District, or SKU filters in the sidebar.")
    st.stop()

st.sidebar.divider()
if product_path:
    st.sidebar.image(product_path, caption="Flagship Product: Ceylon VedaHeal", use_container_width=True)
st.sidebar.info("🌿 **AI Engine:** Pretrained Google TimesFM 3.0\n\n📊 **Data:** End-to-End Synthetic Demo")

# ==========================================
# 1. EXECUTIVE OVERVIEW
# ==========================================
if page == "1. Executive Overview":
    # Hero Banner + Small Space + Exact-Height VedaHeal Tea Photo
    b_col1, b_spacer, b_col2 = st.columns([4.4, 0.12, 1.15], vertical_alignment="center")
    with b_col1:
        st.markdown(
            '<div class="brand-banner">'
            '<div><span class="brand-badge">Ceylon</span>'
            '<span class="brand-title">VedaHeal Supply Chain Control Tower</span></div>'
            '<div class="brand-sub">End-to-end visibility across Procurement, Manufacturing, Inventory, Logistics & Google TimesFM 3.0 Demand Forecasting.</div>'
            '</div>',
            unsafe_allow_html=True
        )
    with b_col2:
        if hero_path:
            with open(hero_path, "rb") as f:
                b64_img = base64.b64encode(f.read()).decode()
            st.markdown(
                f'<img src="data:image/png;base64,{b64_img}" '
                f'style="width:100%; height:125px; object-fit:cover; object-position:center 65%; '
                f'border-radius:14px; border:1px solid #EBD88B; display:block;">',
                unsafe_allow_html=True
            )

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # Top Executive KPIs
    total_rev = sales["Revenue_LKR"].sum() / 1e6
    total_units = sales["Units_Sold"].sum() / 1e6
    otif_rate = (dist["Status"] == "Delivered").mean() * 100
    supplier_otd = proc["On_Time_Delivery"].mean() * 100
    below_reorder = int((inv["Current_Stock"] < inv["Reorder_Point"]).sum())

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Historical Revenue", f"LKR {total_rev:,.1f}M")
    c2.metric("Total Units Sold", f"{total_units:,.2f}M")
    c3.metric("Distribution OTIF", f"{otif_rate:.1f}%")
    c4.metric("Supplier OTD", f"{supplier_otd:.1f}%")
    c5.metric("SKUs Below Reorder", f"{below_reorder}", delta="Action Needed" if below_reorder > 0 else "Optimal", delta_color="inverse")

    st.divider()

    # Row 1: Sri Lanka Map + Next 60-Day Forecast by District
    coords = {
        "Colombo": (6.9271, 79.8612), "Gampaha": (7.0873, 79.9990),
        "Kandy": (7.2906, 80.6337), "Galle": (6.0535, 80.2210),
        "Kurunegala": (7.4818, 80.3609), "Jaffna": (9.6615, 80.0255)
    }
    loc_summary = sales.groupby("Location", as_index=False).agg(
        Units_Sold=("Units_Sold", "sum"),
        Revenue_M=("Revenue_LKR", lambda x: round(x.sum() / 1e6, 2))
    )
    loc_summary["lat"] = loc_summary["Location"].map(lambda x: coords[x][0])
    loc_summary["lon"] = loc_summary["Location"].map(lambda x: coords[x][1])

    col_map, col_fc = st.columns([1.25, 1])
    with col_map:
        st.subheader("Sri Lanka Demand Hotspots")
        fig_map = px.scatter_map(
            loc_summary, lat="lat", lon="lon", size="Units_Sold", color="Revenue_M",
            hover_name="Location", hover_data={"Units_Sold": ":,", "Revenue_M": ":.2f", "lat": False, "lon": False},
            zoom=6.2, center={"lat": 7.8731, "lon": 80.7718},
            map_style="carto-positron",
            color_continuous_scale=[[0, BRAND_GOLD], [0.5, BRAND_GREEN], [1, BRAND_DARK_GREEN]],
            labels={"Revenue_M": "Revenue (LKR M)"}
        )
        fig_map.update_layout(height=400, margin={"r": 0, "t": 10, "l": 0, "b": 0})
        st.plotly_chart(fig_map, use_container_width=True)

    with col_fc:
        st.subheader("Next 60-Day AI Forecast by District")
        fc_loc = forecast.groupby("Location", as_index=False)["Predicted_Units"].sum().sort_values("Predicted_Units", ascending=True)
        fig_fc = px.bar(
            fc_loc, x="Predicted_Units", y="Location", orientation="h",
            text_auto=".3s", color_discrete_sequence=[BRAND_GREEN]
        )
        st.plotly_chart(style_fig(fig_fc, 400), use_container_width=True)

    # Row 2: Aligned 3-Chart Executive Row
    r2_c1, r2_c2, r2_c3 = st.columns([1.2, 1.0, 1.2])

    with r2_c1:
        st.markdown("#### Monthly Revenue (LKR M)")
        span_days = (sales["Date"].max() - sales["Date"].min()).days

        if span_days <= 45:
            # Automatically switch to Daily view for short date filter ranges
            rev_df = sales.groupby("Date", as_index=False)["Revenue_LKR"].sum()
            rev_df["Revenue_M"] = rev_df["Revenue_LKR"] / 1e6
            x_col, tick_fmt = "Date", "%b %d, %Y"
        else:
            # Group by Month-Start so every point aligns directly above its month label
            rev_df = (
                sales.assign(Month=sales["Date"].dt.to_period("M").dt.to_timestamp())
                .groupby("Month", as_index=False)
                .agg(Revenue_LKR=("Revenue_LKR", "sum"), Days=("Date", "nunique"))
            )
            # Exclude incomplete partial edge months (<15 days) to prevent fake drop-offs
            complete_months = rev_df[rev_df["Days"] >= 15]
            if len(complete_months) >= 2:
                rev_df = complete_months
            rev_df["Revenue_M"] = rev_df["Revenue_LKR"] / 1e6
            x_col, tick_fmt = "Month", "%b %Y"

        fig_rev = px.area(
            rev_df, x=x_col, y="Revenue_M", markers=True,
            color_discrete_sequence=[BRAND_GREEN],
            labels={x_col: "Date", "Revenue_M": "Revenue (M)"}
        )
        fig_rev.update_traces(
            fillcolor="rgba(46, 158, 71, 0.22)",
            hovertemplate=f"%{{x|{tick_fmt}}}<br>Revenue: LKR %{{y:,.2f}}M<extra></extra>"
        )
        fig_rev = style_fig(fig_rev, 340)
        fig_rev.update_xaxes(tickformat=tick_fmt)
        fig_rev.update_layout(margin=dict(l=15, r=15, t=20, b=40))
        st.plotly_chart(fig_rev, use_container_width=True)

    with r2_c2:
        st.markdown("#### Revenue Share by SKU")
        sku_rev = sales.groupby("SKU", as_index=False)["Revenue_LKR"].sum()
        fig_sku = px.pie(sku_rev, names="SKU", values="Revenue_LKR", hole=0.48, color_discrete_sequence=[BRAND_GREEN, BRAND_GOLD, BRAND_RED])
        fig_sku = style_fig(fig_sku, 340)
        fig_sku.update_layout(
            margin=dict(l=10, r=10, t=20, b=45),
            legend=dict(orientation="h", yanchor="top", y=-0.05, xanchor="center", x=0.5, font=dict(size=11))
        )
        st.plotly_chart(fig_sku, use_container_width=True)

    with r2_c3:
        st.markdown("#### Supply Chain Scorecard")
        mfg_eff = (mfg["Actual_Units"].sum() / mfg["Planned_Units"].sum()) * 100
        inv_health = (inv["Current_Stock"] >= inv["Reorder_Point"]).mean() * 100
        score_df = pd.DataFrame({
            "Function": ["Manufacturing", "Inventory", "Supplier OTD", "Dist. OTIF"],
            "Score (%)": [mfg_eff, inv_health, supplier_otd, otif_rate]
        })
        fig_sc = px.bar(
            score_df, x="Score (%)", y="Function", orientation="h", text_auto=".1f",
            color="Score (%)", color_continuous_scale=[[0, BRAND_RED], [0.65, BRAND_GOLD], [1, BRAND_GREEN]],
            range_x=[0, 108]
        )
        fig_sc = style_fig(fig_sc, 340)
        fig_sc.update_coloraxes(showscale=False)
        fig_sc.update_layout(margin=dict(l=15, r=15, t=20, b=40), yaxis_title="")
        st.plotly_chart(fig_sc, use_container_width=True)

# ==========================================
# 2. DEMAND & AI FORECASTING (TimesFM 3.0)
# ==========================================
elif page == "2. Demand & AI Forecasting":
    st.title("Demand & AI Forecasting (Google TimesFM 3.0)")
    st.caption("Zero-shot multivariate forecasting powered by monsoon seasonality, rainfall, public holidays, and promotional signals.")

    f1, f2, f3 = st.columns(3)
    selected_loc = f1.selectbox("Select District", sorted(sales["Location"].unique()))
    selected_sku = f2.selectbox("Select SKU", sorted(sales["SKU"].unique()))
    lookback = f3.selectbox("Historical Window", [60, 120, 180, 365], index=1, format_func=lambda x: f"Last {x} Days")

    hist_all = sales[(sales["Location"] == selected_loc) & (sales["SKU"] == selected_sku)].sort_values("Date")
    hist_sub = hist_all.tail(lookback)
    fc_sub = forecast[(forecast["Location"] == selected_loc) & (forecast["SKU"] == selected_sku)].sort_values("Date")

    # KPIs
    total_fc = fc_sub["Predicted_Units"].sum()
    avg_fc = fc_sub["Predicted_Units"].mean()
    peak_fc = fc_sub["Predicted_Units"].max()
    avg_band = ((fc_sub["Upper_Bound"] - fc_sub["Lower_Bound"]) / fc_sub["Predicted_Units"].replace(0, np.nan)).mean() * 100

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Next 60-Day Forecast", f"{total_fc:,.0f} units")
    k2.metric("Avg Daily Demand", f"{avg_fc:,.1f} units/day")
    k3.metric("Peak Day Forecast", f"{peak_fc:,.0f} units")
    k4.metric("Avg Uncertainty Band", f"±{avg_band/2:.1f}%")

    # Visual 1: Main Forecast Line + Shaded Confidence Interval
    fig_main = go.Figure()
    fig_main.add_trace(go.Scatter(x=hist_sub["Date"], y=hist_sub["Units_Sold"], name="Historical Sales", line=dict(color=BRAND_BROWN, width=2)))
    fig_main.add_trace(go.Scatter(x=fc_sub["Date"], y=fc_sub["Predicted_Units"], name="TimesFM 3.0 Forecast", line=dict(color=BRAND_GREEN, width=2.5, dash="dash")))
    fig_main.add_trace(go.Scatter(
        x=pd.concat([fc_sub["Date"], fc_sub["Date"][::-1]]),
        y=pd.concat([fc_sub["Upper_Bound"], fc_sub["Lower_Bound"][::-1]]),
        fill="toself", fillcolor="rgba(46, 158, 71, 0.20)", line=dict(color="rgba(255,255,255,0)"),
        name="80% Confidence Interval"
    ))
    st.subheader(f"Sales & 60-Day Forecast: {selected_sku} in {selected_loc}")
    fig_main = style_fig(fig_main, 410)
    fig_main.update_layout(
        xaxis_title="Date",
        yaxis_title="Units",
        margin=dict(l=20, r=20, t=35, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
    )
    st.plotly_chart(fig_main, use_container_width=True)

    # Row 2: Monsoon Impact + Promo/Holiday Lift
    c_left, c_right = st.columns(2)
    with c_left:
        st.subheader("Monsoon Season Demand Impact by SKU")
        mon_df = sales[sales["Location"] == selected_loc].groupby(["SKU", "Is_Monsoon_Season"], as_index=False)["Units_Sold"].mean()
        mon_df["Season"] = mon_df["Is_Monsoon_Season"].map({0: "Dry / Normal", 1: "Monsoon Season"})
        fig_mon = px.bar(
            mon_df, x="SKU", y="Units_Sold", color="Season", barmode="group", text_auto=".0f",
            color_discrete_map={"Dry / Normal": BRAND_GOLD, "Monsoon Season": BRAND_GREEN},
            labels={"Units_Sold": "Avg Daily Units"}
        )
        st.plotly_chart(style_fig(fig_mon, 350), use_container_width=True)

    with c_right:
        st.subheader("Promotional & Holiday Demand Lift")
        def label_day(row):
            if row["Promo_Active"] == 1:
                return "Promo Active"
            elif row["Is_Public_Holiday"] == 1:
                return "Public Holiday"
            return "Standard Day"
        lift_df = hist_all.copy()
        lift_df["Day_Type"] = lift_df.apply(label_day, axis=1)
        lift_summary = lift_df.groupby("Day_Type", as_index=False)["Units_Sold"].mean()
        fig_lift = px.bar(
            lift_summary, x="Day_Type", y="Units_Sold", color="Day_Type", text_auto=".1f",
            color_discrete_map={"Standard Day": BRAND_BROWN, "Public Holiday": BRAND_GOLD, "Promo Active": BRAND_RED},
            labels={"Units_Sold": "Avg Daily Units"}
        )
        fig_lift.update_layout(showlegend=False)
        st.plotly_chart(style_fig(fig_lift, 350), use_container_width=True)

    # Row 3: Rainfall Correlation + District x SKU Forecast Heatmap
    r3_1, r3_2 = st.columns(2)
    with r3_1:
        st.subheader("Rainfall (mm) vs. Daily Units Sold")
        rain_sample = hist_all.tail(250).copy()
        rain_sample["Season"] = rain_sample["Is_Monsoon_Season"].map({0: "Dry / Normal", 1: "Monsoon"})
        fig_rain = px.scatter(
            rain_sample, x="Avg_Rainfall_mm", y="Units_Sold", color="Season",
            color_discrete_map={"Dry / Normal": BRAND_AMBER, "Monsoon": BRAND_GREEN},
            opacity=0.75, labels={"Avg_Rainfall_mm": "Daily Rainfall (mm)"}
        )
        st.plotly_chart(style_fig(fig_rain, 350), use_container_width=True)

    with r3_2:
        st.subheader("Next 60-Day Forecast Heatmap (District × SKU)")
        heat_df = forecast.pivot_table(index="Location", columns="SKU", values="Predicted_Units", aggfunc="sum")
        fig_heat = px.imshow(
            heat_df, text_auto=".0f", aspect="auto",
            color_continuous_scale=[[0, BRAND_CREAM], [0.5, BRAND_GOLD], [1, BRAND_GREEN]]
        )
        st.plotly_chart(style_fig(fig_heat, 350), use_container_width=True)

# ==========================================
# 3. PROCUREMENT & HERBS
# ==========================================
elif page == "3. Procurement & Herbs":
    st.title("Procurement & Raw Herbal Materials")

    selected_herbs = st.multiselect("Filter Herbal Ingredients", sorted(proc["Material_Name"].unique()), default=sorted(proc["Material_Name"].unique()))
    p_df = proc[proc["Material_Name"].isin(selected_herbs)]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Herbal Spend", f"LKR {p_df['Total_Cost_LKR'].sum()/1e6:,.2f}M")
    c2.metric("Total Volume Procured", f"{p_df['Quantity_Kg'].sum():,.0f} kg")
    c3.metric("Avg Supplier Lead Time", f"{p_df['Lead_Time_Days'].mean():.1f} days")
    c4.metric("On-Time Delivery Rate", f"{p_df['On_Time_Delivery'].mean()*100:.1f}%")

    # Row 1: Supplier Performance Quadrant + Spend by Supplier
    col1, col2 = st.columns([1.3, 1])
    with col1:
        st.subheader("Supplier Performance Matrix (Lead Time vs. OTD %)")
        sup_perf = p_df.groupby(["Supplier_Name", "Material_Name"], as_index=False).agg(
            Avg_Lead_Time=("Lead_Time_Days", "mean"),
            OTD_Rate=("On_Time_Delivery", lambda x: x.mean() * 100),
            Total_Spend=("Total_Cost_LKR", "sum")
        )
        fig_quad = px.scatter(
            sup_perf, x="Avg_Lead_Time", y="OTD_Rate", size="Total_Spend", color="Material_Name",
            hover_name="Supplier_Name", text="Supplier_Name",
            color_discrete_sequence=VEDAHEAL_PALETTE,
            labels={"Avg_Lead_Time": "Avg Lead Time (Days)", "OTD_Rate": "On-Time Delivery (%)"}
        )
        fig_quad.update_traces(textposition="top center")
        fig_quad.add_hline(y=70, line_dash="dot", line_color=BRAND_RED, annotation_text="70% OTD Target")
        fig_quad = style_fig(fig_quad, 390)
        fig_quad.update_layout(
            margin=dict(l=20, r=20, t=45, b=20),
            legend=dict(title_text="", orientation="h", yanchor="bottom", y=1.04, xanchor="left", x=0)
        )
        st.plotly_chart(fig_quad, use_container_width=True)

    with col2:
        st.subheader("Spend Distribution by Supplier")
        sup_spend = p_df.groupby("Supplier_Name", as_index=False)["Total_Cost_LKR"].sum()
        fig_pie = px.pie(sup_spend, names="Supplier_Name", values="Total_Cost_LKR", hole=0.45, color_discrete_sequence=VEDAHEAL_PALETTE)
        st.plotly_chart(style_fig(fig_pie, 390), use_container_width=True)

    # Row 2: Monthly Procurement Spend + Lead Time Variability Box Plot
    r2_1, r2_2 = st.columns(2)
    with r2_1:
        st.subheader("Monthly Herbal Procurement Spend (LKR)")
        p_monthly = p_df.assign(Month=p_df["Order_Date"].dt.to_period("M").dt.to_timestamp())
        p_monthly = p_monthly.groupby(["Month", "Material_Name"], as_index=False)["Total_Cost_LKR"].sum()
        fig_pm = px.bar(p_monthly, x="Month", y="Total_Cost_LKR", color="Material_Name", color_discrete_sequence=VEDAHEAL_PALETTE)
        fig_pm = style_fig(fig_pm, 360)
        fig_pm.update_layout(
            margin=dict(l=20, r=20, t=45, b=20),
            legend=dict(title_text="", orientation="h", yanchor="bottom", y=1.04, xanchor="left", x=0)
        )
        st.plotly_chart(fig_pm, use_container_width=True)

    with r2_2:
        st.subheader("Lead Time Variability by Herb (Days)")
        fig_lt = px.box(p_df, x="Material_Name", y="Lead_Time_Days", color="Material_Name", color_discrete_sequence=VEDAHEAL_PALETTE)
        fig_lt.update_layout(showlegend=False)
        st.plotly_chart(style_fig(fig_lt, 360), use_container_width=True)

    st.subheader("Recent Purchase Orders")
    st.dataframe(p_df.sort_values("Order_Date", ascending=False).head(12), use_container_width=True)

# ==========================================
# 4. MANUFACTURING & PRODUCTION
# ==========================================
elif page == "4. Manufacturing & Production":
    st.title("Manufacturing & Production Efficiency")

    line_opt = st.radio("Filter Production Line", ["All Lines"] + sorted(mfg["Plant_Line"].unique()), horizontal=True)
    m_df = mfg if line_opt == "All Lines" else mfg[mfg["Plant_Line"] == line_opt]

    efficiency = (m_df["Actual_Units"].sum() / m_df["Planned_Units"].sum()) * 100
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Plan Achievement", f"{efficiency:.1f}%")
    c2.metric("Total Actual Output", f"{m_df['Actual_Units'].sum()/1e6:,.2f}M units")
    c3.metric("Avg Defect Rate", f"{m_df['Defect_Rate_Pct'].mean():.2f}%")
    c4.metric("Total Machine Downtime", f"{m_df['Machine_Downtime_Hours'].sum():,.1f} hrs")

    # Row 1: Monthly Planned vs Actual + Defect Rate Control Chart
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Monthly Planned vs. Actual Output")
        mfg_m = m_df.set_index("Date").resample("ME")[["Planned_Units", "Actual_Units"]].sum().reset_index()
        fig_pa = px.line(
            mfg_m, x="Date", y=["Planned_Units", "Actual_Units"], markers=True,
            color_discrete_map={"Planned_Units": BRAND_AMBER, "Actual_Units": BRAND_GREEN}
        )
        st.plotly_chart(style_fig(fig_pa, 360), use_container_width=True)

    with col2:
        st.subheader("Quality Control: Monthly Avg Defect Rate (%)")
        def_m = m_df.set_index("Date").resample("ME")["Defect_Rate_Pct"].mean().reset_index()
        fig_def = px.line(def_m, x="Date", y="Defect_Rate_Pct", markers=True, color_discrete_sequence=[BRAND_RED])
        fig_def.add_hline(y=2.0, line_dash="dash", line_color=BRAND_BROWN, annotation_text="2.0% Max Defect Threshold")
        st.plotly_chart(style_fig(fig_def, 360), use_container_width=True)

    # Row 2: Downtime by Plant Line + Plant Line Scorecard
    r2_1, r2_2 = st.columns(2)
    with r2_1:
        st.subheader("Monthly Machine Downtime by Line (Hours)")
        dt_m = mfg.assign(Month=mfg["Date"].dt.to_period("M").dt.to_timestamp())
        dt_m = dt_m.groupby(["Month", "Plant_Line"], as_index=False)["Machine_Downtime_Hours"].sum()
        fig_dt = px.bar(dt_m, x="Month", y="Machine_Downtime_Hours", color="Plant_Line", barmode="stack",
                        color_discrete_sequence=[BRAND_GREEN, BRAND_GOLD])
        st.plotly_chart(style_fig(fig_dt, 350), use_container_width=True)

    with r2_2:
        st.subheader("Plant Line Scorecard Comparison")
        line_sum = mfg.groupby("Plant_Line", as_index=False).agg(
            Plan_Achievement_Pct=("Achievement_Pct", "mean"),
            Avg_Defect_Pct=("Defect_Rate_Pct", "mean"),
            Avg_Downtime_Hrs=("Machine_Downtime_Hours", "mean")
        )
        fig_ls = px.bar(
            line_sum.melt(id_vars="Plant_Line", var_name="Metric", value_name="Value"),
            x="Metric", y="Value", color="Plant_Line", barmode="group", text_auto=".2f",
            color_discrete_sequence=[BRAND_GREEN, BRAND_AMBER]
        )
        st.plotly_chart(style_fig(fig_ls, 350), use_container_width=True)

# ==========================================
# 5. INVENTORY & WAREHOUSING
# ==========================================
elif page == "5. Inventory & Warehousing":
    st.title("Inventory & Warehousing Health")

    # Merge with Next 60-Day TimesFM Forecast for AI-Driven Replenishment
    fc_60 = forecast.groupby(["Location", "SKU"], as_index=False)["Predicted_Units"].sum()
    fc_60.rename(columns={"Location": "Warehouse_Location", "Predicted_Units": "Next_60d_Forecast"}, inplace=True)
    inv_m = inv.merge(fc_60, on=["Warehouse_Location", "SKU"], how="left")

    def classify_stock(row):
        if row["Current_Stock"] < row["Safety_Stock"]:
            return "Critical (Below Safety)"
        elif row["Current_Stock"] < row["Reorder_Point"]:
            return "Reorder Needed"
        return "Healthy"

    inv_m["Stock_Status"] = inv_m.apply(classify_stock, axis=1)
    inv_m["Suggested_Order_Qty"] = (inv_m["Next_60d_Forecast"] + inv_m["Safety_Stock"] - inv_m["Current_Stock"]).clip(lower=0).round(0)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Stock On Hand", f"{inv_m['Current_Stock'].sum():,.0f} units")
    c2.metric("Avg Days On Hand (DOH)", f"{inv_m['Days_of_Inventory_On_Hand'].mean():.1f} days")
    c3.metric("Below Reorder Point", f"{(inv_m['Current_Stock'] < inv_m['Reorder_Point']).sum()} SKUs")
    c4.metric("Critical Safety Alerts", f"{(inv_m['Stock_Status'] == 'Critical (Below Safety)').sum()} SKUs")

    # Row 1: Current Stock vs Next 60-Day AI Forecast + Stock Health Donut
    col1, col2 = st.columns([1.4, 1])
    with col1:
        st.subheader("Current Stock vs. Next 60-Day AI Demand (by Warehouse)")
        wh_comp = inv_m.groupby("Warehouse_Location", as_index=False)[["Current_Stock", "Next_60d_Forecast"]].sum()
        fig_cov = px.bar(
            wh_comp, x="Warehouse_Location", y=["Current_Stock", "Next_60d_Forecast"], barmode="group",
            color_discrete_map={"Current_Stock": BRAND_GREEN, "Next_60d_Forecast": BRAND_AMBER}
        )
        st.plotly_chart(style_fig(fig_cov, 370), use_container_width=True)

    with col2:
        st.subheader("Inventory Health Segmentation")
        stat_cnt = inv_m["Stock_Status"].value_counts().reset_index()
        stat_cnt.columns = ["Status", "Count"]
        fig_stat = px.pie(
            stat_cnt, names="Status", values="Count", hole=0.48,
            color="Status",
            color_discrete_map={"Healthy": BRAND_GREEN, "Reorder Needed": BRAND_GOLD, "Critical (Below Safety)": BRAND_RED}
        )
        st.plotly_chart(style_fig(fig_stat, 370), use_container_width=True)

    # Row 2: DOH Heatmap + Reorder Point Comparison
    r2_1, r2_2 = st.columns(2)
    with r2_1:
        st.subheader("Days of Inventory On Hand (DOH) Heatmap")
        doh_piv = inv_m.pivot(index="Warehouse_Location", columns="SKU", values="Days_of_Inventory_On_Hand")
        fig_doh = px.imshow(
            doh_piv, text_auto=".1f", aspect="auto",
            color_continuous_scale=[[0, BRAND_RED], [0.4, BRAND_GOLD], [1, BRAND_GREEN]]
        )
        st.plotly_chart(style_fig(fig_doh, 350), use_container_width=True)

    with r2_2:
        st.subheader("Current Stock vs. Reorder Point (by SKU)")
        sku_inv = inv_m.groupby("SKU", as_index=False)[["Current_Stock", "Reorder_Point", "Safety_Stock"]].sum()
        fig_si = px.bar(
            sku_inv, x="SKU", y=["Current_Stock", "Reorder_Point", "Safety_Stock"], barmode="group",
            color_discrete_map={"Current_Stock": BRAND_GREEN, "Reorder_Point": BRAND_GOLD, "Safety_Stock": BRAND_RED}
        )
        st.plotly_chart(style_fig(fig_si, 350), use_container_width=True)

    st.subheader("AI-Driven Replenishment Plan (Actionable Table)")
    st.dataframe(
        inv_m[["Warehouse_Location", "SKU", "Stock_Status", "Current_Stock", "Reorder_Point", "Next_60d_Forecast", "Suggested_Order_Qty"]]
        .sort_values("Suggested_Order_Qty", ascending=False),
        use_container_width=True
    )

# ==========================================
# 6. DISTRIBUTION & LOGISTICS
# ==========================================
elif page == "6. Distribution & Logistics":
    st.title("Distribution & Logistics Performance")

    selected_dests = st.multiselect("Filter Destination Districts", sorted(dist["Destination_District"].unique()), default=sorted(dist["Destination_District"].unique()))
    d_df = dist[dist["Destination_District"].isin(selected_dests)]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Shipments", f"{len(d_df):,}")
    c2.metric("On-Time Delivery (OTIF)", f"{(d_df['Status'] == 'Delivered').mean()*100:.1f}%")
    c3.metric("Avg Transit Time", f"{d_df['Transit_Days'].mean():.1f} days")
    c4.metric("Total Freight Spend", f"LKR {d_df['Transport_Cost_LKR'].sum()/1e6:,.2f}M")

    # Row 1: Delivery Status by District + Monthly OTIF Trend
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("On-Time vs. Delayed Shipments by District")
        fig_stat = px.histogram(
            d_df, x="Destination_District", color="Status", barmode="group",
            color_discrete_map={"Delivered": BRAND_GREEN, "Delayed": BRAND_RED}
        )
        st.plotly_chart(style_fig(fig_stat, 360), use_container_width=True)

    with col2:
        st.subheader("Monthly On-Time Delivery Rate (OTIF %)")
        otif_m = d_df.set_index("Dispatch_Date").resample("ME")["Status"].apply(lambda x: (x == "Delivered").mean() * 100).reset_index()
        otif_m.columns = ["Month", "OTIF_Pct"]
        fig_otif = px.line(otif_m, x="Month", y="OTIF_Pct", markers=True, color_discrete_sequence=[BRAND_GREEN])
        fig_otif.add_hline(y=85, line_dash="dash", line_color=BRAND_RED, annotation_text="85% OTIF Target")
        st.plotly_chart(style_fig(fig_otif, 360), use_container_width=True)

    # Row 2: Average Delay Days + Transport Cost Distribution
    r2_1, r2_2 = st.columns(2)
    with r2_1:
        st.subheader("Average Delivery Delay by District (Days)")
        del_df = d_df.groupby("Destination_District", as_index=False)["Delay_Days"].mean().sort_values("Delay_Days", ascending=True)
        fig_del = px.bar(del_df, x="Delay_Days", y="Destination_District", orientation="h", text_auto=".2f", color_discrete_sequence=[BRAND_AMBER])
        st.plotly_chart(style_fig(fig_del, 350), use_container_width=True)

    with r2_2:
        st.subheader("Transport Cost Distribution by District (LKR)")
        fig_cost = px.box(d_df, x="Destination_District", y="Transport_Cost_LKR", color="Destination_District", color_discrete_sequence=VEDAHEAL_PALETTE)
        fig_cost.update_layout(showlegend=False)
        st.plotly_chart(style_fig(fig_cost, 350), use_container_width=True)

    st.subheader("Monthly Freight Spend Trend (LKR)")
    cost_m = d_df.set_index("Dispatch_Date").resample("ME")["Transport_Cost_LKR"].sum().reset_index()
    fig_cm = px.area(cost_m, x="Dispatch_Date", y="Transport_Cost_LKR", color_discrete_sequence=[BRAND_BROWN])
    fig_cm.update_traces(fillcolor="rgba(244, 196, 48, 0.30)")
    st.plotly_chart(style_fig(fig_cm, 310), use_container_width=True)

# ==========================================
# 7. BUILT-IN USER GUIDE & DOCUMENTATION
# ==========================================
elif page == "7. User Guide & Help":
    st.title("📖 Ceylon VedaHeal | Control Tower User Guide")
    st.caption("Interactive stakeholder documentation covering business use case, measurable impact, filters, and module walkthroughs.")

    # Optional Download Button (automatically appears if you upload the PDF to GitHub)
    pdf_files = [f for f in os.listdir(".") if f.lower().endswith(".pdf")]
    if pdf_files:
        with open(pdf_files[0], "rb") as pdf_file:
            st.download_button(
                label="📥 Download Printable User Guide (PDF)",
                data=pdf_file,
                file_name=pdf_files[0],
                mime="application/pdf",
                type="primary"
            )

    st.divider()

    # Section 1: Business Use Case & Architecture
    u_col1, u_col2 = st.columns([1.3, 1])
    with u_col1:
        st.subheader("1. Business Use Case")
        st.markdown("""
        Herbal wellness demand for **Ceylon VedaHeal** is highly sensitive to Sri Lanka's monsoon seasons, rainfall intensity, public holidays, and promotional campaigns. This Control Tower solves two key operational challenges:
        * **End-to-End Visibility:** Connects Demand Planning, Herbal Procurement, Manufacturing, Inventory, and Logistics in one live workspace.
        * **Unbiased AI Forecasting:** Embeds a decoupled **Google TimesFM 3.0** foundation model to generate 60-day district- and SKU-level demand forecasts.
        * **Zero-Cost Organization-Wide Sharing:** Built on an open-source Python stack (Streamlit + Plotly) with zero per-viewer BI licensing fees.
        """)

    with u_col2:
        st.subheader("2. Quick-Start: Using Global Filters")
        st.info("""
        **Sidebar Controls Apply Across All Modules:**
        * **Date Range:** Filters historical sales, POs, production batches, and shipments simultaneously.
        * **Districts:** Updates the Sri Lanka map, regional forecasts, warehouse alerts, and delivery OTIF.
        * **SKUs:** Isolates `10_Pack`, `30_Box`, or `100_Bulk` across revenue, demand, and stock health.
        * **Chart Tools:** Hover for exact figures, drag to zoom, or click the camera icon on any chart to save it as a PNG.
        """)

    st.divider()

    # Section 2: Business Impact Table
    st.subheader("3. Measurable Business Impact")
    impact_df = pd.DataFrame([
        ["Executive Leadership", "Live KPIs & Sri Lanka district hotspot mapping", "Faster S&OP decisions with instant visibility into revenue, OTIF, and stockout risks."],
        ["Demand Planning", "60-day TimesFM 3.0 forecasts + 80% confidence bands", "Reduces forecast bias, improves monsoon readiness, and quantifies promo lift."],
        ["Procurement", "Supplier Lead Time vs. OTD quadrant (70% target)", "Flags underperforming herbal suppliers and stabilizes raw material lead times."],
        ["Manufacturing", "Plan achievement, defect threshold (2.0%), downtime", "Protects batch quality and minimizes unplanned sachet/box line stoppages."],
        ["Inventory & Warehousing", "AI-driven replenishment table vs. 60-day forecast", "Prevents stockouts while avoiding excess working capital in slow-moving SKUs."],
        ["Distribution & Logistics", "District OTIF trend (85% target) & freight cost analysis", "Pinpoints chronic route bottlenecks and optimizes transport spend."]
    ], columns=["Function", "Core Capability", "Business Impact"])
    st.dataframe(impact_df, use_container_width=True, hide_index=True)

    st.divider()

    # Section 3: Interactive Module-by-Module Guide
    st.subheader("4. Module-by-Module Walkthrough")

    with st.expander("1. Executive Overview — Best for Senior Management & Weekly S&OP", expanded=True):
        st.markdown("""
        * **Top KPI Strip:** Monitors Historical Revenue (LKR M), Units Sold, Distribution OTIF (%), Supplier OTD (%), and SKUs Below Reorder.
        * **Sri Lanka Demand Hotspots:** Bubble size = unit volume; color intensity = revenue by district.
        * **Next 60-Day AI Forecast & Executive Row:** Compares upcoming regional demand, monthly revenue trends, SKU share, and the cross-functional Supply Chain Scorecard.
        """)

    with st.expander("2. Demand & AI Forecasting (Google TimesFM 3.0) — Best for Demand Planners & Sales"):
        st.markdown("""
        * **Forecast Line & Confidence Band:** Plots historical sales against the dashed green TimesFM 3.0 60-day forecast and shaded 80% confidence interval.
        * **Demand Drivers:** Quantifies **Monsoon vs. Dry** demand lift, **Promo & Holiday** spikes, **Rainfall correlation**, and a **District × SKU** 60-day heatmap.
        """)

    with st.expander("3. Procurement & Herbs — Best for Raw Material Buyers"):
        st.markdown("""
        * **Supplier Performance Matrix:** Plots Avg Lead Time vs. OTD % (sized by spend) against a **70% OTD Target** benchmark.
        * **Spend & Variability:** Tracks monthly herbal spend, lead-time box plots by ingredient (`Coriander`, `Ginger`, `Black Pepper`, `Long Pepper`, `Liquorice`), and recent POs.
        """)

    with st.expander("4. Manufacturing & Production — Best for Plant & QA Managers"):
        st.markdown("""
        * **Production & Quality Tracking:** Compares Planned vs. Actual monthly output and flags any month exceeding the **2.0% Max Defect Threshold**.
        * **Line Efficiency:** Breaks down machine downtime and KPI scorecards across `Line_A_Sachets` and `Line_B_Boxes`.
        """)

    with st.expander("5. Inventory & Warehousing — Best for Warehouse & Inventory Controllers"):
        st.markdown("""
        * **Forward-Looking Stock Health:** Compares current warehouse stock directly against the next 60 days of TimesFM 3.0 predicted demand.
        * **AI Replenishment Table:** Automatically calculates `Suggested_Order_Qty = Next 60-Day Forecast + Safety Stock − Current Stock`, sorted by urgency.
        """)

    with st.expander("6. Distribution & Logistics — Best for Fleet & Logistics Coordinators"):
        st.markdown("""
        * **Service Level Monitoring:** Tracks On-Time vs. Delayed shipments, average delay days by district, and monthly OTIF % against the **85% OTIF Target**.
        * **Freight Analytics:** Monitors per-route transport cost variability and total monthly freight spend.
        """)

    st.divider()

    # Section 4: Production Scaling Roadmap
    st.subheader("5. Roadmap: Moving from Demo to Live Production")
    st.markdown("""
    1. **Live Data Integration:** Connect `load_data()` to Google BigQuery, Google Sheets, or ERP/SAP exports instead of static CSVs.
    2. **Automated Commercial ML:** Migrate TimesFM 3.0 forecasting to **Google BigQuery ML (`AI.FORECAST`)** for scheduled weekly runs.
    3. **Enterprise Access Control:** Deploy on **Google Cloud Run** with Identity-Aware Proxy so only authorized staff can view live operational data.
    """)
