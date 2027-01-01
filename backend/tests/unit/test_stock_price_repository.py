from unittest.mock import MagicMock

from app.database.repositories import StockPriceRepository
from app.database.stock_price import StockPrice


def test_create_saves_stock_price():
    db = MagicMock()

    result = StockPriceRepository.create(
        db=db,
        symbol="aapl",
        price=250.50,
        source="finnhub",
    )

    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(result)

    assert isinstance(result, StockPrice)
    assert result.symbol == "AAPL"
    assert result.price == 250.50
    assert result.source == "finnhub"


def test_get_latest_returns_latest_stock_price():
    db = MagicMock()

    expected_stock = StockPrice(
        symbol="AAPL",
        price=250.50,
        source="finnhub",
    )

    db.scalars.return_value.first.return_value = expected_stock

    result = StockPriceRepository.get_latest(db, "aapl")

    assert result == expected_stock
    db.scalars.assert_called_once()


def test_get_latest_returns_none_when_missing():
    db = MagicMock()
    db.scalars.return_value.first.return_value = None

    result = StockPriceRepository.get_latest(db, "AAPL")

    assert result is None


def test_get_history_returns_stock_prices():
    db = MagicMock()

    expected_stocks = [
        StockPrice(symbol="AAPL", price=250.50, source="finnhub"),
        StockPrice(symbol="AAPL", price=251.00, source="finnhub"),
    ]

    db.scalars.return_value.all.return_value = expected_stocks

    result = StockPriceRepository.get_history(db, "aapl")

    assert result == expected_stocks
    assert len(result) == 2
    db.scalars.assert_called_once()


def test_get_history_respects_limit():
    db = MagicMock()

    expected_stocks = [
        StockPrice(symbol="AAPL", price=250.50, source="finnhub"),
    ]

    db.scalars.return_value.all.return_value = expected_stocks

    result = StockPriceRepository.get_history(
        db,
        "AAPL",
        limit=1,
    )

    assert len(result) == 1
    db.scalars.assert_called_once()