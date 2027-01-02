import assert from "node:assert/strict";
import { test } from "node:test";
import {
  capabilityFilters, comparisonLeaders, matchModels, matchProviders, missingProbeLimits, prepare, readState, resolveModelKey, resolveState, stateUrl, summarizePrice, tariffStatus,
} from "./catalog.js";

test("fixed probe limits exclude shared windows, shorthand, defaults and conditional caps", () => {
  const [, matches] = capabilityFilters["exact-limits"];
  const fixed = { context_tokens: "262144", max_output_tokens: "4096" };
  assert.equal(matches({ limits: fixed }), true);
  assert.equal(matches({ limits: { context_tokens: 8192, max_output_tokens: 1024 } }), true);
  for (const cap of [0, "0", -5, "1M", 1.5, true, "9007199254740992", null]) {
    assert.equal(matches({ limits: { ...fixed, max_output_tokens: cap } }), false);
    assert.equal(matches({ limits: { ...fixed, context_tokens: cap } }), false);
  }
  assert.deepEqual(missingProbeLimits({ limits: { context_label: "1M", output_label: "8K" } }),
    ["context window", "maximum output"]);
  for (const option of [
    { output_bound: "remaining_context", default_output_tokens: "128000" },
    { default_visible_output_tokens: "128000" },
    { output_by_thinking: { enabled: "8192", disabled: "4096" } },
    { output_label: "128K" },
  ]) {
    const model = { limits: { context_tokens: "576000", ...option } };
    assert.deepEqual(missingProbeLimits(model), ["maximum output"]);
    assert.equal(matches(model), false);
  }
  assert.equal(matches({ limits: { max_output_tokens: "4096", context_label: "1M" } }), false);
  assert.equal(readState(new URL("https://example.com/?capability=exact-limits")).capability, "exact-limits");
});

test("promotional quotes expire at the exclusive timestamp and keep historical labels", () => {
  const quote = { observation_only: true, effective_until: "2026-12-28T08:00:00Z" };
  const cutoff = Date.parse(quote.effective_until);
  assert.equal(tariffStatus(quote, cutoff - 1), "Observation only");
  assert.equal(tariffStatus(quote, cutoff), "Expired quote");
  assert.equal(tariffStatus({ ...quote, superseded_by: "replacement" }, cutoff), "Historical quote");
  assert.equal(tariffStatus({ effective_from: quote.effective_until }, cutoff - 1), "Upcoming quote");
  assert.equal(tariffStatus({ effective_from: quote.effective_until }, cutoff), "");
  assert.equal(tariffStatus({ ends_on: "2026-12-27" }, cutoff), "");
});

test("reasoning filters distinguish usable controls from capability announcements", () => {
  const [, matches] = capabilityFilters.reasoning;
  for (const reasoning of [{ effortRange: { min: "1", max: "100" } }, { supportsTokenBudget: true },
    { effortForwarded: true }, { budgetTokens: { min: "0" } }, { toggle: true }]) {
    assert.equal(matches({ reasoning }), true);
  }
  for (const reasoning of [{ status: "advertised" }, { mandatory: true }, { status: "no_reasoning_parameter" }]) {
    assert.equal(matches({ reasoning }), false);
  }
});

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

test("retains conditional scope differences without ranking tiered prices", () => {
  const tier = { ...prices(), max_input_tokens: "272000", scope: "Global" };
  assert.deepEqual(summarizePrice([tier, tier, {...tier, scope: "US"}]), {
    status: "scoped", pair: null, scopes: ["Global", "US"],
  });
});

test("summarizes exact USD token pairs without erasing zero", () => {
  const other = { ...prices(), scope: "Other scope" };
  const held = { ...prices(), scope: "Unqualified scope", observation_only: true };
  assert.deepEqual(summarizePrice([prices(), other, other, held]), {
    status: "comparable",
    pair: ["0", "2"],
    scopes: ["Realtime", "Other scope"],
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
    ["x", "y", "z", "extra"]);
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
    ["reported", { context_label: "999.5K" }, []],
    ["unknown", {}, []],
  ].map(([id, limits, modelPrices]) => ({ provider: "lab", id, name: id, route: "default", limits, prices: modelPrices }));
  const data = prepare({ schema: 1, mode: "draft", providers, models, sources: {} });
  for (const [query, expected] of [
    ["sort=context", ["large", "small", "published", "reported", "unknown"]],
    ["sort=context&order=asc", ["small", "large", "reported", "published", "unknown"]],
    ["sort=input", ["large", "small", "published", "reported", "unknown"]],
    ["sort=input&order=desc", ["small", "large", "published", "reported", "unknown"]],
    ["sort=output&order=desc", ["large", "small", "published", "reported", "unknown"]],
    ["order=desc", ["unknown", "small", "reported", "published", "large"]],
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

test("sorts exact output limits in either direction and leaves missing limits last", () => {
  const providers = [{ id: "lab", name: "Lab", routes: [{ id: "default" }] }];
  const limits = { large: "9007199254740993", smaller: "9007199254740992", unknown: undefined };
  const models = Object.entries(limits).map(([id, max]) => ({
    provider: "lab", route: "default", id, name: id, prices: [], limits: { max_output_tokens: max },
  }));
  models.find(row => row.id === "unknown").limits.default_visible_output_tokens = "128000";
  const data = prepare({ schema: 1, mode: "draft", providers, models, sources: {} });
  const url = new URL("https://example.com/?sort=maxOutput");
  const state = readState(url);
  assert.equal(state.order, "desc");
  assert.deepEqual(matchModels(data, state).map(row => row.id), ["large", "smaller", "unknown"]);
  assert.deepEqual(matchModels(data, { ...state, order: "asc" }).map(row => row.id), ["smaller", "large", "unknown"]);
});

test("distinguishes same-name models on one route and hides withheld public tool claims", () => {
  const providers = [{ id: "lab", name: "Lab", routes: [{ id: "responses" }] }];
  const base = { provider: "lab", name: "Same", route: "responses", limits: {}, prices: [] };
  const models = [
    { ...base, id: "global.lab", toolCalling: { status: "advertised" } },
    { ...base, id: "us.lab", toolCalling: { status: "documented", sourceRef: "private" } },
    { ...base, id: "eu.lab", toolCalling: { status: "documented", sourceRef: "public" } },
    { ...base, id: "other", name: "Other", toolCalling: { status: "verified" } },
  ];
  const data = prepare({ schema: 1, mode: "public", providers, models, sources: { public: {} } });
  const rows = [...data.models.values()];
  assert.deepEqual(rows.map(row => row.comparisonName), ["global.lab", "us.lab", "eu.lab", "Other"]);
  assert.deepEqual(rows.map(row => row.toolCalling?.status), [undefined, undefined, "documented", "verified"]);
  const state = readState(new URL("https://example.com/?capability=tools"));
  assert.deepEqual(matchModels(data, state).map(row => row.id).sort(), ["eu.lab", "other"]);
  assert.equal(models[0].toolCalling.status, "advertised");
});

test("shares capability filters and distinguishes listed support from missing or unverified facts", () => {
  const providers = [{ id: "lab", name: "Lab", routes: [{ id: "default" }] }];
  const base = { provider: "lab", route: "default", prices: [], limits: {} };
  const models = [
    { ...base, id: "verified", name: "Verified", toolCalling: { status: "verified" },
      capabilities: { vision: true }, reasoning: { budgetTokens: { min: "0" } } },
    { ...base, id: "reported", name: "Reported", toolCalling: { status: "advertised" },
      capabilities: { vision: false, structuredOutput: true }, cache: { mode: "explicit" } },
    { ...base, id: "unknown", name: "Unknown", toolCalling: { status: "unverified" } },
  ];
  const data = prepare({ schema: 1, mode: "draft", providers, models, sources: {} });
  const url = new URL("https://example.com/?provider=lab&capability=verified-tools");
  const state = readState(url);
  assert.equal(stateUrl(state, url).search, url.search);
  for (const [capability, expected] of [
    ["verified-tools", ["verified"]], ["tools", ["reported", "verified"]], ["reasoning", ["verified"]],
    ["vision", ["verified"]], ["structured", ["reported"]], ["cache", ["reported"]],
  ]) {
    assert.deepEqual(matchModels(data, { ...state, capability }).map(row => row.id), expected);
  }
  assert.equal(readState(new URL("?capability=invalid", url)).capability, "");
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

test("searches provider name and ID by words in any order", () => {
  const data = prepare({
    schema: 1, mode: "public", sources: {}, models: [],
    providers: [
      { id: "tencent-tokenhub", name: "Tencent Cloud TokenHub", routes: [{ id: "default" }] },
      { id: "alibaba", name: "Alibaba Cloud", routes: [{ id: "default" }] },
    ],
  });
  assert.deepEqual(matchProviders(data, "  Cloud   Tencent ").map(provider => provider.id), ["tencent-tokenhub"]);
  assert.deepEqual(matchProviders(data, "cloud tencent-tokenhub").map(provider => provider.id), ["tencent-tokenhub"]);
  assert.deepEqual(matchProviders(data, "cloud").map(provider => provider.id), ["alibaba", "tencent-tokenhub"]);
  assert.deepEqual(matchProviders(data, "cloud absent"), []);
});

test("retains valid exact links while explaining unavailable or ambiguous routes", () => {
  const model = { provider: "lab", id: "vendor/Model", name: "Model", limits: {}, prices: [] };
  const data = prepare({
    schema: 1, mode: "public", sources: {},
    providers: [{ id: "lab", name: "Lab", routes: [{ id: "default" }, { id: "responses" }] }],
    models: [{ ...model, route: "default" }, { ...model, route: "responses" }],
  });
  const [first, second] = data.models.keys();
  const base = readState(new URL("https://example.com/"));
  assert.deepEqual(resolveState(data, {
    ...base, provider: "removed-provider", model: "lab/vendor/Model",
    selected: [first, "lab/vendor/Model", second], comparing: true,
  }), {
    state: { ...base, selected: [first, second], comparing: true },
    notices: [
      "The provider in this link is no longer listed.",
      "This model link is unavailable or ambiguous. Choose the exact route from the catalog.",
      "Some routes in this comparison link are unavailable or ambiguous.",
    ],
  });
  const staleComparison = resolveState(data, { ...base, selected: [first, "@lab/default/Gone"], comparing: true });
  assert.deepEqual(staleComparison.state, { ...base, selected: [first] });
  assert.equal(staleComparison.notices.length, 2);
  assert.deepEqual(resolveState(data, { ...base, provider: "lab", model: first }), {
    state: { ...base, provider: "lab", model: first }, notices: [],
  });
});

test("applies the comparison limit after resolving and deduplicating shared route keys", () => {
  const models = ["First", "Second", "Third", "Fourth"].map(id =>
    ({ provider: "lab", id, name: id, route: "default", limits: {}, prices: [] }));
  const data = prepare({
    schema: 1, mode: "public", sources: {}, models,
    providers: [{ id: "lab", name: "Lab", routes: [{ id: "default" }] }],
  });
  const url = new URL("https://example.com/?compareOpen=1");
  const [first, second, third, fourth] = data.models.keys();
  for (const key of ["@lab/default/Gone", "lab/First", first, second, "lab/Missing", third, fourth]) {
    url.searchParams.append("compare", key);
  }
  const resolved = resolveState(data, readState(url));
  assert.deepEqual(resolved.state.selected, [first, second, third]);
  assert.equal(resolved.state.comparing, true);
  assert.equal(resolved.notices.length, 1);
  assert.deepEqual(stateUrl(resolved.state, url).searchParams.getAll("compare"), [first, second, third]);
});

test("bounds how many comparison keys are accepted from the URL", () => {
  const url = new URL("https://example.com/");
  for (let index = 1; index <= 100; index++) {
    url.searchParams.append("compare", "duplicate");
    url.searchParams.append("compare", String(index));
  }
  const parsed = readState(url);
  assert.equal(parsed.selected.length, 64);
  assert.equal(parsed.selected.at(-1), "63");
});

test("setup membership is specific to the provider and route, independent of streaming", () => {
  const providers = [{ id: "lab", name: "Lab", routes: [{ id: "responses" }, { id: "default" }] }];
  const base = { provider: "lab", id: "same", name: "Model", limits: {}, prices: [] };
  const models = [
    { ...base, route: "responses", inSetup: true },
    { ...base, route: "default", inSetup: false, capabilities: { streaming: true, streamingVerified: true } },
  ];
  const data = prepare({ schema: 1, mode: "public", setupGeneration: "1/4", providers, models, sources: {} });
  const state = readState(new URL("https://example.com/?capability=in-setup"));
  assert.deepEqual(matchModels(data, resolveState(data, state).state).map(row => row.route), ["responses"]);
  assert.equal(resolveState({ ...data, setupGeneration: undefined }, state).state.capability, "");
  assert.deepEqual(matchModels(data, { ...state, capability: "verified-stream" }).map(row => row.route), ["default"]);
});

test("public filters require a source or an exact streaming observation", () => {
  const providers = [{ id: "lab", name: "Lab", routes: [{ id: "responses" }] }];
  const base = { provider: "lab", route: "responses", name: "Model", limits: {}, prices: [] };
  const models = [
    { ...base, id: "observed", capabilities: { streaming: true, streamingVerified: true, vision: true } },
    { ...base, id: "listed", capabilities: { streaming: true, sourceRef: "doc" } },
    { ...base, id: "unlinked", capabilities: { vision: true }, cache: { mode: "automatic", sourceRef: "withheld" },
      reasoning: { toggle: true }, toolCalling: { status: "unverified" } },
  ];
  const data = prepare({ schema: 1, mode: "public", providers, models, sources: { doc: {} } });
  const state = readState(new URL("https://example.com/?capability=verified-stream"));
  assert.deepEqual(matchModels(data, state).map(row => row.id), ["observed"]);
  for (const capability of ["cache", "vision", "reasoning", "tools"]) {
    assert.deepEqual(matchModels(data, { ...state, capability }), []);
  }
});

test("a missing feature citation cannot inherit the general capability source", () => {
  const providers = [{ id: "lab", name: "Lab", routes: [{ id: "default" }] }];
  const capabilities = { sourceRef: "general", vision: true, audioInput: false, streaming: true,
    featureSources: { vision: "withheld", audioInput: "media" } };
  const models = [{ id: "m", provider: "lab", route: "default", name: "Model", limits: {}, prices: [], capabilities }];
  const data = prepare({ schema: 1, mode: "public", providers, models, sources: { general: {}, media: {} } });
  const model = [...data.models.values()][0];
  assert.deepEqual(model.capabilities, { sourceRef: "general", streaming: true, audioInput: false,
    featureSources: { audioInput: "media" } });
  assert.equal(capabilities.vision, true);
});

test("billing terms and request guidance need independent evidence and enable no features", () => {
  const providers = [{ id: "lab", name: "Lab", routes: [{ id: "default" }] }];
  const billingBasis = { kind: "plan_credits", sourceRef: "terms" };
  const requestGuidance = { toolCalling: { note: "Omit tools.", sourceRef: "guide" } };
  const models = [{ id: "m", provider: "lab", route: "default", name: "M", limits: {}, prices: [],
    billingBasis, requestGuidance }];
  const load = sources => prepare({ schema: 1, mode: "public", providers, models, sources });
  const hidden = [...load({}).models.values()][0];
  assert.equal(hidden.billingBasis, undefined);
  assert.equal(hidden.price.status, "missing");
  assert.deepEqual(hidden.requestGuidance, {});
  const data = load({ terms: {}, guide: {} });
  const shown = [...data.models.values()][0];
  assert.deepEqual(shown.price, { status: "plan_credits", pair: null });
  assert.deepEqual(shown.requestGuidance, requestGuidance);
  const query = readState(new URL("https://example.com/?price=plan_credits"));
  assert.deepEqual(matchModels(data, query).map(row => row.id), ["m"]);
  assert.deepEqual(matchModels(data, { ...query, capability: "tools" }), []);
});

test("a cache hit example needs its own public source", () => {
  const providers = [{ id: "lab", name: "Lab", routes: [{ id: "default" }] }];
  const cache = { mode: "prefix_matching", sourceRef: "pricing", exampleSourceRef: "example" };
  const models = [{ id: "m", provider: "lab", route: "default", name: "M", limits: {}, prices: [], cache }];
  const read = sources => [...prepare({ schema: 1, mode: "public", providers, models, sources }).models.values()][0].cache;
  assert.deepEqual(read({ pricing: {} }), { mode: "prefix_matching", sourceRef: "pricing" });
  assert.equal(read({ example: {} }), undefined);
  assert.deepEqual(read({ pricing: {}, example: {} }), cache);
});

test("withheld endpoint and effort sources cannot qualify a public route", () => {
  const providers = [{ id: "lab", name: "Lab", routes: [{ id: "default" }] }];
  const reasoning = { status: "documented", sourceRef: "guide", effortSourceRef: "levels",
    effortValues: ["low", "high"], defaultEffort: "high", toggle: true, toggleEffortValues: ["low"] };
  const routing = { sourceRef: "inventory", activeEndpoints: 2 };
  const models = [{ id: "m", provider: "lab", route: "default", name: "Model", limits: {}, prices: [],
    reasoning, routing }];
  const catalog = { schema: 1, mode: "public", providers, models };
  const hidden = [...prepare({ ...catalog, sources: { guide: {} } }).models.values()][0];
  assert.deepEqual(hidden.reasoning, { status: "documented", sourceRef: "guide" });
  assert.equal(hidden.routing, undefined);
  const shown = [...prepare({ ...catalog, sources: { guide: {}, levels: {}, inventory: {} } }).models.values()][0];
  assert.deepEqual(shown.reasoning, reasoning);
  assert.deepEqual(shown.routing, routing);
});
