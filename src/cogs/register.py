from typing import List

import discord
from discord.ext import commands
from discord import app_commands

class RegisterCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="register", description="[管理者] ステータスをチェックするサイトを登録します。")
    @app_commands.default_permissions(administrator=True)
    async def register(self, interaction: discord.Interaction, site_url: str):
        await interaction.response.defer()

        await self.bot.cursor.execute("SELECT guild_id, url, last_stats FROM watch_sites WHERE guild_id = ?", (str(interaction.guild_id),))
        rows = await self.bot.cursor.fetchall()
        if len(rows) + 1 > self.bot.max_guild_sites_count:
            await interaction.followup.send(embed=discord.Embed(color=self.bot.error_color, title="❌これ以上登録できません。", description=f"{self.bot.max_guild_sites_count}まで登録できます。\n`/unregister`で不要な登録を削除できます。"))
            return

        await self.bot.cursor.execute(
            "INSERT INTO watch_sites (guild_id, url, last_stats) VALUES (?, ?, ?)",
            (str(interaction.guild_id), site_url, "unknown",)
        )

        await self.bot.db.commit()

        await interaction.followup.send(embed=discord.Embed(color=self.bot.success_color, title="✅登録しました。", description=f"```{site_url}```"))

    async def registers_autocomplete(
        self,
        interaction: discord.Interaction,
        current: str,
    ) -> List[app_commands.Choice[str]]:
        options = []
        await self.bot.cursor.execute("SELECT guild_id, url, last_stats FROM watch_sites WHERE guild_id = ?", (str(interaction.guild_id),))
        rows = await self.bot.cursor.fetchall()
        for row in rows:
            options.append(app_commands.Choice(name=f"{row[1]} ({row[2]})", value=row[1]))
        filtered = [o for o in options if current.lower() in o.name.lower()]
        return [o for o in filtered[:25]]

    @app_commands.command(name="unregister", description="[管理者] ステータスをチェックするサイトの登録を解除します。")
    @app_commands.autocomplete(site_url=registers_autocomplete)
    @app_commands.default_permissions(administrator=True)
    async def unregister(self, interaction: discord.Interaction, site_url: str):
        await interaction.response.defer()

        await self.bot.cursor.execute(
            "DELETE FROM watch_sites WHERE guild_id = ? AND url = ?", 
            (str(interaction.guild_id), site_url,)
        )
        await self.bot.cursor.execute(
            "DELETE FROM watch_sites_channel WHERE guild_id = ? AND url = ?", 
            (str(interaction.guild_id), site_url,)
        )
        await self.bot.cursor.execute(
            "DELETE FROM watch_sites_role_mention WHERE guild_id = ? AND url = ?", 
            (str(interaction.guild_id), site_url,)
        )

        await self.bot.db.commit()

        await interaction.followup.send(embed=discord.Embed(color=self.bot.success_color, title="✅登録を解除しました。", description=f"```{site_url}```"))

    @app_commands.command(name="set-channel", description="[管理者] ステータスを通知するチャンネルを指定します。")
    @app_commands.autocomplete(site_url=registers_autocomplete)
    @app_commands.default_permissions(administrator=True)
    async def set_register(self, interaction: discord.Interaction, site_url: str, channel: discord.TextChannel = None):
        await interaction.response.defer()

        if channel:
            await self.bot.cursor.execute(
                "INSERT INTO watch_sites_channel (guild_id, url, channel_id) VALUES (?, ?, ?)",
                (str(interaction.guild_id), site_url, str(channel.id),)
            )
            await interaction.followup.send(embed=discord.Embed(color=self.bot.success_color, title="✅通知チャンネルを設定しました。", description=channel.mention))
        else:
            await self.bot.cursor.execute(
                "DELETE FROM watch_sites_channel WHERE guild_id = ? AND url = ?", 
                (str(interaction.guild_id), site_url,)
            )
            await interaction.followup.send(embed=discord.Embed(color=self.bot.success_color, title="✅通知チャンネルの設定を解除しました。"))

        await self.bot.db.commit()

    @app_commands.command(name="set-role", description="[管理者] 通知する際にメンションするロールを指定します。")
    @app_commands.autocomplete(site_url=registers_autocomplete)
    @app_commands.default_permissions(administrator=True)
    async def set_role(self, interaction: discord.Interaction, site_url: str, role: discord.Role = None):
        await interaction.response.defer()

        if role:
            await self.bot.cursor.execute(
                "INSERT INTO watch_sites_role_mention (guild_id, url, role_id) VALUES (?, ?, ?)",
                (str(interaction.guild_id), site_url, str(role.id),)
            )
            await interaction.followup.send(embed=discord.Embed(color=self.bot.success_color, title="✅通知ロールを設定しました。", description=role.mention))
        else:
            await self.bot.cursor.execute(
                "DELETE FROM watch_sites_role_mention WHERE guild_id = ? AND url = ?", 
                (str(interaction.guild_id), site_url,)
            )
            await interaction.followup.send(embed=discord.Embed(color=self.bot.success_color, title="✅通知ロールの設定を解除しました。"))

        await self.bot.db.commit()


async def setup(bot):
    await bot.add_cog(RegisterCog(bot))