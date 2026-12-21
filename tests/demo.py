"""Create a fictional week for previewing the dashboard."""

import json

from custom_components.virtual_battery.engine import stamp, summary

start = stamp("2025-02-03T00:00:00Z")
meter = {}
for i in range(336):
    slot = i % 48
    usage = (
        0.12 + 0.04 * (i % 4) + (0.5 if slot in (15, 16, 17, 34, 35, 36, 37, 38) else 0)
    )
    meter[str(start + i * 1800)] = [usage, 0.08 if slot < 12 or slot >= 46 else 0.32]
print(
    json.dumps(
        summary(
            {"meter": meter},
            dict(
                standing=50,
                fixed_rate=29,
                fixed_daily=55,
                flexible_rate=25,
                flexible_daily=48,
            ),
        )
    )
)
