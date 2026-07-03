"""
Interactive Butterfly Option Payoff Visualizer
Built with Streamlit
"""
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from options_lib import ButterflySpread, black_scholes_call, black_scholes_put

# Page configuration
st.set_page_config(
    page_title="Butterfly Option Visualizer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🦋 Butterfly Option Payoff Visualizer")
st.markdown("Interactive tool to visualize butterfly spread strategies with adjustable parameters")

# Sidebar controls
st.sidebar.header("Strategy Parameters")

# Option type selection
option_type = st.sidebar.radio(
    "Option Type",
    ["Call Butterfly", "Put Butterfly"],
    help="Choose between call or put butterfly spreads"
)
option_type_value = "call" if option_type == "Call Butterfly" else "put"

# Strike prices
st.sidebar.subheader("Strike Prices")
col1, col2, col3 = st.sidebar.columns(3)

with col1:
    K1 = st.number_input(
        "Lower Strike (K1)",
        min_value=1.0,
        value=90.0,
        step=1.0,
        help="Long option strike"
    )

with col2:
    K2 = st.number_input(
        "Middle Strike (K2)",
        min_value=1.0,
        value=100.0,
        step=1.0,
        help="Short options strike (typically = (K1+K3)/2)"
    )

with col3:
    K3 = st.number_input(
        "Upper Strike (K3)",
        min_value=1.0,
        value=110.0,
        step=1.0,
        help="Long option strike"
    )

# Validate strike order
if not (K1 < K2 < K3):
    st.sidebar.error("⚠️ Strike prices must satisfy: K1 < K2 < K3")

# Option premiums
st.sidebar.subheader("Option Premiums")
col1, col2, col3 = st.sidebar.columns(3)

with col1:
    C1 = st.number_input(
        "Premium K1 (paid)",
        min_value=0.0,
        value=11.5,
        step=0.1,
        help="Premium paid for long position at K1"
    )

with col2:
    C2 = st.number_input(
        "Premium K2 (received)",
        min_value=0.0,
        value=6.0,
        step=0.1,
        help="Premium received for each short position at K2"
    )

with col3:
    C3 = st.number_input(
        "Premium K3 (paid)",
        min_value=0.0,
        value=2.5,
        step=0.1,
        help="Premium paid for long position at K3"
    )

# Spot price range
st.sidebar.subheader("Spot Price Range")
S_min = st.sidebar.number_input(
    "Minimum Spot Price",
    min_value=1.0,
    value=K1 - 20,
    step=1.0
)
S_max = st.sidebar.number_input(
    "Maximum Spot Price",
    min_value=1.0,
    value=K3 + 20,
    step=1.0
)

# Black-Scholes parameters (optional)
st.sidebar.subheader("Black-Scholes Parameters (optional)")
show_bs = st.sidebar.checkbox("Calculate theoretical premiums", value=False)

if show_bs:
    S_current = st.sidebar.number_input("Current Spot Price", min_value=1.0, value=100.0, step=1.0)
    T = st.sidebar.slider("Time to Expiration (days)", 1, 365, 30) / 365.0
    r = st.sidebar.slider("Risk-free Rate (%)", 0.0, 10.0, 2.5) / 100.0
    sigma = st.sidebar.slider("Volatility (%)", 1.0, 100.0, 20.0) / 100.0
    
    # Calculate theoretical premiums
    if option_type_value == "call":
        C1_theo = black_scholes_call(S_current, K1, T, r, sigma)
        C2_theo = black_scholes_call(S_current, K2, T, r, sigma)
        C3_theo = black_scholes_call(S_current, K3, T, r, sigma)
    else:
        C1_theo = black_scholes_put(S_current, K1, T, r, sigma)
        C2_theo = black_scholes_put(S_current, K2, T, r, sigma)
        C3_theo = black_scholes_put(S_current, K3, T, r, sigma)
    
    st.sidebar.info(
        f"**Theoretical Premiums:**\n"
        f"- K1: ${C1_theo:.2f}\n"
        f"- K2: ${C2_theo:.2f}\n"
        f"- K3: ${C3_theo:.2f}"
    )

# Create butterfly spread object
butterfly = ButterflySpread(
    K1=K1, K2=K2, K3=K3,
    option_type=option_type_value,
    C1=C1, C2=C2, C3=C3
)

# Generate spot price array
S = np.linspace(S_min, S_max, 500)

# Calculate payoffs
payoff = butterfly.payoff(S)
pnl = butterfly.profit_loss(S)
iv = butterfly.intrinsic_value(S)

# Get statistics
stats = butterfly.get_statistics()

# Main visualization
st.header("Payoff Diagram")

fig = go.Figure()

# Add individual legs (intrinsic values at expiration)
fig.add_trace(go.Scatter(
    x=S, y=iv['leg1'],
    name=f"Long {option_type_value.capitalize()} K1",
    line=dict(color='green', dash='dot', width=1),
    hovertemplate='S: $%{x:.2f}<br>Payoff: $%{y:.2f}<extra></extra>'
))

fig.add_trace(go.Scatter(
    x=S, y=-2 * iv['leg2'],
    name=f"Short 2x {option_type_value.capitalize()} K2",
    line=dict(color='red', dash='dot', width=1),
    hovertemplate='S: $%{x:.2f}<br>Payoff: $%{y:.2f}<extra></extra>'
))

fig.add_trace(go.Scatter(
    x=S, y=iv['leg3'],
    name=f"Long {option_type_value.capitalize()} K3",
    line=dict(color='blue', dash='dot', width=1),
    hovertemplate='S: $%{x:.2f}<br>Payoff: $%{y:.2f}<extra></extra>'
))

# Add combined payoff at expiration
fig.add_trace(go.Scatter(
    x=S, y=payoff,
    name="Payoff at Expiration",
    line=dict(color='purple', width=2),
    hovertemplate='S: $%{x:.2f}<br>Payoff: $%{y:.2f}<extra></extra>'
))

# Add P&L (accounting for premiums)
fig.add_trace(go.Scatter(
    x=S, y=pnl,
    name="Profit/Loss",
    line=dict(color='darkgreen', width=3),
    hovertemplate='S: $%{x:.2f}<br>P&L: $%{y:.2f}<extra></extra>'
))

# Add zero line
fig.add_hline(y=0, line_dash="dash", line_color="gray", annotation_text="Break-even")

# Add strike prices as vertical lines
fig.add_vline(x=K1, line_dash="dash", line_color="green", annotation_text=f"K1=${K1:.0f}")
fig.add_vline(x=K2, line_dash="dash", line_color="orange", annotation_text=f"K2=${K2:.0f}")
fig.add_vline(x=K3, line_dash="dash", line_color="blue", annotation_text=f"K3=${K3:.0f}")

fig.update_layout(
    title=f"{option_type} Butterfly - Payoff Diagram",
    xaxis_title="Stock Price at Expiration ($)",
    yaxis_title="Profit/Loss ($)",
    hovermode='x unified',
    template="plotly_white",
    height=600,
    font=dict(size=12)
)

st.plotly_chart(fig, use_container_width=True)

# Statistics section
st.header("📈 Strategy Statistics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Max Profit",
        f"${stats['max_profit']:.2f}",
        help="Maximum profit at middle strike (K2) at expiration"
    )

with col2:
    st.metric(
        "Max Loss",
        f"${stats['max_loss']:.2f}",
        help="Maximum loss (occurs outside strike range)"
    )

with col3:
    st.metric(
        "Net Cost",
        f"${stats['net_cost']:.2f}",
        help="Total premium paid (C1 - 2*C2 + C3)"
    )

with col4:
    st.metric(
        "Butterfly Width",
        f"${stats['width']:.2f}",
        help="K3 - K1"
    )

# Breakeven points
st.subheader("Breakeven Points")
be_col1, be_col2 = st.columns(2)

with be_col1:
    st.metric(
        "Lower Breakeven",
        f"${stats['breakeven_lower']:.2f}",
        f"vs K1: {stats['breakeven_lower'] - K1:+.2f}"
    )

with be_col2:
    st.metric(
        "Upper Breakeven",
        f"${stats['breakeven_upper']:.2f}",
        f"vs K3: {stats['breakeven_upper'] - K3:+.2f}"
    )

# Profit zone visualization
st.subheader("Profit Zone")
profit_zone_width = stats['profit_zone_upper'] - stats['profit_zone_lower']
st.info(
    f"**Profit Zone:** ${stats['profit_zone_lower']:.2f} - ${stats['profit_zone_upper']:.2f} "
    f"(Width: ${profit_zone_width:.2f})"
)

# Detailed payoff table
st.header("📊 Detailed Payoff Analysis")

# Select a few key spot prices
key_prices = [S_min, K1, K2, K3, S_max]
table_data = []

for price in key_prices:
    iv_at_price = butterfly.intrinsic_value(np.array([price]))[0] if isinstance(butterfly.intrinsic_value(np.array([price])), dict) else None
    
    payoff_at_price = butterfly.payoff(price)
    pnl_at_price = butterfly.profit_loss(price)
    
    table_data.append({
        "Spot Price": f"${price:.2f}",
        "Payoff at Exp": f"${payoff_at_price:.2f}",
        "Profit/Loss": f"${pnl_at_price:.2f}",
        "Status": "📈 Profit" if pnl_at_price > 0 else "📉 Loss" if pnl_at_price < 0 else "➡️ Break-even"
    })

st.dataframe(table_data, use_container_width=True, hide_index=True)

# Strategy explanation
st.header("📖 Strategy Explanation")

explanation = {
    "Call Butterfly": """
    A **Call Butterfly** is a limited-risk, limited-profit strategy consisting of:
    - **Long 1 Call** at lower strike (K1)
    - **Short 2 Calls** at middle strike (K2)
    - **Long 1 Call** at upper strike (K3)
    
    **Use Case:** Neutral outlook with defined risk/reward when you expect the stock to trade near K2 at expiration.
    
    **Characteristics:**
    - Maximum Profit: Achieved at K2 = (K2 - K1) - Net Cost
    - Maximum Loss: Limited to net premium paid
    - Breakeven Points: K1 + Net Cost and K3 - Net Cost
    - Best when: Low volatility, stock near K2
    """,
    "Put Butterfly": """
    A **Put Butterfly** is the put equivalent of a call butterfly consisting of:
    - **Long 1 Put** at lower strike (K1)
    - **Short 2 Puts** at middle strike (K2)
    - **Long 1 Put** at upper strike (K3)
    
    **Use Case:** Neutral outlook with defined risk/reward when you expect the stock to trade near K2 at expiration.
    
    **Characteristics:**
    - Maximum Profit: Achieved at K2 = (K2 - K1) - Net Cost
    - Maximum Loss: Limited to net premium paid
    - Breakeven Points: K1 + Net Cost and K3 - Net Cost
    - Best when: Low volatility, stock near K2
    """
}

st.markdown(explanation[option_type])

# Footer
st.divider()
st.caption("🦋 Butterfly Option Visualizer - Educational tool for options analysis")
