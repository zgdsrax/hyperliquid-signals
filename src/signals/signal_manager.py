"""
Signal Manager - Quản lý và dispatch signals độc lập
"""

from typing import List, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class Signal:
    """Base Signal class - mỗi indicator tạo signal riêng"""
    indicator_name: str  # RSI, VOLUME, MACD, etc.
    coin: str
    timeframe: str
    signal_type: str
    value: float  # Main value (RSI, volume ratio, etc.)
    price: float
    candle_time: int
    message: str
    severity: str  # LOW, MEDIUM, HIGH, EXTREME
    raw_data: Dict = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "indicator": self.indicator_name,
            "coin": self.coin,
            "timeframe": self.timeframe,
            "signal_type": self.signal_type,
            "value": self.value,
            "price": self.price,
            "candle_time": self.candle_time,
            "message": self.message,
            "severity": self.severity
        }
    
    def to_telegram_message(self) -> str:
        """Format signal for Telegram"""
        emoji_map = {
            "RSI_OVERBOUGHT": "🔴",
            "RSI_OVERSOLD": "🟢",
            "VOLUME_SPIKE": "📈",
            "VOLUME_DUMP": "📉",
            "MACD_BULLISH_CROSS": "🟢",
            "MACD_BEARISH_CROSS": "🔴",
            "MA_BULLISH": "🟢",
            "MA_BEARISH": "🔴",
            "BB_UPPER_BREAK": "📈",
            "BB_LOWER_BREAK": "📉",
            "ATR_VOLATILITY_SPIKE": "⚡",
            "FUNDING_HIGH": "💰",
            "FUNDING_NEGATIVE": "💸",
            "OI_SPIKE": "📊",
            "OI_DUMP": "📉",
            "PRICE_PUMP": "🚀",
            "PRICE_DUMP": "📉"
        }
        
        emoji = emoji_map.get(self.signal_type, "📊")
        
        return f"""{emoji} <b>{self.indicator_name} SIGNAL</b>

<b>Coin:</b> {self.coin}
<b>Timeframe:</b> {self.timeframe}
<b>Signal:</b> {self.signal_type}
<b>Value:</b> {self.value:.4f}
<b>Price:</b> ${self.price:.4f}
<b>Severity:</b> {self.severity}
<b>Message:</b> {self.message}

⏰ {datetime.fromtimestamp(self.candle_time / 1000).strftime('%Y-%m-%d %H:%M') if self.candle_time else 'N/A'}"""


class SignalManager:
    """Quản lý tất cả signals từ các indicators"""
    
    def __init__(self):
        self.signals: List[Signal] = []
        self.signal_history: List[Signal] = []  # Keep history for cooldown
        self.alert_cooldown: Dict[str, int] = {}  # coin:indicator -> last_alert_time
    
    def add_signal(self, signal: Signal):
        """Add a signal to the manager"""
        # Check cooldown (don't spam same signal for same coin)
        key = f"{signal.coin}:{signal.indicator_name}"
        last_alert = self.alert_cooldown.get(key, 0)
        
        # Cooldown: 5 minutes (300 seconds)
        if time.time() - last_alert < 300:
            print(f"Cooldown: skipping {signal.coin} {signal.indicator_name}")
            return
        
        self.signals.append(signal)
        self.alert_cooldown[key] = int(time.time())
    
    def add_signals(self, signals: List[Signal]):
        """Add multiple signals"""
        for signal in signals:
            self.add_signal(signal)
    
    def get_signals_by_indicator(self, indicator: str) -> List[Signal]:
        """Get all signals from a specific indicator"""
        return [s for s in self.signals if s.indicator_name == indicator]
    
    def get_signals_by_coin(self, coin: str) -> List[Signal]:
        """Get all signals for a specific coin"""
        return [s for s in self.signals if s.coin == coin]
    
    def get_high_severity_signals(self) -> List[Signal]:
        """Get only HIGH and EXTREME severity signals"""
        return [s for s in self.signals if s.severity in ["HIGH", "EXTREME"]]
    
    def clear_signals(self):
        """Clear current signals for next scan"""
        self.signals = []
    
    def export_signals(self) -> str:
        """Export signals to JSON"""
        return json.dumps([s.to_dict() for s in self.signals], indent=2)


import time


def test_signal_manager():
    """Test signal manager"""
    manager = SignalManager()
    
    # Create test signals
    test_signal = Signal(
        indicator_name="RSI",
        coin="BTC",
        timeframe="1h",
        signal_type="RSI_OVERBOUGHT",
        value=75.5,
        price=74000,
        candle_time=int(time.time() * 1000),
        message="RSI at 75.5 - Overbought zone",
        severity="MEDIUM"
    )
    
    manager.add_signal(test_signal)
    print(f"Signals count: {len(manager.signals)}")
    print(f"Latest signal: {manager.signals[0].to_telegram_message()}")


if __name__ == "__main__":
    test_signal_manager()