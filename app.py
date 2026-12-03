import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, date
from pathlib import Path

# ------------------------------------------------------------
# Page setup
# ------------------------------------------------------------
st.set_page_config(
    page_title="SolarTrack | Sun Tracking Simulator",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "solar_data.csv"
HERO_FILE = BASE_DIR / "assets" / "solar_hero.png"

# ------------------------------------------------------------
# Theme and visual styling
# ------------------------------------------------------------
with st.sidebar:
    st.markdown("## ☀️ SolarTrack")
    st.caption("Sun-tracking simulation dashboard")
    theme = st.radio("Dashboard theme", ["Light Mode", "Dark Mode"], index=0)
    st.divider()
    st.markdown("### Project navigation")
    st.caption("Explore the simulation, data, performance and environmental estimates.")

if theme == "Dark Mode":
    page_bg = "#0b1220"
    panel_bg = "#111c2e"
    text_color = "#edf4ff"
    muted = "#a8b7cc"
    accent = "#f5b942"
    chart_style = "dark_background"
else:
    page_bg = "#f4f7fb"
    panel_bg = "#ffffff"
    text_color = "#142238"
    muted = "#5d6b7e"
    accent = "#e5a11a"
    chart_style = "default"

st.markdown(
    f"""
    <style>
    .stApp {{ background: {page_bg}; color: {text_color}; }}
    [data-testid="stSidebar"] {{ background: {panel_bg}; }}
    .block-container {{ padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1320px; }}
    h1, h2, h3 {{ color: {text_color}; }}
    p, li, label {{ color: {text_color}; }}
    .hero-wrap {{
        background: linear-gradient(120deg, rgba(8,22,42,.94), rgba(12,48,67,.70));
        border: 1px solid rgba(255,255,255,.12);
        border-radius: 22px;
        padding: 26px 30px;
        color: white;
        margin-bottom: 1rem;
    }}
    .hero-wrap h1 {{ color: white; font-size: clamp(2rem, 4vw, 3.2rem); margin: 0 0 .45rem 0; }}
    .hero-wrap p {{ color: #e4edf8; font-size: 1.05rem; max-width: 760px; margin-bottom: 0; }}
    .eyebrow {{ color: #ffd16a; text-transform: uppercase; letter-spacing: .16em; font-size: .75rem; font-weight: 700; }}
    .section-card {{
        background: {panel_bg};
        border: 1px solid rgba(120,140,165,.22);
        border-radius: 16px;
        padding: 18px 20px;
        min-height: 120px;
    }}
    .section-card small {{ color: {muted}; }}
    div[data-testid="stMetric"] {{
        background: {panel_bg}; border: 1px solid rgba(120,140,165,.22);
        padding: 14px 16px; border-radius: 14px;
    }}
    .stButton button, .stDownloadButton button {{
        border-radius: 10px; font-weight: 650; border: 0;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# Data loading and calculations
# ------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv(DATA_FILE)
    df["Time"] = pd.to_numeric(df["Time"], errors="coerce")
    df["Sun_Angle"] = pd.to_numeric(df["Sun_Angle"], errors="coerce")
    return df.dropna(subset=["Time", "Sun_Angle"]).sort_values("Time").reset_index(drop=True)

try:
    df = load_data()
except Exception as exc:
    st.error(f"Could not load solar_data.csv: {exc}")
    st.stop()

if df.empty:
    st.error("The solar dataset is empty. Please check solar_data.csv.")
    st.stop()

fixed_angle = 90
df["Tracking_Panel_Angle"] = df["Sun_Angle"]
df["Fixed_Efficiency"] = (100 - (df["Sun_Angle"] - fixed_angle).abs() * 100 / 180).clip(0, 100)
df["Tracking_Efficiency"] = (
    100 - (df["Sun_Angle"] - df["Tracking_Panel_Angle"]).abs() * 100 / 180
).clip(0, 100)
df["Energy_Generated"] = df["Tracking_Efficiency"] * 10

fixed_avg = float(df["Fixed_Efficiency"].mean())
tracking_avg = float(df["Tracking_Efficiency"].mean())
improvement = tracking_avg - fixed_avg

# ------------------------------------------------------------
# Hero section
# ------------------------------------------------------------
hero_left, hero_right = st.columns([1.15, 0.85], gap="large")
with hero_left:
    st.markdown(
        """
        <div class="hero-wrap">
          <div class="eyebrow">Renewable energy • Interactive simulation</div>
          <h1>Follow the Sun.<br>Make Every Ray Count.</h1>
          <p>Explore how aligning a solar panel with the sun can improve
          simulated energy capture compared with a fixed-angle panel.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("**Project focus:** Non-electrical sun movement tracking concept for solar panels")
    st.caption("A Python and Streamlit simulation using the supplied solar-angle dataset.")
with hero_right:
    if HERO_FILE.exists():
        st.image(str(HERO_FILE), use_container_width=True)
    else:
        st.info("Add the solar_hero.png image inside the assets folder to display the project banner.")

st.divider()

# ------------------------------------------------------------
# Live status and key metrics
# ------------------------------------------------------------
now = datetime.now()
current_hour = now.hour
status_col, date_col = st.columns([1, 2])
with status_col:
    if 6 <= current_hour <= 18:
        st.success("☀️ Daytime — simulated solar generation window")
    else:
        st.info("🌙 Night-time — outside the simulated generation window")
with date_col:
    st.caption(f"Dashboard date: {date.today().strftime('%d %B %Y')}  ·  Current time: {now.strftime('%I:%M:%S %p')}")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Fixed panel average", f"{fixed_avg:.1f}%")
m2.metric("Tracking panel average", f"{tracking_avg:.1f}%", f"+{improvement:.1f} percentage points")
m3.metric("Dataset records", f"{len(df)}")
m4.metric("Peak sun angle", f"{df['Sun_Angle'].max():.0f}°")

# ------------------------------------------------------------
# Simulation controls
# ------------------------------------------------------------
st.header("☀️ Sun Position Simulator")
control_col, visual_col = st.columns([0.85, 1.15], gap="large")

with control_col:
    time_options = df["Time"].astype(int).tolist()
    selected_time = st.select_slider(
        "Choose a time of day",
        options=time_options,
        value=12 if 12 in time_options else time_options[len(time_options)//2],
        format_func=lambda value: f"{value:02d}:00",
    )
    weather = st.selectbox("Weather condition", ["Sunny", "Cloudy", "Rainy"])
    panel_area = st.number_input("Solar panel area (m²)", min_value=0.1, max_value=500.0, value=10.0, step=0.5)
    electricity_rate = st.number_input("Electricity rate (₹ per kWh)", min_value=0.0, max_value=100.0, value=8.0, step=0.5)
    battery = st.slider("Battery charge level", 0, 100, 75, format="%d%%")

    weather_factor = {"Sunny": 1.0, "Cloudy": 0.70, "Rainy": 0.40}[weather]
    selected_row = df.loc[df["Time"] == selected_time].iloc[0]
    sun_angle = float(selected_row["Sun_Angle"])
    if selected_time < 12:
        sun_position = "East — morning"
        sun_icon = "🌅"
    elif selected_time == 12:
        sun_position = "Near overhead — noon"
        sun_icon = "☀️"
    else:
        sun_position = "West — afternoon"
        sun_icon = "🌇"

    st.markdown(
        f"""
        <div class="section-card">
          <small>SELECTED SUN POSITION</small>
          <h2 style="margin:.3rem 0;">{sun_icon} {sun_position}</h2>
          <div style="font-size:1.8rem;font-weight:750;">{sun_angle:.0f}°</div>
          <small>Weather: {weather} · Battery: {battery}%</small>
        </div>
        """,
        unsafe_allow_html=True,
    )

with visual_col:
    fig_sun, ax_sun = plt.subplots(figsize=(8, 3.4))
    fig_sun.patch.set_alpha(0)
    ax_sun.set_facecolor(panel_bg)
    ax_sun.set_xlim(-1.15, 1.15)
    ax_sun.set_ylim(-0.12, 1.12)
    ax_sun.axis("off")
    arc_x = [-1 + i * 0.025 for i in range(81)]
    arc_y = [0.92 * (1 - x*x) for x in arc_x]
    ax_sun.plot(arc_x, arc_y, linewidth=3, alpha=.65, label="Sun path")
    # Map the selected angle to a position along the illustrated arc.
    normalized = selected_time / 24
    sun_x = -0.9 + normalized * 1.8
    sun_y = 0.92 * (1 - sun_x*sun_x)
    ax_sun.scatter([sun_x], [sun_y], s=360, marker="o", edgecolors="#f59e0b", linewidths=2, zorder=5)
    ax_sun.scatter([sun_x], [sun_y], s=170, marker="o", color="#ffd166", zorder=6)
    ax_sun.plot([-1, 1], [0, 0], linewidth=5, solid_capstyle="round")
    ax_sun.text(-1, -0.10, "EAST", color=muted, fontsize=10, ha="left")
    ax_sun.text(1, -0.10, "WEST", color=muted, fontsize=10, ha="right")
    ax_sun.text(0, 1.02, f"Sun position at {selected_time:02d}:00", color=text_color, fontsize=13, ha="center", weight="bold")
    st.pyplot(fig_sun, use_container_width=True)
    plt.close(fig_sun)

    st.markdown("#### Panel alignment")
    align1, align2 = st.columns(2)
    align1.metric("Fixed panel angle", "90°")
    align2.metric("Tracking panel angle", f"{sun_angle:.0f}°")
    st.caption("The tracking panel angle follows the sun angle in this simulation model.")

# Weather-adjusted estimate based on the selected tracking efficiency.
selected_efficiency = float(selected_row["Tracking_Efficiency"]) * weather_factor
estimated_power = panel_area * selected_efficiency * 0.1
daily_energy_kwh = estimated_power * 5 / 1000
monthly_energy_kwh = daily_energy_kwh * 30
daily_savings = daily_energy_kwh * electricity_rate
co2_saved = daily_energy_kwh * 0.7

st.divider()

# ------------------------------------------------------------
# Performance analysis
# ------------------------------------------------------------
st.header("📊 Performance Analysis")
chart_tab, data_tab, insight_tab = st.tabs(["Efficiency comparison", "Solar dataset", "Key insights"])

with chart_tab:
    chart_left, chart_right = st.columns(2)
    with chart_left:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(df["Time"], df["Fixed_Efficiency"], marker="o", linewidth=2.5, label="Fixed panel")
        ax.plot(df["Time"], df["Tracking_Efficiency"], marker="o", linewidth=2.5, label="Tracking panel")
        ax.set_title("Efficiency across the day", pad=14, weight="bold")
        ax.set_xlabel("Time (24-hour)")
        ax.set_ylabel("Simulated efficiency (%)")
        ax.set_ylim(0, 110)
        ax.grid(alpha=.25)
        ax.legend(frameon=False)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
    with chart_right:
        compare = pd.DataFrame({
            "Panel type": ["Fixed panel", "Tracking panel"],
            "Average efficiency (%)": [fixed_avg, tracking_avg],
        }).set_index("Panel type")
        st.bar_chart(compare, use_container_width=True)
        st.caption("Average values calculated from all records in solar_data.csv.")

with data_tab:
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button(
        "⬇️ Download processed solar report",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="solar_tracking_report.csv",
        mime="text/csv",
        use_container_width=True,
    )

with insight_tab:
    best_fixed = int(df.loc[df["Fixed_Efficiency"].idxmax(), "Time"])
    best_tracking = int(df.loc[df["Tracking_Efficiency"].idxmax(), "Time"])
    st.markdown(f"- The fixed panel's highest value in this dataset occurs at **{best_fixed:02d}:00**.")
    st.markdown(f"- The tracking panel's highest value in this dataset occurs at **{best_tracking:02d}:00**.")
    st.markdown(f"- The average tracking result is **{improvement:.1f} percentage points** above the fixed-panel result in this simulation.")
    st.warning("These are model-based results from the supplied sample dataset, not measurements from a physical solar installation.")

# ------------------------------------------------------------
# Estimates and project information
# ------------------------------------------------------------
st.header("⚡ Energy & Sustainability Estimates")
e1, e2, e3, e4 = st.columns(4)
e1.metric("Estimated power", f"{estimated_power:.2f} W")
e2.metric("Daily energy estimate", f"{daily_energy_kwh:.3f} kWh")
e3.metric("Monthly energy estimate", f"{monthly_energy_kwh:.2f} kWh")
e4.metric("Estimated daily savings", f"₹{daily_savings:.2f}")

st.caption(f"Illustrative CO₂ estimate: {co2_saved:.3f} kg/day. Estimates use simplified assumptions for demonstration and should not be treated as measured output.")

with st.expander("🌱 Environmental impact and solar care tips"):
    st.write(
        "Solar energy is a renewable source that can help reduce reliance on conventional electricity. "
        "For a real installation, panel output depends on location, season, shading, panel rating, temperature, "
        "orientation, inverter losses and maintenance."
    )
    st.markdown(
        "- Keep the panel surface clean and free from shading.\n"
        "- Check mounting stability and alignment regularly.\n"
        "- Compare actual meter readings with model estimates.\n"
        "- Use a qualified technician for physical electrical or structural work."
    )

st.header("🧭 How the simulation works")
steps = st.columns(4)
step_items = [
    ("01", "Sun position", "Read time and sun-angle records from the dataset."),
    ("02", "Panel alignment", "Keep the fixed panel at 90° and let the tracking model follow the sun angle."),
    ("03", "Efficiency", "Calculate and compare the two simulated panel efficiencies."),
    ("04", "Dashboard", "Display charts, estimates and a downloadable report."),
]
for col, (number, title, description) in zip(steps, step_items):
    with col:
        st.markdown(
            f'<div class="section-card"><small>STEP {number}</small><h3>{title}</h3><p style="color:{muted};font-size:.92rem;">{description}</p></div>',
            unsafe_allow_html=True,
        )



# ------------------------------------------------------------
# SOLARTRACK PLUS: additional interactive project tools
# ------------------------------------------------------------
st.divider()
st.header("🚀 SolarTrack Plus — Advanced Project Tools")
st.caption("Explore what-if scenarios, battery sizing, cost recovery and maintenance planning. All outputs below are illustrative simulation estimates.")

plus_tabs = st.tabs(["🎛️ Advanced simulator", "🔋 Battery planner", "💰 Savings & payback", "🧰 Maintenance planner", "📄 Project report"])

with plus_tabs[0]:
    st.subheader("Custom panel and site conditions")
    c1, c2, c3 = st.columns(3)
    with c1:
        custom_tilt = st.slider("Panel tilt angle", 0, 90, 30, help="Illustrative panel tilt from horizontal.")
        custom_azimuth = st.selectbox("Panel facing direction", ["East", "South-East", "South", "South-West", "West"], index=2)
    with c2:
        shading = st.slider("Shading level", 0, 80, 5, format="%d%%")
        dust_loss = st.slider("Dust / soiling loss", 0, 30, 3, format="%d%%")
    with c3:
        temperature = st.slider("Panel temperature", 10, 70, 35, format="%d °C")
        system_loss = st.slider("Other system losses", 0, 30, 10, format="%d%%")
    azimuth_factor = {"East":0.94,"South-East":0.98,"South":1.0,"South-West":0.98,"West":0.94}[custom_azimuth]
    temp_loss = max(0, temperature-25) * 0.004
    tilt_factor = max(0.70, 1 - abs(custom_tilt-30)*0.003)
    condition_factor = max(0, (1-shading/100)*(1-dust_loss/100)*(1-system_loss/100)*(1-temp_loss)*tilt_factor*azimuth_factor)
    custom_eff = selected_efficiency * condition_factor
    custom_power = panel_area * custom_eff * 0.1
    st.markdown("#### Estimated result for selected conditions")
    a,b,c = st.columns(3)
    a.metric("Adjusted efficiency", f"{custom_eff:.1f}%", f"{custom_eff-selected_efficiency:+.1f} pts")
    b.metric("Adjusted power", f"{custom_power:.2f} W")
    c.metric("Daily energy", f"{custom_power*5/1000:.3f} kWh")
    st.progress(min(100, int(custom_eff)))
    st.info("This is a simplified educational model. Real output depends on irradiance, exact location, module specifications, inverter behaviour and measured weather data.")

with plus_tabs[1]:
    st.subheader("Battery capacity and backup-time planner")
    b1,b2 = st.columns(2)
    with b1:
        load_watts = st.number_input("Connected load (W)", min_value=10, max_value=10000, value=300, step=10)
        backup_hours = st.number_input("Required backup (hours)", min_value=0.5, max_value=48.0, value=4.0, step=0.5)
    with b2:
        battery_voltage = st.selectbox("Battery system voltage", [12, 24, 48], index=1)
        usable_fraction = st.slider("Usable battery depth", 40, 90, 80, format="%d%%")
        inverter_eff = st.slider("Inverter efficiency", 70, 98, 90, format="%d%%")
    required_wh = load_watts*backup_hours/max(inverter_eff/100,0.01)
    required_ah = required_wh/(battery_voltage*(usable_fraction/100))
    x,y = st.columns(2)
    x.metric("Suggested nominal capacity", f"{required_wh/(usable_fraction/100):.0f} Wh")
    y.metric("Approx. battery capacity", f"{required_ah:.1f} Ah at {battery_voltage} V")
    st.caption("Sizing estimate only. Actual battery selection must follow manufacturer limits, chemistry, surge load and qualified electrical design.")

with plus_tabs[2]:
    st.subheader("Project cost and payback estimator")
    f1,f2,f3 = st.columns(3)
    with f1:
        project_cost = st.number_input("Estimated system cost (₹)", min_value=0, value=50000, step=1000)
        tariff = st.number_input("Electricity tariff (₹/kWh)", min_value=0.0, value=float(electricity_rate), step=0.5)
    with f2:
        daily_generation = st.number_input("Daily generation (kWh)", min_value=0.0, value=round(daily_energy_kwh,3), step=0.1, format="%.3f")
        operating_days = st.slider("Generating days per year", 1, 365, 300)
    with f3:
        annual_maintenance = st.number_input("Annual maintenance cost (₹)", min_value=0, value=1000, step=100)
        annual_degradation = st.slider("Annual panel degradation", 0.0, 2.0, 0.5, step=0.1, format="%.1f%%")
    annual_value = daily_generation*operating_days*tariff
    net_annual = max(0, annual_value-annual_maintenance)
    payback = project_cost/net_annual if net_annual>0 else None
    p,q,r = st.columns(3)
    p.metric("Estimated yearly energy", f"{daily_generation*operating_days:.1f} kWh")
    q.metric("Gross yearly bill savings", f"₹{annual_value:,.0f}")
    r.metric("Simple payback", f"{payback:.1f} years" if payback else "Not estimated")
    st.caption(f"Net annual benefit after maintenance: ₹{net_annual:,.0f}. Degradation assumption: {annual_degradation:.1f}% per year. This simple payback excludes financing, subsidies, taxes and changing tariffs.")

with plus_tabs[3]:
    st.subheader("Solar panel maintenance checklist")
    st.write("Tick the tasks completed during your inspection. The checklist is interactive for this session.")
    tasks = ["Check panel surface for dust and bird droppings", "Look for nearby shading from trees or buildings", "Inspect mounting frame and fasteners visually", "Check cable insulation for visible damage", "Review inverter / controller status indicators", "Compare energy readings with the previous period", "Check battery terminals and enclosure externally"]
    done = [st.checkbox(task, key="maint_"+str(i)) for i,task in enumerate(tasks)]
    completed = sum(done)
    st.progress(completed/len(tasks))
    st.metric("Maintenance tasks completed", f"{completed}/{len(tasks)}")
    if completed == len(tasks): st.success("Checklist completed for this session!")
    st.warning("Do not open electrical enclosures or touch live wiring. Ask a qualified technician for electrical inspections and repairs.")

with plus_tabs[4]:
    st.subheader("Download a project summary")
    summary = pd.DataFrame([
        ["Fixed panel average efficiency (%)", round(fixed_avg,2)],
        ["Tracking panel average efficiency (%)", round(tracking_avg,2)],
        ["Efficiency improvement (percentage points)", round(improvement,2)],
        ["Selected time", f"{selected_time:02d}:00"],
        ["Selected weather", weather],
        ["Selected sun angle (degrees)", round(sun_angle,2)],
        ["Panel area (m2)", panel_area],
        ["Adjusted efficiency (%)", round(custom_eff,2)],
        ["Adjusted estimated power (W)", round(custom_power,2)],
        ["Estimated daily energy (kWh)", round(custom_power*5/1000,4)],
        ["Battery estimate (Ah)", round(required_ah,2)],
        ["Simple payback (years)", round(payback,2) if payback else "Not estimated"],
    ], columns=["Metric","Value"])
    st.dataframe(summary, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Download SolarTrack project summary (CSV)", summary.to_csv(index=False).encode("utf-8"), "solartrack_project_summary.csv", "text/csv", use_container_width=True)
    st.download_button("⬇️ Download full processed dataset (CSV)", df.to_csv(index=False).encode("utf-8"), "solartrack_full_dataset.csv", "text/csv", use_container_width=True)



# ------------------------------------------------------------
# SOLARTRACK PRO: extra planning, comparison and history tools
# ------------------------------------------------------------
st.divider()
st.header("🌞 SolarTrack Pro — More Interactive Tools")
st.caption("Additional educational planning tools. All projections are estimates, not live sensor readings.")
pro_tabs = st.tabs(["🧪 Scenario lab", "📅 Year planner", "🏠 Home energy match", "🌍 Impact tracker", "🗂️ Simulation history"])

with pro_tabs[0]:
    st.subheader("Compare different operating scenarios")
    st.write("Compare three illustrative operating setups using the same dataset.")
    scenario_specs = [("Balanced setup",30,5,3,35,10),("Clean and clear",30,0,1,30,7),("Partly shaded",25,25,8,45,12)]
    scenario_rows=[]
    for label,tilt,shade,dust,temp,losses in scenario_specs:
        temp_factor=max(0.5,1-max(0,temp-25)*0.004)
        tilt_factor_s=max(0.70,1-abs(tilt-30)*0.003)
        factor=(1-shade/100)*(1-dust/100)*(1-losses/100)*temp_factor*tilt_factor_s
        eff=max(0,min(100,tracking_avg*factor))
        scenario_rows.append({"Scenario":label,"Tilt (°)":tilt,"Shade (%)":shade,"Dust (%)":dust,"Temperature (°C)":temp,"Other losses (%)":losses,"Estimated efficiency (%)":round(eff,1),"Daily energy (kWh)":round(panel_area*eff*0.1*5/1000,3)})
    scenario_df=pd.DataFrame(scenario_rows)
    st.dataframe(scenario_df,use_container_width=True,hide_index=True)
    best_scenario=scenario_df.loc[scenario_df["Estimated efficiency (%)"].idxmax()]
    st.success(f"Best sample scenario: {best_scenario['Scenario']} — {best_scenario['Estimated efficiency (%)']:.1f}% estimated efficiency.")
    st.bar_chart(scenario_df.set_index("Scenario")[["Estimated efficiency (%)"]])
    st.download_button("Download scenario comparison",scenario_df.to_csv(index=False).encode("utf-8"),"solartrack_scenario_comparison.csv","text/csv")

with pro_tabs[1]:
    st.subheader("12-month energy projection")
    annual_days=st.slider("Estimated operating days per month",15,31,30)
    degradation=st.slider("Annual performance reduction (%)",0.0,2.0,0.5,0.1)
    seasonal=st.slider("Seasonal variation range (%)",0,40,15)
    months=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    # Illustrative profile only; not local weather or measured irradiance data.
    profile=[0.92,0.98,1.05,1.08,1.04,0.90,0.82,0.84,0.88,0.94,0.96,0.91]
    projection=[]
    base_daily=custom_power*5/1000
    for idx,month in enumerate(months):
        season_factor=1+(profile[idx]-0.92)*(seasonal/15 if seasonal else 0)
        deg_factor=max(0,1-degradation/100*idx/12)
        kwh=base_daily*annual_days*season_factor*deg_factor
        projection.append({"Month":month,"Estimated energy (kWh)":round(kwh,2),"Estimated value (₹)":round(kwh*electricity_rate,2)})
    projection_df=pd.DataFrame(projection)
    st.line_chart(projection_df.set_index("Month")[["Estimated energy (kWh)"]])
    st.dataframe(projection_df,use_container_width=True,hide_index=True)
    st.metric("Estimated annual energy",f"{projection_df['Estimated energy (kWh)'].sum():,.1f} kWh")
    st.download_button("Download 12-month projection",projection_df.to_csv(index=False).encode("utf-8"),"solartrack_12_month_projection.csv","text/csv")

with pro_tabs[2]:
    st.subheader("Match estimated solar energy with household usage")
    st.write("Enter daily appliance use to estimate how much simulated solar energy could cover it.")
    appliances=[("LED lights",9,5),("Ceiling fan",60,8),("Laptop",65,5),("Television",100,4),("Refrigerator",150,8)]
    usage_rows=[]; total_use=0.0
    for idx,(name,watts,default_hours) in enumerate(appliances):
        ca,cb,cc=st.columns([1.3,1,1])
        ca.write(f"**{name}** ({watts} W)")
        qty=cb.number_input("Quantity",0,20,1,key=f"home_qty_{idx}")
        hours=cc.number_input("Hours/day",0.0,24.0,float(default_hours),0.5,key=f"home_hours_{idx}")
        kwh=watts*qty*hours/1000; total_use+=kwh
        usage_rows.append({"Appliance":name,"Quantity":qty,"Hours/day":hours,"Daily use (kWh)":round(kwh,3)})
    available=daily_energy_kwh
    coverage=min(100,available/total_use*100) if total_use else 0
    h1,h2,h3=st.columns(3)
    h1.metric("Estimated appliance use",f"{total_use:.2f} kWh/day")
    h2.metric("Simulated solar energy",f"{available:.2f} kWh/day")
    h3.metric("Potential usage coverage",f"{coverage:.1f}%")
    st.progress(int(coverage))
    if available>=total_use: st.success("Estimated daily solar energy is equal to or greater than entered appliance use.")
    else: st.info(f"Estimated energy gap: {total_use-available:.2f} kWh/day.")
    usage_df=pd.DataFrame(usage_rows)
    st.dataframe(usage_df,use_container_width=True,hide_index=True)
    st.download_button("Download home energy estimate",usage_df.to_csv(index=False).encode("utf-8"),"solartrack_home_energy_estimate.csv","text/csv")

with pro_tabs[3]:
    st.subheader("Environmental impact tracker")
    impact_days=st.number_input("Number of operating days",min_value=1,max_value=3650,value=365)
    grid_factor=st.number_input("Assumed grid emissions factor (kg CO₂/kWh)",min_value=0.0,max_value=2.0,value=0.70,step=0.05)
    lifetime_years=st.slider("Illustrative system period (years)",1,30,20)
    yearly_kwh=daily_energy_kwh*impact_days
    i1,i2,i3=st.columns(3)
    i1.metric("Estimated annual energy",f"{yearly_kwh:,.1f} kWh")
    i2.metric("Annual avoided emissions",f"{yearly_kwh*grid_factor:,.1f} kg CO₂")
    i3.metric(f"{lifetime_years}-year avoided emissions",f"{yearly_kwh*grid_factor*lifetime_years:,.0f} kg CO₂")
    st.caption("Emissions factor is user-editable and illustrative. Actual avoided emissions depend on the electricity grid and system lifecycle.")

with pro_tabs[4]:
    st.subheader("Save and review simulation runs")
    st.write("Save the current settings in this browser session and download a history file.")
    if "solartrack_history" not in st.session_state: st.session_state.solartrack_history=[]
    if st.button("➕ Save current simulation",key="save_solar_run"):
        st.session_state.solartrack_history.append({"Saved at":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),"Time":f"{selected_time:02d}:00","Weather":weather,"Sun angle (°)":round(sun_angle,1),"Panel area (m²)":panel_area,"Estimated power (W)":round(estimated_power,2),"Daily energy (kWh)":round(daily_energy_kwh,3),"Battery (%)":battery})
        st.success("Simulation saved for this session.")
    if st.session_state.solartrack_history:
        history_df=pd.DataFrame(st.session_state.solartrack_history)
        st.dataframe(history_df,use_container_width=True,hide_index=True)
        st.download_button("Download simulation history",history_df.to_csv(index=False).encode("utf-8"),"solartrack_simulation_history.csv","text/csv")
        if st.button("Clear session history",key="clear_solar_history"):
            st.session_state.solartrack_history=[]; st.rerun()
    else: st.info("No saved runs yet. Use 'Save current simulation' to create your first history entry.")

st.divider()
footer_left, footer_right = st.columns([2, 1])
with footer_left:
    st.markdown("### Solar Panel Sun-Tracking Simulation")
    st.caption("Department of Computer Science and Engineering · Python · Pandas · Matplotlib · Streamlit")
with footer_right:
    if st.button("✨ Complete simulation", use_container_width=True):
        st.balloons()
        st.success("Simulation dashboard completed successfully!")
