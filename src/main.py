from typing import List

import discord
from discord.app_commands.tree import CommandTree
from discord.ext import commands
import aiosqlite
import dotenv
import os 

dotenv.load_dotenv()

intents = discord.Intents.none()
intents.guilds = True

IS_DEBUG = os.environ.get('DEBUG', "0") == "1"

if IS_DEBUG:
    intents.messages = True

    print("デバッグモードが有効です！")
    print("無効にするには.envのDEBUGの値を「0」にします。")

class SharkBotStats(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents, help_command=None)

        self.OWNER_USER_ID = os.environ.get('OWNER_ID')

        self.DB_NAME = "settings.db"
        self.db: aiosqlite.Connection = None
        self.cursor: aiosqlite.Cursor = None

        self.status_text: str = "起動中.."
        self.max_guild_sites_count = int(os.environ.get('MAX_GUILD_SITES_COUNT', '10'))

        self.success_color: discord.Color = discord.Color.green()
        self.error_color: discord.Color = discord.Color.red()

        self.debug = IS_DEBUG

    async def init_db(self):
        await self.cursor.execute("""
CREATE TABLE IF NOT EXISTS watch_sites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id TEXT NOT NULL,
    url TEXT NOT NULL,
    last_stats TEXT
)
""")
        await self.cursor.execute("""
CREATE TABLE IF NOT EXISTS watch_sites_channel (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id TEXT NOT NULL,
    url TEXT NOT NULL,
    channel_id TEXT
)
""")
        await self.cursor.execute("""
CREATE TABLE IF NOT EXISTS watch_sites_role_mention (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    guild_id TEXT NOT NULL,
    url TEXT NOT NULL,
    role_id TEXT
)
""")
        await self.db.commit()

    async def setup_hook(self):
        # DBに接続
        self.db = await aiosqlite.connect(self.DB_NAME)
        self.cursor = await self.db.cursor()

        # DBをセットアップ
        await self.init_db()

        # メインcogをロード
        await self.load_extension("cogs.check")
        await self.load_extension("cogs.register")
        await self.load_extension("cogs.stats")
        await self.load_extension("cogs.ping")
        await self.load_extension("cogs.admin")

        # 追加のcogをロード
        more_cogs = os.environ.get('MORE_COGS')
        if more_cogs:
            for more_cog in more_cogs.split(","):
                await self.load_extension(more_cog)

        # デバッグCogをロード
        if self.debug:
            await self.load_extension("cogs.debug")

        # スラッシュコマンドの同期
        if os.environ.get('TREE_SYNC', 1) == "1":
            await self.tree.sync()
            print("スラッシュコマンドを同期しました。")

bot = SharkBotStats()

@bot.event
async def on_ready():
    print("Ready.")

    if bot.debug:
        print("======デバッグコマンド======")
        print(f"{bot.user.mention} reload")
        print(f"{bot.user.mention} load")

bot.run(os.environ.get('TOKEN'))