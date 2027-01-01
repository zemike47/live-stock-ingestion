// import { useEffect, useState } from "react";
import { lazy, Suspense, useEffect, useState } from "react";
import StockCard from "./components/StockCard";
import ConnectionStatus from "./components/ConnectionStatus";
// import StockHistoryChart from "./components/StockHistoryChart";
const StockHistoryChart = lazy(() => import("./components/StockHistoryChart"));

import { getInitialStockPrices } from "./services/stockApi";
import { useStockWebSocket } from "./hooks/useStockWebSocket";

import type { StockQuote } from "./types/stock";

import "./App.css";

const SYMBOLS = ["AAPL", "TSLA", "MSFT"];

// Merge quotes without allowing older data to overwrite newer data.
function mergeStockQuotes(
  previousStocks: Record<string, StockQuote>,
  incomingStocks: StockQuote[]
): Record<string, StockQuote> {
  const updatedStocks = { ...previousStocks };

  for (const stock of incomingStocks) {
    const existing = updatedStocks[stock.symbol];

    if (!existing || stock.timestamp > existing.timestamp) {
      updatedStocks[stock.symbol] = stock;
    }
  }

  return updatedStocks;
}

function App() {
  const [initialStocks, setInitialStocks] = useState<
    Record<string, StockQuote>
  >({});

  const [selectedSymbol, setSelectedSymbol] = useState("AAPL");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const { status, quotes: liveQuotes, connectionCount } = useStockWebSocket();

  // 1. Fetch initial stock prices through REST API.
  useEffect(() => {
    let cancelled = false;

    async function loadStocks() {
      try {
        const stocks = await getInitialStockPrices(SYMBOLS);

        if (!cancelled) {
          setInitialStocks((previousStocks) =>
            mergeStockQuotes(previousStocks, stocks)
          );

          setError(null);
        }
      } catch (err) {
        if (!cancelled) {
          console.error("Failed to fetch initial stock prices:", err);
          setError("Unable to fetch initial stock prices.");
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadStocks();

    return () => {
      cancelled = true;
    };
  }, []);

  // 2. Refresh latest prices after WebSocket reconnection.
  useEffect(() => {
    // The initial REST request already handles the first connection.
    // We only need another REST request after reconnection.
    if (connectionCount <= 1) return;

    let cancelled = false;

    async function refreshLatestStocks() {
      try {
        console.log(
          "Refreshing latest stock prices after WebSocket reconnection..."
        );

        const refreshedStocks = await getInitialStockPrices(SYMBOLS);

        if (cancelled) return;

        setInitialStocks((previousStocks) =>
          mergeStockQuotes(previousStocks, refreshedStocks)
        );

        setError(null);

        console.log("Latest stock prices synchronized.");
      } catch (err) {
        if (!cancelled) {
          console.error("Failed to synchronize stock prices:", err);
        }
      }
    }

    refreshLatestStocks();

    return () => {
      cancelled = true;
    };
  }, [connectionCount]);

  // 3. Choose the newest quote between REST and WebSocket.
  const stocks = SYMBOLS.map((symbol) => {
    const liveQuote = liveQuotes[symbol];
    const latestSnapshot = initialStocks[symbol];

    if (!liveQuote) return latestSnapshot;
    if (!latestSnapshot) return liveQuote;

    return liveQuote.timestamp >= latestSnapshot.timestamp
      ? liveQuote
      : latestSnapshot;
  }).filter((stock): stock is StockQuote => stock !== undefined);

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <div>
          <p className="eyebrow">MARKET OVERVIEW</p>

          <h1>Live Stock Dashboard</h1>

          <p className="subtitle">
            Monitor stock prices and market movements in real time.
          </p>
        </div>

        <ConnectionStatus status={status} />
      </header>

      <main>
        {/* Live stock cards */}
        <section className="stocks-section">
          <div className="section-header">
            <div>
              <h2>My Watchlist</h2>
              <p>AAPL, TSLA and MSFT</p>
            </div>

            <span className="stock-count">{stocks.length} stocks</span>
          </div>

          {loading && stocks.length === 0 && (
            <p className="message">Loading stock prices...</p>
          )}

          {error && <p className="error-message">{error}</p>}

          {!loading && stocks.length === 0 && (
            <p className="message">No stock prices available.</p>
          )}

          <div className="stock-grid">
            {stocks.map((stock) => (
              <StockCard key={stock.symbol} stock={stock} />
            ))}
          </div>
        </section>

        {/* Historical price chart */}
        <section className="history-section">
          <div className="section-header">
            <div>
              <h2>Historical Price Analysis</h2>
              <p>Stock price history stored in PostgreSQL</p>
            </div>

            <select
              value={selectedSymbol}
              onChange={(event) => setSelectedSymbol(event.target.value)}
              className="stock-selector"
            >
              {SYMBOLS.map((symbol) => (
                <option key={symbol} value={symbol}>
                  {symbol}
                </option>
              ))}
            </select>
          </div>

          <Suspense
            fallback={
              <div className="chart-message">Loading chart component...</div>
            }
          >
            <StockHistoryChart
              key={`${selectedSymbol}-${connectionCount}`}
              symbol={selectedSymbol}
              liveQuote={liveQuotes[selectedSymbol]}
            />
          </Suspense>
        </section>
      </main>

      <footer className="dashboard-footer">
        Live Stock Price Ingestion System
      </footer>
    </div>
  );
}

export default App;
