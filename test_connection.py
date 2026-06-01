print("1. SCRIPT STARTED")

import time
time.sleep(1)

print("2. BEFORE IMPORT")

from bot.client import BinanceClient

print("3. IMPORT DONE")

time.sleep(1)

print("4. CREATING CLIENT")

client = BinanceClient()

print("5. CLIENT CREATED")

time.sleep(1)

print("6. DONE")