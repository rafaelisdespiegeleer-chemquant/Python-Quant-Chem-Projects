"""
Options library for calculating payoffs and Greeks
"""
import numpy as np
from scipy.stats import norm


class ButterflySpread:
    """
    Butterfly spread option strategy.
    
    A butterfly spread consists of:
    - Long 1 call at strike K1 (lower strike)
    - Short 2 calls at strike K2 (middle strike)
    - Long 1 call at strike K3 (upper strike)
    
    Or the equivalent with puts.
    """
    
    def __init__(self, K1, K2, K3, option_type="call", C1=0, C2=0, C3=0):
        """
        Initialize butterfly spread.
        
        Parameters:
        -----------
        K1 : float
            Lower strike price
        K2 : float
            Middle strike price (typically K1 + K3) / 2
        K3 : float
            Upper strike price
        option_type : str
            "call" or "put"
        C1 : float
            Premium paid for long position at K1
        C2 : float
            Premium received for short positions at K2
        C3 : float
            Premium paid for long position at K3
        """
        self.K1 = K1
        self.K2 = K2
        self.K3 = K3
        self.option_type = option_type.lower()
        self.C1 = C1
        self.C2 = C2
        self.C3 = C3
        
        # Net cost of the spread
        self.net_cost = C1 - 2 * C2 + C3
    
    def intrinsic_value(self, S):
        """
        Calculate intrinsic value of individual options at price S.
        
        Parameters:
        -----------
        S : float or array
            Spot price(s)
        
        Returns:
        --------
        dict : Dictionary with intrinsic values for each leg
        """
        S = np.asarray(S)
        
        if self.option_type == "call":
            IV1 = np.maximum(S - self.K1, 0)
            IV2 = np.maximum(S - self.K2, 0)
            IV3 = np.maximum(S - self.K3, 0)
        else:  # put
            IV1 = np.maximum(self.K1 - S, 0)
            IV2 = np.maximum(self.K2 - S, 0)
            IV3 = np.maximum(self.K3 - S, 0)
        
        return {
            'leg1': IV1,
            'leg2': IV2,
            'leg3': IV3
        }
    
    def payoff(self, S):
        """
        Calculate payoff of the butterfly spread at expiration.
        
        Parameters:
        -----------
        S : float or array
            Spot price(s)
        
        Returns:
        --------
        array : Payoff at expiration
        """
        IV = self.intrinsic_value(S)
        
        # Long K1, Short 2xK2, Long K3
        payoff = IV['leg1'] - 2 * IV['leg2'] + IV['leg3']
        
        return payoff
    
    def profit_loss(self, S):
        """
        Calculate profit/loss of the butterfly spread.
        
        Parameters:
        -----------
        S : float or array
            Spot price(s)
        
        Returns:
        --------
        array : P&L = Payoff - Net Cost
        """
        return self.payoff(S) - self.net_cost
    
    def get_statistics(self):
        """
        Calculate key statistics of the butterfly spread.
        
        Returns:
        --------
        dict : Dictionary with key metrics
        """
        # Maximum profit
        max_profit = (self.K2 - self.K1) - self.net_cost
        
        # Maximum loss
        max_loss = -self.net_cost
        
        # Breakeven points
        be1 = self.K1 + self.net_cost
        be2 = self.K3 - self.net_cost
        
        # Width of the butterfly
        width = self.K3 - self.K1
        
        return {
            'max_profit': max_profit,
            'max_loss': max_loss,
            'breakeven_lower': be1,
            'breakeven_upper': be2,
            'profit_zone_lower': self.K1 + self.net_cost,
            'profit_zone_upper': self.K3 - self.net_cost,
            'width': width,
            'net_cost': self.net_cost
        }


def black_scholes_call(S, K, T, r, sigma):
    """
    Black-Scholes call option price.
    
    Parameters:
    -----------
    S : float
        Current stock price
    K : float
        Strike price
    T : float
        Time to expiration (in years)
    r : float
        Risk-free rate
    sigma : float
        Volatility (annualized)
    
    Returns:
    --------
    float : Call option price
    """
    if T <= 0:
        return max(S - K, 0)
    
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    call_price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    
    return call_price


def black_scholes_put(S, K, T, r, sigma):
    """
    Black-Scholes put option price.
    
    Parameters:
    -----------
    S : float
        Current stock price
    K : float
        Strike price
    T : float
        Time to expiration (in years)
    r : float
        Risk-free rate
    sigma : float
        Volatility (annualized)
    
    Returns:
    --------
    float : Put option price
    """
    if T <= 0:
        return max(K - S, 0)
    
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    put_price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    
    return put_price


def calculate_option_greeks(S, K, T, r, sigma, option_type="call"):
    """
    Calculate option Greeks.
    
    Parameters:
    -----------
    S : float
        Current stock price
    K : float
        Strike price
    T : float
        Time to expiration (in years)
    r : float
        Risk-free rate
    sigma : float
        Volatility (annualized)
    option_type : str
        "call" or "put"
    
    Returns:
    --------
    dict : Dictionary with Greeks (delta, gamma, vega, theta, rho)
    """
    if T <= 0:
        return {'delta': 0, 'gamma': 0, 'vega': 0, 'theta': 0, 'rho': 0}
    
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    if option_type == "call":
        delta = norm.cdf(d1)
    else:
        delta = norm.cdf(d1) - 1
    
    gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))
    vega = S * norm.pdf(d1) * np.sqrt(T) / 100  # Per 1% change in volatility
    theta = (-S * norm.pdf(d1) * sigma / (2 * np.sqrt(T)) - 
             r * K * np.exp(-r * T) * norm.cdf(d2)) / 365  # Per day
    
    if option_type == "call":
        rho = K * T * np.exp(-r * T) * norm.cdf(d2) / 100  # Per 1% change in rate
    else:
        rho = -K * T * np.exp(-r * T) * norm.cdf(-d2) / 100
    
    return {
        'delta': delta,
        'gamma': gamma,
        'vega': vega,
        'theta': theta,
        'rho': rho
    }
