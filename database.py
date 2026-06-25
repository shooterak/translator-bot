import aiosqlite
from typing import Optional, Dict, List

DB_PATH = "translator.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # Guild settings (auto-translate channels)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS guild_settings (
                guild_id INTEGER,
                channel_id INTEGER PRIMARY KEY,
                target_lang TEXT NOT NULL
            )
        """)
        
        # User preferences
        await db.execute("""
            CREATE TABLE IF NOT EXISTS user_prefs (
                user_id INTEGER,
                guild_id INTEGER,
                target_lang TEXT NOT NULL,
                PRIMARY KEY (user_id, guild_id)
            )
        """)
        
        # Cross-channel relays
        await db.execute("""
            CREATE TABLE IF NOT EXISTS relays (
                guild_id INTEGER,
                source_channel INTEGER PRIMARY KEY,
                target_channel INTEGER NOT NULL,
                target_lang TEXT NOT NULL
            )
        """)
        
        # Server settings (customization)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS server_settings (
                guild_id INTEGER PRIMARY KEY,
                prefix TEXT DEFAULT '!',
                auto_translate_enabled INTEGER DEFAULT 1,
                reaction_translate_enabled INTEGER DEFAULT 1,
                mention_translate_enabled INTEGER DEFAULT 1,
                welcome_message TEXT DEFAULT 'Welcome {user} to {server}!',
                goodbye_message TEXT DEFAULT 'Goodbye {user}!',
                log_channel INTEGER,
                mod_role TEXT,
                admin_role TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Custom responses
        await db.execute("""
            CREATE TABLE IF NOT EXISTS custom_responses (
                guild_id INTEGER,
                trigger TEXT,
                response TEXT,
                response_type TEXT DEFAULT 'text',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (guild_id, trigger)
            )
        """)
        
        # Command aliases
        await db.execute("""
            CREATE TABLE IF NOT EXISTS command_aliases (
                guild_id INTEGER,
                alias TEXT,
                command TEXT,
                PRIMARY KEY (guild_id, alias)
            )
        """)
        
        # Feature toggles
        await db.execute("""
            CREATE TABLE IF NOT EXISTS feature_toggles (
                guild_id INTEGER,
                feature TEXT,
                enabled INTEGER DEFAULT 1,
                PRIMARY KEY (guild_id, feature)
            )
        """)
        
        # Channel overrides
        await db.execute("""
            CREATE TABLE IF NOT EXISTS channel_overrides (
                guild_id INTEGER,
                channel_id INTEGER,
                feature TEXT,
                enabled INTEGER DEFAULT 1,
                PRIMARY KEY (guild_id, channel_id, feature)
            )
        """)
        
        await db.commit()

# ===== CHANNEL SETTINGS =====

async def get_channel_lang(channel_id: int) -> Optional[str]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT target_lang FROM guild_settings WHERE channel_id = ?", (channel_id,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None

async def set_channel_lang(guild_id: int, channel_id: int, lang: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO guild_settings (guild_id, channel_id, target_lang) VALUES (?, ?, ?)", 
            (guild_id, channel_id, lang)
        )
        await db.commit()

# ===== USER PREFERENCES =====

async def get_user_lang(user_id: int, guild_id: int) -> Optional[str]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT target_lang FROM user_prefs WHERE user_id = ? AND guild_id = ?", 
            (user_id, guild_id)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None

async def set_user_lang(user_id: int, guild_id: int, lang: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO user_prefs (user_id, guild_id, target_lang) VALUES (?, ?, ?)", 
            (user_id, guild_id, lang)
        )
        await db.commit()

async def delete_user_pref(user_id: int, guild_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "DELETE FROM user_prefs WHERE user_id = ? AND guild_id = ?", 
            (user_id, guild_id)
        )
        await db.commit()

# ===== RELAYS =====

async def get_relay_target(source_channel: int) -> Optional[Dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT target_channel, target_lang FROM relays WHERE source_channel = ?", 
            (source_channel,)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                return {"target_channel": row[0], "target_lang": row[1]}
            return None

async def set_relay(guild_id: int, source: int, target: int, lang: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO relays (guild_id, source_channel, target_channel, target_lang) VALUES (?, ?, ?, ?)", 
            (guild_id, source, target, lang)
        )
        await db.commit()

async def delete_relay(source_channel: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM relays WHERE source_channel = ?", (source_channel,))
        await db.commit()

# ===== SERVER SETTINGS =====

async def get_guild_settings(guild_id: int) -> Dict:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT * FROM server_settings WHERE guild_id = ?", 
            (guild_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                columns = [description[0] for description in cursor.description]
                return dict(zip(columns, row))
            # Default settings
            return {
                'guild_id': guild_id,
                'prefix': '!',
                'auto_translate_enabled': 1,
                'reaction_translate_enabled': 1,
                'mention_translate_enabled': 1,
                'welcome_message': 'Welcome {user} to {server}!',
                'goodbye_message': 'Goodbye {user}!',
                'log_channel': None,
                'mod_role': None,
                'admin_role': None
            }

async def update_guild_setting(guild_id: int, key: str, value):
    async with aiosqlite.connect(DB_PATH) as db:
        # Check if guild exists
        async with db.execute("SELECT guild_id FROM server_settings WHERE guild_id = ?", (guild_id,)) as cursor:
            exists = await cursor.fetchone()
        
        if exists:
            await db.execute(
                f"UPDATE server_settings SET {key} = ? WHERE guild_id = ?",
                (value, guild_id)
            )
        else:
            # Insert with defaults
            await db.execute(
                f"INSERT INTO server_settings (guild_id, {key}) VALUES (?, ?)",
                (guild_id, value)
            )
        await db.commit()

# ===== CUSTOM RESPONSES =====

async def add_custom_response(guild_id: int, trigger: str, response: str, response_type: str = 'text'):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO custom_responses (guild_id, trigger, response, response_type) VALUES (?, ?, ?, ?)",
            (guild_id, trigger.lower(), response, response_type)
        )
        await db.commit()

async def get_custom_response(guild_id: int, trigger: str) -> Optional[Dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT * FROM custom_responses WHERE guild_id = ? AND trigger = ?",
            (guild_id, trigger.lower())
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                columns = [description[0] for description in cursor.description]
                return dict(zip(columns, row))
            return None

async def get_all_custom_responses(guild_id: int) -> List[Dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT * FROM custom_responses WHERE guild_id = ?",
            (guild_id,)
        ) as cursor:
            rows = await cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in rows]

async def delete_custom_response(guild_id: int, trigger: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "DELETE FROM custom_responses WHERE guild_id = ? AND trigger = ?",
            (guild_id, trigger.lower())
        )
        await db.commit()

# ===== COMMAND ALIASES =====

async def add_command_alias(guild_id: int, alias: str, command: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO command_aliases (guild_id, alias, command) VALUES (?, ?, ?)",
            (guild_id, alias.lower(), command.lower())
        )
        await db.commit()

async def get_command_alias(guild_id: int, alias: str) -> Optional[str]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT command FROM command_aliases WHERE guild_id = ? AND alias = ?",
            (guild_id, alias.lower())
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None

async def get_all_aliases(guild_id: int) -> Dict:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT alias, command FROM command_aliases WHERE guild_id = ?",
            (guild_id,)
        ) as cursor:
            rows = await cursor.fetchall()
            return {row[0]: row[1] for row in rows}

# ===== FEATURE TOGGLES =====

async def set_feature_enabled(guild_id: int, feature: str, enabled: bool):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO feature_toggles (guild_id, feature, enabled) VALUES (?, ?, ?)",
            (guild_id, feature, 1 if enabled else 0)
        )
        await db.commit()

async def is_feature_enabled(guild_id: int, feature: str) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT enabled FROM feature_toggles WHERE guild_id = ? AND feature = ?",
            (guild_id, feature)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                return bool(row[0])
            return True  # Default: enabled

# ===== CHANNEL OVERRIDES =====

async def set_channel_override(guild_id: int, channel_id: int, feature: str, enabled: bool):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO channel_overrides (guild_id, channel_id, feature, enabled) VALUES (?, ?, ?, ?)",
            (guild_id, channel_id, feature, 1 if enabled else 0)
        )
        await db.commit()

async def get_channel_override(guild_id: int, channel_id: int, feature: str) -> Optional[bool]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT enabled FROM channel_overrides WHERE guild_id = ? AND channel_id = ? AND feature = ?",
            (guild_id, channel_id, feature)
        ) as cursor:
            row = await cursor.fetchone()
            return bool(row[0]) if row else None