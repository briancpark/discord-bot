import discord
from discord.ext import commands
import config
import asyncio

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix=config.COMMAND_PREFIX, intents=intents)

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} server(s)')

async def load_extensions():
    await bot.load_extension('cogs.crypto')
    await bot.load_extension('cogs.alerts')
    print('All cogs loaded successfully')

async def main():
    async with bot:
        await load_extensions()
        await bot.start(config.DISCORD_BOT_TOKEN)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('\nBot shutting down...')
