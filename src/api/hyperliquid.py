"""
Hyperliquid API Client
Lấy data từ Hyperliquid Info API
"""

import requests
import time
from typing import List, Dict, Optional
from loguru import logger


class HyperliquidClient:
    """Client for Hyperliquid Info API"""
    
    BASE_URL = "https://api.hyperliquid.xyz/info"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
    
    def _post(self, payload: dict) -> Optional[dict]:
        """Make POST request to Hyperliquid API"""
        try:
            response = self.session.post(self.BASE_URL, json=payload, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            logger.error(f"Hyperliquid API error: {e}")
            return None
    
    def get_meta(self) -> List[Dict]:
        """Lấy tất cả perpetual pairs metadata"""
        data = self._post({"type": "meta"})
        if data and "universe" in data:
            return data["universe"]
        return []
    
    def get_all_mids(self) -> Dict[str, float]:
        """Lấy tất cả mid prices"""
        data = self._post({"type": "allMids"})
        if data:
            # Convert string prices to float
            return {k: float(v) for k, v in data.items()}
        return {}
    
    def get_candles(self, coin: str, interval: str = "1h", limit: int = 200) -> List[Dict]:
        """
        Lấy candle data cho một coin
        
        Args:
            coin: Tên coin (BTC, ETH, etc.)
            interval: 1m, 15m, 1h, 4h, 1d
            limit: Số lượng candles (max 200)
        
        Returns:
            List of candles, each with: t (time), o, h, l, s (close), v (volume)
        """
        payload = {
            "type": "candleSnapshot",
            "req": {
                "coin": coin,
                "interval": interval,
                "startTime": -1,  # Get latest
                "limit": limit
            }
        }
        data = self._post(payload)
        if data and "candleData" in data:
            return data["candleData"]
        return []
    
    def get_l2_book(self, coin: str) -> Optional[Dict]:
        """Lấy L2 orderbook snapshot"""
        payload = {
            "type": "l2_snapshot",
            "req": {"coin": coin}
        }
        data = self._post(payload)
        if data:
            return {
                "coin": coin,
                "bids": data.get("bids", []),  # [[price, size], ...]
                "asks": data.get("asks", []),
                "time": data.get("time")
            }
        return None
    
    def get_funding_rate(self, coin: str) -> Optional[float]:
        """Lấy funding rate hiện tại cho một coin"""
        # Funding rate is in the perpetuals metadata
        meta = self.get_meta()
        for coin_data in meta:
            if coin_data["name"] == coin:
                # Note: actual funding rate comes from candle or separate endpoint
                return None  # Will get from candles
        return None
    
    def get_recent_funding(self, coin: str, limit: int = 1) -> List[Dict]:
        """Lấy recent funding rates từ candles với funding interval"""
        candles = self.get_candles(coin, interval="1h", limit=limit)
        return candles
    
    def get_pair_data(self, coin: str, intervals: List[str] = None) -> Dict:
        """
        Lấy comprehensive data cho một coin
        
        Returns:
            {
                "coin": str,
                "candles_1m": [...],
                "candles_15m": [...],
                "candles_1h": [...],
                "candles_4h": [...],
                "candles_1d": [...],
                "orderbook": {...},
                "mid_price": float
            }
        """
        if intervals is None:
            intervals = ["1m", "15m", "1h", "4h", "1d"]
        
        result = {"coin": coin, "candles": {}}
        
        for interval in intervals:
            candles = self.get_candles(coin, interval=interval, limit=200)
            if candles:
                result["candles"][interval] = candles
                # Also store latest price
                if candles and not result.get("mid_price"):
                    result["mid_price"] = float(candles[-1].get("s", 0))
        
        # Get orderbook
        result["orderbook"] = self.get_l2_book(coin)
        
        # Get all mids for this coin
        mids = self.get_all_mids()
        result["mid_price"] = mids.get(coin, result.get("mid_price", 0))
        
        return result


def test_hyperliquid_client():
    """Test Hyperliquid client"""
    client = HyperliquidClient()
    
    print("=== Testing Hyperliquid API ===")
    
    # Get meta
    meta = client.get_meta()
    print(f"Total pairs: {len(meta)}")
    
    # Get top 5 by max leverage (probably the most traded)
    active = [m for m in meta if not m.get("isDelisted", False)]
    print(f"Active pairs: {len(active)}")
    
    # Get BTC candles
    print("\n=== BTC 1h Candles ===")
    btc_candles = client.get_candles("BTC", interval="1h", limit=5)
    if btc_candles:
        for c in btc_candles:
            print(f"  {c['t']} | O:{c['o']} H:{c['h']} L:{c['l']} C:{c['s']} V:{c['v']}")
    
    # Get all mids
    print("\n=== Top Prices ===")
    mids = client.get_all_mids()
    for coin in ["BTC", "ETH", "SOL", "HYPE"]:
        if coin in mids:
            print(f"  {coin}: ${mids[coin]:.2f}")
    
    return len(meta) > 0


if __name__ == "__main__":
    test_hyperliquid_client()