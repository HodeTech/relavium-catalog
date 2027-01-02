const labels = new Intl.Collator("en", { numeric: true, sensitivity: "base" });
export const number = new Intl.NumberFormat("en");
export const pageSizes = [10, 25, 50, 100];
const defaultPageSize = 25;
const maxComparisonRoutes = 3;
const maxComparisonLinkKeys = 64;

export function modelKey(model) {
  // The prefix cannot occur in a legacy provider/model key. Preserve the
  // entire upstream identifier (including slashes) after the route segment.
  return `@${encodeURIComponent(model.provider)}/${encodeURIComponent(model.route)}/${model.id}`;
}

export function resolveModelKey(data, key) {
  if (data.models.has(key)) return key;
  return data.legacyKeys.get(key) ?? undefined;
}

export function resolveState(data, state) {
  const notices = [];
  const capability = state.capability === "in-setup" && !data.setupGeneration ? "" : state.capability;
  const provider = data.providers.has(state.provider) ? state.provider : "";
  if (state.provider && !provider) notices.push("The provider in this link is no longer listed.");
  const model = state.model ? resolveModelKey(data, state.model) ?? "" : "";
  if (state.model && !model) {
    notices.push("This model link is unavailable or ambiguous. Choose the exact route from the catalog.");
  }
  const resolved = state.selected.map(key => resolveModelKey(data, key));
  const selected = [...new Set(resolved.filter(Boolean))].slice(0, maxComparisonRoutes);
  const comparing = state.comparing && selected.length >= 2;
  if (resolved.includes(undefined)) {
    notices.push("Some routes in this comparison link are unavailable or ambiguous.");
  }
  if (state.comparing && !comparing) notices.push("Select at least two available routes to compare.");
  return { state: { ...state, provider, model, selected, comparing, capability }, notices };
}

const bounded = ["starts_on", "ends_on", "effective_from", "effective_until", "min_input_tokens", "max_input_tokens"];

function pricePair(observation) {
  const amounts = ["input_tokens", "output_tokens"].map(meter => {
    const rates = observation.rates.filter(rate => rate.meter === meter);
    const [rate] = rates;
    return rates.length === 1 && rate.quantity_unit === "tokens" && rate.per === "1000000" && !rate.condition
      ? rate.amount : undefined;
  });
  return amounts.every(amount => amount !== undefined) ? amounts : null;
}

// Only timestamps declare an exact cutoff. Date-only terms retain the
// provider's printed calendar date, without assuming a time zone.
export function tariffStatus(price, now = Date.now()) {
  if (price.superseded_by) return "Historical quote";
  if (price.effective_until && now >= Date.parse(price.effective_until)) return "Expired quote";
  if (price.effective_from && now < Date.parse(price.effective_from)) return "Upcoming quote";
  return price.observation_only ? "Observation only" : "";
}

export function summarizePrice(prices) {
  if (!prices.length) return { status: "missing", pair: null };
  const usd = prices.filter(price => price.unit === "USD" && !price.observation_only);
  if (!usd.length) return { status: "observed", pair: null };

  // Cache and reasoning meters have their own details. An observation
  // that specifies either text meter must independently support the pair.
  const textRates = usd.filter(price => price.rates.some(rate => ["input_tokens", "output_tokens"].includes(rate.meter)));
  const candidates = textRates.map(price => bounded.some(field => price[field] !== undefined) ? null : pricePair(price));
  const [first] = candidates;
  if (!first || !candidates.every(pair => pair?.[0] === first[0] && pair?.[1] === first[1])) {
    return { status: "scoped", pair: null, scopes: [...new Set(textRates.map(price => price.scope).filter(Boolean))] };
  }
  const scopes = [...new Set(textRates.map(price => price.scope))];
  return { status: "comparable", pair: first, scopes };
}

export function prepare(data) {
  if (data?.schema !== 1 || !["draft", "demo", "public"].includes(data.mode) ||
      !Array.isArray(data.providers) || !Array.isArray(data.models) ||
      !data.sources || typeof data.sources !== "object") {
    throw new Error("Unsupported catalog data");
  }
  const providers = new Map(data.providers.map(provider => [provider.id, { ...provider, models: [] }]));
  const models = new Map();
  const legacyKeys = new Map();
  const names = new Map();
  for (const row of data.models) {
    const provider = providers.get(row.provider);
    const key = modelKey(row);
    if (!provider || models.has(key) || !provider.routes.some(route => route.id === row.route)) {
      throw new Error("Incomplete catalog data");
    }
    const price = row.pricingIncomplete ? { status: "incomplete", pair: null } : summarizePrice(row.prices);
    const model = { ...row, key, price, shorthandContext: shorthandContext(row.limits.context_label) };
    if (row.requestGuidance) {
      model.requestGuidance = Object.fromEntries(Object.entries(row.requestGuidance)
        .filter(([, item]) => item?.sourceRef && Object.hasOwn(data.sources, item.sourceRef)));
    }
    if (row.billingBasis) {
      const { kind, sourceRef } = row.billingBasis;
      if (price.status === "missing" && ["plan_credits", "developer_access"].includes(kind) &&
          sourceRef && Object.hasOwn(data.sources, sourceRef)) {
        model.price = { status: kind, pair: null };
      } else {
        delete model.billingBasis;
      }
    }
    // Older public projections retain some source claims after withholding
    // the source itself. Exact conformance is independent of public links.
    for (const key of ["toolCalling", "reasoning", "cache", "capabilities", "routing"]) {
      const claim = row[key];
      if (!claim) continue;
      if (key === "toolCalling" && claim.status === "verified") continue;
      if (claim.status === "unverified" || claim.mode === "unverified" ||
          (data.mode === "public" && (!claim.sourceRef || !Object.hasOwn(data.sources, claim.sourceRef)))) {
        delete model[key];
        if (key === "capabilities" && claim.streamingVerified === true && claim.streaming === true) {
          model.capabilities = { streaming: true, streamingVerified: true };
        }
      } else if (data.mode === "public" && key === "cache" && claim.exampleSourceRef &&
                 !Object.hasOwn(data.sources, claim.exampleSourceRef)) {
        model.cache = { ...claim };
        delete model.cache.exampleSourceRef;
      } else if (data.mode === "public" && key === "reasoning" && claim.effortSourceRef &&
                 !Object.hasOwn(data.sources, claim.effortSourceRef)) {
        const controls = { ...claim };
        if (controls.toggleEffortValues) delete controls.toggle;
        for (const field of ["effortSourceRef", "effortValues", "effortAliases", "defaultEffort", "toggleEffortValues"]) {
          delete controls[field];
        }
        model.reasoning = controls;
      } else if (data.mode === "public" && key === "capabilities" && claim.featureSources) {
        const featureSources = { ...claim.featureSources };
        model.capabilities = { ...claim, featureSources };
        for (const [field, source] of Object.entries(featureSources)) {
          if (!Object.hasOwn(data.sources, source)) {
            delete featureSources[field];
            if (field !== "streaming" || !claim.streamingVerified) delete model.capabilities[field];
          }
        }
      }
    }
    const nameKey = JSON.stringify([row.provider, row.route, row.name]);
    const previous = names.get(nameKey);
    model.comparisonName = previous ? row.id : row.name;
    if (previous) previous.comparisonName = previous.id;
    names.set(nameKey, model);
    model.search = [row.name, row.id, key, row.developer, provider.name].join(" ").toLowerCase();
    provider.models.push(model);
    models.set(key, model);
    const legacy = `${row.provider}/${row.id}`;
    legacyKeys.set(legacy, legacyKeys.has(legacy) ? null : key);
  }
  return { ...data, providers, models, legacyKeys };
}

export const priceNames = {
  comparable: "Comparable USD",
  plan_credits: "Token Plan credits",
  developer_access: "Free developer access",
  scoped: "Scope varies",
  observed: "Observation only",
  incomplete: "Partial tariff evidence",
  missing: "No price recorded",
};

export const sorts = {
  name: "Model name",
  provider: "Provider name",
  context: "Context window",
  maxOutput: "Maximum output",
  input: "Input price",
  output: "Output price",
};

export function verifiedStream(model) {
  return model.capabilities?.streaming === true && model.capabilities.streamingVerified === true;
}

// A shared window or a per-mode allowance cannot supply the single numeric
// maximum used by the CLI's custom-route text probe.
export function missingProbeLimits({ limits }) {
  const missing = [];
  const exact = value => (typeof value === "number" || typeof value === "string") &&
    /^[1-9][0-9]*$/.test(value) && Number.isSafeInteger(Number(value));
  if (!exact(limits?.context_tokens)) missing.push("context window");
  if (!exact(limits?.max_output_tokens)) missing.push("maximum output");
  return missing;
}

export const capabilityFilters = {
  "in-setup": ["In signed setup", model => model.inSetup === true],
  "exact-limits": ["Exact context and output limits", model => missingProbeLimits(model).length === 0],
  "verified-stream": ["Verified text streaming", verifiedStream],
  "verified-tools": ["Verified tool calling", model => model.toolCalling?.status === "verified"],
  tools: ["Tool calling listed", model => ["verified", "documented", "advertised"].includes(model.toolCalling?.status)],
  reasoning: ["Reasoning controls listed", model => {
    const controls = model.reasoning;
    return Boolean(controls?.effortValues?.length || controls?.toggle || controls?.budgetTokens ||
      controls?.effortRange || controls?.supportsTokenBudget || controls?.effortForwarded);
  }],
  vision: ["Image input listed", model => model.capabilities?.vision === true],
  structured: ["Structured outputs listed", model => model.capabilities?.structuredOutput === true],
  cache: ["Prompt caching listed", model => model.capabilities?.promptCache === true ||
    ["automatic", "explicit", "automatic_and_explicit", "endpoint_dependent", "prefix_matching"].includes(model.cache?.mode)],
};

export const defaultOrder = sort => sort === "context" || sort === "maxOutput" ? "desc" : "asc";

export function readState(url) {
  const { searchParams: params } = url;
  const key = params.get("sort");
  const sort = Object.hasOwn(sorts, key) ? key : "name";
  const order = params.get("order");
  const pageSize = pageSizes.find(size => String(size) === params.get("rows")) ?? defaultPageSize;
  const compareKeys = new Set();
  for (const [name, value] of params) {
    if (name !== "compare" || !value) continue;
    compareKeys.add(value);
    if (compareKeys.size === maxComparisonLinkKeys) break;
  }
  return {
    view: params.get("view") === "providers" ? "providers" : "models",
    q: (params.get("q") ?? "").slice(0, 180),
    provider: params.get("provider") ?? "",
    price: Object.hasOwn(priceNames, params.get("price")) ? params.get("price") : "",
    capability: Object.hasOwn(capabilityFilters, params.get("capability")) ? params.get("capability") : "",
    sort,
    order: order === "asc" || order === "desc" ? order : defaultOrder(sort),
    pageSize,
    page: Math.max(1, Math.min(1_000_000, Number.parseInt(params.get("page"), 10) || 1)),
    model: params.get("model") ?? "",
    selected: [...compareKeys],
    comparing: params.get("compareOpen") === "1",
  };
}

export function stateUrl(state, current) {
  const url = new URL(current);
  const params = new URLSearchParams();
  if (state.view === "providers") params.set("view", "providers");
  if (state.comparing) params.set("compareOpen", "1");
  if (state.provider) params.set("provider", state.provider);
  if (state.price) params.set("price", state.price);
  if (state.capability) params.set("capability", state.capability);
  if (state.q.trim()) params.set("q", state.q.trim());
  if (state.sort !== "name") params.set("sort", state.sort);
  if (state.order !== defaultOrder(state.sort)) params.set("order", state.order);
  if (state.pageSize !== defaultPageSize) params.set("rows", String(state.pageSize));
  if (state.page > 1) params.set("page", state.page);
  if (state.model && !state.comparing) params.set("model", state.model);
  for (const key of state.selected) params.append("compare", key);
  url.search = params;
  url.hash = "";
  return url;
}

function decimalSort(a, b, descending = false) {
  if (a == null || b == null) return Number(a == null) - Number(b == null);
  if (descending) return decimalSort(b, a);
  const [aw, af = ""] = a.split(".");
  const [bw, bf = ""] = b.split(".");
  if (aw.length !== bw.length) return aw.length - bw.length;
  if (aw !== bw) return aw < bw ? -1 : 1;
  const width = Math.max(af.length, bf.length);
  const left = af.padEnd(width, "0");
  const right = bf.padEnd(width, "0");
  return left === right ? 0 : left < right ? -1 : 1;
}

export function comparisonLeaders(values, descending) {
  const known = values.filter(value => value != null);
  if (known.length < 2) return [];
  const ordered = known.sort((a, b) => decimalSort(a, b, descending));
  if (decimalSort(ordered[0], ordered.at(-1)) === 0) return [];
  return values.flatMap((value, index) => value != null && decimalSort(value, ordered[0]) === 0 ? [index] : []);
}

function shorthandContext(label) {
  if (!label) return undefined;
  const shift = label.endsWith("M") ? 6 : 3;
  const [whole, fraction = ""] = label.slice(0, -1).split(".");
  const scaled = fraction.padEnd(shift, "0");
  const remainder = scaled.slice(shift);
  return whole + scaled.slice(0, shift) + (remainder ? "." + remainder : "");
}

function searchTokens(query) {
  return query.trim().toLowerCase().split(/\s+/u).filter(Boolean);
}

export function matchProviders(data, query) {
  const tokens = searchTokens(query);
  return [...data.providers.values()].filter(provider => {
    const identity = `${provider.name} ${provider.id}`.toLowerCase();
    return tokens.every(token => identity.includes(token));
  }).sort((a, b) => labels.compare(a.name, b.name) || labels.compare(a.id, b.id));
}

export function matchModels(data, state) {
  const tokens = searchTokens(state.q);
  const supports = capabilityFilters[state.capability]?.[1];
  const rows = [...data.models.values()].filter(model =>
    (!state.provider || state.provider === model.provider) &&
    (!state.price || state.price === model.price.status) &&
    (!supports || supports(model)) &&
    tokens.every(token => model.search.includes(token)));

  const descending = (state.order ?? defaultOrder(state.sort)) === "desc";
  const direction = descending ? -1 : 1;
  return rows.sort((a, b) => {
    let ordering = 0;
    if (state.sort === "name") ordering = direction * labels.compare(a.name, b.name);
    if (state.sort === "provider") ordering = direction * labels.compare(data.providers.get(a.provider).name, data.providers.get(b.provider).name);
    if (state.sort === "context") {
      ordering = decimalSort(a.limits.context_tokens, b.limits.context_tokens, descending) ||
        (!a.limits.context_tokens && !b.limits.context_tokens
          ? decimalSort(a.shorthandContext, b.shorthandContext, descending) : 0);
    }
    if (state.sort === "maxOutput") {
      ordering = decimalSort(a.limits.max_output_tokens, b.limits.max_output_tokens, descending);
    }
    if (state.sort === "input" || state.sort === "output") {
      const index = state.sort === "input" ? 0 : 1;
      ordering = decimalSort(a.price.pair?.[index], b.price.pair?.[index], descending);
    }
    return ordering || labels.compare(a.name, b.name) || labels.compare(a.key, b.key);
  });
}
