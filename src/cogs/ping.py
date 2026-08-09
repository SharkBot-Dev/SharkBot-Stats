import asyncio
import datetime
import time

import discord
from discord.ext import commands
from discord import app_commands

class PingCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="ping", description="Botの速度を測ります。")
    async def ping(self, interaction: discord.Interaction):
        discord_api_start_time = time.perf_counter()
        await interaction.response.send_message(
            "⏱️計測中です.."
        )
        discord_api_end_time = time.perf_counter()

        discord_latency_ms = (discord_api_end_time - discord_api_start_time) * 1000
        ws_latency_ms = self.bot.latency * 1000

        api_text = f"{discord_latency_ms:.2f}ms"
        ws_text = f"{ws_latency_ms:.2f}ms"

        await interaction.edit_original_response(embed=discord.Embed(color=self.bot.success_color, title="⏱️計測しました。").add_field(name="API速度", value=api_text, inline=True).add_field(name="WebSocket速度", value=ws_text, inline=True), content=None)

async def setup(bot):
    await bot.add_cog(PingCog(bot))