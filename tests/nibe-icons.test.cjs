// Run with node --test tests/nibe-icons.test.cjs. No browser or Home Assistant needed.
const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
let Card;
vm.runInNewContext(fs.readFileSync(require.resolve("../docs/nibe-icons.js"), "utf8"), {
  HTMLElement: class {},
  customElements: { get: () => undefined, define: (_, type) => { Card = type; } },
});
const color = (icon, state, raw_value, register_address) =>
  Card.colorFor({ state, attributes: { icon: "mdi:" + icon, raw_value, register_address } });

test("Both alarm types require a confirmed code or binary state", () => {
  assert.equal(color("alarm-light-outline", "nein", 0), "green");
  assert.equal(color("alarm-light", "Niederdruckalarm (221)", 221), "red");
  assert.equal(color("alarm-light", "222", 222), "red");
  assert.equal(color("alarm-light-outline", "off"), "green");
  assert.equal(color("alarm-light", "on"), "red");
  assert.equal(color("alarm-light-outline", "unknown", 0), "muted");
  assert.equal(color("alarm-light", "unavailable", 222), "muted");
});
test("Defrost uses both binary and detailed states", () => {
  for (const [value, code, expected] of [["off", 0, "blue"], ["on", 1, "red"], ["on", 2, "red"]]) {
    assert.equal(color("snowflake-melt", value), expected);
    assert.equal(color("snowflake-melt", "detail", code), expected);
  }
  assert.equal(color("snowflake-melt", "unknown", 3), "muted");
});
test("Temperature colors follow probe roles, independent of temperature and label", () => {
  for (const id of [19, 42, 1478]) assert.equal(color("thermometer-high", "-1", -10, id), "red");
  for (const id of [20, 107, 1480]) assert.equal(color("thermometer-low", "22", 220, id), "blue");
  for (const id of [550, 1622]) assert.equal(color("thermometer-low", "1", 10, id), "sky");
  assert.equal(color("thermometer-high", "60", 600, 1479), "violet");
});
test("Thermal output and electrical demand use different colors", () => {
  assert.equal(color("heat-wave", "5"), "orange");
  assert.equal(color("lightning-bolt-outline", "2"), "amber");
});
