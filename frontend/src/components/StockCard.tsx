import type { StockQuote } from "../types/stock";

interface StockCardProps {
  stock: StockQuote;
}

function StockCard({ stock }: StockCardProps) {
  const price = Number(stock.price);
  const change = Number(stock.change);
  const percentageChange = Number(stock.percentage_change);

  const isPositive = change >= 0;

  const currencyFormatter = new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  });

  return (
    <article className="stock-card">
      <div className="stock-card-header">
        <h2>{stock.symbol}</h2>

        <span
          className={`change-badge ${isPositive ? "positive" : "negative"}`}
        >
          {isPositive ? "▲" : "▼"} {Math.abs(percentageChange).toFixed(2)}%
        </span>
      </div>

      <p className="stock-price">{currencyFormatter.format(price)}</p>

      <p
        className={`stock-change ${
          isPositive ? "positive-text" : "negative-text"
        }`}
      >
        {change >= 0 ? "+" : ""}
        {currencyFormatter.format(change)}
      </p>

      <div className="stock-details">
        <div>
          <span>Day high</span>
          <strong>{currencyFormatter.format(Number(stock.high))}</strong>
        </div>

        <div>
          <span>Day low</span>
          <strong>{currencyFormatter.format(Number(stock.low))}</strong>
        </div>

        <div>
          <span>Open</span>
          <strong>{currencyFormatter.format(Number(stock.open))}</strong>
        </div>

        <div>
          <span>Previous close</span>
          <strong>
            {currencyFormatter.format(Number(stock.previous_close))}
          </strong>
        </div>
      </div>

      <p className="stock-updated">
        Last quote: {new Date(stock.timestamp * 1000).toLocaleTimeString()}
      </p>
    </article>
  );
}

export default StockCard;
