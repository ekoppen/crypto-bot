#!/usr/bin/env python3
"""Start de paper trading bot.

Gebruik:
    python run_bot.py                 # standaard config (bot_config.json)
    python run_bot.py mijn_config.json
"""

import sys
from crypto_bot.bot import run

config_path = sys.argv[1] if len(sys.argv) > 1 else "bot_config.json"
run(config_path)
