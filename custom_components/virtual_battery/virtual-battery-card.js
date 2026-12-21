(() => {
  const f = (v, d = 2) =>
    Number(v).toLocaleString("en-GB", {
      minimumFractionDigits: d,
      maximumFractionDigits: d,
    });
  const gb = (v) => (v < 0 ? "−" : "") + "£" + f(Math.abs(v));
  const pct = (v) => f(v, 1) + "%";
  const date = (d) =>
    new Date(d + "T12:00:00Z").toLocaleDateString("en-GB", {
      day: "numeric",
      month: "short",
      year: "numeric",
      timeZone: "UTC",
    });
  const panel = (title, sub, body, cls = "") =>
    `<section class="${cls}"><h2>${title}</h2><small>${sub}</small>${body}</section>`;
  const metric = (k, v) =>
    `<div class="metric"><small>${k}</small><strong>${v}</strong></div>`;
  const table = (heads, rows) =>
    `<div class="scroll"><table><thead><tr>${heads.map((k) => "<th>" + k + "</th>").join("")}</tr></thead><tbody>${rows.map((row) => "<tr>" + row.map((v) => "<td>" + v + "</td>").join("") + "</tr>").join("")}</tbody></table></div>`;
  const css = `
.bar i.flexible{background:light-dark(#8050c2,#bda2ff)}
.bar i.alternate{background:light-dark(#bf388d,#ed8fc7)}
.tariffs table{margin-top:12px;table-layout:fixed;white-space:normal}.tariffs td:first-child,.tariffs th:first-child{width:35%}.tariffs td:last-child,.tariffs td:nth-child(2){font-weight:600}.tariffs tr:last-child td{background:var(--soft);padding-inline:6px}.tariffs tr:last-child td:first-child{font-weight:600}

:host{display:block;container-type:inline-size;color:var(--primary-text-color,#192e3b);--ink:var(--primary-text-color,#192e3b);--muted:var(--secondary-text-color,#586b78);--line:color-mix(in srgb,var(--ink) 11%,transparent);--green:light-dark(#007c69,#5fe4c6);--blue:light-dark(#4169bc,#91b5ff);--soft:color-mix(in srgb,var(--ink) 5%,transparent);font:14px/1.45 var(--primary-font-family,Roboto,Arial,sans-serif);font-variant-numeric:tabular-nums}
*{box-sizing:border-box}main{max-width:1240px;margin:auto;padding:24px 26px 48px;display:grid;gap:18px;grid-template-columns:minmax(0,1fr)}
header,.line,.legend,.split,.tools{display:flex;align-items:center;justify-content:space-between;gap:12px}
h1,h2,p{margin:0}h1{font-size:26px;letter-spacing:-.8px;font-weight:650}h2{font-size:18px;letter-spacing:-.35px;font-weight:620}
small,p{color:var(--muted);font-size:13px}small{display:block}p{margin-top:14px}
.status{display:inline-flex;align-items:center;gap:7px;font-size:12px;font-weight:600;color:var(--green);background:color-mix(in srgb,currentColor 9%, transparent);border-radius:20px;padding:6px 12px}
.status:before,.dot{content:'';width:9px;height:9px;background:currentColor;display:inline-block;border-radius:50%}
.grid{display:grid;gap:18px;grid-template-columns:repeat(2,minmax(0,1fr))}section{border-radius:20px;background:var(--ha-card-background,var(--card-background-color,#fff));padding:23px 25px;box-shadow:0 3px 10px #10243606;border:1px solid var(--line);min-width:0}
.hero{background:radial-gradient(ellipse at 95% 10%,#107267,transparent 65%),linear-gradient(125deg,#0e2637,#113943);color:white;--muted:#c0dadb;--line:#ffffff26;display:flex;flex-direction:column;justify-content:space-between}
.hero h2{color:#b7f8e4}.hero b{font-size:46px;line-height:1.2;font-weight:600;letter-spacing:-1.8px}.charges{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:16px 0}.charges>div+div{border-left:1px solid var(--line);padding-left:16px}.charges b{font-size:clamp(30px,4cqw,39px);display:block;margin:3px 0 6px}.charges svg{display:block;width:98px;max-width:100%;margin-bottom:5px}
.metrics.three{grid-template-columns:repeat(3,minmax(0,1fr))}.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(100px,1fr));gap:16px;margin-top:18px}.hero .metrics{margin:0}.hero .metric{border-top:1px solid var(--line);padding-top:12px}
strong{font-size:19px;font-weight:600;display:block;letter-spacing:-.35px}.cash{font-size:37px;letter-spacing:-1.3px;font-weight:650;margin:6px 0;color:var(--green)}
.bar{height:9px;border-radius:9px;background:var(--soft);margin:6px 0 12px;overflow:hidden}.bar i{display:block;height:100%;border-radius:9px;background:var(--green)}.bar i.blue{background:var(--blue)}
.legend{justify-content:flex-start;flex-wrap:wrap;font-size:13px;gap:6px 18px;margin-top:16px}.dot{margin-right:6px}.legend b{font-weight:600}
.scale{position:absolute;top:0;bottom:22px;right:calc(100% + 6px);color:var(--muted);font-size:11px;display:flex;flex-direction:column;justify-content:space-between}.plot{position:relative;margin-left:36px;outline-offset:5px;cursor:crosshair;touch-action:pan-y;margin-top:14px}.plot svg{display:block;width:100%;height:174px;overflow:visible}.axis{display:flex;justify-content:space-between;margin-top:9px;font-size:11px;color:var(--muted)}
.marker{position:absolute;top:0;bottom:22px;width:1px;background:var(--muted);pointer-events:none}.stamp{font-size:12px;margin-left:auto;font-weight:600}
.scroll{overflow:auto;max-height:490px}table{color:inherit;font:inherit;border-collapse:collapse;width:100%;text-align:right;font-size:14px;white-space:nowrap}td,th{padding:11px 5px;border-bottom:1px solid var(--line)}td:first-child,th:first-child{text-align:left;padding-left:0}td:last-child,th:last-child{padding-right:0}td:last-child{font-weight:600}th{font-size:12px;font-weight:500;color:var(--muted);position:sticky;top:0;background:var(--card-background-color,#fff)}tr:hover{background:var(--soft)}
button,input{font:inherit;border:1px solid var(--line);border-radius:11px;background:var(--soft);color:inherit;padding:10px 13px}button{cursor:pointer;font-weight:550}button.primary{background:#007963;color:white}button:hover{filter:brightness(.92)}button:disabled{opacity:.5}input{width:100%;margin-top:5px;background:transparent}label{font-size:13px}.tools{justify-content:flex-start;flex-wrap:wrap;margin-top:18px}form .grid{margin-top:18px}.warning{border-left:4px solid #e4ab45;background:var(--soft);padding:12px 15px;border-radius:8px;font-size:13px}.note{color:var(--muted);font-size:12px}.output{color:var(--green);font-weight:550}.split{align-items:baseline;flex-wrap:wrap}
@container(max-width:800px){main{padding:16px;gap:14px}.grid{grid-template-columns:minmax(0,1fr);gap:14px}section{padding:20px}form .grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@container(max-width:490px){main{padding:13px 10px 32px;gap:12px}h1{font-size:22px}.status{padding:5px 9px;font-size:11px}header{gap:6px}header small{font-size:12px}section{padding:16px;border-radius:16px}.hero b{font-size:39px}.metrics{gap:9px;grid-template-columns:repeat(2,minmax(0,1fr))}.hero .metrics,.three{grid-template-columns:repeat(3,minmax(0,1fr))}.metric small{font-size:12px}strong{font-size:16px}td,th{font-size:12px;padding:10px 3px}.legend{gap:6px 10px;font-size:12px}.plot svg{height:135px}.cash{font-size:32px}.charges{gap:6px}.charges>div+div{padding-left:10px}.charges small{font-size:12px}.hero .charges b{font-size:30px}.charges svg{width:80px}.stamp{margin-left:0}}
.balance h3{font-size:15px;margin:0 0 5px;font-weight:600}.balance strong{font-size:25px;letter-spacing:-.6px}
.periods,.range{display:flex;align-items:center;gap:4px}.periods{border-radius:12px;background:var(--soft);padding:4px}
.periods button,.range button{font-size:13px;background:transparent;border:none;border-radius:9px;padding:7px 13px}
.periods button[aria-pressed=true]{background:#007963;color:white}.range{margin:8px 0 16px;gap:10px}
.range button{font-size:22px;padding:0 11px;background:var(--soft);line-height:32px}
.balances{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.balances article{min-width:0}.balances article+article{border-left:1px solid var(--line);padding-left:20px}
.balances .line{margin:10px 0;font-size:13px}.balances .line b{white-space:nowrap}.balances .bar{background:var(--blue);margin-top:19px}
.balances .dot{color:var(--green)}.balances .gridDot{color:var(--blue)}.balances p{margin:12px 0 6px}.balances td,.balances th{padding:5px 0;font-size:13px}
.balances table{margin-top:7px}.balances tr:last-child{font-weight:600}.balance .note{border-top:1px solid var(--line);padding-top:12px}
@container(max-width:900px){.balances{grid-template-columns:minmax(0,1fr);gap:16px}.balances article+article{border-left:0;padding:16px 0 0;border-top:1px solid var(--line)}}
@container(max-width:620px){.periods{width:100%;gap:0}.periods button{flex:auto;padding:9px 2px;font-size:12px}.range{justify-content:center}.range small{font-size:12px}.balance strong{font-size:22px}}
`;
  function battery(a) {
    const c = a.settings;
    // Rows are labelled by interval start but SOC is measured at interval end.
    const before = a.profile.find((r) => r[0] === "22:30")?.[1];
    const complete = a.profile.at(-1)?.[0] === "23:30";
    const gauge = (soc) =>
      `<svg viewBox="0 0 196 84" aria-hidden="true"><rect x="2" y="3" width="181" height="78" rx="14" stroke="#bcfff0" stroke-width="3" fill="#062b37" fill-opacity=".48"/><path d="M188 29h3q4 0 4 4v18q0 4-4 4h-3" fill="#bcfff0"/>${Array.from({ length: 16 }, (_, i) => `<rect x="${11 + i * 10.3}" y="12" width="8.2" height="60" rx="3" fill="#ffffff24"/><rect x="${11 + i * 10.3}" y="12" width="${8.2 * Math.min(1, Math.max(0, soc * 0.16 - i))}" height="60" rx="3" fill="hsl(${164 - i * 1.2} 77% ${60 + i * 0.95}%)"/>`).join("")}</svg>`;
    const reading = (label, soc, energy) =>
      `<div><small>${label}</small>${Number.isFinite(soc) ? `<b>${pct(soc)}</b>${gauge(soc)}<small>${energy} kWh</small>` : "<small>Awaiting data</small>"}</div>`;
    return `<section class="hero"><h2>Battery charge</h2><small>${date(a.through)} · ${c.capacity} kWh capacity</small>
 <div class="charges">
 ${reading("23:00 · Charge", before, "≈ " + f((before * c.capacity) / 100, 1))}
 ${reading("00:00 · Midnight", complete ? a.soc : null, f(a.stored))}
 </div>
 <div class="metrics">${metric("Above reserve · 00:00", complete ? f(Math.max(0, a.stored - (c.capacity * c.reserve) / 100), 1) + " kWh" : "—")}${metric("Reserve", c.reserve + "%")}${metric("Inverter", c.power + " kW")}</div></section>`;
  }
  function comparisons({ t, dayCount }, c) {
    const daily = (dayCount * c.standing) / 100;
    const rows = [
      [
        c.labels?.meter || "Meter tariff",
        t.actual + daily,
        t.simulated + daily,
        "blue",
      ],
    ];
    for (const [id, name, colour] of [
      ["fixed", c.labels?.fixed || "Flat B", "alternate"],
      ["flexible", c.labels?.flexible || "Flat A", "flexible"],
    ]) {
      const rate = c[id + "_rate"] / 100,
        fees = (dayCount * c[id + "_daily"]) / 100;
      if (rate > 0)
        rows.unshift([
          name,
          t.load * rate + fees,
          t.grid * rate + fees,
          colour,
        ]);
    }
    return rows;
  }
  function costs(selection, c) {
    const { range } = selection;
    const rows = comparisons(selection, c);
    const [, actual, simulated] = rows.at(-1);
    const t = { ...selection.t, actual, simulated };
    const note = c.standing
      ? "Standing charges included."
      : "Set a daily standing charge in Settings to include it.";
    const rounding =
      Math.round(t.actual * 100) - Math.round(t.simulated * 100) !==
      Math.round(t.saving * 100)
        ? `<small>Before rounding · £${f(t.actual, 5)} − £${f(t.simulated, 5)} ≈ £${f(t.saving, 5)}</small>`
        : "";

    const bars = rows.map(([name, cost, _, color]) => [
      name + " without battery",
      cost,
      color,
    ]);
    bars.push([
      (c.labels?.meter || "Meter tariff") + " with battery",
      simulated,
      "",
    ]);
    const max = Math.max(0.001, ...bars.map((b) => b[1]));
    return panel(
      "Net savings",
      range,
      `<div class="split"><div class="cash">${gb(t.saving)}</div><small>${t.actual > 0 ? pct(Math.abs(t.saving / t.actual) * 100) + (t.saving >= 0 ? " lower cost" : " higher cost") : ""}</small></div>` +
        bars
          .map(
            ([k, v, cl]) =>
              `<div class="line"><span>${k}</span><b>${gb(v)}</b></div><div class="bar"><i class="${cl}" style="width:${Math.max(0, (v / max) * 100)}%"></i></div>`,
          )
          .join("") +
        `<small>${note}</small>${rounding}`,
    );
  }
  function chart(a, charge) {
    const r = a.profile,
      n = r.length,
      cols = charge ? [1] : [2, 3],
      max = charge
        ? 100
        : Math.max(1, Math.ceil(Math.max(...r.flatMap((v) => v.slice(2)))));
    const series = cols
      .map((j, k) => {
        const pts = r
          .map((v, i) =>
            [(1000 * (i + 0.5)) / n, 168 - (164 * v[j]) / max].join(","),
          )
          .join(" ");
        const color = j === 2 ? "var(--blue)" : "var(--green)";
        return `<polygon points="${500 / n},168 ${pts} ${1000 - 500 / n},168" fill="${color}" opacity=".09"/><polyline points="${pts}" stroke="${color}" fill="none" stroke-width="${charge ? 3 : 2.4}" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>`;
      })
      .join("");
    const ticks = r
      .map((v, i) => (i % 12 === 0 ? `<span>${v[0]}</span>` : ""))
      .join("");
    return panel(
      charge ? "State of charge" : "Grid import",
      charge
        ? "Charge at the end of each half hour"
        : "Electricity per half hour · kWh",
      `<div class="legend">${cols.map((j) => `<span><i class="dot" style="color:var(--${j === 2 ? "blue" : "green"})"></i>${["", "Battery", "Meter", "Simulated"][j]} <b data-col="${j}"></b></span>`).join("")}<span class="stamp"></span></div>
 <div class="plot" role="slider" tabindex="0" aria-label="Half-hour starting" aria-valuemin="0" aria-valuemax="${n - 1}"><svg viewBox="0 0 1000 170" preserveAspectRatio="none">${[4, 45, 86, 127, 168].map((y) => `<path d="M0 ${y}H1000" stroke="var(--line)" vector-effect="non-scaling-stroke"/>`).join("")}${series}</svg><div class="scale" aria-hidden="true"><span>${charge ? "100%" : max}</span><span>${charge ? "50%" : max / 2}</span><span>0</span></div><div class="marker"></div><div class="axis">${ticks}<span>${r[n - 1][0]}</span></div></div>`,
    );
  }
  function history(a) {
    const days = Object.entries(a.daily).sort().reverse(),
      end = new Date(a.through + "T00:00:00Z"),
      week = new Date(end);
    week.setUTCDate(end.getUTCDate() - ((end.getUTCDay() + 6) % 7));
    const sum = (from) =>
      gb(days.reduce((s, [d, v]) => s + (d >= from ? v.saving : 0), 0));
    return panel(
      "Daily savings",
      "Energy costs excluding standing charges",
      `<div class="metrics three">${metric("This week", sum(week.toISOString().slice(0, 10)))}${metric("This month", sum(a.through.slice(0, 7)))}${metric("This year", sum(a.through.slice(0, 4)))}</div>` +
        table(
          ["Day", "Meter", "Simulated", "Saved"],
          days.map(([d, v]) => [
            date(d),
            gb(v.actual),
            gb(v.simulated),
            gb(v.saving),
          ]),
        ),
    );
  }
  function selectedPeriod(a, period = "all", offset = 0) {
    if (!a.balance) return { period: "all", range: "All days", t: a.total };
    const dates = Object.keys(a.daily).sort();
    const key = (d) => {
      if (period === "all") return "all";
      if (period === "month") return d.slice(0, 7);
      if (period === "day") return d;
      const mon = new Date(d + "T00:00:00Z");
      mon.setUTCDate(mon.getUTCDate() - ((mon.getUTCDay() + 6) % 7));
      return mon.toISOString().slice(0, 10);
    };
    const groups = [...new Set(dates.map(key))].reverse();
    const pos = Math.min(offset, groups.length - 1);
    const days = dates.filter((d) => key(d) === groups[pos]);
    const start = days[0],
      end = days.at(-1),
      prev = dates[dates.indexOf(start) - 1];
    const opening = prev ? a.balance[prev].closing : a.opening;
    const closing = a.balance[end].closing;
    const t = {};
    for (const d of days) {
      for (const [k, v] of Object.entries({ ...a.daily[d], ...a.balance[d] }))
        t[k] = (t[k] || 0) + v;
    }
    const range = start === end ? date(end) : date(start) + " – " + date(end);
    if (days.length === dates.length) Object.assign(t, a.total);
    return {
      t,
      period,
      opening,
      closing,
      range,
      groups,
      pos,
      dayCount: days.length,
    };
  }
  function tariffComparison(selection, c) {
    const rows = comparisons(selection, c);
    if (rows.length < 2) return "";
    return panel(
      "Tariff comparison",
      selection.range,
      table(
        ["Tariff", "Without battery", "With battery", "Saved"],
        rows.map(([name, base, sim]) => [
          name,
          gb(base),
          gb(sim),
          gb(base - sim),
        ]),
      ) +
        "<p>Flat tariffs use the same charging schedule and grid imports. Totals include the configured daily charges.</p>",
      "tariffs",
    );
  }
  function energy(a, { t, period, opening, closing, range, groups, pos }) {
    if (!a.balance)
      return panel("Energy balance", "Waiting for the latest replay data", "");
    const home = Math.max(0, t.load - t.ev),
      direct = Math.max(0, home - t.house_battery),
      share = home ? (t.house_battery / home) * 100 : 0;
    const row = (k, v) =>
      `<div class="line"><span>${k}</span><b>${v}</b></div>`;
    const kwh = (v) => f(v) + " kWh";
    const segment = [
      ["day", "Daily"],
      ["week", "Weekly"],
      ["month", "Monthly"],
      ["all", "All days"],
    ]
      .map(
        ([id, name]) =>
          `<button data-period="${id}" aria-pressed="${id === period}">${name}</button>`,
      )
      .join("");
    const bands = [
      ["peak", "Peak"],
      ["off", "Off-peak"],
      ["free", "Free sessions"],
    ];
    return `<section class="balance">
 <div class="split"><h2>Energy balance</h2><div class="periods" role="group" aria-label="Energy balance period">${segment}</div></div>
 <div class="range">${groups.length > 1 ? '<button aria-label="Previous period" data-step="1" ' + (pos === groups.length - 1 ? "disabled" : "") + ">‹</button>" : ""}
 <small aria-live="polite">${range}</small>
 ${groups.length > 1 ? '<button aria-label="Next period" data-step="-1" ' + (pos === 0 ? "disabled" : "") + ">›</button>" : ""}</div>
 <div class="balances">
 <article><h3>Household use</h3><strong>${kwh(home)}</strong><small>Excludes the EV and inverter</small>
 <div class="bar"><i style="width:${Math.min(100, share)}%"></i></div>
 ${row('<i class="dot"></i>From battery', kwh(t.house_battery))}${row('<i class="dot gridDot"></i>From grid', kwh(direct))}
 <p>${pct(share)} of household use came from the battery.</p>
 <p>EV on grid · ${kwh(t.ev)} (${gb(t.ev_cost)}) estimated. ${t.inferred} half hours inferred from usage patterns. Short charges may be missed.</p></article>
 <article><h3>Battery performance</h3><strong>${kwh(closing)}</strong><small>Stored at the end of the period</small>
 ${row("Stored at start", kwh(opening))}${row("Charging input", "+ " + kwh(t.charge))}${row("Battery output", "− " + kwh(t.output))}${row("Conversion losses", "− " + kwh(t.loss))}
 ${t.battery_standby == null ? "" : row("Battery standby", "− " + kwh(t.battery_standby))}
 <p>Inverter standby used ${kwh(t.standby)}, including ${kwh(Math.max(0, t.output - t.house_battery))} from battery output.</p>
 <small>At reserve for ${t.empty / 2} peak hours</small></article>
 <article><h3>Grid purchases</h3><small>${range}</small><strong>${kwh(t.grid)}</strong><small>Includes charging, standby and EV</small>
 ${table(["Rate", "kWh", "Cost"], [...bands.map(([id, label]) => [label, f(t[id] || 0), gb(t[id + "_cost"] || 0)]), ["Total", f(t.grid), gb(t.simulated)]])}
 <p>Without battery · ${kwh(t.load)} for ${gb(t.actual)}</p>
 <b class="output">${gb(Math.abs(t.saving))} ${t.saving < 0 ? "extra cost" : "saved"}</b></article>
 </div>
 <p>Grid purchases cover ${kwh(t.load)} of home and EV use, ${kwh(t.loss + t.standby + (t.battery_standby || 0))} of losses and standby, ${closing >= opening ? "plus" : "less"} ${kwh(Math.abs(closing - opening))} ${closing >= opening ? "added to storage" : "drawn from storage"}.</p>
 <p class="note">${period === "all" ? "" : period === "week" ? "Weeks start on Monday. " : period === "month" ? "" : ""}Standing charges excluded. Totals use unrounded readings.</p></section>`;
  }
  function finance(a) {
    const c = a.settings,
      days = Object.keys(a.daily).length;
    let total = 0,
      breakEven = null;
    const rows = a.annual.map((v, i) => {
      if (!breakEven && v > 0 && total + v >= c.cost)
        breakEven = i + (c.cost - total) / v;
      total += v;
      return [
        i + 1,
        f(c.capacity * (1 - ((1 - c.retention / 100) * (i + 1)) / 10)) + " kWh",
        gb(v),
        gb(total - c.cost),
      ];
    });
    return (
      `<div class="warning">Illustration based on ${days} complete days repeated at recorded prices. Seasonal use could substantially change these figures.</div><div class="grid">` +
      panel(
        "Investment recovered",
        "From simulated savings to date",
        `<div class="cash">${f((a.total.saving / c.cost) * 100, 2)}%</div><div class="bar"><i style="width:${Math.max(0, Math.min(100, (a.total.saving / c.cost) * 100))}%"></i></div><div class="line"><b>${gb(a.total.saving)}</b><small>of ${gb(c.cost)}</small></div>`,
      ) +
      panel(
        "Ten-year net",
        "After installation costs",
        `<div class="cash">${gb(a.ten_year_net)}</div><small>${breakEven ? "Illustrative payback in " + f(breakEven, 1) + " years" : "No payback within ten years"}</small>`,
      ) +
      "</div>" +
      panel(
        "Annual projection",
        `Linear capacity decline to ${c.retention}% after ten years. No export income, inflation or maintenance costs.`,
        table(["Year", "Capacity", "Saved", "Net to date"], rows),
      )
    );
  }
  const fields = {
    capacity: ["Total capacity (kWh)", 1, 200],
    power: ["Inverter (kW)", 0.1, 100],
    reserve: ["Reserve (%)", 0, 99],
    opening_soc: ["Starting charge (%)", 0, 100],
    efficiency: ["Round-trip efficiency (%)", 10, 100],
    standby: ["Inverter standby (W)", 0, 500],
    batteries: ["Number of batteries", 1, 20],
    battery_standby: ["Standby per battery (W)", 0, 100],
    start_hour: ["Charge from (hour)", 0, 23],
    end_hour: ["Charge until (hour)", 0, 23],
    retention: ["Year 10 retention (%)", 1, 100],
    cost: ["Installed cost (£)", 1, 1000000],
    infer_ev: ["Infer EV use (0 off, 1 on)", 0, 1],
    standing: ["Meter tariff (p/day)", 0, 1000],
    flexible_rate: ["Flat A (p/kWh)", 0, 1000],
    flexible_daily: ["Flat A (p/day)", 0, 1000],
    fixed_rate: ["Flat B (p/kWh)", 0, 1000],
    fixed_daily: ["Flat B (p/day)", 0, 1000],
  };
  function settings(a) {
    return (
      '<div class="grid">' +
      panel(
        "Simulation settings",
        "Changes rerun the full history.",
        `<form><div class="grid">${Object.entries(fields)
          .filter(([k]) => k in a.settings)
          .map(
            ([k, [name, min, max]]) =>
              `<label>${name
                .replace("Flat A", a.labels?.flexible || "Flat A")
                .replace("Flat B", a.labels?.fixed || "Flat B")
                .replace(
                  "Meter tariff",
                  a.labels?.meter || "Meter tariff",
                )}${k === "standing" && a.automatic_standing ? " (automatic)" : ""}<input ${k === "standing" && a.automatic_standing ? "disabled" : ""} type="number" step="${["batteries", "start_hour", "end_hour", "infer_ev"].includes(k) ? 1 : "any"}"  name="${k}" required min="${min}" max="${max}" value="${Number(a.settings[k])}"></label>`,
          )
          .join(
            "",
          )}</div><p class="standby-total"></p><div class="tools"><button class="primary">Save and recalculate</button><button type="button" data-action="restore">Restore defaults</button></div></form>`,
      ) +
      panel(
        "Replay controls",
        "Simulation only · no physical equipment is controlled",
        `<div class="tools"><button data-action="refresh">Refresh readings</button><button data-action="recalculate">Recalculate</button></div><p>Use UK hours from 0 to 23. Equal hours disable scheduled charging. Free intervals still charge the battery. EV use stays on the grid when identified.</p><p>Enter a rate above zero to show each flat tariff. Use pence for all tariff fields. Opening charge must cover the reserve.</p><p role="status" class="output"></p>`,
      ) +
      "</div>"
    );
  }
  class VirtualBattery extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
    }
    setConfig(config) {
      this.entity = config.entity || "sensor.virtual_battery_replay";
      this.page = config.page || "overview";
      this.last = null;
      if (this._ha) this.hass = this._ha;
    }
    set hass(hass) {
      this._ha = hass;
      const s = hass.states[this.entity],
        root = this.shadowRoot,
        theme = hass.themes?.darkMode ? "dark" : "light";
      this.style.colorScheme = theme;
      const standing = {
        ...s?.attributes.settings,
        labels: s?.attributes.labels,
      };
      if (this.last === s && root.firstChild) return;

      this.last = s;
      const a = s?.attributes;
      if (
        !a?.settings ||
        (this.page !== "settings" && (!a.total || !a.profile?.length))
      ) {
        root.innerHTML =
          "<style>" +
          css +
          "</style><main><section><h2>Virtual Battery</h2><p></p></section></main>";
        root.querySelector("p").textContent =
          s?.state || "Waiting for replay data";
        return;
      }
      if (this.page === "settings" && this.dirty && root.querySelector("form"))
        return;
      const name = {
        overview: "Virtual Battery",
        profile: "Half-hour replay",
        payback: "Payback",
        settings: "Settings",
      }[this.page];
      const plots = () =>
        '<div class="grid">' + chart(a, true) + chart(a, false) + "</div>";
      const selection = () => selectedPeriod(a, this.period, this.offset);
      const selected = this.page === "overview" ? selection() : null;
      const body =
        this.page === "overview"
          ? '<div class="grid">' +
            battery(a) +
            '<div id="net" style="display:contents">' +
            costs(selected, standing) +
            "</div></div>" +
            plots() +
            '<div id="energy">' +
            energy(a, selected) +
            '</div><div id="tariffs">' +
            tariffComparison(selected, standing) +
            "</div>" +
            history(a)
          : this.page === "profile"
            ? plots() +
              panel(
                "Half-hour readings",
                "Start time · end charge · grid import in kWh",
                table(
                  ["Start", "Charge", "Meter", "Simulated"],
                  a.profile.map(([h, b, l, g]) => [
                    h,
                    pct(b),
                    f(l, 3),
                    f(g, 3),
                  ]),
                ),
              )
            : this.page === "payback"
              ? finance(a)
              : settings(a);
      root.innerHTML = `<style>${css}</style><main><header><div><h1>${name}</h1><small>Half-hour replay &nbsp; / &nbsp; ${a.through ? date(a.through) : "Waiting for readings"}</small></div><span class="status">Simulation</span></header>${s.state !== "Gap in readings" ? "" : '<div class="warning">Incomplete replay. Missing days were skipped. Check meter history.</div>'}${body}<div class="note">${a.through ? a.intervals + " half-hour readings · Through " + date(a.through) + " · London time" : "Waiting for a complete day"}</div></main>`;
      const region = root.querySelector("#energy");
      if (region)
        region.onclick = (e) => {
          const button = e.target.closest("button");
          if (!button || button.disabled) return;
          const { period, step } = button.dataset;
          if (period) {
            this.period = period;
            this.offset = 0;
          } else if (step)
            this.offset = Math.max(0, (this.offset || 0) + Number(step));
          const next = selection();
          root.querySelector("#net").innerHTML = costs(next, standing);
          region.innerHTML = energy(a, next);
          root.querySelector("#tariffs").innerHTML = tariffComparison(
            next,
            standing,
          );
          region
            .querySelector(
              period
                ? '[data-period="' + period + '"]'
                : '[data-step="' + step + '"]:not(:disabled)',
            )
            ?.focus({ preventScroll: true });
        };
      const plotsEls = root.querySelectorAll(".plot");
      const show = (i) => {
        this.idx = Math.max(0, Math.min(i, a.profile.length - 1));
        const row = a.profile[this.idx];
        root.querySelectorAll("[data-col]").forEach((el) => {
          const j = Number(el.dataset.col);
          el.textContent = j === 1 ? pct(row[j]) : f(row[j], 3);
        });
        root
          .querySelectorAll(".stamp")
          .forEach((el) => (el.textContent = row[0]));
        plotsEls.forEach((el) => {
          el.querySelector(".marker").style.left =
            ((this.idx + 0.5) * 100) / a.profile.length + "%";
          el.setAttribute("aria-valuenow", this.idx);
          el.setAttribute(
            "aria-valuetext",
            row[0] +
              " · " +
              pct(row[1]) +
              " · " +
              row[2] +
              " versus " +
              row[3] +
              " kWh",
          );
        });
      };
      if (plotsEls.length) show(this.idx ?? a.profile.length - 1);
      plotsEls.forEach((el) => {
        el.onpointerdown = el.onpointermove = (e) => {
          const r = el.getBoundingClientRect();
          show(Math.floor(((e.clientX - r.left) * a.profile.length) / r.width));
        };
        el.onkeydown = (e) => {
          if (["ArrowRight", "ArrowLeft"].includes(e.key)) {
            e.preventDefault();
            show(this.idx + (e.key === "ArrowLeft" ? -1 : 1));
          }
        };
      });
      const form = root.querySelector("form");
      if (form) {
        const action = async (service, data = {}) => {
          if (
            service === "restore" &&
            !confirm("Restore default settings and recalculate all days?")
          )
            return;
          root.querySelectorAll("button").forEach((el) => (el.disabled = true));
          root.querySelector(".output").textContent = "Updating…";
          try {
            this.dirty = false;
            await this._ha.callService("virtual_battery", service, data);
            this.last = null;
            this.hass = this._ha;
            root.querySelector(".output").textContent = "Replay updated.";
          } catch {
            const out = root.querySelector(".output");
            if (out)
              out.textContent =
                "Update failed. Check the replay status and your permissions.";
          } finally {
            root
              .querySelectorAll("button")
              .forEach((el) => (el.disabled = false));
          }
        };
        const showStandby = () => {
          const count = form.elements.batteries.valueAsNumber,
            unit = form.elements.battery_standby.valueAsNumber,
            inv = form.elements.standby.valueAsNumber;
          form.querySelector(".standby-total").textContent = Number.isFinite(
            unit + inv,
          )
            ? `${inv} W inverter + ${count} × ${unit} W = ${Number((inv + count * unit).toFixed(3))} W total standby`
            : "";
        };
        showStandby();
        form.oninput = () => {
          this.dirty = true;
          showStandby();
        };
        form.onsubmit = (e) => {
          e.preventDefault();
          action(
            "configure",
            Object.fromEntries(
              [...new FormData(form)].map(([k, v]) => [k, Number(v)]),
            ),
          );
        };
        root
          .querySelectorAll("[data-action]")
          .forEach((b) => (b.onclick = () => action(b.dataset.action)));
      }
    }
  }
  if (!customElements.get("virtual-battery-card"))
    customElements.define("virtual-battery-card", VirtualBattery);
})();
