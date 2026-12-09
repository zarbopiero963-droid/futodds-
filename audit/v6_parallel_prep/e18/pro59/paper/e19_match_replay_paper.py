"""Private historical replay: exact virtual BACK/LAY, never an order gateway."""
from dataclasses import dataclass
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
import json
import re

_CLOCK = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
                    r"(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])")
_NUMBER = re.compile(r"(?:0|[1-9][0-9]{0,9})(?:\.[0-9]{1,8})?")


def clock(s):
    if type(s) is not str or _CLOCK.fullmatch(s) is None:
        raise ValueError("unambiguous observation time required")
    try:
        return datetime.fromisoformat(s.replace("Z","+00:00")).astimezone(timezone.utc)
    except OverflowError as exc:
        raise ValueError("invalid UTC clock") from exc


def decimal(s):
    if type(s) is not str or _NUMBER.fullmatch(s) is None:
        raise ValueError("exact nonnegative decimal string required")
    return Fraction(s)


def identifier(s):
    if type(s) is not str or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}",s):
        raise ValueError("stable opaque identifier required")
    return s


@dataclass(frozen=True)
class Quote:
    observed_at: str
    market: str
    selection: str
    side: str
    odds: str | None
    depth_backer_stake: str | None
    book_status: str
    attested: bool


@dataclass(frozen=True)
class Terminal:
    observed_at: str
    market: str
    selection: str
    outcome: str  # WIN/LOSE/VOID for this binary selection
    attested: bool


@dataclass(frozen=True)
class Ticket:
    entered_at: datetime
    quote_observed_at: datetime
    market: str
    selection: str
    side: str
    odds: Fraction
    stake: Fraction  # backer's stake convention for either side
    retrospective: bool

    @property
    def loss_exposure(self):
        return self.stake if self.side == "BACK" else (self.odds-1)*self.stake


@dataclass(frozen=True)
class EntryIntent:
    """Declarative action shared by manual entry and automatic backtest."""
    stake: str
    minimum_odds: str | None = None
    maximum_odds: str | None = None


@dataclass(frozen=True)
class ReplayStep:
    cursor: str
    market: str
    selection: str
    side: str
    entry: EntryIntent | None = None


def _text(x):
    return str(x) if x is not None else None


class PaperReplay:
    """One explicitly identified binary selection per market; use old data only.

    The caller must attest actual observation timestamps, settle markets under
    known binary rules, and attest available depth in backer-stake units. A
    label or timestamp parsed from an unverified archive is not an attestation.
    One-sided partial fills and real cash movements are not modeled.
    """

    def __init__(self, *, max_quote_age_seconds, commission):
        if type(max_quote_age_seconds) is not int or not 1 <= max_quote_age_seconds <= 600:
            raise ValueError("explicit bounded quote freshness required")
        self._age = max_quote_age_seconds
        self._commission = decimal(commission)
        if self._commission > 1:
            raise ValueError("commission must be a fraction of net positive P&L")
        self._cursor = None
        self._branch = 0
        self._ledgers = {0: []}

    @property
    def retrospective(self):
        return self._branch != 0

    def seek(self, cursor):
        t = clock(cursor)
        if self._cursor is not None and t < self._cursor:
            self._branch += 1
            self._ledgers[self._branch] = []
        self._cursor = t

    def _time(self):
        if self._cursor is None:
            raise ValueError("explicit historical replay cursor required")
        return self._cursor

    def _terminal(self, market, selection, terminals):
        prefix=[]
        for t in terminals:
            if t.market == market and t.selection == selection:
                ts=clock(t.observed_at)
                if ts < self._time():
                    prefix.append((ts,t))
        if not prefix:
            return False, None, None
        if any(t.attested is not True or t.outcome not in ("WIN","LOSE","VOID")
               for _, t in prefix) or len({t.outcome for _,t in prefix}) != 1:
            return True, None, None
        when,outcome=min((ts,t.outcome) for ts,t in prefix)
        return True, when, outcome

    def available_quote(self, quotes, terminals, *, market, selection, side):
        identifier(market); identifier(selection)
        if side not in ("BACK","LAY"):
            raise ValueError("explicit BACK or LAY required")
        if self._terminal(market,selection,terminals)[0]:
            return None
        cut=self._time()
        candidates=[]
        for q in quotes:
            # Market-wide suspension may omit selection and side; latest
            # matching update must not fall back to older valid liquidity.
            if q.market == market and q.selection in (selection,"*") and q.side in (side,"*"):
                timestamp=clock(q.observed_at)
                if timestamp < cut:
                    candidates.append((timestamp,q))
        if not candidates:
            return None
        ts=max(t for t,_ in candidates)
        latest=[item for t,item in candidates if t==ts]
        if len(latest) != 1 or (cut-ts).total_seconds() > self._age:
            return None
        q=latest[0]
        if (q.attested is not True or q.book_status != "OPEN" or q.selection != selection
                or q.side != side or q.odds is None or q.depth_backer_stake is None):
            return None
        try:
            odds,depth=decimal(q.odds),decimal(q.depth_backer_stake)
        except ValueError:
            return None
        if odds <= 1 or depth <= 0:
            return None
        return ts, odds, depth

    def record_virtual(self, quotes, terminals, *, market, selection, side, stake):
        amount=decimal(stake)
        if amount <= 0:
            raise ValueError("positive backer stake required")
        q=self.available_quote(quotes,terminals,market=market,selection=selection,side=side)
        if q is None:
            return None
        ts,odds,depth=q
        ledger=self._ledgers[self._branch]
        if any(ticket.market==market and ticket.selection!=selection for ticket in ledger):
            raise ValueError("one binary selection per market required")
        consumed=sum(t.stake for t in ledger if
                     (t.quote_observed_at,t.market,t.selection,t.side)==(ts,market,selection,side))
        if amount > depth-consumed:
            return None
        ticket=Ticket(self._time(),ts,market,selection,side,odds,amount,self.retrospective)
        ledger.append(ticket)
        return ticket

    def statement(self, *, market, selection, terminals):
        identifier(market); identifier(selection)
        matched=tuple(t for t in self._ledgers[self._branch]
                      if t.market==market and t.selection==selection and t.entered_at <= self._time())
        exposure=sum((t.loss_exposure for t in matched),Fraction(0))
        _,when,outcome=self._terminal(market,selection,terminals)
        if not matched or outcome is None or when is None or any(t.entered_at>=when for t in matched):
            return {"scope":"VIRTUAL_REPLAY","retrospective":self.retrospective,"settled":False,
                    "tickets":len(matched),"gross_loss_exposure":exposure,"gross":None,
                    "commission":None,"net":None}
        gross=Fraction(0)
        if outcome != "VOID":
            for t in matched:
                if t.side=="BACK":
                    gross+=(t.odds-1)*t.stake if outcome=="WIN" else -t.stake
                else:
                    gross+=-(t.odds-1)*t.stake if outcome=="WIN" else t.stake
        fee=max(Fraction(0),gross)*self._commission
        return {"scope":"VIRTUAL_REPLAY","retrospective":self.retrospective,"settled":True,
                "tickets":len(matched),"gross_loss_exposure":exposure,"gross":gross,
                "commission":fee,"net":gross-fee}

    def advance(self, step, quotes, terminals):
        """One forward-only step for a UI or a declarative backtest.

        A separate explicit seek() begins a retrospective branch if reversed.
        The report exposes only this requested side and realized prefix P&L;
        there is deliberately no archive length, next time, or outcome field.
        """
        if (type(step) is not ReplayStep or type(quotes) not in (tuple,list)
                or type(terminals) not in (tuple,list)):
            raise ValueError("fixed step and immutable-source sequences required")
        if self._cursor is not None and clock(step.cursor) < self._cursor:
            raise ValueError("use explicit retrospective seek to rewind")
        identifier(step.market)
        identifier(step.selection)
        if step.side not in ("BACK","LAY"):
            raise ValueError("explicit BACK or LAY required")
        lo=hi=None
        if step.entry is not None:
            if type(step.entry) is not EntryIntent or decimal(step.entry.stake)<=0:
                raise ValueError("declarative positive stake required")
            lo=decimal(step.entry.minimum_odds) if step.entry.minimum_odds is not None else None
            hi=decimal(step.entry.maximum_odds) if step.entry.maximum_odds is not None else None
            if ((lo is not None and lo<=1) or (hi is not None and hi<=1) or
                    (lo is not None and hi is not None and lo>hi)):
                raise ValueError("invalid entry odds interval")
        self.seek(step.cursor)
        query={"market":step.market,"selection":step.selection}
        q=self.available_quote(quotes,terminals,side=step.side,**query)
        entered=None
        decision="VIEW_ONLY"
        if step.entry is not None:
            if q is None:
                decision="QUOTE_UNAVAILABLE"
            elif (lo is not None and q[1]<lo) or (hi is not None and q[1]>hi):
                decision="ODDS_OUTSIDE_INTENT"
            else:
                entered=self.record_virtual(quotes,terminals,side=step.side,
                                            stake=step.entry.stake,**query)
                decision="VIRTUAL_RECORDED" if entered else "INSUFFICIENT_HISTORICAL_DEPTH"
        status=self.statement(terminals=terminals,**query)
        for k in ("gross_loss_exposure","gross","commission","net"):
            status[k]=_text(status[k])
        return {"cursor":self._time().isoformat(),**query,"side":step.side,
                "decision":decision, "quote":None if q is None else
                {"observed_at":q[0].isoformat(),"odds":_text(q[1]),"backer_stake_depth":_text(q[2])},
                "ticket":None if entered is None else
                {"stake":_text(entered.stake),"loss_exposure":_text(entered.loss_exposure)},
                "statement":status}


def replay_digest(steps_output):
    packed=json.dumps(steps_output,sort_keys=True,separators=(",",":"),allow_nan=False)
    return sha256(packed.encode("utf-8")).hexdigest()


def automatic_replay(steps,quotes,terminals,*,max_quote_age_seconds,commission):
    """Fold a bounded, predeclared list; no callbacks or access to future tape."""
    if type(steps) not in (tuple,list) or not 1<=len(steps)<=100_000:
        raise ValueError("explicit bounded step list required")
    session=PaperReplay(max_quote_age_seconds=max_quote_age_seconds,commission=commission)
    outputs=[session.advance(step,quotes,terminals) for step in steps]
    return {"scope":"VIRTUAL_REPLAY","transcript":outputs,"sha256":replay_digest(outputs)}
