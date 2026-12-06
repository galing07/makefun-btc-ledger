# BTC Ledger bot: 96-step breakout entries, 25% sizing, trailing exits.
# Deterministic, standard library only. See STRATEGY.md.
import json
import sys

STEP = 900000
HOLD = {"action": "hold"}
# asset -> [closes, qty, pending(side, t, spend), peak, last_t]
A = {}
bal = 10**12
last_close = {}


def equity():
    return bal + sum(A[x][1] * last_close[x] // 10**12 for x in A if x in last_close)


def decide(line):
    global bal
    try:
        c = json.loads(line)
        a, t, o, k = c["asset"], c["t"], int(c["open"]), int(c["close"])
        if not isinstance(a, str) or type(t) is not int:
            return HOLD
    except Exception:
        return HOLD
    v = A.setdefault(a, [[], 0, None, 0, None])
    # Apply this asset's pending fill at this candle's open.
    if v[2] is not None:
        side, pt, spend = v[2]
        if v[4] is not None and t == pt + STEP:
            if side == "buy":
                qty = (spend * 9970 // 10000) * 10**12 // o
                if qty > 0:
                    bal -= spend
                    v[1] += qty
            else:
                qty = v[1]
                if qty > 0:
                    bal += (qty * o // 10**12) * 9970 // 10000
                    v[1] = 0
        v[2] = None
    v[4] = t
    last_close[a] = k
    xs = v[0]
    xs.append(k)
    if v[1] > 0:
        v[3] = max(v[3], k)
        ma24 = sum(xs[-24:]) / len(xs[-24:])
        if k < v[3] * 0.96 or k < ma24:
            v[2] = ("sell", t, 0)
            v[3] = 0
            return {"action": "sell", "pct": 100}
        return HOLD
    if len(xs) > 272:
        return HOLD
    if len(xs) > 96 and k > max(xs[-97:-1]):
        ma48 = sum(xs[-48:]) / 48
        if k > ma48:
            spend = equity() * 25 // 100
            if spend <= bal:
                v[2] = ("buy", t, spend)
                v[3] = k
                return {"action": "buy", "pct": 25}
    return HOLD


def main():
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()
