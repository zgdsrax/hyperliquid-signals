"""
RSI (Relative Strength Index) Indicator
Mỗi signal độc lập, không cộng chung với indicators khác
"""

from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class RSISignal:
    """RSI Signal - Independent indicator signal"""
    coin: str
    timeframe: str
    signal_type: str  # RSI_OVERBOUGHT, RSI_OVERSOLD, RSI_NEUTRAL
    rsi_value: float
    price: float
    candle_time: int
    message: str
    severity: str  # LOW, MEDIUM, HIGH, EXTREME


class RSICalculator:
    """Calculate RSI for a given candle series"""
    
    @staticmethod
    def calculate(candles: List[Dict], period: int = 14) -> List[float]:
        """
        Calculate RSI values
        
        Args:
            candles: List of candles with 's' (close) prices
            period: RSI period (default 14)
        
        Returns:
            List of RSI values
        """
        if len(candles) < period + 1:
            return []
        
        closes = [float(c.get("s", 0)) for c in candles]
        rsi_values = []
        
        # Calculate price changes
        gains = []
        losses = []
        for i in range(1, len(closes)):
            change = closes[i] - closes[i-1]
            gains.append(max(change, 0))
            losses.append(max(-change, 0))
        
        # First average
        avg_gain = sum(gains[:period]) / period
        avg_loss = sum(losses[:period]) / period
        
        # Calculate first RSI
        if avg_loss == 0:
            rsi_values.append(100)
        else:
            rs = avg_gain / avg_loss
            rsi_values.append(100 - (100 / (1 + rs)))
        
        # Calculate subsequent RSI values using smoothed averages
        for i in range(period, len(gains)):
            avg_gain = (avg_gain * (period - 1) + gains[i]) / period
            avg_loss = (avg_loss * (period - 1) + losses[i]) / period
            
            if avg_loss == 0:
                rsi_values.append(100)
            else:
                rs = avg_gain / avg_loss
                rsi_values.append(100 - (100 / (1 + rs)))
        
        return rsi_values
    
    @staticmethod
    def get_latest_rsi(candles: List[Dict], period: int = 14) -> Optional[float]:
        """Get only the latest RSI value"""
        rsi_values = RSICalculator.calculate(candles, period)
        return rsi_values[-1] if rsi_values else None
    
    @staticmethod
    def check_signal(candles: List[Dict], coin: str, timeframe: str, 
                     period: int = 14,
                     overbought_threshold: float = 70,
                     oversold_threshold: float = 30) -> Optional[RSISignal]:
        """
        Check for RSI signal
        
        Returns RSISignal if overbought/oversold, None otherwise
        """
        rsi_values = RSICalculator.calculate(candles, period)
        if not rsi_values:
            return None
        
        rsi = rsi_values[-1]
        price = float(candles[-1].get("s", 0))
        candle_time = candles[-1].get("t", 0)
        
        # Determine signal type
        if rsi >= overbought_threshold:
            signal_type = "RSI_OVERBOUGHT"
            # Severity based on how extreme
            if rsi >= 90:
                severity = "EXTREME"
            elif rsi >= 80:
                severity = "HIGH"
            else:
                severity = "MEDIUM"
            message = f"RSI at {rsi:.1f} - Overbought zone"
            
        elif rsi <= oversold_threshold:
            signal_type = "RSI_OVERSOLD"
            if rsi <= 10:
                severity = "EXTREME"
            elif rsi <= 20:
                severity = "HIGH"
            else:
                severity = "MEDIUM"
            message = f"RSI at {rsi:.1f} - Oversold zone"
            
        else:
            # No signal in neutral zone
            return None
        
        return RSISignal(
            coin=coin,
            timeframe=timeframe,
            signal_type=signal_type,
            rsi_value=rsi,
            price=price,
            candle_time=candle_time,
            message=message,
            severity=severity
        )


def analyze_multiple_coins(coins: List[str], client, timeframe: str = "1h") -> List[RSISignal]:
    """
    Analyze RSI for multiple coins
    
    Returns list of RSISignals (only from coins with signals)
    """
    signals = []
    
    for coin in coins:
        candles = client.get_candles(coin, interval=timeframe, limit=50)
        if candles:
            signal = RSICalculator.check_signal(candles, coin, timeframe)
            if signal:
                signals.append(signal)
    
    return signals


def format_signal_message(signal: RSISignal) -> str:
    """Format RSI signal for Telegram/Discord"""
    emoji = "🔴" if signal.signal_type == "RSI_OVERBOUGHT" else "🟢"
    return f"""{emoji} <b>RSI SIGNAL</b>

<b>Coin:</b> {signal.coin}
<b>Timeframe:</b> {signal.timeframe}
<b>Signal:</b> {signal.signal_type}
<b>RSI Value:</b> {signal.rsi_value:.1f}
<b>Price:</b> ${signal.price:.4f}
<b>Severity:</b> {signal.severity}
<b>Message:</b> {signal.message}

⏰ {signal.candle_time}"""


def test_rsi_indicator():
    """Test RSI indicator"""
    import sys
    sys.path.insert(0, str(__file__).replace("rsi.py", ""))
    
    from api.hyperliquid import HyperliquidClient
    
    client = HyperliquidClient()
    coins = ["BTC", "ETH", "SOL", "HYPE"]
    
    print("=== RSI Analysis ===")
    signals = analyze_multiple_coins(coins, client, timeframe="1h")
    
    if signals:
        for s in signals:
            print(f"\n{s.coin} {s.timeframe}:")
            print(f"  Signal: {s.signal_type}")
            print(f"  RSI: {s.rsi_value:.1f}")
            print(f"  Price: ${s.price}")
            print(f"  Severity: {s.severity}")
    else:
        print("No RSI signals detected")


if __name__ == "__main__":
    test_rsi_indicator()