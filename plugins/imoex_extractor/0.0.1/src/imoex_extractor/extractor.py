import logging
import asyncio
import aiohttp
import pandas as pd


class Extractor:

    def __init__(self):
        self.adaptor = None

    async def handle(self, msg):
        command = msg.get('command')
        sender = msg.get('sender')
        if command == 'start':
            await self.start(sender)
        elif command == 'get_imoex':
            await self.get_imoex(sender)
        else:
            return False
        return True

    async def start(self, recipient):
        if recipient:
            await self.adaptor.send(self.adaptor.get_msg('started', None, recipient))

    async def get_imoex(self, recipient):
        async with aiohttp.ClientSession() as session:
            till_date, df = await get_index_data(session)
            if df is None or till_date is None:
                logging.warning('Failed to retrieve index data')
                return
            tickers = df['ticker'].tolist()
            closing_prices = await get_closing_prices(session, tickers, till_date)
            processed_prices = []
            for price in closing_prices:
                if isinstance(price, Exception):
                    processed_prices.append(None)
                else:
                    processed_prices.append(price)
            df['closing_price'] = processed_prices
            data = df.to_csv(index=False, sep=',', lineterminator=';')
            body = {'data': data}
            if recipient:
                await self.adaptor.send(self.adaptor.get_msg('imoex', body, recipient))


async def get_index_data(session):
    url = "https://iss.moex.com/iss/statistics/engines/stock/markets/index/analytics/IMOEX.json?limit=100"
    try:
        async with session.get(url) as response:
            response.raise_for_status()
            data = await response.json()
            till_date = data.get('analytics.dates').get('data')[0][1]
            analytics_data = data.get('analytics').get('data')
            df = pd.DataFrame(analytics_data, columns=data.get('analytics').get('columns'))
            df = df[['ticker', 'weight']]
            df['weight'] = (df['weight'] / 100).round(4)
            return till_date, df
    except aiohttp.ClientError as e:
        logging.error(f"Error receiving index data: {e}")
        return None, None


async def get_closing_price(session, ticker, date):
    url = f"https://iss.moex.com/iss/history/engines/stock/markets/shares/boards/TQBR/securities/{ticker}.json"
    params = {
        'from': date,
        'till': date
    }
    try:
        async with session.get(url, params=params) as response:
            response.raise_for_status()
            data = await response.json()
            history_data = data['history']['data']
            if history_data:
                columns = data['history']['columns']
                close_idx = columns.index('LEGALCLOSEPRICE')
                closing_price = history_data[0][close_idx]
                return closing_price
            else:
                logging.warning(f'No data for {ticker} as of {date}')
                return None
    except aiohttp.ClientError as e:
        logging.error(f'Error receiving price for {ticker}: {e}')
        return None


async def get_closing_prices(session, tickers, till_date):
    tasks = [get_closing_price(session, ticker, till_date) for ticker in tickers]
    return await asyncio.gather(*tasks, return_exceptions=True)
