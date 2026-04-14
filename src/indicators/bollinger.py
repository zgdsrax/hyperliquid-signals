"""
Bollinger Bands Indicator
Mỗi signal độc lập, không cộng chung với indicators khác
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class BBSignal:
    """Bollinger Bands Signal"""
    coin: str
    timeframe: str
    signal_type: str  # BB_UPPER_BREAK, BB_LOWER_BREAK, BB_SQUEEZE
    upper_band: float
    middle_band: float
    lower_band: float
    price: float
    position: float  # % position between bands
    candle_time: int
    message: str
    severity: str


class BollingerCalculator:
    """Calculate Bollinger Bands"""
    
    @staticmethod
    def calculate(candles: List[Dict], period: int = 20, std_dev: float = 2.0) -> Dict:
        """Calculate Bollinger Bands"""
        if len(candles) < period:
            return {}
        
        closes = [float(c.get("s", 0)) for c in candles]
        
        # Calculate SMA
        sma = sum(closes[-period:]) / period
        
        # Calculate standard deviation
        variance = sum((c - sma) ** 2 for c in closes[-period:]) / period
        std = variance ** 0.5
        
        upper = sma + (std_dev * std)
        lower = sma - (std_dev * std)
        
        return {
            "upper": upper,
            "middle": sma,
            "lower": lower,
            "std": std
        }
    
    @staticmethod
    def check_signal(candles: List[Dict], coin: str, timeframe: str,
                   period: int = 20, std_dev: float = 2.0) -> Optional[BBSignal]:
        """Check for Bollinger Bands signals"""
        if len(candles) < period + 1:
            return None
        
        bb = BollingerCalculator.calculate(candles, period, std_dev)
        if not bb:
            return None
        
        price = float(candles[-1].get("s", 0))
        candle_time = candles[-1].get("t", 0)
        
        # Calculate bandwidth for squeeze detection
        bandwidth = (bb["upper"] - bb["lower"]) / bb["middle"] * 100
        
        # Check for upper band break
        if price > bb["upper"]:
            return BBSignal(
                coin=coin,
                timeframe=timeframe,
                signal_type="BB_UPPER_BREAK",
                upper_band=bb["upper"],
                middle_band=bb["middle"],
                lower_band=bb["lower"],
                price=price,
                position=100 + ((price - bb["upper"]) / bb["upper"] * 100),
                candle_time=candle_time,
                message=f"Price ${price:.2f} broke above upper band ${bb['upper']:.2f}",
                severity="HIGH"
            )
        
        # Check for lower band break
        if price < bb["lower"]:
            return BBSignal(
                coin=coin,
                timeframe=timeframe,
                signal_type="BB_LOWER_BREAK",
                upper_band=bb["upper"],
                middle_band=bb["middle"],
                lower_band=bb["lower"],
                price=price,
                position=-100 + ((price - bb["lower"]) / bb["lower"] * 100),
                candle_time=candle_time,
                message=f"Price ${price:.2f} broke below lower band ${bb['lower']:.2f}",
                severity="HIGH"
            )
        
        return None


if __name__ == "__main__":
    print("Bollinger Bands indicator loaded")