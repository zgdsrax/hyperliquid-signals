#!/usr/bin/env python3
"""
Hyperliquid Signals Bot
Usage:
    python main.py                    # Run continuously
    python main.py --once             # Run once and exit
    python main.py --coins BTC,ETH,SOL  # Monitor specific coins
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.bot import main

if __name__ == "__main__":
    main()