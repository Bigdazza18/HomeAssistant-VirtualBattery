const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const { views } = require("../examples/dashboard.json");
const a = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
(async () => {
  const browser = await chromium.launch(
    process.env.CHROME ? { channel: "chrome" } : {},
  );
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", (e) => errors.push(e));
    await page.setContent(
      '<body style="margin:0;background:#f3f5f8;--primary-font-family:Arial"></body>',
    );
    await page.addScriptTag({
      path: "custom_components/virtual_battery/virtual-battery-card.js",
    });
    for (const width of [1100, 375, 320]) {
      await page.setViewportSize({ width, height: 850 });
      for (const { cards: [config] } of views) {
        const view = config.page;
        await page.evaluate(
          ({ config, a }) => {
            const el = document.createElement("virtual-battery-card");
            document.body.replaceChildren(el);
            el.setConfig(config);
            el.hass = {
              states: {
                "sensor.virtual_battery_replay": {
                  state: a.status,
                  attributes: a,
                },
              },
              themes: { darkMode: false },
              callService: (...args) => (window.called = args),
            };
          },
          { config, a },
        );
        const body = await page.locator("main").innerText({ timeout: 2000 });
        assert.doesNotMatch(body, /undefined|NaN|Invalid Date/);
        assert.equal(
          await page.evaluate(() => document.body.scrollWidth > innerWidth + 1),
          false,
        );
        if (width === 1100 && process.env.PREVIEW) {
          if (view === "overview")
            await page.screenshot({ path: "docs/overview.png" });
          await page.screenshot({
            path: `docs/dashboard-${view}.png`,
            fullPage: true,
          });
        }
        if (view === "overview") {
          assert.match(body, /Flat A without battery/);
          await page.locator("[data-period=day]").click();
          await page.locator('[data-step="1"]').click();
          assert.match(await page.locator("#net").innerText(), /8 Feb 2025/);
        }
        if (view === "settings") {
          await page.locator("[name=batteries]").fill("3");
          await page.locator("[name=battery_standby]").fill("4");
          assert.match(
            await page.locator(".standby-total").innerText(),
            /42 W/,
          );
          await page.locator(".primary").click();
          assert.equal(
            (await page.evaluate(() => window.called))[2].batteries,
            3,
          );
        }
      }
    }
    assert.deepEqual(errors, []);
    console.log("All four views passed at 1100, 375 and 320 px.");
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
