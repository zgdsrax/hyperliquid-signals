"""
Open Interest Indicator
Mỗi signal độc lập, không cộng chung với indicators khác
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class OISignal:
    """Open Interest Signal"""
    coin: str
    timeframe: str
    signal_type: str  # OI_SPIKE, OI_DUMP
    current_oi: float
    previous_oi: float
    oi_change_pct: float
    price: float
    candle_time: int
    message: str
    severity: str


class OIAnalyzer:
    """Analyze Open Interest changes"""
    
    @staticmethod
    def estimate_oi_from_candles(candles: List[Dict]) -> List[float]:
        """
        Estimate OI from candle data
        Note: True OI requires exchange API. This is volume-based approximation.
        """
        if len(candles) < 2:
            return []
        
        # OI estimation based on trading volume
        # This is a rough approximation - actual OI from exchange would be more accurate
        volumes = [float(c.get("v", 0)) for c in candles]
        
        # Estimate OI as cumulative volume (not accurate but gives relative changes)
        estimated_oi = []
        for i, v in enumerate(volumes):
            if i == 0:
                estimated_oi.append(v)
            else:
                # Weighted average with previous OI
                estimated_oi.append(estimated_oi[-1] * 0.7 + v * 0.3)
        
        return estimated_oi
    
    @staticmethod
    def check_signal(candles: List[Dict], coin: str, timeframe: str,
                   change_threshold: float = 20) -> Optional[OISignal]:
        """Check for OI change signals"""
        if len(candles) < 20:
            return None
        
        oi_values = OIAnalyzer.estimate_oi_from_candles(candles)
        if len(oi_values) < 20:
            return None
        
        current_oi = oi_values[-1]
        previous_oi = sum(oi_values[-5:-1]) / 4  # Average of last 4 periods
        
        if previous_oi == 0:
            return None
        
        oi_change = ((current_oi - previous_oi) / previous_oi) * 100
        
        price = float(candles[-1].get("s", 0))
        candle_time = candles[-1].get("t", 0)
        
        # Check for OI spike
        if oi_change >= change_threshold:
            if oi_change >= 50:
                severity = "EXTREME"
            elif oi_change >= 30:
                severity = "HIGH"
            else:
                severity = "MEDIUM"
            
            return OISignal(
                coin=coin,
                timeframe=timeframe,
                signal_type="OI_SPIKE",
                current_oi=current_oi,
                previous_oi=previous_oi,
                oi_change_pct=oi_change,
                price=price,
                candle_time=candle_time,
                message=f"OI spike: +{oi_change:.1f}% (OI increased significantly)",
                severity=severity
            )
        
        # Check for OI dump
        if oi_change <= -change_threshold:
            if oi_change <= -50:
                severity = "EXTREME"
            elif oi_change <= -30:
                severity = "HIGH"
            else:
                severity = "MEDIUM"
            
            return OISignal(
                coin=coin,
                timeframe=timeframe,
                signal_type="OI_DUMP",
                current_oi=current_oi,
                previous_oi=previous_oi,
                oi_change_pct=oi_change,
                price=price,
                candle_time=candle_time,
                message=f"OI dump: {oi_change:.1f}% (OI decreased significantly)",
                severity=severity
            )
        
        return None


if __name__ == "__main__":
    print("Open Interest indicator loaded")