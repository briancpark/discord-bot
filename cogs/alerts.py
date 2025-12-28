import discord
from discord.ext import commands, tasks
from services.coingecko import CoinGeckoAPI
from utils.embeds import (
    create_alert_embed,
    create_alert_list_embed,
    create_error_embed,
    create_success_embed
)
import config

class Alerts(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.api = CoinGeckoAPI()
        self.alerts = {}
        self.check_alerts_task.start()

    async def cog_unload(self):
        self.check_alerts_task.cancel()
        await self.api.close()

    @commands.command(name='alert', help='Set a price alert (e.g., !alert bitcoin above 50000)')
    async def alert(self, ctx, crypto: str, condition: str, price: float):
        async with ctx.typing():
            if condition.lower() not in ['above', 'below']:
                embed = create_error_embed(
                    "Invalid condition. Please use 'above' or 'below'.\n"
                    "Example: `!alert bitcoin above 50000`"
                )
                await ctx.send(embed=embed)
                return

            if price <= 0:
                embed = create_error_embed("Price must be a positive number.")
                await ctx.send(embed=embed)
                return

            coin_id = crypto.lower()
            coin_data = await self.api.get_coin_info(coin_id)

            if not coin_data or not coin_data.get('current_price'):
                embed = create_error_embed(
                    f"Could not find cryptocurrency '{crypto}'. "
                    f"Use `!search {crypto}` to find the correct name."
                )
                await ctx.send(embed=embed)
                return

            user_id = ctx.author.id

            if user_id not in self.alerts:
                self.alerts[user_id] = []

            if len(self.alerts[user_id]) >= 10:
                embed = create_error_embed(
                    "You have reached the maximum of 10 alerts. "
                    "Please remove some alerts using `!removealert <number>` before adding new ones."
                )
                await ctx.send(embed=embed)
                return

            alert = {
                'user_id': user_id,
                'channel_id': ctx.channel.id,
                'coin_id': coin_id,
                'coin_name': coin_data.get('name'),
                'condition': condition.lower(),
                'target_price': price
            }

            self.alerts[user_id].append(alert)

            embed = create_success_embed(
                f"Alert set for **{coin_data.get('name')}**!\n"
                f"You will be notified when the price goes **{condition.lower()}** ${price:,.2f}\n\n"
                f"Current price: ${coin_data.get('current_price'):,.2f}"
            )
            await ctx.send(embed=embed)

    @commands.command(name='alerts', help='List your active price alerts')
    async def alerts_list(self, ctx):
        user_id = ctx.author.id
        user_alerts = self.alerts.get(user_id, [])

        embed = create_alert_list_embed(user_alerts, ctx.author.name)
        await ctx.send(embed=embed)

    @commands.command(name='removealert', help='Remove a price alert by number')
    async def remove_alert(self, ctx, alert_number: int):
        user_id = ctx.author.id

        if user_id not in self.alerts or not self.alerts[user_id]:
            embed = create_error_embed("You have no active alerts to remove.")
            await ctx.send(embed=embed)
            return

        if alert_number < 1 or alert_number > len(self.alerts[user_id]):
            embed = create_error_embed(
                f"Invalid alert number. Please specify a number between 1 and {len(self.alerts[user_id])}."
            )
            await ctx.send(embed=embed)
            return

        removed_alert = self.alerts[user_id].pop(alert_number - 1)

        if not self.alerts[user_id]:
            del self.alerts[user_id]

        embed = create_success_embed(
            f"Alert removed for **{removed_alert.get('coin_name')}** "
            f"({removed_alert.get('condition')} ${removed_alert.get('target_price'):,.2f})"
        )
        await ctx.send(embed=embed)

    @tasks.loop(seconds=config.ALERT_CHECK_INTERVAL)
    async def check_alerts_task(self):
        if not self.alerts:
            return

        for user_id, user_alerts in list(self.alerts.items()):
            alerts_to_remove = []

            for idx, alert in enumerate(user_alerts):
                try:
                    current_price = await self.api.get_price(alert['coin_id'])

                    if current_price is None:
                        continue

                    should_trigger = False
                    if alert['condition'] == 'above' and current_price >= alert['target_price']:
                        should_trigger = True
                    elif alert['condition'] == 'below' and current_price <= alert['target_price']:
                        should_trigger = True

                    if should_trigger:
                        channel = self.bot.get_channel(alert['channel_id'])
                        if channel:
                            user = await self.bot.fetch_user(user_id)
                            embed = create_alert_embed(
                                alert['condition'],
                                alert['coin_name'],
                                alert['target_price'],
                                current_price
                            )
                            await channel.send(f"{user.mention}", embed=embed)

                        alerts_to_remove.append(idx)

                except Exception as e:
                    print(f"Error checking alert: {e}")
                    continue

            for idx in reversed(alerts_to_remove):
                user_alerts.pop(idx)

            if not user_alerts:
                del self.alerts[user_id]

    @check_alerts_task.before_loop
    async def before_check_alerts(self):
        await self.bot.wait_until_ready()

    @alert.error
    async def alert_error(self, ctx, error):
        if isinstance(error, commands.MissingRequiredArgument):
            embed = create_error_embed(
                "Invalid alert format. Use: `!alert <crypto> <above/below> <price>`\n"
                "Example: `!alert bitcoin above 50000`"
            )
            await ctx.send(embed=embed)
        elif isinstance(error, commands.BadArgument):
            embed = create_error_embed(
                "Invalid price format. Please provide a valid number.\n"
                "Example: `!alert ethereum below 2000`"
            )
            await ctx.send(embed=embed)

    @remove_alert.error
    async def remove_alert_error(self, ctx, error):
        if isinstance(error, commands.MissingRequiredArgument):
            embed = create_error_embed(
                "Please specify the alert number to remove.\n"
                "Use `!alerts` to see your alert numbers."
            )
            await ctx.send(embed=embed)
        elif isinstance(error, commands.BadArgument):
            embed = create_error_embed("Please provide a valid alert number.")
            await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Alerts(bot))
