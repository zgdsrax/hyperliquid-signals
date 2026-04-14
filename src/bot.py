"""
Hyperliquid Signals Bot
Chạy tất cả indicators độc lập và gửi signal riêng biệt cho Telegram
"""

import time
import sys
from pathlib import Path
from datetime import datetime
from typing import List
import requests
import yaml

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.api.hyperliquid import HyperliquidClient
from src.indicators.rsi import RSICalculator, RSISignal
from src.indicators.volume import VolumeAnalyzer, VolumeSignal
from src.indicators.macd import MACDCalculator, MACDSignal
from src.indicators.ma_cross import MACalculator, MASignal
from src.indicators.bollinger import BollingerCalculator, BBSignal
from src.indicators.atr import ATRCalculator, ATRSignal
from src.indicators.price_change import PriceChangeAnalyzer, PriceChangeSignal
from src.signals.signal_manager import SignalManager, Signal


class HyperliquidSignalsBot:
    """Main bot for Hyperliquid trading signals"""
    
    def __init__(self, config_path: str = None):
        # Load config
        self.config = self._load_config(config_path)
        
        # Initialize API client
        self.client = HyperliquidClient()
        
        # Initialize signal manager
        self.signal_manager = SignalManager()
        
        # Load coins to monitor
        self.coins = self._load_coins()
        
        # Load alert config
        self._load_alert_config()
        
        print(f"✅ Bot initialized - monitoring {len(self.coins)} coins")
    
    def _load_config(self, config_path: str = None) -> dict:
        """Load configuration"""
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "settings.yaml"
        
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"⚠️ Config error: {e}")
            return {}
    
    def _load_coins(self) -> List[str]:
        """Load coins to monitor from config"""
        config_coins = self.config.get("monitoring", {}).get("coins", [])
        if config_coins:
            return config_coins
        
        # Default: top coins by volume
        meta = self.client.get_meta()
        active = [c["name"] for c in meta if not c.get("isDelisted", False)]
        # Return top 20 by alphabetical for now
        return sorted(active)[:20]
    
    def _load_alert_config(self):
        """Load alert channels"""
        alert_path = Path(__file__).parent.parent / "config" / "alert_channels.yaml"
        try:
            with open(alert_path, 'r') as f:
                config = yaml.safe_load(f)
                self.telegram_token = config.get("telegram", {}).get("bot_token", "")
                self.telegram_chat_id = config.get("telegram", {}).get("chat_id", "")
        except Exception:
            self.telegram_token = ""
            self.telegram_chat_id = ""
    
    def get_all_candles(self, coin: str, timeframe: str = "1h") -> dict:
        """Get candles for all timeframes"""
        return {
            "1m": self.client.get_candles(coin, interval="1m", limit=100),
            "15m": self.client.get_candles(coin, interval="15m", limit=100),
            "1h": self.client.get_candles(coin, interval="1h", limit=200),
            "4h": self.client.get_candles(coin, interval="4h", limit=200),
            "1d": self.client.get_candles(coin, interval="1d", limit=100),
        }
    
    def run_indicator_rsi(self, coin: str, timeframe: str = "1h") -> List[Signal]:
        """Run RSI indicator"""
        candles = self.client.get_candles(coin, interval=timeframe, limit=100)
        if not candles:
            return []
        
        signal = RSICalculator.check_signal(candles, coin, timeframe)
        if signal:
            return [Signal(
                indicator_name="RSI",
                coin=signal.coin,
                timeframe=signal.timeframe,
                signal_type=signal.signal_type,
                value=signal.rsi_value,
                price=signal.price,
                candle_time=signal.candle_time,
                message=signal.message,
                severity=signal.severity
            )]
        return []
    
    def run_indicator_volume(self, coin: str, timeframe: str = "1h") -> List[Signal]:
        """Run Volume indicator"""
        candles = self.client.get_candles(coin, interval=timeframe, limit=50)
        if not candles:
            return []
        
        signal = VolumeAnalyzer.check_signal(candles, coin, timeframe)
        if signal:
            return [Signal(
                indicator_name="VOLUME",
                coin=signal.coin,
                timeframe=signal.timeframe,
                signal_type=signal.signal_type,
                value=signal.volume_ratio,
                price=signal.price,
                candle_time=signal.candle_time,
                message=signal.message,
                severity=signal.severity
            )]
        return []
    
    def run_indicator_macd(self, coin: str, timeframe: str = "1h") -> List[Signal]:
        """Run MACD indicator"""
        candles = self.client.get_candles(coin, interval=timeframe, limit=100)
        if not candles:
            return []
        
        signal = MACDCalculator.check_signal(candles, coin, timeframe)
        if signal:
            return [Signal(
                indicator_name="MACD",
                coin=signal.coin,
                timeframe=signal.timeframe,
                signal_type=signal.signal_type,
                value=signal.histogram,
                price=signal.price,
                candle_time=signal.candle_time,
                message=signal.message,
                severity=signal.severity
            )]
        return []
    
    def run_indicator_ma(self, coin: str, timeframe: str = "1h") -> List[Signal]:
        """Run MA Cross indicator"""
        candles = self.client.get_candles(coin, interval=timeframe, limit=250)
        if not candles:
            return []
        
        signal = MACalculator.check_signal(candles, coin, timeframe)
        if signal:
            return [Signal(
                indicator_name="MA_CROSS",
                coin=signal.coin,
                timeframe=signal.timeframe,
                signal_type=signal.signal_type,
                value=signal.fast_ma - signal.slow_ma,
                price=signal.price,
                candle_time=signal.candle_time,
                message=signal.message,
                severity=signal.severity
            )]
        return []
    
    def run_indicator_bb(self, coin: str, timeframe: str = "1h") -> List[Signal]:
        """Run Bollinger Bands indicator"""
        candles = self.client.get_candles(coin, interval=timeframe, limit=50)
        if not candles:
            return []
        
        signal = BollingerCalculator.check_signal(candles, coin, timeframe)
        if signal:
            return [Signal(
                indicator_name="BOLLINGER",
                coin=signal.coin,
                timeframe=signal.timeframe,
                signal_type=signal.signal_type,
                value=signal.position,
                price=signal.price,
                candle_time=signal.candle_time,
                message=signal.message,
                severity=signal.severity
            )]
        return []
    
    def run_indicator_atr(self, coin: str, timeframe: str = "1h") -> List[Signal]:
        """Run ATR indicator"""
        candles = self.client.get_candles(coin, interval=timeframe, limit=100)
        if not candles:
            return []
        
        signal = ATRCalculator.check_signal(candles, coin, timeframe)
        if signal:
            return [Signal(
                indicator_name="ATR",
                coin=signal.coin,
                timeframe=signal.timeframe,
                signal_type=signal.signal_type,
                value=signal.atr_ratio,
                price=signal.price,
                candle_time=signal.candle_time,
                message=signal.message,
                severity=signal.severity
            )]
        return []
    
    def run_indicator_price_change(self, coin: str, timeframe: str = "1h") -> List[Signal]:
        """Run Price Change indicator"""
        candles = self.client.get_candles(coin, interval=timeframe, limit=50)
        if not candles:
            return []
        
        signal = PriceChangeAnalyzer.check_signal(candles, coin, timeframe)
        if signal:
            return [Signal(
                indicator_name="PRICE",
                coin=signal.coin,
                timeframe=signal.timeframe,
                signal_type=signal.signal_type,
                value=signal.change_pct,
                price=signal.current_price,
                candle_time=signal.candle_time,
                message=signal.message,
                severity=signal.severity
            )]
        return []
    
    def scan_all(self) -> List[Signal]:
        """Run all indicators on all coins"""
        all_signals = []
        timeframe = "1h"
        
        print(f"\n📊 Scanning {len(self.coins)} coins with all indicators...")
        
        for coin in self.coins:
            print(f"  Checking {coin}...", end=" ")
            
            # RSI
            try:
                signals = self.run_indicator_rsi(coin, timeframe)
                all_signals.extend(signals)
            except Exception as e:
                print(f"RSI error: {e}")
            
            # Volume
            try:
                signals = self.run_indicator_volume(coin, timeframe)
                all_signals.extend(signals)
            except Exception as e:
                print(f"Vol error: {e}")
            
            # MACD
            try:
                signals = self.run_indicator_macd(coin, timeframe)
                all_signals.extend(signals)
            except Exception as e:
                print(f"MACD error: {e}")
            
            # MA Cross
            try:
                signals = self.run_indicator_ma(coin, timeframe)
                all_signals.extend(signals)
            except Exception as e:
                print(f"MA error: {e}")
            
            # Bollinger
            try:
                signals = self.run_indicator_bb(coin, timeframe)
                all_signals.extend(signals)
            except Exception as e:
                print(f"BB error: {e}")
            
            # ATR
            try:
                signals = self.run_indicator_atr(coin, timeframe)
                all_signals.extend(signals)
            except Exception as e:
                print(f"ATR error: {e}")
            
            # Price Change
            try:
                signals = self.run_indicator_price_change(coin, timeframe)
                all_signals.extend(signals)
            except Exception as e:
                print(f"Price error: {e}")
            
            print("✓")
            
            # Rate limit
            time.sleep(0.1)
        
        return all_signals
    
    def send_telegram_alert(self, signal: Signal):
        """Send signal to Telegram"""
        if not self.telegram_token or not self.telegram_chat_id:
            return
        
        url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
        data = {
            "chat_id": self.telegram_chat_id,
            "text": signal.to_telegram_message(),
            "parse_mode": "HTML"
        }
        
        try:
            requests.post(url, json=data, timeout=10)
        except Exception as e:
            print(f"Telegram error: {e}")
    
    def run_scan(self):
        """Run one complete scan"""
        print("\n" + "="*60)
        print(f"🔍 SCAN STARTED: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        # Run all indicators
        signals = self.scan_all()
        
        print(f"\n📈 Found {len(signals)} signals")
        
        # Send alerts
        for signal in signals:
            # Print signal
            emoji = "🔴" if "BEARISH" in signal.signal_type or "OVERBOUGHT" in signal.signal_type or "DUMP" in signal.signal_type else "🟢"
            print(f"  {emoji} [{signal.indicator_name}] {signal.coin}: {signal.signal_type} ({signal.severity})")
            
            # Send to Telegram
            self.send_telegram_alert(signal)
            time.sleep(0.5)  # Rate limit Telegram
        
        return signals


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Hyperliquid Signals Bot")
    parser.add_argument("--once", action="store_true", help="Run once and exit")
    parser.add_argument("--interval", type=int, default=15, help="Scan interval in minutes")
    parser.add_argument("--coins", type=str, default="", help="Comma-separated coin list")
    
    args = parser.parse_args()
    
    bot = HyperliquidSignalsBot()
    
    if args.coins:
        bot.coins = [c.strip() for c in args.coins.split(",")]
        print(f"Monitoring: {bot.coins}")
    
    if args.once:
        bot.run_scan()
    else:
        print(f"\n🚀 Bot running - scanning every {args.interval} minutes")
        print("Press Ctrl+C to stop\n")
        
        bot.run_scan()  # Run once immediately
        
        # Schedule
        while True:
            time.sleep(args.interval * 60)
            bot.run_scan()


if __name__ == "__main__":
    main()