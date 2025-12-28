import discord
from typing import Dict, List, Optional

def create_price_embed(coin_data: Dict) -> discord.Embed:
    price = coin_data.get('current_price', 0)
    change_24h = coin_data.get('price_change_24h', 0)

    color = discord.Color.green() if change_24h >= 0 else discord.Color.red()

    embed = discord.Embed(
        title=f"{coin_data.get('name')} ({coin_data.get('symbol')})",
        color=color
    )

    if coin_data.get('image'):
        embed.set_thumbnail(url=coin_data['image'])

    embed.add_field(
        name="Current Price",
        value=f"${price:,.2f}" if price else "N/A",
        inline=True
    )

    change_symbol = "+" if change_24h >= 0 else ""
    embed.add_field(
        name="24h Change",
        value=f"{change_symbol}{change_24h:.2f}%" if change_24h is not None else "N/A",
        inline=True
    )

    market_cap = coin_data.get('market_cap')
    if market_cap:
        embed.add_field(
            name="Market Cap",
            value=f"${market_cap:,.0f}",
            inline=True
        )

    high_24h = coin_data.get('high_24h')
    low_24h = coin_data.get('low_24h')
    if high_24h and low_24h:
        embed.add_field(
            name="24h High",
            value=f"${high_24h:,.2f}",
            inline=True
        )
        embed.add_field(
            name="24h Low",
            value=f"${low_24h:,.2f}",
            inline=True
        )

    embed.set_footer(text="Data provided by CoinGecko")

    return embed

def create_comparison_embed(coin1_data: Dict, coin2_data: Dict) -> discord.Embed:
    embed = discord.Embed(
        title="Cryptocurrency Comparison",
        color=discord.Color.blue()
    )

    price1 = coin1_data.get('current_price', 0)
    price2 = coin2_data.get('current_price', 0)
    change1 = coin1_data.get('price_change_24h', 0)
    change2 = coin2_data.get('price_change_24h', 0)

    embed.add_field(
        name=f"{coin1_data.get('name')} ({coin1_data.get('symbol')})",
        value=f"**Price:** ${price1:,.2f}\n**24h:** {change1:+.2f}%",
        inline=True
    )

    embed.add_field(
        name=f"{coin2_data.get('name')} ({coin2_data.get('symbol')})",
        value=f"**Price:** ${price2:,.2f}\n**24h:** {change2:+.2f}%",
        inline=True
    )

    better_performer = coin1_data.get('name') if change1 > change2 else coin2_data.get('name')
    embed.add_field(
        name="Better 24h Performance",
        value=better_performer,
        inline=False
    )

    embed.set_footer(text="Data provided by CoinGecko")

    return embed

def create_top_coins_embed(coins: List[Dict]) -> discord.Embed:
    embed = discord.Embed(
        title="Top Cryptocurrencies by Market Cap",
        color=discord.Color.gold()
    )

    for coin in coins:
        rank = coin.get('rank', 'N/A')
        name = coin.get('name', 'Unknown')
        symbol = coin.get('symbol', '')
        price = coin.get('current_price', 0)
        change = coin.get('price_change_24h', 0)

        change_symbol = "+" if change >= 0 else ""
        change_emoji = "📈" if change >= 0 else "📉"

        embed.add_field(
            name=f"{rank}. {name} ({symbol})",
            value=f"${price:,.2f} {change_emoji} {change_symbol}{change:.2f}%",
            inline=False
        )

    embed.set_footer(text="Data provided by CoinGecko")

    return embed

def create_search_results_embed(coins: List[Dict]) -> discord.Embed:
    embed = discord.Embed(
        title="Search Results",
        description="Here are the cryptocurrencies matching your search:",
        color=discord.Color.blue()
    )

    for coin in coins:
        rank = coin.get('market_cap_rank', 'N/A')
        name = coin.get('name', 'Unknown')
        symbol = coin.get('symbol', '')
        coin_id = coin.get('id', '')

        rank_text = f"Rank: {rank}" if rank != 'N/A' else "Unranked"
        embed.add_field(
            name=f"{name} ({symbol})",
            value=f"{rank_text}\nID: `{coin_id}`",
            inline=False
        )

    embed.set_footer(text="Use the coin ID or symbol with !price command")

    return embed

def create_alert_embed(alert_type: str, coin_name: str, target_price: float, current_price: float) -> discord.Embed:
    embed = discord.Embed(
        title="🚨 Price Alert Triggered!",
        color=discord.Color.orange()
    )

    embed.add_field(
        name="Cryptocurrency",
        value=coin_name,
        inline=True
    )

    embed.add_field(
        name="Target Price",
        value=f"${target_price:,.2f}",
        inline=True
    )

    embed.add_field(
        name="Current Price",
        value=f"${current_price:,.2f}",
        inline=True
    )

    embed.add_field(
        name="Condition",
        value=f"Price went {alert_type} ${target_price:,.2f}",
        inline=False
    )

    embed.set_footer(text="This alert has been automatically removed")

    return embed

def create_alert_list_embed(alerts: List[Dict], username: str) -> discord.Embed:
    embed = discord.Embed(
        title=f"Active Alerts for {username}",
        color=discord.Color.blue()
    )

    if not alerts:
        embed.description = "You have no active alerts."
    else:
        for idx, alert in enumerate(alerts, 1):
            coin_name = alert.get('coin_name', 'Unknown')
            condition = alert.get('condition', '')
            target_price = alert.get('target_price', 0)

            embed.add_field(
                name=f"{idx}. {coin_name}",
                value=f"Alert when price goes **{condition}** ${target_price:,.2f}",
                inline=False
            )

    embed.set_footer(text="Use !removealert <number> to remove an alert")

    return embed

def create_error_embed(error_message: str) -> discord.Embed:
    embed = discord.Embed(
        title="Error",
        description=error_message,
        color=discord.Color.red()
    )

    return embed

def create_success_embed(message: str) -> discord.Embed:
    embed = discord.Embed(
        title="Success",
        description=message,
        color=discord.Color.green()
    )

    return embed
