"""Keep the two dashboard examples equivalent and free of instance data."""

import json
from pathlib import Path

import yaml


def test_dashboard_layout():
    examples = Path(__file__).resolve().parents[1] / "examples"
    expected = {
        "views": [
            {
                "title": title,
                "path": page,
                "type": "panel",
                "cards": [{"type": "custom:virtual-battery-card", "page": page}],
            }
            for title, page in [
                ("Overview", "overview"),
                ("Half hours", "profile"),
                ("Payback", "payback"),
                ("Settings", "settings"),
            ]
        ]
    }
    assert yaml.safe_load((examples / "dashboard.yaml").read_text()) == expected
    assert json.loads((examples / "dashboard.json").read_text()) == expected
