"""
Price Change Indicator
Mỗi signal độc lập, không cộng chung với indicators khác
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class PriceChangeSignal:
    """Price Change Signal"""
    coin: str
    timeframe: str
    signal_type: str  # PRICE_PUMP, PRICE_DUMP, PRICE_STABLE
    change_pct: float
    current_price: float
    previous_price: float
    candle_time: int
    message: str
    severity: str


class PriceChangeAnalyzer:
    """Analyze price changes"""
    
    @staticmethod
    def check_signal(candles: List[Dict], coin: str, timeframe: str,
                    pump_threshold: float = 10.0,   # 10% pump
                    dump_threshold: float = -10.0,  # -10% dump
                    lookback: int = 24) -> Optional[PriceChangeSignal]:
        """Check for significant price changes"""
        if len(candles) < lookback + 1:
            return None
        
        current_price = float(candles[-1].get("s", 0))
        previous_price = float(candles[-lookback].get("s", 0))
        candle_time = candles[-1].get("t", 0)
        
        if previous_price == 0:
            return None
        
        change_pct = ((current_price - previous_price) / previous_price) * 100
        
        # Check for pump
        if change_pct >= pump_threshold:
            if change_pct >= 30:
                severity = "EXTREME"
            elif change_pct >= 20:
                severity = "HIGH"
            else:
                severity = "MEDIUM"
            
            return PriceChangeSignal(
                coin=coin,
                timeframe=timeframe,
                signal_type="PRICE_PUMP",
                change_pct=change_pct,
                current_price=current_price,
                previous_price=previous_price,
                candle_time=candle_time,
                message=f"Price pumped +{change_pct:.1f}% in {lookback}h (${previous_price:.2f} -> ${current_price:.2f})",
                severity=severity
            )
        
        # Check for dump
        if change_pct <= dump_threshold:
            if change_pct <= -30:
                severity = "EXTREME"
            elif change_pct <= -20:
                severity = "HIGH"
            else:
                severity = "MEDIUM"
            
            return PriceChangeSignal(
                coin=coin,
                timeframe=timeframe,
                signal_type="PRICE_DUMP",
                change_pct=change_pct,
                current_price=current_price,
                previous_price=previous_price,
                candle_time=candle_time,
                message=f"Price dumped {change_pct:.1f}% in {lookback}h (${previous_price:.2f} -> ${current_price:.2f})",
                severity=severity
            )
        
        return None


def analyze_multiple_coins(coins: List[str], client, timeframe: str = "1h") -> List[PriceChangeSignal]:
    """Analyze price changes for multiple coins"""
    signals = []
    for coin in coins:
        candles = client.get_candles(coin, interval=timeframe, limit=50)
        if candles:
            signal = PriceChangeAnalyzer.check_signal(candles, coin, timeframe)
            if signal:
                signals.append(signal)
    return signals


if __name__ == "__main__":
    print("Price Change indicator loaded")