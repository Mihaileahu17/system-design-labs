"""Private Watchlists (Lab 3 component: WatchlistService).

The service is built for one authenticated subject, so every method is scoped to
that owner: a Watchlist of another User is reported as not found (404), never 403.
Reads and writes go to the write leader (read-your-writes, Lab 4).

Every method is a Lab 5 STUB and raises NotImplementedError, served as 501.
"""

from uuid import UUID

from ..core.security import Subject
from ..schemas.watchlists import Watchlist, WatchlistItem, WatchlistList


def _stub(operation_id: str) -> NotImplementedError:
    return NotImplementedError(f"{operation_id} is a Lab 5 stub")


class WatchlistService:
    def __init__(self, subject: Subject):
        self.owner = subject

    def list_mine(self, limit: int, cursor: str | None) -> WatchlistList:
        raise _stub("listMyWatchlists")

    def get(self, watchlist_id: UUID) -> Watchlist:
        raise _stub("getWatchlist")

    def add_item(self, watchlist_id: UUID, symbol: str) -> tuple[WatchlistItem, bool]:
        """Return the item and whether it was created now (False: it was already present)."""
        raise _stub("addWatchlistItem")

    def remove_item(self, watchlist_id: UUID, symbol: str) -> None:
        """Succeeds also when the Stock is not in the Watchlist."""
        raise _stub("removeWatchlistItem")
