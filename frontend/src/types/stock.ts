export interface StockQuote {
  symbol: string;
  price: string;
  change: string;
  percentage_change: string;
  high: string;
  low: string;
  open: string;
  previous_close: string;
  timestamp: number;
}

export interface HistoricalStockPrice {
  id: number;
  symbol: string;
  price: string;
  recorded_at: string;
  source: string | null;
}

export type ConnectionStatus = "connecting" | "connected" | "disconnected";
