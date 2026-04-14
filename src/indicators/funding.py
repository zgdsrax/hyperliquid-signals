"""
Funding Rate Indicator
Mỗi signal độc lập, không cộng chung với indicators khác

Hyperliquid funding rates are in candles data (if available) or via separate endpoint
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class FundingSignal:
    """Funding Rate Signal"""
    coin: str
    timeframe: str
    signal_type: str  # FUNDING_HIGH, FUNDING_NEGATIVE, FUNDING_NEUTRAL
    funding_rate: float  # As decimal (0.0001 = 0.01%)
    price: float
    candle_time: int
    message: str
    severity: str


class FundingAnalyzer:
    """Analyze funding rates"""
    
    HIGH_THRESHOLD = 0.001  # 0.1% per funding period
    NEGATIVE_THRESHOLD = -0.001  # -0.1%
    
    # Note: Hyperliquid doesn't expose real-time funding via /info endpoint
    # This would need to be derived from trades or use external data
    # Placeholder for when exchange provides this data
    
    @staticmethod
    def check_signal_from_candles(candles: List[Dict], coin: str, timeframe: str) -> Optional[FundingSignal]:
        """
        Check for funding signals from available data
        Note: This is a placeholder - actual funding data requires external source
        """
        if len(candles) < 2:
            return None
        
        # Funding rate indicator (simulated based on volume/price divergence)
        # In production, this would be actual funding rate from exchange
        return None
    
    @staticmethod
    def format_funding_alert(coin: str, funding_rate: float, price: float, 
                            timeframe: str = "1h") -> FundingSignal:
        """Create funding signal from known funding rate"""
        candle_time = int(time.time() * 1000)
        
        if funding_rate > FundingAnalyzer.HIGH_THRESHOLD:
            signal_type = "FUNDING_HIGH"
            severity = "HIGH" if funding_rate > 0.005 else "MEDIUM"
            message = f"High funding rate: {funding_rate*100:.4f}% (makers paying)"
        elif funding_rate < FundingAnalyzer.NEGATIVE_THRESHOLD:
            signal_type = "FUNDING_NEGATIVE"
            severity = "HIGH" if funding_rate < -0.005 else "MEDIUM"
            message = f"Negative funding rate: {funding_rate*100:.4f}% (longs paying)"
        else:
            signal_type = "FUNDING_NEUTRAL"
            severity = "LOW"
            message = f"Neutral funding rate: {funding_rate*100:.4f}%"
        
        return FundingSignal(
            coin=coin,
            timeframe=timeframe,
            signal_type=signal_type,
            funding_rate=funding_rate,
            price=price,
            candle_time=candle_time,
            message=message,
            severity=severity
        )


if __name__ == "__main__":
    print("Funding Rate indicator loaded")