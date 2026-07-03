# 🦋 Butterfly Option Payoff Visualizer

An interactive Python tool to visualize and analyze butterfly option spreads with adjustable parameters.

## Overview

This project provides a comprehensive toolkit for understanding and visualizing butterfly option strategies. Butterfly spreads are neutral options strategies with limited risk and limited profit potential, ideal for traders expecting minimal price movement.

### What's Included

- **Interactive Streamlit App** - Real-time visualization with parameter adjustment
- **Options Library** - Black-Scholes pricing and butterfly spread calculations
- **Payoff Diagrams** - Interactive charts showing profit/loss at different spot prices
- **Strategy Analytics** - Key metrics including max profit, max loss, breakeven points
- **Theoretical Pricing** - Optional Black-Scholes premium calculations

## Features

### 1. Interactive Parameter Adjustment
- Customize strike prices (K1, K2, K3)
- Adjust option premiums (C1, C2, C3)
- Set spot price range for visualization
- Toggle between Call and Put butterflies

### 2. Payoff Visualization
- Interactive Plotly charts
- Individual leg analysis (Long/Short positions)
- Combined P&L diagram
- Strike price markers
- Breakeven point indicators

### 3. Strategy Statistics
- Maximum profit and loss
- Net cost of the strategy
- Butterfly spread width
- Lower and upper breakeven points
- Profit zone visualization

### 4. Black-Scholes Integration
- Theoretical premium calculation
- Optional parameter adjustment (volatility, time to expiration, risk-free rate)
- Real-time theoretical pricing

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Setup

1. Clone or navigate to the repository:
```bash
cd Python-Quant-Chem-Projects
```

2. Install dependencies:
```bash
pip3 install -r requirements.txt
```

## Usage

### Running the Application

```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

### Using the Options Library Directly

```python
from options_lib import ButterflySpread, black_scholes_call

# Create a call butterfly spread
butterfly = ButterflySpread(
    K1=90,      # Lower strike
    K2=100,     # Middle strike
    K3=110,     # Upper strike
    option_type="call",
    C1=11.5,    # Premium for K1
    C2=6.0,     # Premium for K2
    C3=2.5      # Premium for K3
)

# Calculate profit/loss at spot price $105
spot_price = 105
pnl = butterfly.profit_loss(spot_price)
print(f"P&L at spot price ${spot_price}: ${pnl:.2f}")

# Get strategy statistics
stats = butterfly.get_statistics()
print(f"Max Profit: ${stats['max_profit']:.2f}")
print(f"Max Loss: ${stats['max_loss']:.2f}")
print(f"Breakeven Points: ${stats['breakeven_lower']:.2f} and ${stats['breakeven_upper']:.2f}")
```

## Understanding Butterfly Spreads

### Call Butterfly

A call butterfly consists of:
- **Long 1 Call** at lower strike (K1)
- **Short 2 Calls** at middle strike (K2)
- **Long 1 Call** at upper strike (K3)

**Profit/Loss Profile:**
- Maximum Profit: (K2 - K1) - Net Cost (achieved at K2)
- Maximum Loss: Net Cost (occurs outside K1 to K3 range)
- Profit Zone: Between breakeven points

**When to Use:**
- Neutral market outlook
- Expect low volatility
- Want defined risk/reward

### Put Butterfly

A put butterfly is identical in structure but uses puts instead of calls:
- **Long 1 Put** at lower strike (K1)
- **Short 2 Puts** at middle strike (K2)
- **Long 1 Put** at upper strike (K3)

Same profit/loss characteristics as call butterfly, used when expecting puts to trade near K2.

## Key Concepts

### Strike Prices
- **K1 (Lower Strike):** You buy this option at the lower strike
- **K2 (Middle Strike):** You sell 2 options at the middle strike (typically = (K1+K3)/2)
- **K3 (Upper Strike):** You buy this option at the upper strike

### Premiums
- **C1:** Premium you pay for the K1 option
- **C2:** Premium you receive for each K2 option sold (so -2*C2 total)
- **C3:** Premium you pay for the K3 option
- **Net Cost:** C1 - 2*C2 + C3

### Breakeven Points
- **Lower Breakeven:** K1 + Net Cost
- **Upper Breakeven:** K3 - Net Cost
- Profit occurs between these two points

## File Structure

```
.
├── app.py                 # Streamlit application
├── options_lib.py        # Options library and calculations
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Dependencies

- **numpy** - Numerical computations
- **matplotlib** - Static plotting (alternative visualization)
- **streamlit** - Web application framework
- **plotly** - Interactive charts
- **scipy** - Scientific computing (Black-Scholes)
- **pandas** - Data manipulation

## Examples

### Example 1: Creating a Standard Butterfly

```python
from options_lib import ButterflySpread
import numpy as np

# Create a butterfly with K2 centered between K1 and K3
butterfly = ButterflySpread(K1=90, K2=100, K3=110, C1=11, C2=5.5, C3=2)

# Calculate P&L across range
spots = np.linspace(80, 120, 100)
pnl = butterfly.profit_loss(spots)
```

### Example 2: Using Black-Scholes

```python
from options_lib import black_scholes_call, black_scholes_put

# Calculate call price: S=100, K=100, T=0.25 years, r=2%, σ=20%
call_price = black_scholes_call(S=100, K=100, T=0.25, r=0.02, sigma=0.20)
print(f"Call Price: ${call_price:.2f}")
```

## Limitations & Disclaimers

- This is an **educational tool** for learning about options strategies
- Real-world pricing includes bid-ask spreads, transaction costs, and commissions not shown here
- Black-Scholes model assumes European-style options
- Market conditions and volatility are constantly changing
- Past performance does not guarantee future results
- **Always consult with a financial advisor before trading options**

## Future Enhancements

- [ ] Support for additional strategies (straddles, strangles, condors, etc.)
- [ ] Historical data integration for real options pricing
- [ ] Greeks calculation and visualization
- [ ] Greeks heatmaps over time
- [ ] Risk analysis (VaR, Sharpe ratio)
- [ ] Backtesting capabilities
- [ ] Export to PDF/CSV

## References

- Black, F., & Scholes, M. (1973). "The pricing of options and corporate liabilities"
- Hull, J. C. (2017). "Options, Futures, and Other Derivatives" (10th ed.)
- McMillan, L. G. (2002). "Options as a Strategic Investment"

## License

This project is provided as-is for educational purposes.

## Contact & Support

For questions or issues, please create an issue in the repository.

---

**Happy Trading! 🦋** (Disclaimer: For educational purposes only - not financial advice)
