import { useEffect, useState } from "react";

import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { getStockPriceHistory } from "../services/stockApi";

import type { HistoricalStockPrice, StockQuote } from "../types/stock";

interface StockHistoryChartProps {
  symbol: string;
  liveQuote?: StockQuote;
}

interface ChartData {
  timestamp: number;
  price: number;
}

function StockHistoryChart({ symbol, liveQuote }: StockHistoryChartProps) {
  const [history, setHistory] = useState<HistoricalStockPrice[]>([]);
  const [livePoints, setLivePoints] = useState<ChartData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch historical records from PostgreSQL
  useEffect(() => {
    let cancelled = false;

    async function loadHistory() {
      setLoading(true);
      setError(null);
      setHistory([]);
      setLivePoints([]);

      try {
        const records = await getStockPriceHistory(symbol);

        if (cancelled) return;

        // Display records from oldest to newest
        const orderedRecords = [...records].sort(
          (a, b) =>
            new Date(a.recorded_at).getTime() -
            new Date(b.recorded_at).getTime()
        );

        setHistory(orderedRecords);
      } catch (err) {
        if (!cancelled) {
          console.error("Failed to fetch stock history:", err);
          setError("Unable to load historical stock prices.");
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadHistory();

    return () => {
      cancelled = true;
    };
  }, [symbol]);

  // Append new prices received through WebSocket
  useEffect(() => {
    if (!liveQuote || liveQuote.symbol !== symbol) {
      return;
    }

    const newPoint: ChartData = {
      timestamp: Date.now(),
      price: Number(liveQuote.price),
    };

    setLivePoints((previousPoints) =>
      [...previousPoints, newPoint].slice(-100)
    );
  }, [liveQuote, symbol]);

  // Combine PostgreSQL history and live WebSocket updates
  const chartData: ChartData[] = [
    ...history.map((record) => ({
      timestamp: new Date(record.recorded_at).getTime(),
      price: Number(record.price),
    })),
    ...livePoints,
  ].sort((a, b) => a.timestamp - b.timestamp);

  const formatTime = (timestamp: number) =>
    new Date(timestamp).toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    });

  if (loading) {
    return (
      <div className="chart-message">Loading {symbol} historical prices...</div>
    );
  }

  if (error) {
    return <div className="chart-error">{error}</div>;
  }

  if (chartData.length === 0) {
    return (
      <div className="chart-message">
        No historical prices available for {symbol}.
      </div>
    );
  }

  const latestPrice = chartData[chartData.length - 1].price;

  return (
    <div className="history-card">
      <div className="history-card-header">
        <div>
          <h3>{symbol} Price History</h3>
          <p>
            {history.length} PostgreSQL records · {livePoints.length} live chart
            updates
          </p>
        </div>

        <strong>${latestPrice.toFixed(2)}</strong>
      </div>

      <div className="chart-container">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart
            data={chartData}
            margin={{
              top: 10,
              right: 20,
              left: 10,
              bottom: 10,
            }}
          >
            <CartesianGrid stroke="#263449" strokeDasharray="3 3" />

            <XAxis
              dataKey="timestamp"
              type="number"
              scale="time"
              domain={["dataMin", "dataMax"]}
              tickFormatter={formatTime}
              stroke="#94a3b8"
              minTickGap={30}
            />

            <YAxis
              domain={["auto", "auto"]}
              tickFormatter={(value: number) => `$${value.toFixed(2)}`}
              stroke="#94a3b8"
              width={80}
            />

            <Tooltip
              labelFormatter={(label) =>
                new Date(Number(label)).toLocaleString()
              }
              formatter={(value) => [
                `$${Number(value).toFixed(2)}`,
                "Stock Price",
              ]}
              contentStyle={{
                backgroundColor: "#151e30",
                border: "1px solid #334155",
                borderRadius: "8px",
                color: "#e5e7eb",
              }}
            />

            <Line
              type="monotone"
              dataKey="price"
              stroke="#22c55e"
              strokeWidth={2}
              dot={false}
              activeDot={{ r: 5 }}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export default StockHistoryChart;
