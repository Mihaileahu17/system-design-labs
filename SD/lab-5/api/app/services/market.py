"""Public market-data reads (Lab 3 components: StockCatalogService, PriceService, HistoryService).

Every method is a Lab 5 STUB and raises NotImplementedError, served as 501.
Implementations read accepted data (replicas, L1, Redis; Lab 4) and never call
the Market Data Provider.
"""

from ..schemas.enums import Exchange, HistoryRange, Sector, SecurityType
from ..schemas.market import (
    MarketOverview,
    PriceHistory,
    PriceQuote,
    StockDetail,
    StockList,
    TrendingList,
)


def _stub(operation_id: str) -> NotImplementedError:
    return NotImplementedError(f"{operation_id} is a Lab 5 stub")


class StockCatalogService:
    """Overview, trending, filter and search over active Stocks."""

    def get_overview(self) -> MarketOverview:
        raise _stub("getMarketOverview")

    def list_trending(self, limit: int) -> TrendingList:
        raise _stub("listTrendingStocks")

    def list_stocks(
        self,
        query: str | None,
        exchange: Exchange | None,
        sector: Sector | None,
        security_type: SecurityType | None,
        limit: int,
        cursor: str | None,
    ) -> StockList:
        raise _stub("listStocks")

    def get_stock(self, symbol: str) -> StockDetail:
        raise _stub("getStock")


class PriceService:
    """Latest accepted price; the only place where the freshness rule is applied."""

    def get_quote(self, symbol: str) -> PriceQuote:
        raise _stub("getStockPrice")


class HistoryService:
    """Daily bars, split-adjusted."""

    def get_history(self, symbol: str, range_: HistoryRange) -> PriceHistory:
        raise _stub("getStockHistory")
