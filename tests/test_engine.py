import unittest
from math import sqrt

from custom_components.virtual_battery.engine import DEFAULT as BASE
from custom_components.virtual_battery.engine import breakdown, stamp
from custom_components.virtual_battery.engine import inputs as build
from custom_components.virtual_battery.engine import run as simulate
from custom_components.virtual_battery.engine import summary as replay

START = stamp("2025-01-01T00:00:00Z")
DEFAULT = dict(
    BASE, capacity=20, standby=40, batteries=2, battery_standby=5, power=10, infer_ev=1
)


def inputs(db):
    return build(db, DEFAULT)


def run(rows, initial=None):
    return simulate(rows, DEFAULT, initial)


def summary(db, cfg=DEFAULT):
    return replay(db, cfg)


class TestReplay(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(inputs({}), [])

    def test_balance(self):
        rows = inputs({"meter": {str(START + i * 1800): [1, 0.30] for i in range(98)}})
        old = 2.0
        for v in run(rows):
            self.assertAlmostEqual(
                v["grid"] + old,
                v["load"]
                + v["standby"]
                + v["battery_standby"]
                + v["loss"]
                + v["stored"],
            )
            self.assertTrue(2.0 <= v["stored"] <= 20.0)
            self.assertGreaterEqual(v["grid"], 0)
            self.assertLessEqual(v["charge"], 5)
            old = v["stored"]

    def test_free(self):
        t = START + 14 * 1800
        rows = inputs(
            {
                "meter": {str(START + i * 1800): [0, 0.36] for i in range(15)},
                "free": {str(t): t + 1800},
            }
        )
        r = run(rows[-1:])[0]
        self.assertEqual((r["charge"], r["simulated"]), (5, 0))

    def test_ev(self):
        r = run([(START, "test", 4, 0.36, 3.5, False, False)], initial=20.0)[0]
        self.assertAlmostEqual(r["grid"], 3.5)

    def test_gap(self):
        self.assertEqual(
            len(inputs({"meter": {str(START): [0, 0.3], str(START + 3600): [1, 0.3]}})),
            2,
        )

    def test_inference(self):
        db = {"meter": {str(START + i * 1800): [3.6, 0.0666] for i in range(2)}}
        self.assertTrue(inputs(db)[0][5])
        db["ev"] = {str(START): [0, True, True], str(START + 3600): [6000, True, True]}
        self.assertEqual(inputs(db)[0][4:6], (3, False))

    def test_retention(self):
        db = {
            "meter": {
                str(START + i * 1800): [0.45, 0.0666 if i < 14 else 0.3646]
                for i in range(48)
            }
        }
        s = summary(db)
        self.assertLess(s["annual"][-1], s["annual"][0])
        self.assertEqual(s["total"], summary(db, dict(DEFAULT, retention=100))["total"])

    def test_breakdown(self):
        db = {
            "meter": {
                str(START + i * 1800): [1, 0.0666 if i < 12 or i >= 46 else 0.3646]
                for i in range(48)
            },
            "free": {str(START + 20 * 1800): START + 22 * 1800},
        }
        s = summary(db)
        for d, t in s["daily"].items():
            b = s["balance"][d]
            bands = ["off", "peak", "free"]
            self.assertAlmostEqual(sum(b.get(k, 0) for k in bands), t["grid"], places=4)
            self.assertAlmostEqual(
                sum(b.get(k + "_cost", 0) for k in bands), t["simulated"], places=4
            )
            self.assertTrue(0 <= b["house_battery"] <= t["load"] - t["ev"])
        self.assertGreater(b["free"], 0)
        self.assertEqual(b["free_cost"], 0)
        self.assertAlmostEqual(
            b["closing"],
            10.0
            + s["total"]["charge"]
            - s["total"]["output"]
            - s["total"]["loss"]
            - s["total"]["battery_standby"],
            places=4,
        )

    def test_ev_grid_and_standby(self):
        r = run([(START + 36000, "test", 4, 0.36, 3.5, False, False)], initial=20.0)
        b = breakdown(r)
        self.assertAlmostEqual(b["house_battery"], 0.5)
        self.assertAlmostEqual(b["peak"], 3.5)
        self.assertAlmostEqual(b["peak_cost"], 1.26)

    def test_start_midnight(self):
        db = {"meter": {str(START + i * 1800): [0.2, 0.0666] for i in range(48)}}
        s = summary(db)
        db["meter"][str(START - 1800)] = [10, 0.25]
        self.assertEqual(summary(db)["total"], s["total"])
        self.assertEqual(list(s["daily"]), ["2025-01-01"])
        self.assertEqual(s["opening"], 10.0)
        self.assertEqual(s["profile"][0][:2], ["00:00", 73.7])
        self.assertEqual(s["total"], s["daily"]["2025-01-01"])
        self.assertEqual(s["profile"][3][1], 100)

    def test_battery_standby(self):
        db = {
            "meter": {
                str(START + i * 1800): [0.2, 0.0666 if i < 12 or i >= 46 else 0.3646]
                for i in range(48)
            }
        }
        legacy = dict(DEFAULT, standby=37)
        del legacy["battery_standby"]
        s = summary(db, legacy)
        self.assertEqual(s["settings"]["standby"], 37)
        self.assertEqual(s["total"]["battery_standby"], 0)
        self.assertEqual(s["total"]["standby"], 0.888)
        s = summary(db, dict(legacy, battery_standby=5))
        self.assertEqual(s["total"]["battery_standby"], 0.24)
        off = summary(db, dict(legacy, battery_standby=0))
        self.assertEqual(off["total"]["battery_standby"], 0)
        self.assertLess(s["annual"][0], off["annual"][0])
        self.assertEqual(s["total"]["actual"], off["total"]["actual"])
        self.assertEqual(s["total"]["output"], off["total"]["output"])

    def test_dc_standby_at_reserve(self):
        row = (START, "test", 1, 0.36, 0, False, False)
        item = run([row])[0]
        self.assertAlmostEqual(item["stored"], 2.0)
        self.assertAlmostEqual(item["grid"], 1 + 0.02 + 0.005 / sqrt(0.9))
        self.assertEqual(item["output"], 0)


def test_clock_changes_and_incomplete_days():
    for local, count in [
        ("2025-03-30T00:00:00+00:00", 46),
        ("2025-10-26T00:00:00+01:00", 50),
    ]:
        start = stamp(local)
        data = {"meter": {str(start + i * 1800): [0.2, 0.12] for i in range(count)}}
        assert summary(data)["intervals"] == count
        del data["meter"][str(start)]
        assert "total" not in summary(data)


def test_import_validation():
    from custom_components.virtual_battery.engine import collect

    db = {}
    row = dict(
        start="2025-01-01T00:00:00Z",
        end="2025-01-01T00:30:00Z",
        consumption=0.4,
        rate=0.12,
    )
    collect(db, "meter", "0", {"charges": [row], "is_export": True})
    assert not db
    collect(db, "meter", "0", {"charges": [None, {}, dict(row, rate="nan"), row, row]})
    assert db["meter"] == {str(START): [0.4, 0.12]}


def test_charge_window():
    db = {"meter": {str(START + i * 1800): [0.1, 0.35] for i in range(48)}}
    for start, end, count in [(23, 6, 14), (1, 4, 6), (0, 0, 0)]:
        assert (
            sum(r[-1] for r in build(db, dict(BASE, start_hour=start, end_hour=end)))
            == count
        )


def ledger_rows(loads, reports, rates=None):
    meter = {
        str(START + i * 1800): [load, rates[i] if rates else 0.3]
        for i, load in enumerate(loads)
    }
    events = {str(START + minute * 60): [wh, True, True] for minute, wh in reports}
    return build({"meter": meter, "ev": events}, BASE)


def test_delayed_report_excludes_quiet_tail_and_later_appliance_spike():
    loads = [0.2, 3.6, 3.7, 1.1, 0.22, 0.3, 0.55, 0.2, 2.1, 0.25]
    readings = [(0, 0), (300, 7500)]
    rows = ledger_rows(loads, readings)
    assert rows[0][4] == 0
    assert all(r[4] > 0 for r in rows[1:4])
    assert all(r[4] == 0 for r in rows[4:])
    assert abs(sum(r[4] for r in rows) - 7.5) < 1e-9
    assert [r[4] for r in rows] == [
        r[4] for r in ledger_rows(loads, readings, [0.01] * 4 + [0.45] * 6)
    ]


def test_real_peak_charge_is_retained():
    loads = [0.25] * 11 + [3.5, 3.6, 3.5, 0.25, 0.25]
    rows = ledger_rows(loads, [(330, 2000), (480, 11000)])
    assert sum(r[4] for r in rows if not r[-1]) > 5
    assert rows[-1][4] == 0
    assert abs(sum(r[4] for r in rows) - 9) < 1e-9


def test_shared_interval_redistributes_excess_without_losing_energy():
    rows = ledger_rows([3, 3, 3], [(0, 0), (50, 5000), (90, 8900)])
    assert all(0 <= r[4] <= r[2] for r in rows)
    assert abs(sum(r[4] for r in rows) - 8.9) < 1e-9


def test_slow_charge_and_inconsistent_totals():
    rows = ledger_rows([0.7] * 6, [(0, 0), (180, 3000)])
    assert all(abs(r[4] - 0.5) < 1e-9 for r in rows)
    rows = ledger_rows([0.1, 0, 0.2], [(0, 0), (90, 10000)])
    assert all(r[4] == r[2] for r in rows)
    assert all(r[4] == 0 for r in ledger_rows([3, 3], [(0, 500), (60, 0)]))
