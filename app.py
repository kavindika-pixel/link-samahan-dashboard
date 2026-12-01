import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page Configuration
st.set_page_config(
    page_title="Link Samahan | Supply Chain Control Tower",
    page_icon="🌿",
    layout="wide"
)

# Load Data (Cached for instant speed)
@st.cache_data
def load_data():
    sales = pd.read_csv("1_demand_sales.csv", parse_dates=["Date"])
    forecast = pd.read_csv("forecast_output.csv", parse_dates=["Date"])
    proc = pd.read_csv("2_procurement.csv", parse_dates=["Order_Date", "Delivery_Date"])
    mfg = pd.read_csv("3_manufacturing.csv", parse_dates=["Date"])
    inv = pd.read_csv("4_inventory.csv")
    dist = pd.read_csv("5_distribution.csv", parse_dates=["Dispatch_Date", "Expected_Delivery", "Actual_Delivery"])
    return sales, forecast, proc, mfg, inv, dist

sales, forecast, proc, mfg, inv, dist = load_data()

# Sidebar Navigation
st.sidebar.title("🌿 Link Samahan")
st.sidebar.caption("Supply Chain Control Tower (Demo)")
page = st.sidebar.radio(
    "Navigate Supply Chain Functions",
    [
        "Executive Overview",
        "Demand & AI Forecasting",
        "Procurement & Herbs",
        "Manufacturing & Production",
        "Inventory & Warehousing",
        "Distribution & Logistics"
    ]
)

# ==========================================
# 1. EXECUTIVE OVERVIEW
# ==========================================
if page == "Executive Overview":
    st.title("Executive Supply Chain Overview")
    
    # Top KPIs
    total_rev = sales["Revenue_LKR"].sum() / 1e6
    otif_rate = (dist["Status"] == "Delivered").mean() * 100
    supplier_otd = proc["On_Time_Delivery"].mean() * 100
    stockout_risks = int(inv["Stockout_Risk_Flag"].sum())
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Historical Revenue", f"LKR {total_rev:,.1f}M")
    c2.metric("Distribution On-Time Rate", f"{otif_rate:.1f}%")
    c3.metric("Supplier On-Time Delivery", f"{supplier_otd:.1f}%")
    c4.metric("SKUs at Stockout Risk", f"{stockout_risks}", delta="Action Needed" if stockout_risks > 0 else "Healthy", delta_color="inverse")
    
    st.divider()
    
    # District Demand Map (Sri Lanka Coordinates)
    coords = {
        "Colombo": (6.9271, 79.8612), "Gampaha": (7.0873, 79.9990),
        "Kandy": (7.2906, 80.6337), "Galle": (6.0535, 80.2210),
        "Kurunegala": (7.4818, 80.3609), "Jaffna": (9.6615, 80.0255)
    }
    loc_summary = sales.groupby("Location", as_index=False)["Units_Sold"].sum()
    loc_summary["lat"] = loc_summary["Location"].map(lambda x: coords[x][0])
    loc_summary["lon"] = loc_summary["Location"].map(lambda x: coords[x][1])
    
    col_map, col_bar = st.columns([1.2, 1])
    with col_map:
        st.subheader("Sri Lanka Demand Hotspots")
        fig_map = px.scatter_mapbox(
            loc_summary, lat="lat", lon="lon", size="Units_Sold", color="Units_Sold",
            hover_name="Location", zoom=6.2, center={"lat": 7.8731, "lon": 80.7718},
            mapbox_style="carto-positron", color_continuous_scale="Greens"
        )
        fig_map.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
        st.plotly_chart(fig_map, use_container_width=True)
        
    with col_bar:
        st.subheader("Next 60-Day Forecast by District")
        fc_loc = forecast.groupby("Location", as_index=False)["Predicted_Units"].sum().sort_values("Predicted_Units", ascending=True)
        fig_fc = px.bar(fc_loc, x="Predicted_Units", y="Location", orientation="h", color_discrete_sequence=["#2E7D32"])
        st.plotly_chart(fig_fc, use_container_width=True)

# ==========================================
# 2. DEMAND & AI FORECASTING (TimesFM 3.0)
# ==========================================
elif page == "Demand & AI Forecasting":
    st.title("Demand & AI Forecasting (Google TimesFM 3.0)")
    st.caption("Powered by pretrained Google TimesFM 3.0 with monsoon, holiday, and promotion covariates.")
    
    f1, f2 = st.columns(2)
    selected_loc = f1.selectbox("Select District", sorted(sales["Location"].unique()))
    selected_sku = f2.selectbox("Select SKU", sorted(sales["SKU"].unique()))
    
    hist_sub = sales[(sales["Location"] == selected_loc) & (sales["SKU"] == selected_sku)].tail(120)
    fc_sub = forecast[(forecast["Location"] == selected_loc) & (forecast["SKU"] == selected_sku)]
    
    # KPIs for selection
    k1, k2, k3 = st.columns(3)
    k1.metric("Next 60-Day Predicted Demand", f"{fc_sub['Predicted_Units'].sum():,.0f} units")
    k2.metric("Avg Daily Forecast", f"{fc_sub['Predicted_Units'].mean():,.1f} units/day")
    k3.metric("Peak Day Forecast", f"{fc_sub['Predicted_Units'].max():,.0f} units")
    
    # Historical vs Forecast Chart with Confidence Interval
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hist_sub["Date"], y=hist_sub["Units_Sold"], name="Historical Sales", line=dict(color="#1565C0")))
    fig.add_trace(go.Scatter(x=fc_sub["Date"], y=fc_sub["Predicted_Units"], name="TimesFM 3.0 Forecast", line=dict(color="#2E7D32", dash="dash")))
    fig.add_trace(go.Scatter(
        x=pd.concat([fc_sub["Date"], fc_sub["Date"][::-1]]),
        y=pd.concat([fc_sub["Upper_Bound"], fc_sub["Lower_Bound"][::-1]]),
        fill="toself", fillcolor="rgba(46, 125, 50, 0.2)", line=dict(color="rgba(255,255,255,0)"),
        name="80% Confidence Interval"
    ))
    fig.update_layout(title=f"Sales & 60-Day Forecast: {selected_sku} in {selected_loc}", xaxis_title="Date", yaxis_title="Units")
    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 3. PROCUREMENT & HERBS
# ==========================================
elif page == "Procurement & Herbs":
    st.title("Procurement & Raw Herbal Materials")
    
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Spend", f"LKR {proc['Total_Cost_LKR'].sum()/1e6:,.2f}M")
    c2.metric("Avg Supplier Lead Time", f"{proc['Lead_Time_Days'].mean():.1f} days")
    c3.metric("On-Time Delivery Rate", f"{proc['On_Time_Delivery'].mean()*100:.1f}%")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Average Lead Time by Herb")
        lt_df = proc.groupby("Material_Name", as_index=False)["Lead_Time_Days"].mean()
        st.plotly_chart(px.bar(lt_df, x="Material_Name", y="Lead_Time_Days", color="Material_Name"), use_container_width=True)
    with col2:
        st.subheader("Spend by Supplier (LKR)")
        sup_df = proc.groupby("Supplier_Name", as_index=False)["Total_Cost_LKR"].sum()
        st.plotly_chart(px.pie(sup_df, names="Supplier_Name", values="Total_Cost_LKR", hole=0.4), use_container_width=True)

# ==========================================
# 4. MANUFACTURING & PRODUCTION
# ==========================================
elif page == "Manufacturing & Production":
    st.title("Manufacturing & Production Efficiency")
    
    efficiency = (mfg["Actual_Units"].sum() / mfg["Planned_Units"].sum()) * 100
    c1, c2, c3 = st.columns(3)
    c1.metric("Plan Achievement", f"{efficiency:.1f}%")
    c2.metric("Avg Defect Rate", f"{mfg['Defect_Rate_Pct'].mean():.2f}%")
    c3.metric("Total Downtime", f"{mfg['Machine_Downtime_Hours'].sum():,.1f} hrs")
    
    mfg_monthly = mfg.set_index("Date").resample("ME")[["Planned_Units", "Actual_Units"]].sum().reset_index()
    fig_mfg = px.line(mfg_monthly, x="Date", y=["Planned_Units", "Actual_Units"], title="Monthly Planned vs Actual Production")
    st.plotly_chart(fig_mfg, use_container_width=True)

# ==========================================
# 5. INVENTORY & WAREHOUSING
# ==========================================
elif page == "Inventory & Warehousing":
    st.title("Inventory & Warehousing Health")
    
    # Combine current inventory with upcoming 30-day forecast to spot future stockouts
    fc_30 = forecast.groupby(["Location", "SKU"], as_index=False)["Predicted_Units"].sum()
    fc_30.rename(columns={"Location": "Warehouse_Location", "Predicted_Units": "Next_60d_Forecast"}, inplace=True)
    inv_merged = inv.merge(fc_30, on=["Warehouse_Location", "SKU"], how="left")
    
    st.subheader("Stock Alerts (Below Safety Stock)")
    alerts = inv_merged[inv_merged["Stockout_Risk_Flag"] == 1]
    if len(alerts) > 0:
        st.error(f"⚠️ {len(alerts)} warehouse SKUs are currently below safety stock!")
        st.dataframe(alerts[["Warehouse_Location", "SKU", "Current_Stock", "Safety_Stock", "Next_60d_Forecast"]], use_container_width=True)
    else:
        st.success("All warehouses are above safety stock.")
        
    st.subheader("Current Stock vs Reorder Point by Warehouse")
    fig_inv = px.bar(inv_merged, x="Warehouse_Location", y=["Current_Stock", "Reorder_Point"], color="SKU", barmode="group")
    st.plotly_chart(fig_inv, use_container_width=True)

# ==========================================
# 6. DISTRIBUTION & LOGISTICS
# ==========================================
elif page == "Distribution & Logistics":
    st.title("Distribution & Logistics")
    
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Shipments", f"{len(dist):,}")
    c2.metric("On-Time Deliveries", f"{(dist['Status']=='Delivered').mean()*100:.1f}%")
    c3.metric("Avg Transport Cost", f"LKR {dist['Transport_Cost_LKR'].mean():,.0f}")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Delivery Status by District")
        st.plotly_chart(px.histogram(dist, x="Destination_District", color="Status", barmode="group"), use_container_width=True)
    with col2:
        st.subheader("Transport Cost Distribution by District")
        st.plotly_chart(px.box(dist, x="Destination_District", y="Transport_Cost_LKR", color="Destination_District"), use_container_width=True)
