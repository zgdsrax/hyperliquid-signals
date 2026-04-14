"""
MACD Indicator
Mỗi signal độc lập, không cộng chung với indicators khác
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class MACDSignal:
    """MACD Signal - Independent indicator signal"""
    coin: str
    timeframe: str
    signal_type: str  # MACD_BULLISH_CROSS, MACD_BEARISH_CROSS, MACD_DIVERGENCE
    macd_line: float
    signal_line: float
    histogram: float
    price: float
    candle_time: int
    message: str
    severity: str


class MACDCalculator:
    """Calculate MACD"""
    
    @staticmethod
    def calculate_ema(prices: List[float], period: int) -> List[float]:
        """Calculate Exponential Moving Average"""
        if len(prices) < period:
            return []
        
        ema = [sum(prices[:period]) / period]
        multiplier = 2 / (period + 1)
        
        for price in prices[period:]:
            ema.append((price - ema[-1]) * multiplier + ema[-1])
        
        return ema
    
    @staticmethod
    def calculate_macd(candles: List[Dict], 
                      fast_period: int = 12,
                      slow_period: int = 26,
                      signal_period: int = 9) -> Dict:
        """Calculate MACD values"""
        if len(candles) < slow_period + signal_period:
            return {}
        
        closes = [float(c.get("s", 0)) for c in candles]
        
        # Calculate EMAs
        fast_ema = MACDCalculator.calculate_ema(closes, fast_period)
        slow_ema = MACDCalculator.calculate_ema(closes, slow_period)
        
        # MACD line = Fast EMA - Slow EMA
        # Need to align since slow EMA starts later
        macd_values = []
        for i in range(len(slow_ema)):
            fast_idx = i + (len(fast_ema) - len(slow_ema))
            if fast_idx >= 0 and fast_idx < len(fast_ema):
                macd_values.append(fast_ema[fast_idx] - slow_ema[i])
        
        # Signal line = 9-period EMA of MACD
        if len(macd_values) < signal_period:
            return {}
        
        signal_values = MACDCalculator.calculate_ema(macd_values, signal_period)
        
        # Histogram = MACD - Signal
        result = []
        for i in range(len(signal_values)):
            macd_idx = i + (len(macd_values) - len(signal_values))
            if macd_idx >= 0 and macd_idx < len(macd_values):
                result.append({
                    "macd": macd_values[macd_idx],
                    "signal": signal_values[i],
                    "histogram": macd_values[macd_idx] - signal_values[i]
                })
        
        return result
    
    @staticmethod
    def check_signal(candles: List[Dict], coin: str, timeframe: str) -> Optional[MACDSignal]:
        """Check for MACD crossover signal"""
        macd_data = MACDCalculator.calculate_macd(candles)
        if len(macd_data) < 3:
            return None
        
        # Get last 3 values
        prev2 = macd_data[-3]
        prev1 = macd_data[-2]
        current = macd_data[-1]
        
        price = float(candles[-1].get("s", 0))
        candle_time = candles[-1].get("t", 0)
        
        # Check for bullish crossover (MACD crosses above signal)
        if prev2["macd"] < prev2["signal"] and prev1["macd"] >= prev1["signal"]:
            # Already crossed, check if it just happened
            return None
        
        # Check for bearish crossover (MACD crosses below signal)
        if prev2["macd"] > prev2["signal"] and prev1["macd"] <= prev1["signal"]:
            return None
        
        # More robust check: current vs previous
        if prev1["macd"] < prev1["signal"] and current["macd"] >= current["signal"]:
            severity = "HIGH" if abs(current["histogram"]) > abs(prev1["histogram"]) * 1.5 else "MEDIUM"
            return MACDSignal(
                coin=coin,
                timeframe=timeframe,
                signal_type="MACD_BULLISH_CROSS",
                macd_line=current["macd"],
                signal_line=current["signal"],
                histogram=current["histogram"],
                price=price,
                candle_time=candle_time,
                message=f"MACD crossed above signal (MACD: {current['macd']:.4f}, Signal: {current['signal']:.4f})",
                severity=severity
            )
        
        if prev1["macd"] > prev1["signal"] and current["macd"] <= current["signal"]:
            severity = "HIGH" if abs(current["histogram"]) > abs(prev1["histogram"]) * 1.5 else "MEDIUM"
            return MACDSignal(
                coin=coin,
                timeframe=timeframe,
                signal_type="MACD_BEARISH_CROSS",
                macd_line=current["macd"],
                signal_line=current["signal"],
                histogram=current["histogram"],
                price=price,
                candle_time=candle_time,
                message=f"MACD crossed below signal (MACD: {current['macd']:.4f}, Signal: {current['signal']:.4f})",
                severity=severity
            )
        
        return None


def analyze_multiple_coins(coins: List[str], client, timeframe: str = "1h") -> List[MACDSignal]:
    """Analyze MACD for multiple coins"""
    signals = []
    for coin in coins:
        candles = client.get_candles(coin, interval=timeframe, limit=100)
        if candles:
            signal = MACDCalculator.check_signal(candles, coin, timeframe)
            if signal:
                signals.append(signal)
    return signals


if __name__ == "__main__":
    print("MACD indicator module loaded")