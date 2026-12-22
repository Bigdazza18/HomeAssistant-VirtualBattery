# Virtual Battery for Home Assistant

What would a home battery have saved you last week? Virtual Battery replays your half-hourly import readings at their recorded prices. Change battery capacity, charge hours or standby consumption and see the effect on the same days. Everything runs locally. No inverter or charger is controlled.

![Overview of a simulated week with a 10 kWh battery](docs/overview.png)

*Example using fictional readings. The headline compares electricity costs with and without storage on the same tariff.*

[Explore all four dashboard views](examples/README.md) · [Copy dashboard YAML](examples/dashboard.yaml) · [Copy dashboard JSON](examples/dashboard.json)

## Before installing

- Home Assistant 2026.10 or newer with Recorder and HTTP enabled. One simulation per installation.
- UK half-hourly **import cost** data in the format below. The [EDF Energy integration](https://github.com/stevekirtley/HomeAssistant-EDFEnergy) previous accumulative cost sensor is the intended source. Check its attributes in Developer Tools → States. A cumulative kWh sensor alone is insufficient.
- The original prototype needs a [migration plan](#upgrading-the-prototype) before restart. Do not install alongside another project using the same `virtual_battery` domain.

## Install

1. In Home Assistant Marketplace (or HACS on earlier versions), open **Custom repositories**. Add `https://github.com/Bigdazza18/HomeAssistant-VirtualBattery` as **Integration**. Search for **Virtual Battery** and download it. Alternatively, unpack the [release ZIP](https://github.com/Bigdazza18/HomeAssistant-VirtualBattery/releases/latest) into your Home Assistant configuration directory so the manifest is at `custom_components/virtual_battery/manifest.json`.
2. Restart Home Assistant. Go to **Settings → Devices & services → Add integration → Virtual Battery**. Select your electricity import cost sensor. Leave the two optional sources blank unless they match the formats below.
3. Enable advanced mode in your profile. In **Settings → Dashboards → three-dot menu → Resources**, add `/virtual_battery/card.js` as a **JavaScript module**. Refresh the browser.
4. Create an empty dashboard. In its raw configuration editor paste the contents of [dashboard.yaml](examples/dashboard.yaml) or [dashboard.json](examples/dashboard.json) for the Overview, Half hours, Payback and Settings views. JSON is valid YAML. Use a new dashboard to avoid replacing existing views.

To add one manual card instead, use the following YAML. Choose `overview`, `profile`, `payback` or `settings`. Adjust the entity if you renamed the sensor.

```yaml
type: custom:virtual-battery-card
page: overview
entity: sensor.virtual_battery_replay
```

## Configure the simulation

Open the dashboard's **Settings** view. Enter the total rated capacity before reserve, battery count, inverter power, efficiency, starting charge and reserve. Inverter standby is counted once on the AC side. Battery standby is per unit on the DC side. Use **Save and recalculate** to replay all retained readings.

- Charge hours use the 24-hour London clock. The start is inclusive and the end is exclusive. For example, 23 to 6 charges overnight. Equal hours disable the schedule. Intervals at zero or negative prices still allow charging.
- Enter the meter standing charge in pence per day. Flat A and B are optional comparisons. Set their unit rates in pence per kWh and daily charges in pence. A zero unit rate hides a comparison. These settings apply to the whole period. Daily savings exclude standing charges because they cancel on the same tariff.
- The meter sensor must expose a `charges` list with timezone-aware timestamps, kWh and **pounds per kWh**. For example, 32p is `0.32` in the source. Each record must span exactly 30 minutes.

```json
{"charges":[{"start":"2025-02-03T08:00:00Z","end":"2025-02-03T08:30:00Z","consumption":0.42,"rate":0.32}]}
```

An optional free-session entity can supply a `free_electricity_windows` attribute with start and end timestamps in the same format. An optional EV ledger must have a JSON **state** with Unix seconds `t`, cumulative energy in Wh `e` and optional charging flag `p`. Ledger increases stay on the grid. When the car reports late, the replay looks for consecutive half hours with at least 1.5 kWh of metered demand each. It estimates background use from nearby quieter readings and allows a partial interval at either end when demand exceeds that background by at least 0.5 kWh. If the likely charging intervals cannot accommodate the recorded energy, it uses the wider report window. Allocations share the available metered energy and never depend on the tariff.

The last allocated half hour estimates when charging ended. Slow charging, missing readings and simultaneous appliances can make timing uncertain. The separate EV inference option (off by default) estimates charging without ledger coverage and can misclassify sustained household loads.

## History and limitations

At startup and on **Refresh readings**, Virtual Battery checks up to nine days of available Recorder history and the current sources. It retains imported readings across restarts in local Home Assistant storage. Source changes trigger a replay. **Recalculate** uses retained data and current states. **Restore defaults** resets the model settings only. Removing the integration deletes its saved replay. Remove its dashboard resource separately.

If you see **Waiting for a complete day**, check the source units and timestamps. Each complete London day needs 48 readings, or 46 or 50 when clocks change. Incomplete days are skipped. Stored energy carries across missing days and the dashboard flags internal gaps. Costs and projections use only included days.

The model assumes constant power limits and symmetric conversion losses. It cannot reconstruct short demand spikes, unseen solar generation, export revenue or equipment-specific behaviour. Opening and closing stored energy can differ. Payback repeats the observed days after a warm-up cycle and assumes linear capacity decline. Short samples are poor annual forecasts.

## Upgrading the prototype

Only use these steps for the original single-store prototype with an empty config entry and local `edf`, `kia` and `free` history. Existing public installations with a configured meter upgrade normally.

1. Back up the existing integration directory, dashboard, resource registration and Home Assistant storage. Keep the existing integration entry. Do not delete it.
2. Create `virtual_battery_migration.json` in the Home Assistant configuration directory. Replace the example values below. Use your existing entry ID and the Unix timestamp of your original first replay midnight. Supply your actual charging hours, battery count, tariff rates and other previously hard-coded settings. The old store's saved settings take precedence. The optional standing charge sensor reports **pounds per day** and overrides the manual pence value when available.
3. Install this release from **Bigdazza18/HomeAssistant-VirtualBattery**, restart and replace the old card resource with `/virtual_battery/card.js`. Verify the replay sensor, readings, settings and totals. Remove the temporary plan once the integration is working.

```json
{
  "entry_id": "REPLACE_WITH_YOUR_ENTRY_ID",
  "start": 1735689600,
  "sources": {
    "meter": "sensor.example_import_cost",
    "ev": "input_text.example_ledger",
    "free": "event.example_free_sessions",
    "standing_sensor": "sensor.example_standing_charge"
  },
  "settings": {"batteries": 1, "infer_ev": 0, "fixed_rate": 25, "fixed_daily": 55},
  "labels": {"meter": "Current", "fixed": "Comparison", "flexible": "Alternative"}
}
```

The import copies all points into entry-specific storage, keeps the old store intact and excludes pre-start readings from the replay. A mismatched plan, missing history, gaps between complete days or conflicting destination data stops the import. For a migrated installation, Restore defaults returns to the imported settings. Keep local plans and backups private.

## Development

Use Python 3.14 with a virtual environment and Node.js 22. The tests use synthetic data.

```sh
python -m pip install -r requirements-test.txt
python -m pytest -q
npm install --no-save playwright@1.56.1
npx playwright install chromium
PYTHONPATH=. python tests/demo.py | node tests/card.cjs
```

Please remove account IDs, meter numbers and readings from issue reports. Licensed under [MIT](LICENSE).
