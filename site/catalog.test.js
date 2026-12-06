import assert from "node:assert/strict";
import { test } from "node:test";
import { matchModels, prepare, readState, stateUrl, summarizePrice } from "./catalog.js";

function prices(input = "0", output = "2") {
  return {
    unit: "USD",
    scope: "Realtime",
    rates: [
      { meter: "input_tokens", amount: input, per: "1000000", quantity_unit: "tokens" },
      { meter: "output_tokens", amount: output, per: "1000000", quantity_unit: "tokens" },
    ],
  };
}

test("summarizes exact USD token pairs without erasing zero", () => {
  assert.deepEqual(summarizePrice([prices(), { ...prices(), scope: "Other scope" }]), {
    status: "comparable",
    pair: ["0", "2"],
  });
  assert.equal(summarizePrice([]).status, "missing");
  assert.equal(summarizePrice([{ ...prices(), unit: "provider:CR", observation_only: true }]).status, "observed");
  assert.equal(summarizePrice([{ ...prices(), observation_only: true }]).status, "observed");
});

test("keeps scoped, bounded, incomplete and incompatible rates in details", () => {
  assert.equal(summarizePrice([prices(), prices("1")]).status, "scoped");
  for (const field of ["starts_on", "ends_on", "effective_from", "effective_until", "min_input_tokens", "max_input_tokens"]) {
    assert.equal(summarizePrice([{ ...prices(), [field]: "test value" }]).status, "scoped", field);
  }
  const [input, output] = prices().rates;
  assert.equal(summarizePrice([{ ...prices(), rates: [input] }]).status, "scoped");
  assert.equal(summarizePrice([{ ...prices(), rates: [{ ...input, condition: "discount" }, output] }]).status, "scoped");
  assert.equal(summarizePrice([{ ...prices(), rates: [input, output, { ...output, amount: "4", condition: "peak" }] }]).status, "scoped");
  assert.equal(summarizePrice([{ ...prices(), rates: [{ ...input, per: "1000" }, output] }]).status, "scoped");
  assert.equal(summarizePrice([{ ...prices(), rates: [{ ...input, quantity_unit: "characters" }, output] }]).status, "scoped");
  const cacheOnly = { ...prices(), rates: [{ ...input, meter: "cache_read_tokens" }] };
  assert.equal(summarizePrice([cacheOnly]).status, "scoped");
  assert.deepEqual(summarizePrice([prices(), cacheOnly]).pair, ["0", "2"]);
});

test("preserves provider-qualified IDs containing slashes and literal URL delimiters", () => {
  const current = new URL("https://example.com/subdir/");
  const state = { ...readState(current), view: "providers", model: "p/vendor/id?tag=1&x=#",
    q: "atlas a/b", provider: "p", selected: ["p/vendor/id?tag=1&x=#", "other/id"], page: 3 };
  const reread = readState(stateUrl(state, current));
  assert.deepEqual(reread, state);
  assert.equal(readState(stateUrl({ ...state, comparing: true }, current)).view, "providers");
  assert.deepEqual(readState(new URL("?compare=x&compare=x&compare=y&compare=z&compare=extra", current)).selected,
    ["x", "y", "z"]);
});

test("searches qualified identities and sorts exact decimal strings with missing values last", () => {
  const providers = ["host", "lab"].map(id => ({ id, name: id, routes: [{ id: "default" }] }));
  const models = [
    ["host", "lab/atlas", [prices("0.100000000000000000002")]],
    ["lab", "atlas", [prices("0.100000000000000000001")]],
    ["host", "missing", []],
    ["host", "free", [prices("0")]],
  ].map(([provider, id, modelPrices]) => ({ provider, id, name: id, route: "default", limits: {}, prices: modelPrices }));
  const data = prepare({ schema: 1, mode: "draft", providers, models, sources: {} });
  const base = readState(new URL("https://example.com/"));
  assert.deepEqual(matchModels(data, { ...base, sort: "input" }).map(row => row.key),
    ["host/free", "lab/atlas", "host/lab/atlas", "host/missing"]);
  assert.deepEqual(matchModels(data, { ...base, q: "lab atlas" }).map(row => row.key), ["lab/atlas", "host/lab/atlas"]);
  assert.deepEqual(matchModels(data, { ...base, provider: "host", price: "missing" }).map(row => row.key), ["host/missing"]);
});

test("public models with held price sources cannot expose a comparable tariff", () => {
  const source = {
    schema: 1, mode: "public", sources: {},
    providers: [{ id: "lab", name: "Lab", routes: [{ id: "default" }] }],
    models: [{ provider: "lab", id: "model", name: "Model", route: "default", limits: {},
      prices: [prices()], pricingIncomplete: true }],
  };
  assert.deepEqual(prepare(source).models.get("lab/model").price, { status: "incomplete", pair: null });
});
