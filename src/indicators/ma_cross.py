"""
MA Cross Indicator
Mỗi signal độc lập, không cộng chung với indicators khác
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class MASignal:
    """MA Cross Signal"""
    coin: str
    timeframe: str
    signal_type: str  # MA_BULLISH, MA_BEARISH
    fast_ma: float
    slow_ma: float
    price: float
    candle_time: int
    message: str
    severity: str


class MACalculator:
    """Calculate Moving Averages and detect crossovers"""
    
    @staticmethod
    def calculate_sma(prices: List[float], period: int) -> List[float]:
        """Simple Moving Average"""
        if len(prices) < period:
            return []
        
        sma = []
        for i in range(period - 1, len(prices)):
            sma.append(sum(prices[i - period + 1:i + 1]) / period)
        return sma
    
    @staticmethod
    def calculate_ema(prices: List[float], period: int) -> List[float]:
        """Exponential Moving Average"""
        if len(prices) < period:
            return []
        
        multiplier = 2 / (period + 1)
        ema = [sum(prices[:period]) / period]
        
        for price in prices[period:]:
            ema.append((price - ema[-1]) * multiplier + ema[-1])
        return ema
    
    @staticmethod
    def check_signal(candles: List[Dict], coin: str, timeframe: str,
                    fast_periods: List[int] = [9, 20],
                    slow_periods: List[int] = [50, 200]) -> Optional[MASignal]:
        """Check for MA crossover signals"""
        if len(candles) < max(slow_periods) + 2:
            return None
        
        closes = [float(c.get("s", 0)) for c in candles]
        price = closes[-1]
        candle_time = candles[-1].get("t", 0)
        
        # Check multiple MA pairs
        for fast in fast_periods:
            for slow in slow_periods:
                if len(closes) < slow + 2:
                    continue
                
                fast_ma = MACalculator.calculate_sma(closes, fast)
                slow_ma = MACalculator.calculate_sma(closes, slow)
                
                if len(fast_ma) < 2 or len(slow_ma) < 2:
                    continue
                
                # Align arrays
                offset = len(fast_ma) - len(slow_ma)
                if offset < 0:
                    continue
                
                prev_fast = fast_ma[-2]
                prev_slow = slow_ma[-1]
                curr_fast = fast_ma[-1]
                curr_slow = slow_ma[-1]
                
                # Bullish crossover: fast MA crosses above slow MA
                if prev_fast <= prev_slow and curr_fast > curr_slow:
                    spread = (curr_fast - curr_slow) / curr_slow * 100
                    severity = "HIGH" if spread > 1 else "MEDIUM"
                    return MASignal(
                        coin=coin,
                        timeframe=timeframe,
                        signal_type="MA_BULLISH",
                        fast_ma=curr_fast,
                        slow_ma=curr_slow,
                        price=price,
                        candle_time=candle_time,
                        message=f"MA{fast} crossed above MA{slow} (MA{fast}: {curr_fast:.2f}, MA{slow}: {curr_slow:.2f})",
                        severity=severity
                    )
                
                # Bearish crossover: fast MA crosses below slow MA
                if prev_fast >= prev_slow and curr_fast < curr_slow:
                    spread = (curr_slow - curr_fast) / curr_slow * 100
                    severity = "HIGH" if spread > 1 else "MEDIUM"
                    return MASignal(
                        coin=coin,
                        timeframe=timeframe,
                        signal_type="MA_BEARISH",
                        fast_ma=curr_fast,
                        slow_ma=curr_slow,
                        price=price,
                        candle_time=candle_time,
                        message=f"MA{fast} crossed below MA{slow} (MA{fast}: {curr_fast:.2f}, MA{slow}: {curr_slow:.2f})",
                        severity=severity
                    )
        
        return None


if __name__ == "__main__":
    print("MA Cross indicator loaded")