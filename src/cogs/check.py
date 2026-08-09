import discord
from discord.ext import commands, tasks
import aiohttp
import datetime
import asyncio

class CheckCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def check_sites_task(self, r):
        async with aiohttp.ClientSession() as session:
            async with session.get(r[1]) as resp:
                if resp.ok:
                    print(f"{datetime.datetime.now().strftime("%Y/%m/%d %H:%M:%S")} {r[1]}: OK")
                else:
                    print(f"{datetime.datetime.now().strftime("%Y/%m/%d %H:%M:%S")} {r[1]}: Error")

                await self.bot.cursor.execute(
                    "UPDATE watch_sites SET last_stats = ? WHERE url = ? AND guild_id = ?",
                    (f"OK" if resp.ok else "Error", r[1],  str(r[0]),)
                )

                await self.bot.db.commit()

            if not resp.ok:
                if r[2] == "Error":
                    return

                await self.bot.cursor.execute("SELECT url, channel_id, guild_id FROM watch_sites_channel WHERE url = ? AND guild_id = ?", (str(r[1]), str(r[0]),))
                channel_row = await self.bot.cursor.fetchone()
                if channel_row:
                    channel = self.bot.get_channel(int(channel_row[1]))
                    if channel:
                        await self.bot.cursor.execute("SELECT guild_id, url, role_id FROM watch_sites_role_mention WHERE url = ? AND guild_id = ?", (str(r[1]), str(r[0])))
                        role_row = await self.bot.cursor.fetchone()

                        embed = discord.Embed(title=f"❌サイトがダウンしました。", description=r[1], color=self.bot.error_color, timestamp=datetime.datetime.now())
                        
                        if role_row:
                            await channel.send(embed=embed, content=f"<@&{role_row[2]}>")
                        else:
                            await channel.send(embed=embed)
            else:
                if r[2] == "OK":
                    return

                await self.bot.cursor.execute("SELECT url, channel_id, guild_id FROM watch_sites_channel WHERE url = ? AND guild_id = ?", (str(r[1]), str(r[0]),))
                channel_row = await self.bot.cursor.fetchone()
                if channel_row:
                    channel = self.bot.get_channel(int(channel_row[1]))
                    if channel:
                        await self.bot.cursor.execute("SELECT guild_id, url, role_id FROM watch_sites_role_mention WHERE url = ? AND guild_id = ?", (str(r[1]), str(r[0])))
                        role_row = await self.bot.cursor.fetchone()

                        embed = discord.Embed(title=f"✅サイトが復旧しました。", description=r[1], color=self.bot.success_color, timestamp=datetime.datetime.now())

                        if role_row:
                            await channel.send(embed=embed, content=f"<@&{role_row[2]}>")
                        else:
                            await channel.send(embed=embed)

    @tasks.loop(minutes=1)
    async def check_sites_loop(self):
        await self.bot.cursor.execute("SELECT guild_id, url, last_stats FROM watch_sites") 
        rows = await self.bot.cursor.fetchall()
        for r in rows:
            try:
                asyncio.create_task(self.check_sites_task(r))
            except:
                continue

    @tasks.loop(seconds=10)
    async def check_status_loop(self):
        await self.bot.change_presence(activity=discord.CustomActivity(name=self.bot.status_text))

    @commands.Cog.listener("on_ready")
    async def on_ready_check_start(self):
        self.check_sites_loop.start()
        self.check_status_loop.start()
        print("チェックを開始します。")

        self.bot.status_text = "/stats"

async def setup(bot):
    await bot.add_cog(CheckCog(bot))