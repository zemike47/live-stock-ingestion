import { useEffect, useState } from "react";

import type { ConnectionStatus, StockQuote } from "../types/stock";

interface UseStockWebSocketReturn {
  status: ConnectionStatus;
  quotes: Record<string, StockQuote>;
  connectionCount: number;
}

export function useStockWebSocket(): UseStockWebSocketReturn {
  const [status, setStatus] = useState<ConnectionStatus>("connecting");

  const [quotes, setQuotes] = useState<Record<string, StockQuote>>({});

  const [connectionCount, setConnectionCount] = useState(0);

  useEffect(() => {
    const url = import.meta.env.VITE_WS_URL;

    if (!url) {
      console.error("VITE_WS_URL is not configured.");
      setStatus("disconnected");
      return;
    }

    let socket: WebSocket | null = null;
    let reconnectTimer: ReturnType<typeof setTimeout> | null = null;

    let retryAttempt = 0;
    let shouldReconnect = true;

    function scheduleReconnect() {
      if (!shouldReconnect || reconnectTimer !== null) {
        return;
      }

      const delay = Math.min(1000 * 2 ** retryAttempt, 30000);

      retryAttempt++;

      console.log(`WebSocket reconnecting in ${delay / 1000} seconds...`);

      reconnectTimer = setTimeout(() => {
        reconnectTimer = null;
        connect();
      }, delay);
    }

    function connect() {
      if (!shouldReconnect) return;

      setStatus("connecting");

      try {
        socket = new WebSocket(url);
      } catch (error) {
        console.error("WebSocket connection failed:", error);
        setStatus("disconnected");
        scheduleReconnect();
        return;
      }

      socket.onopen = () => {
        if (!shouldReconnect) return;

        console.log("WebSocket connected.");

        retryAttempt = 0;

        // Count every successful connection, including the first one.
        setConnectionCount((count) => count + 1);

        setStatus("connected");
      };

      socket.onmessage = (event: MessageEvent) => {
        try {
          const quote = JSON.parse(event.data) as StockQuote;

          if (!quote.symbol) return;

          setQuotes((previousQuotes) => ({
            ...previousQuotes,
            [quote.symbol]: quote,
          }));
        } catch (error) {
          console.error("Failed to parse stock update:", error);
        }
      };

      socket.onerror = (error) => {
        console.error("WebSocket error:", error);
      };

      socket.onclose = () => {
        if (!shouldReconnect) return;

        console.log("WebSocket disconnected.");

        setStatus("disconnected");
        scheduleReconnect();
      };
    }

    connect();

    return () => {
      shouldReconnect = false;

      if (reconnectTimer !== null) {
        clearTimeout(reconnectTimer);
      }

      socket?.close();
    };
  }, []);

  return {
    status,
    quotes,
    connectionCount,
  };
}
