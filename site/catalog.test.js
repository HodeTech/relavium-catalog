import assert from "node:assert/strict";
import { test } from "node:test";
import { comparisonLeaders, matchModels, prepare, readState, resolveModelKey, stateUrl, summarizePrice } from "./catalog.js";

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
  const state = { ...readState(current), view: "providers", model: "@p/default/vendor/id?tag=1&x=#",
    q: "atlas a/b", provider: "p", selected: ["@p/default/vendor/id?tag=1&x=#", "@other/default/id"], page: 3 };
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
    ["@host/default/free", "@lab/default/atlas", "@host/default/lab/atlas", "@host/default/missing"]);
  assert.deepEqual(matchModels(data, { ...base, q: "lab atlas" }).map(row => row.key), ["@lab/default/atlas", "@host/default/lab/atlas"]);
  assert.deepEqual(matchModels(data, { ...base, provider: "host", price: "missing" }).map(row => row.key), ["@host/default/missing"]);
});

test("keeps identical upstream IDs on separate routes and never guesses a legacy ambiguous link", () => {
  const providers = [{ id: "lab", name: "Lab", routes: [{ id: "default" }, { id: "responses" }] }];
  const base = { provider: "lab", id: "vendor/Model", name: "Model", limits: {}, prices: [prices()] };
  const source = { schema: 1, mode: "draft", sources: {}, providers,
    models: [{ ...base, route: "default" }, { ...base, route: "responses", prices: [prices("3")] },
      { ...base, id: "default/vendor/Model", route: "responses" }] };
  const data = prepare(source);
  assert.equal(data.models.size, 3);
  assert.equal(data.models.get("@lab/default/vendor/Model").price.pair[0], "0");
  assert.equal(data.models.get("@lab/responses/vendor/Model").price.pair[0], "3");
  assert.equal(resolveModelKey(data, "lab/vendor/Model"), undefined);
  assert.equal(resolveModelKey(data, "lab/default/vendor/Model"), "@lab/responses/default/vendor/Model");
  assert.equal(resolveModelKey(data, "@lab/default/vendor/Model"), "@lab/default/vendor/Model");
  assert.throws(() => prepare({ ...source, models: [...source.models, source.models[0]] }), /Incomplete catalog data/);
});

test("public models with held price sources cannot expose a comparable tariff", () => {
  const source = {
    schema: 1, mode: "public", sources: {},
    providers: [{ id: "lab", name: "Lab", routes: [{ id: "default" }] }],
    models: [{ provider: "lab", id: "model", name: "Model", route: "default", limits: {},
      prices: [prices()], pricingIncomplete: true }],
  };
  assert.deepEqual(prepare(source).models.get("@lab/default/model").price, { status: "incomplete", pair: null });
});

test("toggles exact sort order without promoting shorthand or unknown context", () => {
  const providers = [{ id: "lab", name: "Lab", routes: [{ id: "default" }] }];
  const models = [
    ["small", { context_tokens: "10" }, [prices("2", "1")]],
    ["large", { context_tokens: "100" }, [prices("0", "8")]],
    ["published", { context_label: "1M" }, []],
    ["unknown", {}, []],
  ].map(([id, limits, modelPrices]) => ({ provider: "lab", id, name: id, route: "default", limits, prices: modelPrices }));
  const data = prepare({ schema: 1, mode: "draft", providers, models, sources: {} });
  for (const [query, expected] of [
    ["sort=context", ["large", "small", "published", "unknown"]],
    ["sort=context&order=asc", ["small", "large", "published", "unknown"]],
    ["sort=input", ["large", "small", "published", "unknown"]],
    ["sort=input&order=desc", ["small", "large", "published", "unknown"]],
    ["sort=output&order=desc", ["large", "small", "published", "unknown"]],
    ["order=desc", ["unknown", "small", "published", "large"]],
  ]) {
    const state = readState(new URL(`https://example.com/?${query}`));
    assert.deepEqual(matchModels(data, state).map(row => row.id), expected, query);
  }
});

test("shares page size and sort direction, and bounds unrecognized page sizes", () => {
  const url = new URL("https://example.com/?sort=context&order=asc&rows=50&page=2");
  assert.equal(stateUrl(readState(url), url).search, url.search);
  assert.equal(readState(new URL("?rows=9999", url)).pageSize, 25);
  assert.equal(readState(new URL("?order=sideways", url)).order, "asc");
});

test("highlights values only when at least two exact values differ", () => {
  assert.deepEqual(comparisonLeaders(["1", undefined, "1.000"], false), []);
  assert.deepEqual(comparisonLeaders([undefined, "1"], false), []);
  assert.deepEqual(comparisonLeaders(["1", "0", "0.0"], false), [1, 2]);
  assert.deepEqual(comparisonLeaders(["9007199254740992", "9007199254740993"], true), [1]);
});

test("finds hosted models by the model developer without changing provider identity", () => {
  const data = prepare({
    schema: 1, mode: "public", sources: {},
    providers: [{ id: "host", name: "Hosting Service", routes: [{ id: "default" }] }],
    models: [{ provider: "host", id: "chat", name: "Chat", developer: "Research Lab",
      route: "default", limits: {}, prices: [] }],
  });
  const state = readState(new URL("https://example.com/?q=research+lab"));
  assert.deepEqual(matchModels(data, state).map(model => [model.provider, model.developer]), [["host", "Research Lab"]]);
});
