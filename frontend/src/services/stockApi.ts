import api from "./api";

import type { StockQuote, HistoricalStockPrice } from "../types/stock";

export async function getLatestStockPrice(symbol: string): Promise<StockQuote> {
  const response = await api.get<StockQuote>(
    `/stocks/${encodeURIComponent(symbol)}/latest`
  );

  return response.data;
}

export async function getInitialStockPrices(
  symbols: string[]
): Promise<StockQuote[]> {
  return Promise.all(symbols.map((symbol) => getLatestStockPrice(symbol)));
}

export async function getStockPriceHistory(
  symbol: string
): Promise<HistoricalStockPrice[]> {
  const response = await api.get<HistoricalStockPrice[]>(
    `/stocks/${encodeURIComponent(symbol)}/history`
  );

  return response.data;
}
