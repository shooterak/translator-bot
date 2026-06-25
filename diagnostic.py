import os
import asyncio
import discord
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("DISCORD_TOKEN")

print(f"1. Token found: {'✅ YES' if token else '❌ NO'}")
if token:
    print(f"2. Token length: {len(token)} characters (Should be ~70-75)")
    print(f"3. Token prefix: {token[:10]}...")

if not token:
    print("🚨 CRITICAL: .env file not loading or missing. Ensure .env is in the SAME folder as this script.")
    exit()

# Create a minimal client with default intents
intents = discord.Intents.default()
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"✅ SUCCESS! Bot is online as: {client.user}")
    await client.close()

print("4. Attempting to connect to Discord... (This takes ~5 seconds)")

try:
    # Windows-specific fix for Python 3.10+
    if os.name == 'nt':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    client.run(token)
except discord.LoginFailure:
    print("❌ FAILURE: Invalid token. Double-check the Bot Token in the Developer Portal.")
except discord.GatewayNotFound:
    print("❌ FAILURE: Network issue. Firewall or VPN blocking Discord.")
except Exception as e:
    print(f"❌ UNKNOWN FAILURE: {e}")