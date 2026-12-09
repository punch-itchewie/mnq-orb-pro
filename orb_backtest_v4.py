"""
MES ORB Backtest - Study v4 (state dump + full order logging)
Fractal: 9:46-9:51 ET | Entry: close beyond zone +/- 5.00 | Stop 25.00 / Target 25.00
1 contract MES ($5/pt) | $2/side | Data: MES_12_2026#0.csv (Databento ohlcv-1m, 2yr)
"""
import pandas as pd
import backtrader as bt
from datetime import time as dtime, date

DATA_PATH = r"C:\Users\ashco\Documents\DB MES\MES_12_2026#0.csv"
TRADES_OUT = "trades_v4.csv"
ORDERS_OUT = "orders_v4.csv"

FRACTAL_START = dtime(9, 46)
FRACTAL_END   = dtime(9, 51)
OFFSET_TICKS  = 20
STOP_TICKS    = 100
RR_TARGET     = 1.0
DELAY_MINUTES = 130
TICK          = 0.25


class MESORB(bt.Strategy):

    def __init__(self):
        self.zone_day = None
        self.zone_high = None
        self.zone_low = None
        self.after = 0
        self.traded = False
        self.entry_price = None
        self.entry_dt = None
        self._sign = 0
        self.stop_ord = None
        self.tgt_ord = None
        self.nbars = 0
        self.zone_days = 0
        self.signal_days = 0
        self.signaled_today = False
        self.dbg2_days = set()
        self.f = open(TRADES_OUT, "w", newline="")
        self.f.write("entry_time,side,entry_price,exit_time,exit_price,gross_pnl,net_pnl\n")
        self.of = open(ORDERS_OUT, "w", newline="")
        self.of.write("time,status,exectype,price,size,commission\n")

    def next(self):
        dt = self.data.datetime.datetime(0)
        t = dt.time()
        d = dt.date()
        self.nbars += 1

        if self.zone_day != d:
            self.zone_day = d
            self.zone_high = None
            self.zone_low = None
            self.after = 0
            self.traded = False
            self.signaled_today = False

        if FRACTAL_START <= t < FRACTAL_END:
            self.zone_high = self.data.high[0] if self.zone_high is None else max(self.zone_high, self.data.high[0])
            self.zone_low  = self.data.low[0]  if self.zone_low  is None else min(self.zone_low,  self.data.low[0])
            return

        if self.zone_high is None:
            return

        # DBG2: full state at 09:51 for first 3 days and last 10 days
        is_early = d <= date(2024, 10, 3)
        is_late = d >= date(2026, 9, 18)
        if t == dtime(9, 51) and (is_early or (is_late and d not in self.dbg2_days)):
            self.dbg2_days.add(d)
            print(f"DBG2 {d} zday={self.zone_day} zh={self.zone_high:.2f} zl={self.zone_low:.2f} "
                  f"traded={self.traded} pos={self.position.size} after={self.after}")

        if self.traded or self.position.size != 0:
            return

        if self.after == 0:
            self.zone_days += 1

        self.after += 1
        if self.after > DELAY_MINUTES:
            return

        offset = OFFSET_TICKS * TICK
        close = self.data.close[0]
        side = 0
        if close > self.zone_high + offset:
            side = 1
        elif close < self.zone_low - offset:
            side = -1

        if side != 0 and not self.signaled_today:
            self.signaled_today = True
            self.signal_days += 1

        if side == 0:
            return

        self.traded = True
        self._sign = side
        if side == 1:
            self.buy()
        else:
            self.sell()

    def notify_order(self, order):
        self.of.write(f"{bt.num2date(order.created.dt):%Y-%m-%d %H:%M:%S},{order.getstatusname()},"
                      f"{order.getordername()},{order.created.price:.2f},{order.created.size},"
                      f"{order.executed.comm:.2f}\n")
        self.of.flush()

        if order.status == order.Completed and self.entry_price is None and order.exectype == bt.Order.Market:
            self.entry_price = order.executed.price
            self.entry_dt = bt.num2date(order.executed.dt)
            stop_dist = STOP_TICKS * TICK
            tgt_dist = stop_dist * RR_TARGET
            if self._sign == 1:
                self.stop_ord = self.sell(exectype=bt.Order.Stop, price=self.entry_price - stop_dist)
                self.tgt_ord  = self.sell(exectype=bt.Order.Limit, price=self.entry_price + tgt_dist)
            else:
                self.stop_ord = self.buy(exectype=bt.Order.Stop, price=self.entry_price + stop_dist)
                self.tgt_ord  = self.buy(exectype=bt.Order.Limit, price=self.entry_price - tgt_dist)
            return

        if order.status in (order.Completed, order.Canceled, order.Margin, order.Rejected):
            if order is self.stop_ord or order is self.tgt_ord:
                sibling = self.tgt_ord if order is self.stop_ord else self.stop_ord
                if sibling and sibling.alive():
                    self.cancel(sibling)

    def notify_trade(self, trade):
        if trade.isclosed:
            self.f.write(f"{self.entry_dt:%Y-%m-%d %H:%M:%S},{self._sign},"
                         f"{self.entry_price:.2f},{bt.num2date(trade.dtclose):%Y-%m-%d %H:%M:%S},"
                         f"{trade.price:.2f},{trade.pnl:.2f},{trade.pnlcomm:.2f}\n")
            self.f.flush()
            self.entry_price = None
            self.stop_ord = None
            self.tgt_ord = None

    def stop(self):
        self.f.close()
        self.of.close()
        print("\n========== DIAGNOSTICS ==========")
        print(f"Bars processed   : {self.nbars:,}")
        print(f"Zone formed days : {self.zone_days}")
        print(f"Signal days      : {self.signal_days}")
        print("=================================\n")


if __name__ == "__main__":
    df = pd.read_csv(DATA_PATH)
    df["dt"] = pd.to_datetime(df["Date"] + " " + df["Time"], format="%Y-%m-%d %H:%M:%S")
    df = df.set_index("dt").sort_index()
    print(f"PANDAS rows: {len(df):,}  span {df.index[0]} -> {df.index[-1]}")

    cerebro = bt.Cerebro()
    cerebro.broker.setcash(100000.0)
    cerebro.broker.setcommission(commission=2.0, mult=5.0)
    cerebro.broker.set_coc(True)

    data = bt.feeds.PandasData(
        dataname=df[["Open", "High", "Low", "Close", "Volume"]],
        datetime=None, open="Open", high="High", low="Low",
        close="Close", volume="Volume", openinterest=None,
        timeframe=bt.TimeFrame.Minutes, compression=1)
    cerebro.adddata(data)
    cerebro.addsizer(bt.sizers.FixedSize, stake=1)
    cerebro.addstrategy(MESORB)
    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name="trades")
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name="dd")

    print("Starting portfolio: %.2f" % cerebro.broker.getvalue())
    results = cerebro.run()
    strat = results[0]

    ta = strat.analyzers.trades.get_analysis()
    dd = strat.analyzers.dd.get_analysis()
    total = ta.get("total", {}).get("closed", 0) if ta else 0
    won = ta.get("won", {}).get("total", 0) if ta else 0
    gross = ta.get("pnl", {}).get("gross", {}).get("total", 0.0) if ta else 0.0
    net = ta.get("pnl", {}).get("net", {}).get("total", 0.0) if ta else 0.0
    wonpnl = ta.get("won", {}).get("pnl", {}).get("total", 0.0) if ta else 0.0
    lostpnl = ta.get("lost", {}).get("pnl", {}).get("total", 0.0) if ta else 0.0
    pf = (wonpnl / abs(lostpnl)) if lostpnl else float("inf")
    maxdd = dd.get("max", {}).get("moneydown", 0.0) if dd else 0.0

    print("========== MES ORB v1 - 2yr study ==========")
    print(f"Trades          : {total}")
    if total:
        print(f"Win rate        : {100*won/total:.1f}%")
        print(f"Gross PnL       : ${gross:,.2f}")
        print(f"Net PnL         : ${net:,.2f}")
        print(f"Profit factor   : {pf:.2f}")
    print(f"Max drawdown    : ${maxdd:,.2f}")
    print(f"Final portfolio : ${cerebro.broker.getvalue():,.2f}")
    print(f"Logs            : {TRADES_OUT} , {ORDERS_OUT}")
