import aiohttp
from typing import Optional, Dict, List

class CoinGeckoAPI:
    BASE_URL = "https://api.coingecko.com/api/v3"

    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self._coin_cache: Optional[List[Dict]] = None

    async def get_session(self) -> aiohttp.ClientSession:
        if not self.session or self.session.closed:
            self.session = aiohttp.ClientSession()
        return self.session

    async def close(self):
        if self.session and not self.session.closed:
            await self.session.close()

    async def get_price(self, coin_id: str, currency: str = 'usd') -> Optional[float]:
        try:
            session = await self.get_session()
            url = f"{self.BASE_URL}/simple/price"
            params = {
                'ids': coin_id,
                'vs_currencies': currency
            }
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get(coin_id, {}).get(currency)
                return None
        except Exception as e:
            print(f"Error fetching price for {coin_id}: {e}")
            return None

    async def get_coin_info(self, coin_id: str) -> Optional[Dict]:
        try:
            session = await self.get_session()
            url = f"{self.BASE_URL}/coins/{coin_id}"
            params = {
                'localization': 'false',
                'tickers': 'false',
                'community_data': 'false',
                'developer_data': 'false'
            }
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return {
                        'id': data.get('id'),
                        'symbol': data.get('symbol', '').upper(),
                        'name': data.get('name'),
                        'current_price': data.get('market_data', {}).get('current_price', {}).get('usd'),
                        'market_cap': data.get('market_data', {}).get('market_cap', {}).get('usd'),
                        'price_change_24h': data.get('market_data', {}).get('price_change_percentage_24h'),
                        'high_24h': data.get('market_data', {}).get('high_24h', {}).get('usd'),
                        'low_24h': data.get('market_data', {}).get('low_24h', {}).get('usd'),
                        'image': data.get('image', {}).get('small')
                    }
                return None
        except Exception as e:
            print(f"Error fetching coin info for {coin_id}: {e}")
            return None

    async def search_coin(self, query: str) -> List[Dict]:
        try:
            session = await self.get_session()
            url = f"{self.BASE_URL}/search"
            params = {'query': query}
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    coins = data.get('coins', [])
                    return [
                        {
                            'id': coin.get('id'),
                            'symbol': coin.get('symbol', '').upper(),
                            'name': coin.get('name'),
                            'market_cap_rank': coin.get('market_cap_rank')
                        }
                        for coin in coins[:5]
                    ]
                return []
        except Exception as e:
            print(f"Error searching for {query}: {e}")
            return []

    async def get_top_coins(self, limit: int = 5) -> List[Dict]:
        try:
            session = await self.get_session()
            url = f"{self.BASE_URL}/coins/markets"
            params = {
                'vs_currency': 'usd',
                'order': 'market_cap_desc',
                'per_page': min(limit, 10),
                'page': 1,
                'sparkline': 'false'
            }
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return [
                        {
                            'rank': coin.get('market_cap_rank'),
                            'id': coin.get('id'),
                            'symbol': coin.get('symbol', '').upper(),
                            'name': coin.get('name'),
                            'current_price': coin.get('current_price'),
                            'price_change_24h': coin.get('price_change_percentage_24h'),
                            'market_cap': coin.get('market_cap')
                        }
                        for coin in data
                    ]
                return []
        except Exception as e:
            print(f"Error fetching top coins: {e}")
            return []

    async def validate_coin_id(self, coin_id: str) -> bool:
        result = await self.get_price(coin_id)
        return result is not None
