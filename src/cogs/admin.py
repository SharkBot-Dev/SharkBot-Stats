import datetime

import discord
from discord.ext import commands
from discord import app_commands

class AdminCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="change-status", description="[Bot管理者] ステータスを変更します。")
    async def change_status(self, interaction: discord.Interaction, status_text: str = "/stats"):
        if str(interaction.user.id) != self.bot.OWNER_USER_ID:
            await interaction.response.send_message(ephemeral=True, embed=discord.Embed(title="権限がありません。", description="Botの管理者のみが実行できます。", color=self.bot.error_color))
            return

        await interaction.response.defer()

        self.bot.status_text = status_text
        await self.bot.change_presence(activity=discord.CustomActivity(name=self.bot.status_text))

        await interaction.followup.send(embed=discord.Embed(title="✅ステータスを変更しました。", description=status_text, color=self.bot.success_color))

async def setup(bot):
    await bot.add_cog(AdminCog(bot))