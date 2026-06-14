"""
Portfolio Task 12 — Interactive Visualization
Energy Transition Tracker · SDG 7 · Affordable and Clean Energy

Deploy on Streamlit Cloud:
  1. Create GitHub repo with this file + requirements.txt
  2. Go to share.streamlit.io → New app → Connect repo
  3. Public URL is generated automatically

Install locally:
  pip install streamlit pandas plotly
  python -m streamlit run app.py --theme.base light
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# ── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title="Energy Transition Tracker · SDG 7",
    page_icon="⚡",
    layout="wide",
)

# Force light theme via CSS regardless of system setting
st.markdown("""
<style>
    .stApp { background-color: #ffffff !important; color: #111111 !important; }
    .stApp > header { background-color: #ffffff !important; }
    .block-container { padding-top: 1.5rem !important; }

    /* Fix dark dropdowns */
    div[data-baseweb="select"] > div {
        background-color: #f5f5f5 !important;
        border-color: #cccccc !important;
        color: #111111 !important;
    }
    div[data-baseweb="select"] span { color: #111111 !important; }

    /* Fix radio labels — multiple selectors for robustness */
    div[data-testid="stRadio"] label { color: #111111 !important; }
    div[data-testid="stRadio"] label p { color: #111111 !important; }
    div[data-testid="stRadio"] label span { color: #111111 !important; }
    div[data-testid="stRadio"] div[role="radiogroup"] p { color: #111111 !important; }

    /* Fix all text */
    p, span, label, .stMarkdown p { color: #111111 !important; }
    h1, h2, h3 { font-family: Georgia, serif !important; color: #111111 !important; }
    [data-testid="stWidgetLabel"] p { color: #111111 !important; }

    /* Metrics */
    .stMetric { background: #f9f9f9; border-radius: 6px; padding: 8px; }
    [data-testid="stMetricLabel"] { color: #555555 !important; }
    [data-testid="stMetricValue"] { color: #111111 !important; }

    /* Remove extra spacing from divider */
    hr { margin: 0.2rem 0 0.8rem 0 !important; }
</style>
""", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────
@st.cache_data(ttl=3600)
def load_data():
    url = ("https://raw.githubusercontent.com/owid/"
           "energy-data/master/owid-energy-data.csv")
    df = pd.read_csv(url)
    df = df[df['iso_code'].notna()]
    df = df[~df['iso_code'].str.startswith('OWID')]
    df = df[df['year'] >= 1965]
    return df

with st.spinner("Loading global energy data..."):
    df = load_data()

# ── Header ────────────────────────────────────────────────────
st.markdown("# Energy Transition Tracker")
st.markdown("**SDG 7 · Affordable and Clean Energy** — "
            "How is each country's energy mix evolving over time?")

# ── Controls ──────────────────────────────────────────────────
countries = sorted(df['country'].unique())

c1, c2, c3 = st.columns([2, 2, 1])
with c1:
    country1 = st.selectbox(
        "Country",
        countries,
        index=countries.index("Germany") if "Germany" in countries else 0,
    )
with c2:
    default_c2 = countries.index("France") + 1 if "France" in countries else 0
    country2 = st.selectbox(
        "Compare with (optional)",
        ["\u2014 none \u2014"] + countries,
        index=default_c2,
    )
with c3:
    view = st.radio("Unit", ["TWh", "%"], horizontal=True)

compare = country2 != "\u2014 none \u2014"

# ── Opening story ─────────────────────────────────────────────
st.info(
    "🔍 **Suggested story:** Germany has cut coal by nearly half since 2000 "
    "— yet remains over 60% dependent on fossil fuels. "
    "France, by contrast, runs largely on nuclear. "
    "Toggle to **%** to compare structure rather than volume."
)

# ── Energy sources ────────────────────────────────────────────
SOURCES = [
    ('Coal',             'coal_consumption',            '#4a4a4a'),
    ('Oil',              'oil_consumption',              '#8B6914'),
    ('Gas',              'gas_consumption',              '#CC6600'),
    ('Nuclear',          'nuclear_consumption',          '#9B59B6'),
    ('Hydropower',       'hydro_consumption',            '#3498DB'),
    ('Wind',             'wind_consumption',             '#2ECC71'),
    ('Solar',            'solar_consumption',            '#F1C40F'),
    ('Other renewables', 'other_renewable_consumption',  '#1ABC9C'),
]

# ── Chart builder ─────────────────────────────────────────────
def make_chart(country_name):
    cd = df[df['country'] == country_name].sort_values('year').copy()

    for _, col, _ in SOURCES:
        if col not in cd.columns:
            cd[col] = 0.0
        cd[col] = pd.to_numeric(cd[col], errors='coerce').fillna(0.0)

    cd['_total'] = sum(cd[col] for _, col, _ in SOURCES)

    # Drop trailing years with incomplete data
    # (OWID often has partial data for the most recent year)
    if len(cd) > 2:
        median_total = cd['_total'].median()
        cd = cd[cd['_total'] > median_total * 0.6].copy()

    # Generate insight subtitle
    subtitle = ""
    if len(cd) > 0:
        latest = cd.iloc[-1]
        total  = latest['_total']
        if total > 0:
            fossil = (latest.get('coal_consumption', 0)
                      + latest.get('oil_consumption', 0)
                      + latest.get('gas_consumption', 0))
            renew  = (latest.get('solar_consumption', 0)
                      + latest.get('wind_consumption', 0)
                      + latest.get('hydro_consumption', 0)
                      + latest.get('other_renewable_consumption', 0))
            yr = int(latest['year'])
            subtitle = (f"  <span style='font-size:14px; color:#555; font-weight:normal'>"
                        f"{yr}: {fossil/total*100:.0f}% fossil · "
                        f"{renew/total*100:.0f}% renewables</span>")

    fig = go.Figure()
    for name, col, color in SOURCES:
        y = (cd[col] / cd['_total'].replace(0, float('nan')) * 100
             if view == "%" else cd[col])

        fig.add_trace(go.Scatter(
            x=cd['year'], y=y,
            name=name,
            stackgroup='one',
            line=dict(width=0.5, color=color),
            fillcolor=color,
            hovertemplate=(
                f"<b>{name}</b><br>"
                f"%{{x}}: %{{y:.1f}}{'%' if view == '%' else ' TWh'}"
                "<extra></extra>"
            ),
        ))

    y_title = "Share of primary energy (%)" if view == "%" else "Primary energy (TWh)"
    tick_font = dict(size=13, color='#333333', family='Georgia, serif')

    # Tighter legend in compare mode (half-width charts)
    r_margin = 130 if compare else 170

    fig.update_layout(
        title=dict(
            text=f"<b>{country_name}</b>{subtitle}",
            font=dict(family='Georgia, serif', size=22, color='#111111'),
            x=0.0, xanchor='left',
        ),
        xaxis=dict(
            title='',
            gridcolor='rgba(0,0,0,0.07)',
            dtick=10,
            tickfont=tick_font,
            color='#333333',
        ),
        yaxis=dict(
            title=dict(
                text=y_title,
                font=dict(size=13, color='#555555', family='Georgia, serif'),
            ),
            gridcolor='rgba(0,0,0,0.07)',
            tickfont=tick_font,
            color='#333333',
        ),
        plot_bgcolor='white',
        paper_bgcolor='white',
        legend=dict(
            orientation='v',
            yanchor='middle', y=0.5,
            xanchor='left',   x=1.02,
            font=dict(size=11 if compare else 13,
                      family='Georgia, serif', color='#111111'),
            bgcolor='rgba(255,255,255,0.97)',
            bordercolor='rgba(0,0,0,0.15)',
            borderwidth=1,
            tracegroupgap=4,
        ),
        margin=dict(l=60, r=r_margin, t=55, b=30),
        height=440,
        font=dict(family='Georgia, serif', color='#111111'),
        hovermode='x unified',
        yaxis_range=[0, 100] if view == "%" else None,
    )

    return fig, cd

# ── Insight generator ─────────────────────────────────────────
def show_insight(cd, name):
    if len(cd) < 1:
        return
    latest = cd.iloc[-1]
    yr    = int(latest['year'])
    total = latest['_total']
    if total <= 0:
        return

    fossil = (latest.get('coal_consumption', 0)
              + latest.get('oil_consumption', 0)
              + latest.get('gas_consumption', 0))
    renew  = (latest.get('solar_consumption', 0)
              + latest.get('wind_consumption', 0)
              + latest.get('hydro_consumption', 0)
              + latest.get('other_renewable_consumption', 0))
    nuke   = latest.get('nuclear_consumption', 0)

    fp = fossil / total * 100
    rp = renew  / total * 100
    np_ = nuke  / total * 100

    # Auto-generated insight sentence
    st.markdown(
        f"**{name}** ({yr}): "
        f"**{fp:.0f}%** fossil fuels · "
        f"**{rp:.0f}%** renewables · "
        f"**{np_:.0f}%** nuclear"
    )

    m1, m2, m3 = st.columns(3)
    m1.metric("🔥 Fossil fuels", f"{fp:.0f}%")
    m2.metric("🌿 Renewables",   f"{rp:.0f}%")
    m3.metric("⚛️ Nuclear",      f"{np_:.0f}%")

# ── Display ───────────────────────────────────────────────────
if compare:
    left, right = st.columns(2)
    with left:
        fig1, cd1 = make_chart(country1)
        st.plotly_chart(fig1, use_container_width=True)
        show_insight(cd1, country1)
    with right:
        fig2, cd2 = make_chart(country2)
        st.plotly_chart(fig2, use_container_width=True)
        show_insight(cd2, country2)
else:
    fig1, cd1 = make_chart(country1)
    st.plotly_chart(fig1, use_container_width=True)
    show_insight(cd1, country1)

# ── Footer ────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<small style='color:#888888'>"
    "Source: Our World in Data \u2014 Energy dataset \u00b7 "
    "github.com/owid/energy-data \u00b7 "
    "SDG 7 \u00b7 Affordable and Clean Energy"
    "</small>",
    unsafe_allow_html=True,
)