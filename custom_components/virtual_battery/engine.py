"""Half-hour replay. All timestamps are Unix seconds, all energy in kWh."""

import json
from collections import defaultdict
from datetime import datetime, timedelta
from math import isfinite, sqrt
from statistics import median
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/London")
DEFAULT = dict(
    capacity=10,
    reserve=10,
    efficiency=90,
    standby=30,
    battery_standby=0,
    batteries=1,
    power=5,
    retention=80,
    cost=5000,
    opening_soc=50,
    start_hour=23,
    end_hour=6,
    standing=0,
    flexible_rate=0,
    flexible_daily=0,
    fixed_rate=0,
    fixed_daily=0,
    infer_ev=0,
)


def stamp(value):
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if value.tzinfo is None:
        raise ValueError("A timezone offset is required")
    return int(value.timestamp())


def collect(db, kind, state, attrs):
    """Ignore unusable points without dropping earlier valid readings."""
    if kind == "ev":
        try:
            data = json.loads(state)
            t = int(data["t"])
            energy = float(data["e"])
            if 0 < t < 10**10 and isfinite(energy) and energy >= 0:
                db.setdefault("ev", {})[str(t)] = [energy, data.get("p"), data.get("h")]
        except (ValueError, TypeError, KeyError, OverflowError):
            pass
        return
    if kind == "meter" and attrs.get("is_export"):
        return
    for r in (
        attrs.get("charges" if kind == "meter" else "free_electricity_windows") or []
    ):
        try:
            t, end = stamp(r["start"]), stamp(r["end"])
            if kind == "free" and end > t:
                db.setdefault("free", {})[str(t)] = end
            elif kind == "meter" and t % 1800 == 0 and end - t == 1800:
                load, rate = float(r["consumption"]), float(r["rate"])
                if isfinite(load) and isfinite(rate) and load >= 0:
                    db.setdefault("meter", {})[str(t)] = [load, rate]
        except (ValueError, TypeError, KeyError, AttributeError, OverflowError):
            continue


def complete_days(db):
    """Local calendar days can contain 46, 48 or 50 meter intervals."""
    groups = defaultdict(dict)
    for key, v in db.get("meter", {}).items():
        t = int(key)
        if t < db.get("start", 0):
            continue
        day = datetime.fromtimestamp(t, TZ).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        groups[day][t] = v
    valid = {}
    for day, points in sorted(groups.items()):
        if len(points) == (stamp(day + timedelta(days=1)) - stamp(day)) // 1800:
            valid.update(points)
    return valid


def _charging_weights(meter, overlap):
    """Estimate active half hours from demand, independently of tariff times."""
    # A pair of high readings distinguishes typical home charging from a
    # single appliance spike. Use the local low-load median as background.
    high = {t for t in overlap if meter[t][0] >= 1.5}
    sustained = {t for t in high if t - 1800 in high or t + 1800 in high}
    if not sustained:
        return {}
    quiet = [
        meter[t][0]
        for t in range(min(overlap) - 7200, max(overlap) + 7201, 1800)
        if t in meter and meter[t][0] < 1.5
    ]
    base = median(quiet) if quiet else 0.25
    # Allow one partial interval at either edge, but do not carry on
    # charging through ordinary background demand until the next report.
    return {
        t: fraction * (meter[t][0] - base)
        for t, fraction in overlap.items()
        if t in sustained
        or (
            (t - 1800 in sustained or t + 1800 in sustained)
            and meter[t][0] - base >= 0.5
        )
    }


def _allocate(ev, meter, overlap, energy):
    """Fit one ledger increase, respecting previously assigned meter capacity."""
    available = {t: max(0, meter[t][0] - ev[t]) for t in overlap}
    weights = _charging_weights(meter, overlap)
    if sum(available[t] for t in weights) < energy:
        # Weak or conflicting evidence: retain the report window. Do not
        # force a slow charge into a brief high-load interval.
        weights = {
            t: fraction * max(0.01, meter[t][0] - 0.25)
            for t, fraction in overlap.items()
        }
    while weights and energy > 1e-10:
        scale = energy / sum(weights.values())
        full = [t for t, w in weights.items() if scale * w >= available[t]]
        if not full:
            for t, w in weights.items():
                ev[t] += scale * w
            return
        for t in full:
            ev[t] += available[t]
            energy -= available[t]
            del weights[t]


def inputs(db, cfg=DEFAULT):
    meter = {int(t): v for t, v in db.get("meter", {}).items()}
    reports = sorted((int(t), *v) for t, v in db.get("ev", {}).items())
    free = [(int(t), end) for t, end in db.get("free", {}).items()]
    ev = defaultdict(float)
    known = set()
    for (a, old, p, h), (b, new, q, k) in zip(reports, reports[1:]):
        if b - a > 86400 or new < old:
            continue
        slots = range(a // 1800 * 1800, b, 1800)
        overlap = {}
        for t in slots:
            if t not in meter:
                continue
            fraction = (min(t + 1800, b) - max(t, a)) / 1800
            if new > old or (fraction == 1 and b - a <= 3600 and not p and not q):
                known.add(t)
            overlap[t] = fraction
        if new > old and overlap:
            _allocate(ev, meter, overlap, (new - old) / 1000)
    rows = []
    for t in sorted(meter):
        load, rate = meter[t]
        if any(a <= t and t + 1800 <= b for a, b in free):
            rate = 0
        inferred = False
        # Only infer sustained charger-like loads in the absence of ledger data.
        if (
            cfg.get("infer_ev")
            and t not in known
            and load >= 2.8
            and any(meter.get(t + d, [0])[0] >= 2.8 for d in (-1800, 1800))
        ):
            base = [
                meter[i][0]
                for i in range(t - 10800, t + 10801, 1800)
                if i in meter and meter[i][0] < 1.5
            ]
            ev[t] = min(3.7, load - (median(base) if base else 0.3))
            inferred = True
        dt = datetime.fromtimestamp(t, TZ)
        rows.append(
            (
                t,
                dt.date().isoformat(),
                load,
                rate,
                min(load, ev[t]),
                inferred,
                (dt.hour - cfg["start_hour"]) % 24
                < (cfg["end_hour"] - cfg["start_hour"]) % 24
                or rate <= 0,
            )
        )
    return rows


def run(rows, cfg=DEFAULT, initial=None):
    cap = cfg["capacity"]
    floor = cap * cfg["reserve"] / 100
    eta = sqrt(cfg["efficiency"] / 100)
    limit = cfg["power"] / 2
    idle = cfg["standby"] / 2000
    battery_idle = (
        cfg.get("batteries", 1)
        * cfg.get("battery_standby", DEFAULT["battery_standby"])
        / 2000
    )
    stored = floor if initial is None else max(floor, min(cap, initial))
    result = []
    for t, day, load, rate, ev, inferred, cheap in rows:
        # Battery electronics draw on the DC side. At reserve the grid
        # covers only the shortfall through the charging converter.
        stored -= battery_idle
        target = cap if cheap else floor
        charge = min(limit, max(0, target - stored) / eta)
        output = (
            0 if cheap else min(limit, load - ev + idle, max(0, stored - floor) * eta)
        )
        stored = max(floor, min(cap, stored + charge * eta - output / eta))
        grid = load + idle + charge - output
        result.append(
            dict(
                rate=rate,
                cheap=cheap,
                t=t,
                day=day,
                load=load,
                grid=grid,
                ev=ev,
                inferred=int(inferred),
                ev_cost=rate * ev,
                charge=charge,
                output=output,
                loss=charge * (1 - eta) + output * (1 / eta - 1),
                actual=rate * load,
                simulated=rate * grid,
                saving=rate * (load - grid),
                stored=stored,
                soc=100 * stored / cap,
                standby=idle,
                battery_standby=battery_idle,
                empty=int(not cheap and stored <= floor + 1e-8),
                peak_grid=0 if cheap else max(0, grid - ev),
            )
        )
    return result


def totals(items):
    return {
        k: round(sum(i[k] for i in items), 5)
        for k in items[0]
        if k not in ("t", "day", "soc", "stored", "rate", "cheap")
    }


def breakdown(items):
    # Inverter overhead is served before household demand. EV is always on grid.
    amounts = defaultdict(float)
    for i in items:
        band = "free" if i["rate"] == 0 else "off" if i["cheap"] else "peak"
        amounts[band] += i["grid"]
        amounts[band + "_cost"] += i["grid"] * i["rate"]
        amounts["house_battery"] += max(0, i["output"] - i["standby"])
    amounts["closing"] = items[-1]["stored"]
    return {k: round(v, 7) for k, v in amounts.items()}


def summary(db, cfg=DEFAULT):
    cfg = {**DEFAULT, **cfg}
    meter = complete_days(db)
    rows = inputs({**db, "meter": meter}, cfg)
    if not rows:
        return {"status": "Waiting for a complete day", "settings": cfg}
    opening = cfg["capacity"] * max(cfg["reserve"], cfg["opening_soc"]) / 100
    items = run(rows, cfg, initial=opening)
    days = {}
    for item in items:
        days.setdefault(item["day"], []).append(item)
    last = list(days.values())[-1]
    # Repeat observed midnight-to-midnight cycles after a warmup to avoid counting
    # the initial fill as an expense in every projected period.
    sample = rows
    years = []
    for y in range(10):
        capacity = cfg["capacity"] * (1 - (1 - cfg["retention"] / 100) * (y + 0.5) / 10)
        trial = run(sample * 2, dict(cfg, capacity=capacity))
        years.append(
            round(sum(i["saving"] for i in trial[len(sample) :]) * 365 / len(days), 2)
        )
    missing = (rows[-1][0] - rows[0][0]) // 1800 + 1 - len(rows)
    return dict(
        status="Gap in readings" if missing else "Ready",
        omitted=len(db["meter"]) - len(rows),
        through=last[-1]["day"],
        intervals=len(rows),
        soc=round(last[-1]["soc"], 2),
        stored=round(last[-1]["stored"], 3),
        total=totals(items),
        opening=opening,
        balance={d: breakdown(v) for d, v in days.items()},
        daily={d: totals(v) for d, v in days.items()},
        annual=years,
        ten_year_net=round(sum(years) - cfg["cost"], 2),
        settings=cfg,
        profile=[
            [
                datetime.fromtimestamp(i["t"], TZ).strftime("%H:%M"),
                round(i["soc"], 1),
                round(i["load"], 3),
                round(i["grid"], 3),
            ]
            for i in last
        ],
    )
