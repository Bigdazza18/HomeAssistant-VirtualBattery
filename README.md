# Virtual Battery for Home Assistant

What would a home battery have saved you last week? Virtual Battery replays your half-hourly import readings at their recorded prices. Change battery capacity, charge hours or standby consumption and see the effect on the same days. Everything runs locally. No inverter or charger is controlled.

![Overview of a simulated week with a 10 kWh battery](docs/overview.png)

*Example using fictional readings. The headline compares electricity costs with and without storage on the same tariff.*

## Before installing

- Home Assistant 2026.10 or newer with Recorder and HTTP enabled. One simulation per installation.
- UK half-hourly **import cost** data in the format below. The [EDF Energy integration](https://github.com/stevekirtley/HomeAssistant-EDFEnergy) previous accumulative cost sensor is the intended source. Check its attributes in Developer Tools → States. A cumulative kWh sensor alone is insufficient.
- This release is for fresh installs. If you already run a custom integration called `virtual_battery`, keep that installation and its backups separate. This version does not migrate prototype storage.

## Install

1. In HACS open the three-dot menu → **Custom repositories**. Add `https://github.com/Bigdazza18/HomeAssistant-VirtualBattery` as **Integration**. Search for **Virtual Battery** and download it. Alternatively, unpack the [release ZIP](https://github.com/Bigdazza18/HomeAssistant-VirtualBattery/releases/latest) into your Home Assistant configuration directory so the manifest is at `custom_components/virtual_battery/manifest.json`.
2. Restart Home Assistant. Go to **Settings → Devices & services → Add integration → Virtual Battery**. Select your electricity import cost sensor. Leave the two optional sources blank unless they match the formats below.
3. Enable advanced mode in your profile. In **Settings → Dashboards → three-dot menu → Resources**, add `/virtual_battery/card.js` as a **JavaScript module**. Refresh the browser.
4. Create an empty dashboard. In its raw configuration editor paste the contents of [dashboard.json](examples/dashboard.json) for the Overview, Half hours, Payback and Settings views. JSON is valid YAML. Use a new dashboard to avoid replacing existing views.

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

An optional free-session entity can supply a `free_electricity_windows` attribute with start and end timestamps in the same format. An optional EV ledger must have a JSON **state** with Unix seconds `t`, cumulative energy in Wh `e` and optional charging flag `p`. EV energy is estimated across overlapping intervals and kept on grid. EV inference is off by default. Enabling it can misclassify sustained household loads.

## History and limitations

At startup and on **Refresh readings**, Virtual Battery checks up to nine days of available Recorder history and the current sources. It retains imported readings across restarts in local Home Assistant storage. Source changes trigger a replay. **Recalculate** uses retained data and current states. **Restore defaults** resets the model settings only. Removing the integration deletes its saved replay. Remove its dashboard resource separately.

If you see **Waiting for a complete day**, check the source units and timestamps. Each complete London day needs 48 readings, or 46 or 50 when clocks change. Incomplete days are skipped. Stored energy carries across missing days and the dashboard flags internal gaps. Costs and projections use only included days.

The model assumes constant power limits and symmetric conversion losses. It cannot reconstruct short demand spikes, unseen solar generation, export revenue or equipment-specific behaviour. Opening and closing stored energy can differ. Payback repeats the observed days after a warm-up cycle and assumes linear capacity decline. Short samples are poor annual forecasts.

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
