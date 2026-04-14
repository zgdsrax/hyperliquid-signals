"""
ATR (Average True Range) Indicator
Mỗi signal độc lập, không cộng chung với indicators khác
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class ATRSignal:
    """ATR Volatility Signal"""
    coin: str
    timeframe: str
    signal_type: str  # ATR_VOLATILITY_SPIKE, ATR_VOLATILITY_DROP
    current_atr: float
    sma_atr: float
    atr_ratio: float
    price: float
    candle_time: int
    message: str
    severity: str


class ATRCalculator:
    """Calculate ATR (Average True Range)"""
    
    @staticmethod
    def calculate_true_range(high: float, low: float, prev_close: float) -> float:
        """Calculate True Range"""
        tr1 = high - low
        tr2 = abs(high - prev_close)
        tr3 = abs(low - prev_close)
        return max(tr1, tr2, tr3)
    
    @staticmethod
    def calculate(candles: List[Dict], period: int = 14) -> List[float]:
        """Calculate ATR values"""
        if len(candles) < period + 1:
            return []
        
        atr_values = []
        highs = [float(c.get("h", 0)) for c in candles]
        lows = [float(c.get("l", 0)) for c in candles]
        closes = [float(c.get("s", 0)) for c in candles]
        
        # First ATR = Simple average of first TR values
        tr_values = []
        for i in range(1, len(candles)):
            tr = ATRCalculator.calculate_true_range(highs[i], lows[i], closes[i-1])
            tr_values.append(tr)
        
        # First ATR
        first_atr = sum(tr_values[:period]) / period
        atr_values.append(first_atr)
        
        # Subsequent ATR values using smoothing
        for i in range(period, len(tr_values)):
            atr = (atr_values[-1] * (period - 1) + tr_values[i]) / period
            atr_values.append(atr)
        
        return atr_values
    
    @staticmethod
    def check_signal(candles: List[Dict], coin: str, timeframe: str,
                   period: int = 14, spike_threshold: float = 2.0) -> Optional[ATRSignal]:
        """Check for ATR volatility signals"""
        if len(candles) < period + 20:
            return None
        
        atr_values = ATRCalculator.calculate(candles, period)
        if not atr_values or len(atr_values) < 20:
            return None
        
        current_atr = atr_values[-1]
        sma_atr = sum(atr_values[-20:-1]) / 19  # 19 period SMA of ATR
        atr_ratio = current_atr / sma_atr if sma_atr > 0 else 0
        
        price = float(candles[-1].get("s", 0))
        candle_time = candles[-1].get("t", 0)
        
        # Check for volatility spike
        if atr_ratio >= spike_threshold:
            if atr_ratio >= 3:
                severity = "EXTREME"
            elif atr_ratio >= 2.5:
                severity = "HIGH"
            else:
                severity = "MEDIUM"
            
            return ATRSignal(
                coin=coin,
                timeframe=timeframe,
                signal_type="ATR_VOLATILITY_SPIKE",
                current_atr=current_atr,
                sma_atr=sma_atr,
                atr_ratio=atr_ratio,
                price=price,
                candle_time=candle_time,
                message=f"ATR spike: {atr_ratio:.1f}x average ({current_atr:.4f} vs avg {sma_atr:.4f})",
                severity=severity
            )
        
        return None


if __name__ == "__main__":
    print("ATR indicator loaded")