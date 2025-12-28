import discord
from discord.ext import commands
from services.coingecko import CoinGeckoAPI
from utils.embeds import (
    create_price_embed,
    create_comparison_embed,
    create_top_coins_embed,
    create_search_results_embed,
    create_error_embed
)

class Crypto(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.api = CoinGeckoAPI()

    async def cog_unload(self):
        await self.api.close()

    @commands.command(name='price', help='Get the current price of a cryptocurrency')
    async def price(self, ctx, crypto: str):
        async with ctx.typing():
            coin_id = crypto.lower()
            coin_data = await self.api.get_coin_info(coin_id)

            if not coin_data or not coin_data.get('current_price'):
                search_results = await self.api.search_coin(crypto)
                if search_results:
                    embed = create_error_embed(
                        f"Could not find '{crypto}'. Did you mean one of these?\n"
                        f"Try: `!search {crypto}`"
                    )
                else:
                    embed = create_error_embed(
                        f"Could not find cryptocurrency '{crypto}'. "
                        f"Please check the name or symbol and try again."
                    )
                await ctx.send(embed=embed)
                return

            embed = create_price_embed(coin_data)
            await ctx.send(embed=embed)

    @commands.command(name='search', help='Search for a cryptocurrency by name')
    async def search(self, ctx, *, query: str):
        async with ctx.typing():
            results = await self.api.search_coin(query)

            if not results:
                embed = create_error_embed(
                    f"No results found for '{query}'. Please try a different search term."
                )
                await ctx.send(embed=embed)
                return

            embed = create_search_results_embed(results)
            await ctx.send(embed=embed)

    @commands.command(name='compare', help='Compare two cryptocurrencies')
    async def compare(self, ctx, crypto1: str, crypto2: str):
        async with ctx.typing():
            coin1_data = await self.api.get_coin_info(crypto1.lower())
            coin2_data = await self.api.get_coin_info(crypto2.lower())

            if not coin1_data or not coin1_data.get('current_price'):
                embed = create_error_embed(
                    f"Could not find '{crypto1}'. Use `!search {crypto1}` to find the correct name."
                )
                await ctx.send(embed=embed)
                return

            if not coin2_data or not coin2_data.get('current_price'):
                embed = create_error_embed(
                    f"Could not find '{crypto2}'. Use `!search {crypto2}` to find the correct name."
                )
                await ctx.send(embed=embed)
                return

            embed = create_comparison_embed(coin1_data, coin2_data)
            await ctx.send(embed=embed)

    @commands.command(name='top', help='Show top cryptocurrencies by market cap')
    async def top(self, ctx, limit: int = 5):
        async with ctx.typing():
            if limit < 1 or limit > 10:
                embed = create_error_embed("Please specify a number between 1 and 10.")
                await ctx.send(embed=embed)
                return

            coins = await self.api.get_top_coins(limit)

            if not coins:
                embed = create_error_embed("Could not fetch top cryptocurrencies. Please try again later.")
                await ctx.send(embed=embed)
                return

            embed = create_top_coins_embed(coins)
            await ctx.send(embed=embed)

    @price.error
    async def price_error(self, ctx, error):
        if isinstance(error, commands.MissingRequiredArgument):
            embed = create_error_embed("Please specify a cryptocurrency. Example: `!price bitcoin`")
            await ctx.send(embed=embed)

    @search.error
    async def search_error(self, ctx, error):
        if isinstance(error, commands.MissingRequiredArgument):
            embed = create_error_embed("Please specify a search term. Example: `!search cardano`")
            await ctx.send(embed=embed)

    @compare.error
    async def compare_error(self, ctx, error):
        if isinstance(error, commands.MissingRequiredArgument):
            embed = create_error_embed(
                "Please specify two cryptocurrencies to compare. Example: `!compare bitcoin ethereum`"
            )
            await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Crypto(bot))
