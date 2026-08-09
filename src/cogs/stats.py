import asyncio
import datetime

import discord
from discord.ext import commands
from discord import app_commands

import psutil

class StatsCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    def create_bar(self, percentage, length=20):
        filled = int(percentage / 100 * length)
        return "⬛" * filled + "⬜" * (length - filled)

    async def get_system_status(self):
        loop = asyncio.get_running_loop()

        cpu_usage = await loop.run_in_executor(None, psutil.cpu_percent, 1)
        memory = await loop.run_in_executor(None, psutil.virtual_memory)
        disk = await loop.run_in_executor(None, psutil.disk_usage, "/")

        return cpu_usage, memory, disk

    @app_commands.command(name="stats", description="ステータスを表示します。")
    async def stats(self, interaction: discord.Interaction):
        await interaction.response.defer()

        await self.bot.cursor.execute("SELECT guild_id, url, last_stats FROM watch_sites WHERE guild_id = ?", (str(interaction.guild_id),))
        sites_rows = await self.bot.cursor.fetchall()

        embeds = []

        if sites_rows:
            embed = discord.Embed(title="サイトのステータス", color=self.bot.success_color)

            for row in sites_rows:
                status_text = "✅稼働しています。" if row[2] == "OK" else "❌停止しています。"
                embed.add_field(name=f"{row[1]}", value=status_text, inline=False)

            embed.set_footer(text="🛠️/registerコマンドで登録できます。")

            embeds.append(embed)
        else:
            embed = discord.Embed(title="✅サイトのステータス", color=self.bot.success_color)

            embed.set_footer(text="🛠️/registerコマンドで登録できます。")

            embeds.append(embed)

        cpu_usage, memory, disk = await self.get_system_status()
        server_stats_embed = discord.Embed(title="✅サーバーのステータス", color=self.bot.success_color, timestamp=datetime.datetime.now())
        server_stats_embed.add_field(
            name="CPU 使用率",
            value=f"{cpu_usage}%\n{self.create_bar(cpu_usage)}",
            inline=False,
        )
        memory_usage = memory.percent
        server_stats_embed.add_field(
            name="メモリ 使用率",
            value=f"{memory.percent}% ({memory.used // (1024**2)}MB / {memory.total // (1024**2)}MB)\n{self.create_bar(memory_usage)}",
            inline=False,
        )
        disk_usage = disk.percent
        server_stats_embed.add_field(
            name="ディスク 使用率",
            value=f"{disk.percent}% ({disk.used // (1024**3)}GB / {disk.total // (1024**3)}GB)\n{self.create_bar(disk_usage)}",
            inline=False,
        )

        embeds.append(server_stats_embed)

        await interaction.followup.send(embeds=embeds)

async def setup(bot):
    await bot.add_cog(StatsCog(bot))