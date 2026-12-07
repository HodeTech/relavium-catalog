const labels = new Intl.Collator("en", { numeric: true, sensitivity: "base" });
export const number = new Intl.NumberFormat("en");
export const pageSizes = [10, 25, 50, 100];
const defaultPageSize = 25;

export function modelKey(model) {
  // The prefix cannot occur in a legacy provider/model key. Preserve the
  // entire upstream identifier (including slashes) after the route segment.
  return `@${encodeURIComponent(model.provider)}/${encodeURIComponent(model.route)}/${model.id}`;
}

export function resolveModelKey(data, key) {
  if (data.models.has(key)) return key;
  return data.legacyKeys.get(key) ?? undefined;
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
    return { status: "scoped", pair: null };
  }
  return { status: "comparable", pair: first };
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
  for (const row of data.models) {
    const provider = providers.get(row.provider);
    const key = modelKey(row);
    if (!provider || models.has(key) || !provider.routes.some(route => route.id === row.route)) {
      throw new Error("Incomplete catalog data");
    }
    const price = row.pricingIncomplete ? { status: "incomplete", pair: null } : summarizePrice(row.prices);
    const model = { ...row, key, price };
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
  scoped: "Scope varies",
  observed: "Observation only",
  incomplete: "Partial tariff evidence",
  missing: "No price recorded",
};

export const sorts = {
  name: "Model name",
  provider: "Provider name",
  context: "Context window",
  input: "Input price",
  output: "Output price",
};

export const defaultOrder = sort => sort === "context" ? "desc" : "asc";

export function readState(url) {
  const { searchParams: params } = url;
  const key = params.get("sort");
  const sort = Object.hasOwn(sorts, key) ? key : "name";
  const order = params.get("order");
  const pageSize = pageSizes.find(size => String(size) === params.get("rows")) ?? defaultPageSize;
  return {
    view: params.get("view") === "providers" ? "providers" : "models",
    q: (params.get("q") ?? "").slice(0, 180),
    provider: params.get("provider") ?? "",
    price: Object.hasOwn(priceNames, params.get("price")) ? params.get("price") : "",
    sort,
    order: order === "asc" || order === "desc" ? order : defaultOrder(sort),
    pageSize,
    page: Math.max(1, Math.min(1_000_000, Number.parseInt(params.get("page"), 10) || 1)),
    model: params.get("model") ?? "",
    selected: [...new Set(params.getAll("compare"))].filter(Boolean).slice(0, 3),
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

export function matchModels(data, state) {
  const tokens = state.q.trim().toLowerCase().split(/\s+/u).filter(Boolean);
  const rows = [...data.models.values()].filter(model =>
    (!state.provider || state.provider === model.provider) &&
    (!state.price || state.price === model.price.status) &&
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
          ? Number(!a.limits.context_label) - Number(!b.limits.context_label) : 0);
    }
    if (state.sort === "input" || state.sort === "output") {
      const index = state.sort === "input" ? 0 : 1;
      ordering = decimalSort(a.price.pair?.[index], b.price.pair?.[index], descending);
    }
    return ordering || labels.compare(a.name, b.name) || labels.compare(a.key, b.key);
  });
}
