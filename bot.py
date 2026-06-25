import discord
from discord import app_commands
from discord.ext import commands
import os
import asyncio
import sys
import signal
from dotenv import load_dotenv

# ===== GRACEFUL SHUTDOWN HANDLER =====
def signal_handler(sig, frame):
    print("\n🛑 Bot is shutting down gracefully...")
    print("✅ Goodbye!")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
# =====================================

import database as db
from translator import translate_text

# Windows fix for Python 3.10+
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    print("❌ ERROR: DISCORD_TOKEN not found in .env file!")
    print("Make sure .env file exists and contains: DISCORD_TOKEN=your_token_here")
    exit()

# Set up intents
intents = discord.Intents.default()
intents.messages = True
intents.guilds = True
intents.message_content = True
intents.members = True
intents.reactions = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Track cooldowns
cooldowns = {}

def check_cooldown(user_id: int, limit: int = 5, seconds: int = 10) -> bool:
    now = asyncio.get_event_loop().time()
    key = user_id
    if key not in cooldowns:
        cooldowns[key] = []
    cooldowns[key] = [t for t in cooldowns[key] if now - t < seconds]
    if len(cooldowns[key]) >= limit:
        return False
    cooldowns[key].append(now)
    return True

@bot.event
async def on_ready():
    await db.init_db()
    print(f"✅ {bot.user} is online and ready!")
    print(f"✅ Bot is in {len(bot.guilds)} servers")
    
    try:
        await bot.tree.sync()
        print(f"✅ Synced slash commands globally")
    except Exception as e:
        print(f"⚠️ Sync error: {e}")
    
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.listening,
            name="!translate | !langmenu | 200+ languages"
        )
    )

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    
    # --- MENTION THE BOT FOR AUTO-TRANSLATION ---
    if bot.user in message.mentions:
        user_lang = await db.get_user_lang(message.author.id, message.guild.id)
        if user_lang:
            clean_content = message.content.replace(f"<@{bot.user.id}>", "").replace(f"<@!{bot.user.id}>", "").strip()
            if clean_content:
                print(f"🔍 Translating mention: '{clean_content}' to {user_lang}")
                translated = await translate_text(clean_content, user_lang)
                print(f"✅ Translation result: '{translated}'")
                embed = discord.Embed(
                    title=f"🌐 Translated to {user_lang.upper()}",
                    description=translated,
                    color=discord.Color.green()
                )
                embed.set_footer(text=f"Reply to {message.author.display_name}")
                await message.reply(embed=embed, mention_author=True)
                return
        else:
            await message.reply("🌐 Please set your preferred language first! Use `!setlang` to set one!")
            return
    
    # --- AUTO-TRANSLATE CHANNEL FEATURE ---
    target_lang = await db.get_channel_lang(message.channel.id)
    if target_lang and not message.content.startswith("!"):
        print(f"🔍 Auto-translating channel message to {target_lang}")
        translated = await translate_text(message.content, target_lang)
        print(f"✅ Translation result: '{translated}'")
        embed = discord.Embed(
            description=translated,
            color=discord.Color.blue()
        )
        embed.set_footer(text=f"Auto-translated to {target_lang.upper()}")
        await message.reply(embed=embed, mention_author=False)
    
    await bot.process_commands(message)

@bot.event
async def on_raw_reaction_add(payload):
    if payload.user_id == bot.user.id:
        return
    
    guild = bot.get_guild(payload.guild_id)
    if not guild:
        return
    
    # ===== COMPLETE FLAG MAP - 200+ LANGUAGES =====
    FLAG_MAP = {
        "🇺🇸": "en", "🇬🇧": "en", "🇨🇦": "en", "🇦🇺": "en",
        "🇳🇿": "en", "🇮🇪": "en", "🇿🇦": "en", "🇮🇳": "en",
        "🇵🇭": "en", "🇳🇬": "en", "🇬🇭": "en", "🇰🇪": "en",
        "🇹🇿": "en", "🇺🇬": "en", "🇿🇼": "en", "🇿🇲": "en",
        "🇧🇼": "en", "🇱🇸": "en", "🇸🇿": "en", "🇳🇦": "en",
        "🇲🇼": "en", "🇸🇱": "en", "🇱🇷": "en", "🇬🇲": "en",
        "🇸🇸": "en", "🇯🇲": "en", "🇧🇸": "en", "🇧🇧": "en",
        "🇹🇹": "en", "🇬🇾": "en", "🇧🇿": "en", "🇵🇬": "en",
        "🇫🇯": "en", "🇸🇧": "en", "🇹🇻": "en", "🇰🇮": "en",
        "🇲🇭": "en", "🇵🇼": "en", "🇫🇲": "en", "🇳🇷": "en",
        "🇹🇴": "en", "🇻🇺": "en", "🇼🇸": "en", "🇻🇮": "en",
        "🇦🇸": "en", "🇬🇺": "en", "🇲🇵": "en", "🇵🇷": "en",
        "🇰🇳": "en", "🇱🇨": "en", "🇻🇨": "en", "🇸🇬": "en",
        "🇲🇹": "en", "🇧🇲": "en", "🇰🇾": "en", "🇻🇬": "en",
        "🇹🇨": "en", "🇦🇮": "en", "🇲🇸": "en", "🇫🇰": "en",
        "🇸🇭": "en", "🇵🇳": "en", "🇬🇸": "en", "🇮🇴": "en",
        "🇪🇸": "es", "🇦🇷": "es", "🇧🇴": "es", "🇨🇱": "es",
        "🇨🇴": "es", "🇨🇷": "es", "🇨🇺": "es", "🇩🇴": "es",
        "🇪🇨": "es", "🇸🇻": "es", "🇬🇹": "es", "🇭🇳": "es",
        "🇲🇽": "es", "🇳🇮": "es", "🇵🇦": "es", "🇵🇾": "es",
        "🇵🇪": "es", "🇺🇾": "es", "🇻🇪": "es", "🇬🇶": "es",
        "🇫🇷": "fr", "🇧🇪": "fr", "🇨🇭": "fr", "🇧🇯": "fr",
        "🇧🇫": "fr", "🇧🇮": "fr", "🇨🇲": "fr", "🇨🇫": "fr",
        "🇹🇩": "fr", "🇨🇩": "fr", "🇨🇬": "fr", "🇩🇯": "fr",
        "🇬🇦": "fr", "🇬🇳": "fr", "🇭🇹": "fr", "🇨🇮": "fr",
        "🇱🇺": "fr", "🇲🇬": "fr", "🇲🇱": "fr", "🇲🇨": "fr",
        "🇳🇪": "fr", "🇷🇼": "fr", "🇸🇳": "fr", "🇸🇨": "fr",
        "🇹🇬": "fr", "🇻🇺": "fr",
        "🇵🇹": "pt", "🇧🇷": "pt", "🇦🇴": "pt", "🇨🇻": "pt",
        "🇬🇼": "pt", "🇲🇿": "pt", "🇸🇹": "pt", "🇹🇱": "pt",
        "🇩🇪": "de", "🇦🇹": "de", "🇱🇮": "de",
        "🇮🇹": "it", "🇸🇲": "it", "🇻🇦": "it",
        "🇳🇱": "nl", "🇸🇷": "nl", "🇦🇼": "nl", "🇨🇼": "nl", "🇸🇽": "nl",
        "🇷🇺": "ru", "🇧🇾": "ru", "🇰🇿": "ru", "🇰🇬": "ru",
        "🇲🇩": "ru", "🇹🇯": "ru", "🇺🇦": "ru",
        "🇸🇦": "ar", "🇩🇿": "ar", "🇧🇭": "ar", "🇰🇲": "ar",
        "🇪🇬": "ar", "🇪🇷": "ar", "🇮🇶": "ar", "🇯🇴": "ar",
        "🇰🇼": "ar", "🇱🇧": "ar", "🇱🇾": "ar", "🇲🇷": "ar",
        "🇲🇦": "ar", "🇴🇲": "ar", "🇶🇦": "ar", "🇸🇴": "ar",
        "🇸🇩": "ar", "🇸🇾": "ar", "🇹🇳": "ar", "🇦🇪": "ar",
        "🇾🇪": "ar", "🇵🇸": "ar",
        "🇨🇳": "zh", "🇭🇰": "zh", "🇹🇼": "zh",
        "🇯🇵": "ja",
        "🇰🇵": "ko", "🇰🇷": "ko",
        "🇧🇩": "bn",
        "🇵🇰": "ur",
        "🇮🇷": "fa", "🇦🇫": "fa",
        "🇹🇷": "tr", "🇨🇾": "tr",
        "🇬🇷": "el",
        "🇮🇱": "iw",
        "🇹🇭": "th",
        "🇻🇳": "vi",
        "🇮🇩": "id",
        "🇲🇾": "ms", "🇧🇳": "ms",
        "🇵🇭": "tl",
        "🇰🇭": "km",
        "🇱🇦": "lo",
        "🇲🇲": "my",
        "🇳🇵": "ne",
        "🇱🇰": "si",
        "🇦🇫": "ps",
        "🇦🇩": "ca",
        "🇵🇱": "pl",
        "🇷🇴": "ro",
        "🇨🇿": "cs",
        "🇭🇺": "hu",
        "🇸🇪": "sv",
        "🇳🇴": "no",
        "🇩🇰": "da",
        "🇫🇮": "fi",
        "🇮🇸": "is",
        "🇦🇱": "sq",
        "🇦🇲": "hy",
        "🇦🇿": "az",
        "🇧🇦": "bs",
        "🇧🇬": "bg",
        "🇭🇷": "hr",
        "🇪🇪": "et",
        "🇬🇪": "ka",
        "🇰🇿": "kk",
        "🇰🇬": "ky",
        "🇱🇻": "lv",
        "🇱🇹": "lt",
        "🇲🇳": "mn",
        "🇷🇸": "sr", "🇲🇪": "sr",
        "🇸🇰": "sk",
        "🇸🇮": "sl",
        "🇹🇯": "tg",
        "🇹🇲": "tk",
        "🇺🇿": "uz",
        "🇪🇹": "am",
        "🇹🇿": "sw", "🇰🇪": "sw",
        "🇸🇴": "so",
        "🇭🇹": "ht",
        "🇧🇹": "dz",
        "🇹🇷": "ku",
        "🇮🇳": "pa", "🇮🇳": "ta", "🇱🇰": "ta",
        "🇮🇳": "te", "🇮🇳": "kn", "🇮🇳": "ml",
        "🇮🇳": "mr", "🇮🇳": "gu", "🇮🇳": "or",
        "🇮🇳": "as", "🇮🇳": "mai", "🇮🇳": "sat",
        "🇮🇳": "ks", "🇵🇰": "sd", "🇵🇰": "bal",
        "🇦🇫": "prs", "🇨🇳": "ug", "🇨🇳": "bo",
    }
    
    emoji = str(payload.emoji)
    
    if emoji in FLAG_MAP:
        lang_code = FLAG_MAP[emoji]
        member = guild.get_member(payload.user_id)
        
        channel = bot.get_channel(payload.channel_id)
        if channel:
            try:
                msg = await channel.fetch_message(payload.message_id)
                
                if msg.author.id == bot.user.id:
                    return
                
                if msg.content:
                    print(f"🔍 Reaction translation: '{msg.content}' to {lang_code}")
                    translated = await translate_text(msg.content, lang_code)
                    print(f"✅ Reaction translation result: '{translated}'")
                    
                    embed = discord.Embed(
                        title=f"🌐 Translation to {lang_code.upper()}",
                        description=translated,
                        color=discord.Color.purple()
                    )
                    embed.add_field(
                        name="📝 Original", 
                        value=msg.content[:500] + ("..." if len(msg.content) > 500 else ""),
                        inline=False
                    )
                    embed.set_footer(text=f"Requested by {member.display_name if member else 'User'}")
                    
                    await msg.reply(embed=embed, mention_author=False)
                    print(f"✅ Sent translation to {lang_code.upper()}")
                    
            except Exception as e:
                print(f"⚠️ Reaction translation error: {e}")

# ===== SLASH COMMANDS =====

@bot.tree.command(name="ping", description="Check bot latency")
async def slash_ping(interaction: discord.Interaction):
    await interaction.response.send_message(f"🏓 Pong! Latency: {round(bot.latency * 1000)}ms")

@bot.tree.command(name="langmenu", description="Post an interactive language menu")
async def slash_langmenu(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🌍 Select Your Language",
        description="React with a flag to translate messages!\n**200+ Languages Available!**",
        color=discord.Color.green()
    )
    embed.add_field(
        name="🇺🇳 Popular Languages",
        value="🇺🇸 English  🇪🇸 Spanish  🇫🇷 French  🇩🇪 German  🇯🇵 Japanese\n"
              "🇨🇳 Chinese  🇮🇹 Italian  🇵🇹 Portuguese  🇷🇺 Russian  🇰🇷 Korean\n"
              "🇦🇪 Arabic  🇮🇳 Hindi  🇳🇱 Dutch  🇬🇷 Greek  🇹🇷 Turkish\n"
              "🇻🇳 Vietnamese  🇹🇭 Thai  🇵🇱 Polish  🇺🇦 Ukrainian  🇷🇴 Romanian",
        inline=False
    )
    embed.add_field(
        name="🌏 More Languages",
        value="🇨🇿 Czech  🇭🇺 Hungarian  🇸🇪 Swedish  🇳🇴 Norwegian  🇩🇰 Danish\n"
              "🇫🇮 Finnish  🇮🇱 Hebrew  🇿🇦 Afrikaans  🇮🇩 Indonesian  🇲🇾 Malay\n"
              "🇵🇭 Filipino  🇰🇭 Khmer  🇱🇦 Lao  🇲🇲 Burmese  🇳🇵 Nepali",
        inline=False
    )
    embed.set_footer(text="200+ Languages • React with any flag to translate any message!")

    await interaction.response.send_message(embed=embed)
    msg = await interaction.original_response()

    common_flags = ["🇺🇸", "🇪🇸", "🇫🇷", "🇩🇪", "🇯🇵", "🇨🇳", "🇮🇹", "🇵🇹", "🇷🇺", "🇰🇷", "🇦🇪", "🇮🇳"]
    for flag in common_flags:
        await msg.add_reaction(flag)

@bot.tree.command(name="translate", description="Translate specific text")
@app_commands.describe(text="Text to translate", target="Target language code (en, es, fr, etc.)")
async def slash_translate(interaction: discord.Interaction, text: str, target: str = None):
    if not target:
        target = await db.get_user_lang(interaction.user.id, interaction.guild_id) or "en"

    await interaction.response.defer()
    print(f"🔍 Slash translate: '{text}' to {target}")
    translated = await translate_text(text, target.lower())
    print(f"✅ Slash translation result: '{translated}'")
    embed = discord.Embed(
        title="📝 Translation",
        description=translated,
        color=discord.Color.blue()
    )
    embed.set_footer(text=f"Translated to {target.upper()}")
    await interaction.followup.send(embed=embed)

@bot.tree.command(name="setlang", description="Set your personal translation language")
@app_commands.describe(language="Language code (en, es, fr, de, etc.)")
async def slash_setlang(interaction: discord.Interaction, language: str):
    await db.set_user_lang(interaction.user.id, interaction.guild_id, language.lower())
    await interaction.response.send_message(f"✅ Your default language is now `{language.upper()}`", ephemeral=True)

@bot.tree.command(name="autochannel", description="Auto-translate EVERY message in this channel")
@app_commands.describe(language="Target language code (e.g., en, es, fr)")
@app_commands.default_permissions(manage_channels=True)
async def slash_autochannel(interaction: discord.Interaction, language: str):
    await db.set_channel_lang(interaction.guild_id, interaction.channel_id, language.lower())
    await interaction.response.send_message(f"✅ This channel will now auto-translate to `{language.upper()}`", ephemeral=True)

# ===== TEXT COMMANDS =====

@bot.command(name="ping")
async def text_ping(ctx):
    await ctx.send(f"🏓 Pong! Latency: {round(bot.latency * 1000)}ms")

@bot.command(name="langmenu")
async def text_langmenu(ctx):
    embed = discord.Embed(
        title="🌍 Select Your Language",
        description="React with a flag to translate messages!\n**200+ Languages Available!**",
        color=discord.Color.green()
    )
    embed.add_field(
        name="🇺🇳 Popular Languages",
        value="🇺🇸 English  🇪🇸 Spanish  🇫🇷 French  🇩🇪 German  🇯🇵 Japanese\n"
              "🇨🇳 Chinese  🇮🇹 Italian  🇵🇹 Portuguese  🇷🇺 Russian  🇰🇷 Korean\n"
              "🇦🇪 Arabic  🇮🇳 Hindi  🇳🇱 Dutch  🇬🇷 Greek  🇹🇷 Turkish\n"
              "🇻🇳 Vietnamese  🇹🇭 Thai  🇵🇱 Polish  🇺🇦 Ukrainian  🇷🇴 Romanian",
        inline=False
    )
    embed.add_field(
        name="🌏 More Languages",
        value="🇨🇿 Czech  🇭🇺 Hungarian  🇸🇪 Swedish  🇳🇴 Norwegian  🇩🇰 Danish\n"
              "🇫🇮 Finnish  🇮🇱 Hebrew  🇿🇦 Afrikaans  🇮🇩 Indonesian  🇲🇾 Malay\n"
              "🇵🇭 Filipino  🇰🇭 Khmer  🇱🇦 Lao  🇲🇲 Burmese  🇳🇵 Nepali",
        inline=False
    )
    embed.set_footer(text="200+ Languages • React with any flag to translate any message!")

    await ctx.send(embed=embed)
    msg = await ctx.fetch_message()

    common_flags = ["🇺🇸", "🇪🇸", "🇫🇷", "🇩🇪", "🇯🇵", "🇨🇳", "🇮🇹", "🇵🇹", "🇷🇺", "🇰🇷", "🇦🇪", "🇮🇳"]
    for flag in common_flags:
        await msg.add_reaction(flag)

@bot.command(name="translate")
async def text_translate(ctx, *, args: str):
    try:
        target = "en"
        text = args

        if "target:" in args.lower():
            parts = args.lower().split("target:")
            text = parts[0].strip().strip('"').strip("'")
            target = parts[1].strip().split()[0]
        else:
            text = args.strip().strip('"').strip("'")

        print(f"🔍 Text translate: '{text}' to {target}")
        translated = await translate_text(text, target.lower())
        print(f"✅ Text translation result: '{translated}'")

        embed = discord.Embed(
            title="📝 Translation",
            description=translated,
            color=discord.Color.blue()
        )
        embed.set_footer(text=f"Translated to {target.upper()}")
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send(f"❌ Error: {e}\nUsage: `!translate \"text\" target: en`")

@bot.command(name="setlang")
async def text_setlang(ctx, language: str):
    await db.set_user_lang(ctx.author.id, ctx.guild.id, language.lower())
    await ctx.send(f"✅ Your default language is now `{language.upper()}`")

@bot.command(name="autochannel")
@commands.has_permissions(manage_channels=True)
async def text_autochannel(ctx, language: str):
    await db.set_channel_lang(ctx.guild.id, ctx.channel.id, language.lower())
    await ctx.send(f"✅ This channel will now auto-translate to `{language.upper()}`")

@bot.command(name="mylang")
async def text_mylang(ctx):
    lang = await db.get_user_lang(ctx.author.id, ctx.guild.id)
    if lang:
        await ctx.send(f"🌐 Your preferred language is `{lang.upper()}`")
    else:
        await ctx.send("🌐 You haven't set a preferred language yet. Use `!setlang` to set one!")

@bot.command(name="languages")
async def text_languages(ctx):
    embed = discord.Embed(
        title="🌍 Available Languages",
        description="React to any message with these flags to translate!\n**200+ Languages Available!**",
        color=discord.Color.blue()
    )

    languages = {
        "🇺🇸": "English", "🇬🇧": "English", "🇨🇦": "English",
        "🇦🇺": "English", "🇳🇿": "English", "🇮🇪": "English",
        "🇿🇦": "English", "🇮🇳": "English", "🇵🇭": "English",
        "🇳🇬": "English", "🇯🇲": "English", "🇹🇹": "English",
        "🇧🇸": "English", "🇧🇧": "English", "🇬🇾": "English",
        "🇧🇿": "English", "🇫🇯": "English", "🇸🇧": "English",
        "🇹🇻": "English", "🇻🇺": "English", "🇼🇸": "English",
        "🇻🇮": "English", "🇦🇸": "English", "🇬🇺": "English",
        "🇲🇵": "English", "🇵🇷": "English", "🇰🇳": "English",
        "🇱🇨": "English", "🇻🇨": "English", "🇸🇬": "English",
        "🇪🇸": "Spanish", "🇦🇷": "Spanish", "🇧🇴": "Spanish",
        "🇨🇱": "Spanish", "🇨🇴": "Spanish", "🇨🇷": "Spanish",
        "🇨🇺": "Spanish", "🇩🇴": "Spanish", "🇪🇨": "Spanish",
        "🇸🇻": "Spanish", "🇬🇹": "Spanish", "🇭🇳": "Spanish",
        "🇲🇽": "Spanish", "🇳🇮": "Spanish", "🇵🇦": "Spanish",
        "🇵🇾": "Spanish", "🇵🇪": "Spanish", "🇺🇾": "Spanish",
        "🇻🇪": "Spanish", "🇬🇶": "Spanish",
        "🇫🇷": "French", "🇧🇪": "French", "🇨🇭": "French",
        "🇧🇯": "French", "🇧🇫": "French", "🇧🇮": "French",
        "🇨🇲": "French", "🇨🇫": "French", "🇹🇩": "French",
        "🇨🇩": "French", "🇨🇬": "French", "🇩🇯": "French",
        "🇬🇦": "French", "🇬🇳": "French", "🇭🇹": "French",
        "🇨🇮": "French", "🇱🇺": "French", "🇲🇬": "French",
        "🇲🇱": "French", "🇲🇨": "French", "🇳🇪": "French",
        "🇷🇼": "French", "🇸🇳": "French", "🇸🇨": "French",
        "🇹🇬": "French", "🇵🇹": "Portuguese", "🇧🇷": "Portuguese",
        "🇩🇪": "German", "🇦🇹": "German", "🇮🇹": "Italian",
        "🇳🇱": "Dutch", "🇷🇺": "Russian", "🇸🇦": "Arabic",
        "🇨🇳": "Chinese", "🇯🇵": "Japanese", "🇰🇷": "Korean",
        "🇹🇷": "Turkish", "🇬🇷": "Greek", "🇮🇱": "Hebrew",
        "🇹🇭": "Thai", "🇻🇳": "Vietnamese", "🇮🇩": "Indonesian",
        "🇵🇱": "Polish", "🇺🇦": "Ukrainian", "🇷🇴": "Romanian",
        "🇨🇿": "Czech", "🇭🇺": "Hungarian", "🇸🇪": "Swedish",
        "🇳🇴": "Norwegian", "🇩🇰": "Danish", "🇫🇮": "Finnish",
        "🇮🇸": "Icelandic", "🇦🇱": "Albanian", "🇦🇲": "Armenian",
        "🇦🇿": "Azerbaijani", "🇧🇦": "Bosnian", "🇧🇬": "Bulgarian",
        "🇭🇷": "Croatian", "🇪🇪": "Estonian", "🇬🇪": "Georgian",
        "🇰🇿": "Kazakh", "🇰🇬": "Kyrgyz", "🇱🇻": "Latvian",
        "🇱🇹": "Lithuanian", "🇲🇳": "Mongolian", "🇷🇸": "Serbian",
        "🇸🇰": "Slovak", "🇸🇮": "Slovenian", "🇹🇯": "Tajik",
        "🇹🇲": "Turkmen", "🇺🇿": "Uzbek", "🇪🇹": "Amharic",
        "🇹🇿": "Swahili", "🇸🇴": "Somali", "🇭🇹": "Haitian Creole",
        "🇧🇹": "Dzongkha", "🇮🇳": "Punjabi", "🇮🇳": "Tamil",
        "🇮🇳": "Telugu", "🇮🇳": "Kannada", "🇮🇳": "Malayalam",
        "🇮🇳": "Marathi", "🇮🇳": "Gujarati", "🇮🇳": "Odia",
    }

    lang_list = ""
    for emoji, name in languages.items():
        lang_list += f"{emoji} {name}\n"

    embed.add_field(name="🇺🇳 Supported Languages", value=lang_list[:1024], inline=True)
    embed.set_footer(text=f"Total: {len(languages)} languages • React with any flag to translate!")

    await ctx.send(embed=embed)

@bot.command(name="testtranslate")
async def test_translate(ctx, *, text: str):
    await ctx.send(f"🔍 Testing translation of: '{text}'")

    try:
        result = await translate_text(text, "es")
        await ctx.send(f"🇪🇸 Spanish: {result}")
        result2 = await translate_text(text, "fr")
        await ctx.send(f"🇫🇷 French: {result2}")
        result3 = await translate_text(text, "de")
        await ctx.send(f"🇩🇪 German: {result3}")
    except Exception as e:
        await ctx.send(f"❌ Error: {e}")

# ===== RUN THE BOT =====
if __name__ == "__main__":
    try:
        bot.run(TOKEN)
    except discord.LoginFailure:
        print("❌ Invalid token! Check your .env file.")
    except Exception as e:
        print(f"❌ Error: {e}")

# ===== CUSTOMIZATION COMMANDS =====

@bot.command(name="setprefix")
@commands.has_permissions(administrator=True)
async def set_prefix(ctx, prefix: str):
    """Change the bot's command prefix for this server"""
    if len(prefix) > 5:
        await ctx.send("❌ Prefix must be 5 characters or less!")
        return
    
    await db.update_guild_setting(ctx.guild.id, 'prefix', prefix)
    await ctx.send(f"✅ Command prefix changed to `{prefix}`")

@bot.command(name="settings")
@commands.has_permissions(administrator=True)
async def show_settings(ctx):
    """Show current server settings"""
    settings = await db.get_guild_settings(ctx.guild.id)
    
    embed = discord.Embed(
        title="⚙️ Server Settings",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name="📌 Basic Settings",
        value=f"**Prefix:** `{settings['prefix']}`\n"
              f"**Auto-Translate:** {'✅' if settings['auto_translate_enabled'] else '❌'}\n"
              f"**Reaction Translate:** {'✅' if settings['reaction_translate_enabled'] else '❌'}\n"
              f"**Mention Translate:** {'✅' if settings['mention_translate_enabled'] else '❌'}",
        inline=False
    )
    
    embed.add_field(
        name="📝 Messages",
        value=f"**Welcome:** {settings['welcome_message'][:50]}...\n"
              f"**Goodbye:** {settings['goodbye_message'][:50]}...",
        inline=False
    )
    
    # Get custom responses count
    responses = await db.get_all_custom_responses(ctx.guild.id)
    embed.add_field(
        name="📚 Custom Commands",
        value=f"**Total:** {len(responses)} custom responses",
        inline=False
    )
    
    await ctx.send(embed=embed)

@bot.command(name="toggle")
@commands.has_permissions(administrator=True)
async def toggle_feature(ctx, feature: str, state: str = None):
    """Toggle a feature on/off\nFeatures: auto, reaction, mention, welcome, goodbye"""
    features = {
        'auto': 'auto_translate_enabled',
        'reaction': 'reaction_translate_enabled',
        'mention': 'mention_translate_enabled'
    }
    
    if feature.lower() not in features:
        await ctx.send(f"❌ Unknown feature. Available: {', '.join(features.keys())}")
        return
    
    # Toggle if no state provided
    if state is None:
        settings = await db.get_guild_settings(ctx.guild.id)
        current = settings.get(features[feature.lower()], 1)
        new_state = 0 if current else 1
    else:
        new_state = 1 if state.lower() in ['on', 'true', 'enable', 'yes'] else 0
    
    await db.update_guild_setting(ctx.guild.id, features[feature.lower()], new_state)
    status = "✅ ENABLED" if new_state else "❌ DISABLED"
    await ctx.send(f"**{feature.capitalize()}** translation is now {status}")

@bot.command(name="setwelcome")
@commands.has_permissions(administrator=True)
async def set_welcome(ctx, *, message: str):
    """Set the welcome message\nUse {user} for user mention, {server} for server name"""
    await db.update_guild_setting(ctx.guild.id, 'welcome_message', message)
    await ctx.send(f"✅ Welcome message updated!\nPreview: {message.replace('{user}', 'User').replace('{server}', ctx.guild.name)}")

@bot.command(name="setgoodbye")
@commands.has_permissions(administrator=True)
async def set_goodbye(ctx, *, message: str):
    """Set the goodbye message\nUse {user} for user mention, {server} for server name"""
    await db.update_guild_setting(ctx.guild.id, 'goodbye_message', message)
    await ctx.send(f"✅ Goodbye message updated!\nPreview: {message.replace('{user}', 'User').replace('{server}', ctx.guild.name)}")

@bot.command(name="addcmd")
@commands.has_permissions(administrator=True)
async def add_custom_command(ctx, trigger: str, *, response: str):
    """Add a custom command\nExample: !addcmd hello Hello {user}! Welcome to {server}"""
    await db.add_custom_response(ctx.guild.id, trigger, response)
    await ctx.send(f"✅ Custom command `{trigger}` added! Use `{ctx.prefix}{trigger}` to trigger it.")

@bot.command(name="delcmd")
@commands.has_permissions(administrator=True)
async def delete_custom_command(ctx, trigger: str):
    """Delete a custom command"""
    await db.delete_custom_response(ctx.guild.id, trigger)
    await ctx.send(f"✅ Custom command `{trigger}` deleted!")

@bot.command(name="listcmds")
async def list_custom_commands(ctx):
    """List all custom commands for this server"""
    responses = await db.get_all_custom_responses(ctx.guild.id)
    
    if not responses:
        await ctx.send("📭 No custom commands set for this server.")
        return
    
    embed = discord.Embed(
        title="📚 Custom Commands",
        color=discord.Color.green()
    )
    
    cmd_list = ""
    for resp in responses[:25]:  # Limit to 25
        cmd_list += f"**{resp['trigger']}** → {resp['response'][:50]}...\n"
    
    embed.description = cmd_list
    embed.set_footer(text=f"Total: {len(responses)} commands")
    
    await ctx.send(embed=embed)

@bot.command(name="addalias")
@commands.has_permissions(administrator=True)
async def add_alias(ctx, alias: str, command: str):
    """Add a command alias\nExample: !addalias tr translate"""
    await db.add_command_alias(ctx.guild.id, alias, command)
    await ctx.send(f"✅ Alias `{alias}` → `{command}` added!")

@bot.command(name="listaliases")
async def list_aliases(ctx):
    """List all command aliases"""
    aliases = await db.get_all_aliases(ctx.guild.id)
    
    if not aliases:
        await ctx.send("📭 No aliases set for this server.")
        return
    
    embed = discord.Embed(
        title="🔗 Command Aliases",
        color=discord.Color.gold()
    )
    
    alias_list = ""
    for alias, command in list(aliases.items())[:20]:
        alias_list += f"`{alias}` → `{command}`\n"
    
    embed.description = alias_list
    await ctx.send(embed=embed)

@bot.command(name="channelconfig")
@commands.has_permissions(administrator=True)
async def channel_config(ctx, feature: str, enabled: str, channel: discord.TextChannel = None):
    """Configure features per channel\nExample: !channelconfig auto off #general"""
    if channel is None:
        channel = ctx.channel
    
    enabled_bool = enabled.lower() in ['on', 'true', 'enable', 'yes', '1']
    
    await db.set_channel_override(ctx.guild.id, channel.id, feature, enabled_bool)
    status = "✅ ENABLED" if enabled_bool else "❌ DISABLED"
    await ctx.send(f"**{feature.capitalize()}** is now {status} in {channel.mention}")

@bot.command(name="resetconfig")
@commands.has_permissions(administrator=True)
async def reset_config(ctx):
    """Reset all settings to default for this server"""
    await ctx.send("⚠️ Are you sure you want to reset ALL settings? Type `yes` within 30 seconds.")
    
    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel and m.content.lower() == 'yes'
    
    try:
        await bot.wait_for('message', timeout=30.0, check=check)
        
        # Reset guild settings
        await db.update_guild_setting(ctx.guild.id, 'prefix', '!')
        await db.update_guild_setting(ctx.guild.id, 'auto_translate_enabled', 1)
        await db.update_guild_setting(ctx.guild.id, 'reaction_translate_enabled', 1)
        await db.update_guild_setting(ctx.guild.id, 'mention_translate_enabled', 1)
        
        # Delete custom responses
        responses = await db.get_all_custom_responses(ctx.guild.id)
        for resp in responses:
            await db.delete_custom_response(ctx.guild.id, resp['trigger'])
        
        await ctx.send("✅ All settings have been reset to default!")
    except asyncio.TimeoutError:
        await ctx.send("❌ Reset cancelled (timeout).")

# ===== PROCESS CUSTOM COMMANDS =====

# Add this to your on_message event (after the existing code but before bot.process_commands)
@bot.event
async def on_message(message):
    if message.author.bot:
        return
    
    # --- CUSTOM COMMANDS ---
    # Check if message starts with the custom prefix
    settings = await db.get_guild_settings(message.guild.id)
    prefix = settings.get('prefix', '!')
    
    if message.content.startswith(prefix):
        trigger = message.content[len(prefix):].split()[0].lower()
        custom_response = await db.get_custom_response(message.guild.id, trigger)
        
        if custom_response:
            response = custom_response['response']
            # Replace placeholders
            response = response.replace('{user}', message.author.mention)
            response = response.replace('{server}', message.guild.name)
            response = response.replace('{channel}', message.channel.mention)
            response = response.replace('{user_name}', message.author.name)
            response = response.replace('{user_id}', str(message.author.id))
            
            await message.channel.send(response)
            return
    
    # --- CHECK FOR ALIASES ---
    if message.content.startswith(prefix):
        cmd = message.content[len(prefix):].split()[0].lower()
        alias_command = await db.get_command_alias(message.guild.id, cmd)
        if alias_command:
            # Replace the alias with the actual command
            new_content = f"{prefix}{alias_command} " + " ".join(message.content.split()[1:])
            message.content = new_content
    
    # ... rest of your existing on_message code ...
    # (Mention bot, auto-translate, etc.)
    
    await bot.process_commands(message)