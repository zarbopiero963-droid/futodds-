"""Offline diagnostic book geometry for qualified integer price/size grids."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import accumulate


@dataclass(frozen=True)
class BookSnapshot:
    # The caller qualifies feed, instrument and currency/size unit in book_key.
    book_key: str
    event_sequence: int
    bids: tuple[tuple[int, int], ...]
    asks: tuple[tuple[int, int], ...]

    def __post_init__(self) -> None:
        if (not isinstance(self.book_key, str) or not self.book_key.strip()
                or type(self.event_sequence) is not int or self.event_sequence < 0):
            raise ValueError("Invalid book identity or sequence.")
        for levels, side in ((self.bids, "bid"), (self.asks, "ask")):
            if not isinstance(levels, tuple) or not 1 <= len(levels) <= 64:
                raise ValueError("A two-sided visible book with ≤64 levels per side is required.")
            for level in levels:
                if (not isinstance(level, tuple) or len(level) != 2
                        or any(type(v) is not int or v <= 0 for v in level)):
                    raise ValueError("Price ticks and displayed size units must be positive integers.")
            prices = tuple(price for price, _ in levels)
            if len(set(prices)) != len(prices) or prices != tuple(sorted(prices, reverse=side == "bid")):
                raise ValueError("Quotes must be unique and ordered best-to-worst.")
        if self.bids[0][0] >= self.asks[0][0]:
            raise ValueError("Locked or crossed quote state.")


def visible_book_geometry(book: BookSnapshot) -> tuple[Fraction, int]:
    """235: midpoint and spread in ticks, not execution prices."""
    bid, ask = book.bids[0][0], book.asks[0][0]
    return Fraction(bid + ask, 2), ask - bid


def visible_depth_profile(book: BookSnapshot) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """236: cumulative displayed sizes by rank; no padding for unobserved levels."""
    return tuple(accumulate(q for _, q in book.bids)), tuple(accumulate(q for _, q in book.asks))


def multilevel_order_flow(
    earlier: BookSnapshot, later: BookSnapshot, *, levels: int,
) -> tuple[int, ...]:
    """237: signed rank-by-rank queue changes from an unbroken eligible event pair."""
    if (type(levels) is not int or not 1 <= levels <= 64
            or earlier.book_key != later.book_key
            or later.event_sequence != earlier.event_sequence + 1):
        raise ValueError("Same book and consecutive, qualified events required.")
    if min(len(earlier.bids), len(earlier.asks), len(later.bids), len(later.asks)) < levels:
        raise ValueError("Not all requested price ranks were observed.")

    out = []
    for (p0, b0), (r0, a0), (p1, b1), (r1, a1) in zip(
        earlier.bids[:levels], earlier.asks[:levels], later.bids[:levels], later.asks[:levels],
    ):
        bid = (b1 if p1 >= p0 else 0) - (b0 if p1 <= p0 else 0)
        ask = (a1 if r1 <= r0 else 0) - (a0 if r1 >= r0 else 0)
        out.append(bid - ask)
    return tuple(out)
