"""
Volume Indicator
Mỗi signal độc lập, không cộng chung với indicators khác
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class VolumeSignal:
    """Volume Signal - Independent indicator signal"""
    coin: str
    timeframe: str
    signal_type: str  # VOLUME_SPIKE, VOLUME_DUMP, VOLUME_NORMAL
    current_volume: float
    average_volume: float
    volume_ratio: float  # current / average
    price: float
    candle_time: int
    message: str
    severity: str  # LOW, MEDIUM, HIGH, EXTREME


class VolumeAnalyzer:
    """Analyze volume patterns"""
    
    @staticmethod
    def calculate_avg_volume(candles: List[Dict], lookback: int = 20) -> float:
        """Calculate average volume over lookback period"""
        if len(candles) < lookback:
            lookback = len(candles)
        
        if lookback == 0:
            return 0
        
        total_volume = sum(float(c.get("v", 0)) for c in candles[-lookback:])
        return total_volume / lookback
    
    @staticmethod
    def calculate_volume_ratio(candles: List[Dict], lookback: int = 20) -> float:
        """Calculate current volume vs average volume ratio"""
        if len(candles) < 2:
            return 1.0
        
        avg_volume = VolumeAnalyzer.calculate_avg_volume(candles[:-1], lookback)
        current_volume = float(candles[-1].get("v", 0))
        
        if avg_volume == 0:
            return 1.0
        
        return current_volume / avg_volume
    
    @staticmethod
    def check_signal(candles: List[Dict], coin: str, timeframe: str,
                     spike_threshold: float = 3.0,  # 3x average
                     dump_threshold: float = 0.3,    # 0.3x average (30%)
                     lookback: int = 20) -> Optional[VolumeSignal]:
        """
        Check for volume signal
        
        Returns VolumeSignal if spike/dump detected, None otherwise
        """
        if len(candles) < lookback + 1:
            return None
        
        current_volume = float(candles[-1].get("v", 0))
        avg_volume = VolumeAnalyzer.calculate_avg_volume(candles[:-1], lookback)
        volume_ratio = current_volume / avg_volume if avg_volume > 0 else 0
        price = float(candles[-1].get("s", 0))
        candle_time = candles[-1].get("t", 0)
        
        # Check for spike
        if volume_ratio >= spike_threshold:
            if volume_ratio >= 5:
                severity = "EXTREME"
            elif volume_ratio >= 4:
                severity = "HIGH"
            elif volume_ratio >= 3:
                severity = "MEDIUM"
            else:
                severity = "LOW"
            
            return VolumeSignal(
                coin=coin,
                timeframe=timeframe,
                signal_type="VOLUME_SPIKE",
                current_volume=current_volume,
                average_volume=avg_volume,
                volume_ratio=volume_ratio,
                price=price,
                candle_time=candle_time,
                message=f"Volume {volume_ratio:.1f}x average ({current_volume:.0f} vs avg {avg_volume:.0f})",
                severity=severity
            )
        
        # Check for dump
        if volume_ratio <= dump_threshold:
            if volume_ratio <= 0.1:
                severity = "EXTREME"
            elif volume_ratio <= 0.2:
                severity = "HIGH"
            elif volume_ratio <= 0.3:
                severity = "MEDIUM"
            else:
                severity = "LOW"
            
            return VolumeSignal(
                coin=coin,
                timeframe=timeframe,
                signal_type="VOLUME_DUMP",
                current_volume=current_volume,
                average_volume=avg_volume,
                volume_ratio=volume_ratio,
                price=price,
                candle_time=candle_time,
                message=f"Volume {volume_ratio:.1f}x average ({current_volume:.0f} vs avg {avg_volume:.0f})",
                severity=severity
            )
        
        return None


def analyze_multiple_coins(coins: List[str], client, timeframe: str = "1h") -> List[VolumeSignal]:
    """Analyze volume for multiple coins"""
    signals = []
    
    for coin in coins:
        candles = client.get_candles(coin, interval=timeframe, limit=50)
        if candles:
            signal = VolumeAnalyzer.check_signal(candles, coin, timeframe)
            if signal:
                signals.append(signal)
    
    return signals


def format_signal_message(signal: VolumeSignal) -> str:
    """Format volume signal for Telegram/Discord"""
    emoji = "📈" if signal.signal_type == "VOLUME_SPIKE" else "📉"
    return f"""{emoji} <b>VOLUME SIGNAL</b>

<b>Coin:</b> {signal.coin}
<b>Timeframe:</b> {signal.timeframe}
<b>Signal:</b> {signal.signal_type}
<b>Volume Ratio:</b> {signal.volume_ratio:.1f}x
<b>Current Volume:</b> {signal.current_volume:.0f}
<b>Avg Volume:</b> {signal.average_volume:.0f}
<b>Price:</b> ${signal.price:.4f}
<b>Severity:</b> {signal.severity}
<b>Message:</b> {signal.message}

⏰ {signal.candle_time}"""


if __name__ == "__main__":
    # Quick test
    print("Volume indicator module loaded")