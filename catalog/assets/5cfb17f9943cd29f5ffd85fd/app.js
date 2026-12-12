import {
  capabilityFilters, comparisonLeaders, defaultOrder, matchModels, matchProviders, number, pageSizes, prepare,
  priceNames, readState, resolveState, sorts, stateUrl,
} from "./catalog.js";
const brandMarks = [{"developer":"Alibaba Cloud","file":"alibaba-cloud.png","owner":"Alibaba Cloud","reference":"https://www.alibabacloud.com/"},{"file":"alibaba-model-studio.png","owner":"Alibaba Cloud Model Studio","provider":"alibaba","provider_name":"Alibaba Cloud Model Studio (Singapore Token Plan)","reference":"https://www.alibabacloud.com/product/modelstudio"},{"developer":"Amazon","file":"amazon.png","owner":"Amazon","reference":"https://www.aboutamazon.com/"},{"file":"amazon-bedrock.png","owner":"AWS","provider":"amazon-bedrock","provider_name":"Amazon Bedrock (US West Oregon)","reference":"https://aws.amazon.com/architecture/icons/"},{"developer":"Anthropic","file":"anthropic.png","owner":"Anthropic","provider":"anthropic","provider_name":"Anthropic","reference":"https://www.anthropic.com/press-kit"},{"file":"deepinfra.png","owner":"DeepInfra","provider":"deepinfra","provider_name":"DeepInfra","reference":"https://deepinfra.com/media-center"},{"developer":"DeepSeek","file":"deepseek.png","owner":"DeepSeek","provider":"deepseek","provider_name":"DeepSeek","reference":"https://api-docs.deepseek.com/"},{"file":"evren.png","owner":"EVREN","provider":"evren","provider_name":"EVREN","reference":"https://evren.ssyz.org.tr/llm/models"},{"file":"fireworks-ai.png","owner":"Fireworks AI","provider":"fireworks-ai","provider_name":"Fireworks AI","reference":"https://fireworks.ai/"},{"file":"gemini.png","owner":"Google Gemini","provider":"gemini","provider_name":"Google Gemini API","reference":"https://gemini.google.com/"},{"developer":"Google","file":"google.png","owner":"Google","reference":"https://about.google/products/"},{"developer":"Meta","file":"meta.png","owner":"Meta","provider":"meta","provider_name":"Meta Model API","reference":"https://www.meta.com/brand/resources/meta/company-brand/"},{"developer":"MiniMax","file":"minimax.png","owner":"MiniMax","provider":"minimax","provider_name":"MiniMax","reference":"https://platform.minimax.io/docs/guides/models-intro"},{"developer":"Mistral AI","file":"mistral-ai.png","owner":"Mistral AI","reference":"https://mistral.ai/brand/"},{"file":"kimi.png","owner":"Moonshot AI (Kimi)","provider":"moonshotai","provider_name":"Moonshot AI (Kimi API)","reference":"https://www.kimi.com/"},{"developer":"Moonshot AI","file":"moonshot.png","owner":"Moonshot AI","reference":"https://www.moonshot.cn/"},{"developer":"NVIDIA","file":"nvidia.png","owner":"NVIDIA","provider":"nvidia","provider_name":"NVIDIA NIM","reference":"https://build.nvidia.com/"},{"developer":"OpenAI","file":"openai.png","owner":"OpenAI","provider":"openai","provider_name":"OpenAI","reference":"https://openai.com/brand/#usage-terms"},{"file":"openrouter.svg","owner":"OpenRouter","provider":"openrouter","provider_name":"OpenRouter","reference":"https://openrouter.ai/brand"},{"developer":"SubQ","file":"subq.png","owner":"SubQ","provider":"subq","provider_name":"SubQ","reference":"https://subq.ai/"},{"developer":"Tencent","file":"tencent.png","owner":"Tencent","reference":"https://www.tencent.net.cn/newsroom/media-resources/logos/"},{"file":"tencent-cloud.png","owner":"Tencent Cloud","provider":"tencent-tokenhub","provider_name":"Tencent Cloud TokenHub (Singapore)","reference":"https://cloud.tencent.com/"},{"file":"together-symbol.png","owner":"Together AI","provider":"togetherai","provider_name":"Together AI","reference":"https://www.together.ai/press"},{"developer":"xAI","file":"spacexsi-symbol.svg","owner":"SpaceX Super Intelligence","provider":"xai","provider_name":"xAI (Grok API)","reference":"https://spacexsi.com/brand"},{"developer":"Xiaomi","file":"xiaomi.png","owner":"Xiaomi","reference":"https://www.mi.com/global/"},{"file":"xiaomi-mimo.png","owner":"Xiaomi MiMo","provider":"xiaomi","provider_name":"Xiaomi MiMo","reference":"https://mimo.mi.com/"},{"developer":"Z.ai","file":"zai.png","owner":"Z.AI","provider":"zai","provider_name":"Z.AI","reference":"https://chat.z.ai/"}];
const providerBrands = new Map(brandMarks.filter(mark => mark.provider).map(mark => [mark.provider, mark]));
const developerBrands = new Map(brandMarks.filter(mark => mark.developer).map(mark => [mark.developer, mark]));

const $ = id => document.getElementById(id);
const search = $("search");
const dialog = $("detail");
const results = $("results");
const tray = $("compare-tray");
const format = value => value == null ? "Not recorded" : number.format(typeof value === "string" ? BigInt(value) : value);
const lifecycleLabels = { active: "Active", deprecated: "Deprecated", retired: "Retired" };
const toolCallingLabels = {
  verified: "Verified on this route",
  documented: "Documented · round trip unverified",
  advertised: "Provider-reported · round trip unverified",
  unsupported: "Unsupported on this route",
  unverified: "Unverified",
};
const shortToolLabels = {
  verified: "Verified", documented: "Documented", advertised: "Reported",
  unsupported: "Unsupported", unverified: "Unverified",
};
const capabilityNames = {
  streaming: "Text streaming", parallelTools: "Parallel tool calls", vision: "Image input",
  audioInput: "Audio input", structuredOutput: "Structured output",
};
const reasoningLabels = {
  documented: "Documented", advertised: "Provider-reported", no_effort_control: "No adjustable effort",
  unsupported: "Unsupported", unverified: "Unverified",
};
const cacheLabels = {
  automatic: "Automatic", explicit: "Explicit", automatic_and_explicit: "Automatic and explicit",
  unsupported: "Unsupported", unverified: "Unverified",
};
const meterNames = {
  input_tokens: "Input",
  output_tokens: "Output",
  reasoning_tokens: "Reasoning",
  cache_read_tokens: "Cache read",
  cache_write_tokens: "Cache write",
  cache_storage: "Cache storage",
};
const meterOrder = new Map(Object.keys(meterNames).map((meter, index) => [meter, index]));
let data;
let state = readState(new URL(location.href));
let linkNotices = [];
let returnFocus;
let dialogKey;
let closingSelection;
let differencesOnly = false;
let comparisonOffset;
let resultsKey;
let trayKey;

function el(tag, className, ...children) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  element.append(...children);
  return element;
}

function action(label, className, onClick) {
  const button = el("button", className, label);
  button.type = "button";
  button.addEventListener("click", onClick);
  return button;
}

function go(link, onClick) {
  link.addEventListener("click", event => {
    if (event.button !== 0 || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    onClick();
  });
  return link;
}

function internal(label, className, changes, onClick = () => update(changes)) {
  const link = el("a", className, label);
  link.href = stateUrl({ ...state, ...changes }, location.href);
  return go(link, onClick);
}

function external(value, label) {
  if (!value) return "";
  try {
    const url = new URL(value);
    if (url.protocol !== "https:" || url.username || url.password) return "";
    const link = el("a", "source-link", label, " ↗");
    link.href = url.href;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.referrerPolicy = "no-referrer";
    link.setAttribute("aria-label", `${label} (opens in a new tab)`);
    return link;
  } catch {
    return "";
  }
}

function announce(message) {
  $(dialog.open ? "detail-announcement" : "announcement").textContent = message;
}

function focusControl(key) {
  if (!key) return undefined;
  return [...document.querySelectorAll("[data-restore-focus]")].find(node =>
    node.dataset.restoreFocus === key && !node.disabled && !node.closest("[hidden], dialog:not([open])"));
}

function update(changes, { replace = false, focus, modal = false, parentDialog, openerFocus } = {}) {
  state = { ...state, ...changes };
  linkNotices = [];
  const url = stateUrl(state, location.href);
  if (url.href !== location.href) {
    const entry = {
      catalogModal: modal || (replace && Boolean(history.state?.catalogModal)),
      parentDialog: parentDialog ?? (replace ? history.state?.parentDialog : undefined),
      openerFocus: openerFocus ?? (replace ? history.state?.openerFocus : undefined),
    };
    history[replace ? "replaceState" : "pushState"](entry, "", url);
  }
  render();
  focus?.();
}

function configureOptions(select, first, entries) {
  select.replaceChildren(new Option(first, ""), ...entries.map(([value, label]) => new Option(label, value)));
}

function setActive(tab, current) {
  if (current) tab.setAttribute("aria-current", "page");
  else tab.removeAttribute("aria-current");
}

function showModel(model) {
  update({ model: model.key, comparing: false }, { modal: true, openerFocus: `model:${model.key}` });
}

function tabState(view) {
  return { view, q: "", provider: "", price: "", capability: "", sort: "name", order: "asc", page: 1,
    model: "", comparing: false };
}

function setProvider(provider) {
  update({ ...tabState("models"), provider },
    { focus: () => search.focus() });
}

function focusResults() {
  results.scrollIntoView({ block: "start" });
  results.focus({ preventScroll: true });
}

function render() {
  const modelsView = state.view === "models";
  for (const view of ["models", "providers"]) {
    $(`${view}-tab`).href = stateUrl({ ...state, ...tabState(view) }, location.href);
  }
  setActive($("models-tab"), modelsView);
  setActive($("providers-tab"), !modelsView);
  if (search.value !== state.q) search.value = state.q;
  search.placeholder = modelsView ? "Search models" : "Search providers";
  $("search-label").textContent = modelsView ? "Search by model, provider or developer" : "Search providers";
  for (const field of ["provider", "price", "capability", "sort"]) {
    $(field).value = state[field];
    $(field).closest("label").hidden = !modelsView;
  }
  $("sort-order").closest(".sort-controls").hidden = !modelsView;
  $("sort-order").value = state.order;
  const filterCount = [state.provider, state.price, state.capability].filter(Boolean).length +
    Number(state.sort !== "name" || state.order !== "asc");
  $("filter-toggle").hidden = !modelsView;
  $("filter-toggle").textContent = `Filters & sort${filterCount ? ` (${filterCount})` : ""}`;
  $("filter-fields").hidden = !modelsView;
  $("page-size").value = String(state.pageSize);
  $("price-basis").hidden = !modelsView;
  const active = document.activeElement;
  $("clear").hidden = !state.q && (!modelsView ||
    (!state.provider && !state.price && !state.capability && state.sort === "name" && state.order === "asc"));
  const control = active instanceof HTMLElement ? active.dataset.restoreFocus : null;
  const selection = JSON.stringify(state.selected);
  const nextResultsKey = JSON.stringify(modelsView
    ? [state.view, state.q, state.provider, state.price, state.capability, state.sort, state.order, state.page,
      state.pageSize, selection]
    : [state.view, state.q, selection]);
  if (nextResultsKey !== resultsKey) {
    if (modelsView) renderModels();
    else renderProviders();
    resultsKey = nextResultsKey;
  }
  if (selection !== trayKey) {
    renderTray();
    trayKey = selection;
  }
  if (control && !active.isConnected) {
    const fromTray = control === "compare" || control === "clear-compare" || control.startsWith("remove:");
    (focusControl(control) ?? (fromTray ? tray.querySelector("button") : null) ?? search).focus();
  }
  const hasDialog = Boolean(state.model || state.comparing);
  const notice = $(hasDialog ? "dialog-link-notice" : "link-notice");
  $(hasDialog ? "link-notice" : "dialog-link-notice").hidden = true;
  notice.hidden = linkNotices.length === 0;
  const message = linkNotices.join(" ");
  if (notice.textContent !== message) notice.textContent = message;
  if (hasDialog && message) dialog.setAttribute("aria-describedby", notice.id);
  else dialog.removeAttribute("aria-describedby");
  renderDialog();
}

function brandFrame(brand) {
  if (!brandMarks.length) return "";
  const frame = el("span", "brand-frame");
  frame.setAttribute("aria-hidden", "true");
  if (!brand) {
    frame.classList.add("brand-frame-empty");
    return frame;
  }
  const mark = el("img");
  mark.alt = "";
  mark.width = 26;
  mark.height = 26;
  mark.loading = "lazy";
  mark.decoding = "async";
  mark.addEventListener("error", () => {
    frame.classList.add("brand-frame-empty");
    mark.remove();
  }, { once: true });
  mark.src = new URL(brand.file, import.meta.url).href;
  frame.append(mark);
  return frame;
}

function providerMark(provider) {
  const brand = providerBrands.get(provider.id);
  return brandFrame(brand?.provider_name === provider.name ? brand : null);
}

function td(label, child, className = "") {
  const cell = el("td", className, child);
  cell.dataset.label = label;
  cell.setAttribute("role", "cell");
  return cell;
}

function exactUsd(amount) {
  return `$${amount}`;
}

function toolFact(model, compact = false) {
  const status = model.toolCalling?.status ?? "unverified";
  return el("span", `fact-status ${status}`, compact ? shortToolLabels[status] : toolCallingLabels[status]);
}

function capabilityFact(model, key) {
  const capabilities = model.capabilities;
  if (key === "streaming" && capabilities?.streamingVerified) return "Verified on this route";
  if (capabilities?.[key] === undefined) return "Unverified";
  if (capabilities.status === "advertised") return capabilities[key] ? "Provider-reported" : "Provider reports no support";
  return capabilities[key] ? "Documented" : "Unsupported";
}

function reasoningFact(model, compact = false) {
  const controls = model.reasoning;
  const status = reasoningLabels[controls?.status ?? "unverified"];
  const values = controls?.effortValues;
  const aliases = Object.entries(controls?.effortAliases ?? {});
  const budget = controls?.budgetTokens;
  const details = [
    values?.length ? el("span", "effort-values", ...values.map(value => el("code", "", value))) : "",
    controls?.toggle ? el("span", "feature-note", "Thinking toggle") : "",
    budget ? el("span", "feature-note", budget.max !== undefined
      ? `${format(budget.min)}–${format(budget.max)} reasoning tokens`
      : `From ${format(budget.min)} reasoning tokens`) : "",
    !compact && aliases.length ? el("span", "feature-note", "Accepted aliases",
      el("span", "effort-values", ...aliases.map(([alias, value]) => el("code", "", `${alias} → ${value}`)))) : "",
  ];
  return el("span", "feature-value", status, ...details);
}

function cacheFact(model) {
  const mode = model.cache?.mode ?? "unverified";
  return mode !== "unverified" || model.capabilities?.promptCache === undefined
    ? cacheLabels[mode] : capabilityFact(model, "promptCache");
}

function contextValue(model) {
  if (model.limits.context_tokens) return format(model.limits.context_tokens);
  if (model.limits.context_label) {
    const label = el("abbr", "context-shorthand muted", `~${model.limits.context_label}`);
    label.title = "Provider-reported shorthand; exact token count is unverified";
    return label;
  }
  return el("span", "muted", "Unknown");
}

function comparisonToggle(model, compact = false) {
  const selected = state.selected.includes(model.key);
  const full = !selected && state.selected.length >= 3;
  const button = action(compact ? el("span", "compare-symbol", selected ? "✓" : "+")
    : (selected ? "Remove from comparison" : "Add to comparison"),
    compact ? "select-model" : "button secondary", () => {
      if (full) {
        announce("Comparison is full. Remove a model to add another.");
        return;
      }
      const keys = selected ? state.selected.filter(key => key !== model.key) : [...state.selected, model.key];
      update({ selected: keys }, { replace: dialog.open });
      announce(`${model.name} ${selected ? "removed from" : "added to"} comparison. ${keys.length} of 3 selected.`);
    });
  button.dataset.restoreFocus = `toggle:${model.key}`;
  if (compact) {
    const provider = data.providers.get(model.provider);
    const route = provider.routes.length > 1 ? `, ${model.route} route` : "";
    button.setAttribute("aria-label", `Compare ${model.name} from ${provider.name}${route}`);
    button.append(el("span", "compare-action-label", selected ? "Selected" : "Compare"));
  }
  if (compact) button.title = selected ? "Remove from comparison" : full ? "Comparison is full" : "Add to comparison";
  button.setAttribute("aria-pressed", String(selected));
  if (full) button.setAttribute("aria-disabled", "true");
  return button;
}

function modelRow(model) {
  const provider = data.providers.get(model.provider);
  const link = internal(model.name, "model-link", { model: model.key, comparing: false }, () => showModel(model));
  link.dataset.restoreFocus = `model:${model.key}`;
  const id = el("code", "model-id", model.id);
  const providerLink = internal(provider.name, "provider-link",
    { ...tabState("models"), provider: provider.id }, () => setProvider(provider.id));
  const creator = model.developer ? el("span", "model-developer", model.developer) : "";
  const routeLabel = provider.routes.length > 1 ? el("span", "model-developer", model.route) : "";
  const modelMark = model.developer ? brandFrame(developerBrands.get(model.developer)) : "";
  const lifecycle = model.lifecycle?.status;
  const status = lifecycle && lifecycle !== "active"
    ? el("span", "lifecycle-warning", lifecycleLabels[lifecycle]) : "";
  const modelCell = td("Model", el("div", "model-cell", modelMark,
    el("div", "model-identity", link, el("div", "model-metadata", id, creator, routeLabel, status))), "model-col");
  const providerCell = td("Provider", el("div", "provider-cell", providerMark(provider), providerLink), "provider-col");
  const contextCell = td("Context", contextValue(model), "numeric context-col");
  const maxOutput = model.limits.max_output_tokens;
  const outputLimitCell = td("Max output", maxOutput ? format(maxOutput) : el("span", "muted", "Unknown"),
    "numeric max-output-col");
  const toolsCell = td("Tool calling", toolFact(model, true), "tools-col");
  const inputCell = td("Input", model.price.pair ? exactUsd(model.price.pair[0])
    : el("span", "price-status", priceNames[model.price.status]), "numeric input-col");
  const outputCell = td("Output", model.price.pair ? exactUsd(model.price.pair[1]) : el("span", "muted", "—"), "numeric output-col");
  const row = el("tr", "", modelCell, providerCell, contextCell, outputLimitCell, toolsCell, inputCell, outputCell,
    td("Compare", comparisonToggle(model, true), "select-col"));
  row.setAttribute("role", "row");
  return row;
}

function modelTable(rows) {
  const headers = [
    ["Model", "name"], ["Provider", "provider"], ["Context", "context"], ["Max output", "maxOutput"], ["Tools", null],
    ["Input", "input"], ["Output", "output"], ["Compare", null],
  ].map(([heading, key]) => {
    const cell = el("th", heading === "Compare" ? "select-head" : "");
    cell.scope = "col";
    cell.setAttribute("role", "columnheader");
    if (!key) {
      cell.textContent = heading;
      return cell;
    }
    const active = key === state.sort;
    const nextOrder = active ? (state.order === "asc" ? "desc" : "asc") : defaultOrder(key);
    if (active) cell.setAttribute("aria-sort", state.order === "desc" ? "descending" : "ascending");
    const button = action(heading, "column-sort", () => update({ sort: key, order: nextOrder, page: 1 }));
    button.dataset.restoreFocus = `sort:${key}`;
    button.title = `Sort ${heading.toLowerCase()} ${nextOrder === "asc" ? "ascending" : "descending"}`;
    const direction = el("span", "sort-icon", active ? (state.order === "desc" ? "↓" : "↑") : "↕");
    direction.setAttribute("aria-hidden", "true");
    button.append(direction);
    cell.append(button, el("span", "mobile-column-label", heading));
    return cell;
  });
  const heading = el("tr", "", ...headers);
  const head = el("thead", "", heading);
  const body = el("tbody", "", ...rows.map(modelRow));
  const table = el("table", "model-table", el("caption", "visually-hidden",
    "Model routes, token limits, tool calling and comparable USD prices per million tokens"), head, body);
  // Responsive cards change the table's display values. Keep the native
  // table relationships available when browsers derive roles from layout.
  heading.setAttribute("role", "row");
  head.setAttribute("role", "rowgroup");
  body.setAttribute("role", "rowgroup");
  table.setAttribute("role", "table");
  return el("div", "table-wrap", table);
}

function renderModels() {
  const all = matchModels(data, state);
  const { pageSize } = state;
  const pages = Math.max(1, Math.ceil(all.length / pageSize));
  const page = Math.min(state.page, pages);
  const offset = (page - 1) * pageSize;
  const visible = all.slice(offset, offset + pageSize);
  $("results-count").textContent = all.length > pageSize
    ? `${number.format(offset + 1)}–${number.format(offset + visible.length)} of ${number.format(all.length)} routes`
    : `${format(all.length)} model ${all.length === 1 ? "route" : "routes"}`;
  results.replaceChildren(all.length ? modelTable(visible) : empty("No matching models", "Try a different search or clear your filters."));
  const navigation = $("pagination");
  $("table-footer").hidden = all.length === 0;
  navigation.hidden = pages === 1;
  navigation.replaceChildren();
  if (!navigation.hidden) {
    const move = (label, target, disabled) => {
      const button = action(label, "button secondary", () => update({ page: target }, { focus: focusResults }));
      button.disabled = disabled;
      button.dataset.restoreFocus = label;
      return button;
    };
    navigation.append(move("Previous", page - 1, page <= 1), el("span", "", `Page ${page} of ${pages}`),
      move("Next", page + 1, page >= pages));
  }
}

function empty(title, message) {
  return el("div", "empty", el("h2", "", title), el("p", "", message));
}

function renderProviders() {
  const providers = matchProviders(data, state.q);
  $("results-count").textContent = `${format(providers.length)} ${providers.length === 1 ? "provider" : "providers"}`;
  $("table-footer").hidden = true;
  results.replaceChildren(providers.length ? el("div", "provider-grid", ...providers.map(provider => {
    const link = internal(provider.name, "model-link", { ...tabState("models"), provider: provider.id }, () => setProvider(provider.id));
    const count = provider.models.length;
  const browse = internal(`Browse ${format(count)} ${count === 1 ? "model" : "models"} →`, "browse-models",
      { ...tabState("models"), provider: provider.id }, () => setProvider(provider.id));
    browse.setAttribute("aria-label", `Browse ${format(count)} models from ${provider.name}`);
    return el("article", "provider-card", el("div", "provider-card-title", providerMark(provider),
      el("div", "", el("h2", "", link), el("p", "muted", provider.id))),
    el("div", "provider-card-foot", browse,
      external(provider.docs, "Documentation")));
  })) : empty("No matching providers", "Try a different provider name."));
}

function renderTray() {
  tray.hidden = state.selected.length === 0;
  tray.replaceChildren();
  if (tray.hidden) return;
  const chips = state.selected.map(key => {
    const model = data.models.get(key);
    const definition = data.providers.get(model.provider);
    const provider = definition.routes.length > 1 ? `${definition.name} · ${model.route}` : definition.name;
    const name = `${model.name} · ${provider}`;
    const chip = action(el("span", "tray-chip-label", el("strong", "", model.name), el("small", "", provider)), "tray-chip", () => {
      const index = state.selected.indexOf(key);
      const selected = state.selected.filter(value => value !== key);
      const adjacent = selected[Math.min(index, selected.length - 1)];
      update({ selected }, { focus: () => focusControl(`remove:${adjacent}`)?.focus() });
    });
    const remove = el("span", "tray-chip-remove", "×");
    remove.setAttribute("aria-hidden", "true");
    chip.append(remove);
    chip.title = name;
    chip.setAttribute("aria-label", `Remove ${name} from comparison`);
    chip.dataset.restoreFocus = `remove:${key}`;
    return chip;
  });
  const compare = action("Compare models", "button primary", () => {
    differencesOnly = false;
    comparisonOffset = undefined;
    update({ comparing: true, model: "" }, { modal: true, openerFocus: "compare" });
  });
  compare.disabled = state.selected.length < 2;
  compare.dataset.restoreFocus = "compare";
  const clear = action("Clear", "text-button", () => update({ selected: [] }, { focus: () => search.focus() }));
  clear.setAttribute("aria-label", "Clear comparison selection");
  clear.dataset.restoreFocus = "clear-compare";
  const status = state.selected.length === 1 ? "Select one more model" : `${state.selected.length} of 3 selected`;
  const choices = el("div", "tray-chips", ...chips);
  choices.setAttribute("aria-label", "Selected model routes");
  choices.setAttribute("role", "group");
  tray.append(choices, el("div", "tray-actions", el("span", "tray-count", status), clear, compare));
}

function term(label, value) {
  return el("div", "term", el("dt", "", label), el("dd", "", value));
}

function conditions(observation) {
  const result = [];
  if (observation.min_input_tokens != null) result.push(`From ${format(observation.min_input_tokens)} input tokens`);
  if (observation.max_input_tokens != null) result.push(`Up to ${format(observation.max_input_tokens)} input tokens`);
  if (observation.starts_on) result.push(`Starts on ${observation.starts_on}`);
  if (observation.ends_on) result.push(`Ends on ${observation.ends_on}`);
  if (observation.effective_from) result.push(`Effective from ${observation.effective_from}`);
  if (observation.effective_until) result.push(`Until ${observation.effective_until} (exclusive)`);
  return result;
}

function tariff(observation, index) {
  const source = Object.hasOwn(data.sources, observation.evidence_ref) ? data.sources[observation.evidence_ref] : null;
  const detail = el("details", "tariff");
  detail.open = index === 0;
  const orderedRates = [...observation.rates].sort((a, b) =>
    (meterOrder.get(a.meter) ?? meterOrder.size) - (meterOrder.get(b.meter) ?? meterOrder.size));
  const rates = orderedRates.map(rate => term(meterNames[rate.meter] ?? rate.meter, el("span", "",
    el("strong", "", `${rate.amount} ${observation.unit}`), ` / ${format(rate.per)} ${rate.quantity_unit.replaceAll("_", " ")}`,
    rate.condition ? el("span", "rate-condition", rate.condition) : "")));
  const qualifiers = conditions(observation);
  const body = el("div", "tariff-body");
  if (qualifiers.length) body.append(el("ul", "conditions", ...qualifiers.map(value => el("li", "", value))));
  body.append(el("dl", "rates", ...rates));
  for (const note of observation.notes ?? []) body.append(el("p", "tariff-note", note));
  if (source) {
    const metadata = [source.retrievedAt && `Observed ${source.retrievedAt}`, source.effectiveFrom &&
      source.effectiveFrom !== source.retrievedAt &&
      `Source effective from ${source.effectiveFrom}`].filter(Boolean);
    body.append(el("div", "source", external(source.sourceUrl, "Source evidence"),
      source.method ? el("span", "", source.method === "synthetic" ? "Synthetic example" : source.method.replaceAll(/[-_]/gu, " ")) : "",
      ...metadata.map(value => el("span", "muted", value))));
  }
  const label = el("summary", "", el("span", "", observation.scope),
    el("span", "price-status", observation.unit),
    observation.observation_only ? el("span", "price-status", "Observation only") : "");
  detail.append(label, body);
  return detail;
}

async function copy(value, label, button) {
  try {
    await navigator.clipboard.writeText(value);
    if (button?.isConnected) button.textContent = "Copied";
    announce(`${label} copied.`);
  } catch {
    const input = el("input", "manual-copy");
    input.value = value;
    input.readOnly = true;
    input.setAttribute("aria-label", `Copy ${label.toLowerCase()} manually`);
    $("detail-content").querySelector(".manual-copy")?.remove();
    $("detail-content").prepend(input);
    input.focus();
    input.select();
    announce(`Select and copy the ${label.toLowerCase()}.`);
  }
}

function setDialogMark(mark) {
  const target = $("detail-mark");
  target.hidden = !mark || !brandMarks.length;
  target.replaceChildren(target.hidden ? "" : brandFrame(mark));
}

function factSource(ref, label) {
  return external(data.sources[ref]?.sourceUrl, label);
}

function modelSection(title, text, content) {
  return el("section", "detail-section", el("div", "section-title", el("h3", "", title), text), content);
}

function showDetail(model) {
  const provider = data.providers.get(model.provider);
  const route = provider.routes.find(item => item.id === model.route);
  $("detail-kicker").textContent = [provider.name, provider.routes.length > 1 ? route.id : ""].filter(Boolean).join(" · ");
  $("detail-title").textContent = model.name;
  setDialogMark(developerBrands.get(model.developer));
  const limitSources = model.limitSources ?? {};
  const lifecycleRef = model.lifecycle?.evidenceRef;
  const toolSource = model.toolCalling?.sourceRef;
  const capSource = model.capabilities?.sourceRef;
  const reasoningSource = model.reasoning?.sourceRef;
  const cacheSource = model.cache?.sourceRef ?? (model.capabilities?.promptCache !== undefined ? capSource : undefined);
  const cited = new Set([limitSources.context, limitSources.output, lifecycleRef, toolSource, capSource,
    reasoningSource, cacheSource]);
  const records = (model.modelSources ?? []).filter(ref => !cited.has(ref)).map(ref => data.sources[ref]).filter(Boolean);
  const modelSources = records.filter(record => record.sourceUrl).map(record => el("li", "",
    external(record.sourceUrl, new URL(record.sourceUrl).hostname),
    record.retrievedAt ? el("span", "muted", ` · Observed ${record.retrievedAt.slice(0, 10)}`) : ""));
  const detailTerm = (label, value, ref) => term(label,
    el("span", "feature-value", value, factSource(ref, `${label} source`)));
  const overview = el("dl", "overview-metrics",
    detailTerm("Context window", contextValue(model), limitSources.context),
    detailTerm("Maximum output", format(model.limits.max_output_tokens), limitSources.output),
    ...(model.price.pair ? [
      term("Input / 1M tokens", exactUsd(model.price.pair[0])),
      term("Output / 1M tokens", exactUsd(model.price.pair[1])),
    ] : [term("Pricing", priceNames[model.price.status])]));
  const features = el("dl", "detail-facts capability-facts",
    detailTerm("Tool calling", toolFact(model), toolSource),
    ...Object.entries(capabilityNames).map(([key, label]) => term(label, capabilityFact(model, key))),
    detailTerm("Reasoning controls", reasoningFact(model), reasoningSource),
    detailTerm("Prompt caching", cacheFact(model), cacheSource));
  const capabilitySources = capSource ? el("p", "section-source", factSource(capSource, "Source for capability claims")) : "";
  const prices = model.prices.length ? model.prices.map(tariff) :
    model.pricingIncomplete ? [] : [el("p", "muted", "No price has been recorded for this route.")];
  const billing = modelSection("Pricing",
    el("p", "muted", model.pricingIncomplete ? "Some tariff evidence is pending publication review."
      : model.prices.length ? "Rates are listed by tariff scope and unit." : ""),
    el("div", "tariffs", ...prices));
  const priceHeading = billing.querySelector("h3");
  priceHeading.tabIndex = -1;
  return [
    overview,
    el("div", "api-id", el("div", "", el("p", "term-label", "API model ID"), el("code", "", model.id)),
      action("Copy ID", "button secondary", event => copy(model.id, "Model ID", event.currentTarget))),
    el("div", "detail-actions", comparisonToggle(model),
      action("Copy link", "button secondary", event => copy(stateUrl({ ...state, ...tabState("models"),
        model: model.key, selected: [] }, location.href).href, "Model link", event.currentTarget)),
      model.prices.length ? action("View tariffs ↓", "text-button", () => {
        priceHeading.scrollIntoView({ block: "start" });
        priceHeading.focus({ preventScroll: true });
      }) : ""),
    modelSection("Capabilities", "", el("div", "", features, capabilitySources)),
    billing,
    modelSection("Route and sources", external(provider.docs, "Provider documentation"),
      el("div", "", el("dl", "detail-facts route-facts",
        model.developer ? term("Model developer", model.developer) : "",
        term("Route", route.id), term("API protocol", route.protocol),
        model.lifecycle ? detailTerm("Provider-reported lifecycle", lifecycleLabels[model.lifecycle.status], lifecycleRef) : ""),
      modelSources.length ? el("ul", "model-sources", ...modelSources) : "")),
  ];
}

function comparison() {
  const selected = state.selected.map(key => data.models.get(key));
  $("detail-kicker").textContent = `${selected.length} routes selected`;
  $("detail-title").textContent = "Compare models";
  setDialogMark();
  const headings = selected.map((model, index) => {
    const provider = data.providers.get(model.provider);
    const open = action(model.name, "model-link", () => {
      const surface = $("detail-content").querySelector(".comparison-scroll");
      comparisonOffset = { top: surface.scrollTop, left: surface.scrollLeft };
      update({ comparing: false, model: model.key }, { modal: true, parentDialog: "compare" });
    });
    open.dataset.restoreFocus = `dialog-model:${model.key}`;
    const remove = action("Remove", "text-button", () => {
      const keys = state.selected.filter(key => key !== model.key);
      if (keys.length < 2) {
        closeDetail(keys);
      } else {
        update({ selected: keys }, { replace: true,
          focus: () => focusControl(`dialog-model:${keys[Math.min(index, keys.length - 1)]}`)?.focus() });
      }
      announce(`${model.name} removed from comparison.`);
    });
    remove.setAttribute("aria-label", `Remove ${model.name} from the ${provider.name} comparison column`);
    const heading = el("th", "comparison-model", brandFrame(developerBrands.get(model.developer)), open,
      el("span", "comparison-provider",
      provider.routes.length > 1 ? `${provider.name} · ${model.route}` : provider.name), remove);
    heading.scope = "col";
    return heading;
  });
  const first = el("th", "comparison-key", "Model");
  first.scope = "col";
  const priceValue = index => model => {
    if (model.price.pair) return exactUsd(model.price.pair[index]);
    const dash = el("span", "muted", "—");
    dash.setAttribute("aria-label", "No comparable USD rate");
    return dash;
  };
  const priceFields = selected.some(model => model.price.pair) ? [
    { label: "Input / 1M tokens", value: priceValue(0), amount: model => model.price.pair?.[0], leader: "Lowest shown" },
    { label: "Output / 1M tokens", value: priceValue(1), amount: model => model.price.pair?.[1], leader: "Lowest shown" },
  ] : [];
  const groups = [["Token limits", [
    { label: "Context window", value: contextValue, amount: model => model.limits.context_tokens,
      leader: "Largest exact", descending: true },
    { label: "Maximum output", value: model => format(model.limits.max_output_tokens),
      amount: model => model.limits.max_output_tokens, leader: "Largest exact", descending: true },
  ]], ["Pricing", [
    ...priceFields,
    { label: "Published tariff scope", value: model =>
      model.price.scopes?.length ? el("ul", "comparison-scopes", ...model.price.scopes.map(scope => el("li", "", scope)))
        : el("span", "price-status", priceNames[model.price.status]) },
  ]], ["Capabilities", [
    { label: "Tool calling", value: model => toolFact(model) },
    ...Object.entries(capabilityNames).map(([key, label]) => ({ label, value: model => capabilityFact(model, key) })),
    { label: "Reasoning controls", value: model => reasoningFact(model, true) },
    { label: "Prompt caching", value: cacheFact },
  ]], ["Route details", [
    { label: "API model ID", value: model => el("code", "model-id", model.id) },
    ...(selected.some(model => model.developer) ? [{ label: "Model developer", value: model => model.developer ?? "Unknown" }] : []),
    { label: "Provider route", value: model => model.route },
    { label: "API protocol", value: model => data.providers.get(model.provider).routes.find(route => route.id === model.route).protocol },
    ...(selected.some(model => model.lifecycle) ? [{ label: "Provider-reported lifecycle",
      value: model => lifecycleLabels[model.lifecycle?.status] ?? "Not recorded" }] : []),
  ]]];
  const sections = groups.map(([name, fields]) => {
    const sectionHeading = el("th", "", el("span", "", name));
    sectionHeading.colSpan = selected.length + 1;
    sectionHeading.scope = "rowgroup";
    const rows = fields.map(({ label, value, amount, leader, descending = false }) => {
      const rowHeading = el("th", "comparison-key", label);
      rowHeading.scope = "row";
      const values = selected.map(value);
      const amounts = amount ? selected.map(amount) : [];
      const leaders = comparisonLeaders(amounts, descending);
      const cells = values.map((item, index) => el("td", leaders.includes(index) ? "comparison-leader" : "",
        item, leaders.includes(index) ? el("span", "leader-label", leader) : ""));
      const row = el("tr", "", rowHeading, ...cells);
      const same = new Set(values.map((item, index) => amounts[index]?.replace(/(\.\d*?)0+$/u, "$1").replace(/\.$/u, "")
        ?? (typeof item === "string" ? item : item.textContent))).size === 1;
      return { row, same };
    });
    const body = el("tbody", "", el("tr", "comparison-section", sectionHeading), ...rows.map(item => item.row));
    return { body, rows };
  });
  const matrix = el("table", "comparison-matrix",
    el("caption", "visually-hidden", "Selected model routes, token limits, pricing and capabilities"),
    el("thead", "", el("tr", "", first, ...headings)), ...sections.map(section => section.body));
  const scroll = el("div", "comparison-scroll", matrix);
  scroll.dataset.count = String(selected.length);
  scroll.tabIndex = 0;
  scroll.setAttribute("role", "region");
  scroll.setAttribute("aria-label", "Model comparison table");
  scroll.addEventListener("focusin", event => {
    requestAnimationFrame(() => {
      const column = event.target.closest(".comparison-model");
      if (!column || !column.contains(document.activeElement) || scroll.scrollWidth <= scroll.clientWidth) return;
      const regionLeft = scroll.getBoundingClientRect().left + scroll.clientLeft;
      const visibleLeft = regionLeft + first.offsetWidth;
      const visibleRight = regionLeft + scroll.clientWidth;
      const box = column.getBoundingClientRect();
      if (box.left < visibleLeft) scroll.scrollLeft += Math.floor(box.left - visibleLeft);
      else if (box.right > visibleRight) scroll.scrollLeft += Math.ceil(box.right - visibleRight);
    });
  });
  const noDifferences = el("p", "empty-differences muted", "All displayed fields match.");
  const refreshDifferences = () => {
    let any = false;
    for (const { body, rows } of sections) {
      for (const { row, same } of rows) row.hidden = differencesOnly && same;
      body.hidden = rows.every(({ row }) => row.hidden);
      any ||= !body.hidden;
    }
    noDifferences.hidden = any;
  };
  const toggle = el("input");
  toggle.type = "checkbox";
  toggle.checked = differencesOnly;
  toggle.addEventListener("change", () => {
    differencesOnly = toggle.checked;
    refreshDifferences();
    announce(differencesOnly ? "Showing fields with different displayed values." : "Showing all compared fields.");
  });
  refreshDifferences();
  return [
    el("div", "comparison-controls",
      el("label", "check-label", toggle, "Differences only"),
      action("Copy comparison link", "button secondary", event => copy(stateUrl({
        ...state, ...tabState("models"), comparing: true,
      }, location.href).href, "Comparison link", event.currentTarget))),
    ...(selected.length === 3 ? [el("p", "compare-scroll-hint", "Scroll sideways to see all models.")] : []),
    scroll, noDifferences,
  ];
}

function renderDialog() {
  const model = data.models.get(state.model);
  const comparing = state.comparing && state.selected.length >= 2;
  if (!model && !comparing) {
    if (dialog.open) {
      dialog.close();
      $("detail-announcement").textContent = "";
    }
    dialogKey = undefined;
    return;
  }
  const key = comparing ? `compare:${state.selected.join("|")}` : `model:${model.key}`;
  if (dialogKey === key) {
    if (!comparing) {
      const current = $("detail-content").querySelector('[data-restore-focus]');
      const replacement = comparisonToggle(model);
      const focused = document.activeElement === current;
      current?.replaceWith(replacement);
      if (focused) replacement.focus();
    }
    return;
  }
  const previous = dialogKey;
  dialogKey = key;
  dialog.classList.toggle("comparison-dialog", comparing);
  $("detail-announcement").textContent = "";
  const content = $("detail-content");
  content.replaceChildren(...(comparing ? comparison() : showDetail(model)));
  if (!comparing || !previous?.startsWith("compare:")) content.scrollTop = 0;
  const returnToCompare = !comparing && history.state?.parentDialog === "compare";
  $("close-detail").setAttribute("aria-label", returnToCompare ? "Back to comparison" : "Close dialog");
  $("close-detail").textContent = returnToCompare ? "←" : "×";
  if (!dialog.open) {
    returnFocus = history.state?.openerFocus ?? document.activeElement?.dataset.restoreFocus;
    dialog.showModal();
  }
  const choice = comparing && previous?.startsWith("model:") ? focusControl(`dialog-model:${previous.slice(6)}`) : null;
  if (choice && comparisonOffset) {
    content.querySelector(".comparison-scroll").scrollTo(comparisonOffset);
    comparisonOffset = undefined;
    choice.focus({ preventScroll: true });
  } else {
    (choice ?? $("detail-title")).focus();
  }
}

function closeDetail(selected = state.selected) {
  if (history.state?.catalogModal) {
    if (closingSelection) return;
    closingSelection = selected;
    history.back();
  } else {
    update({ model: "", comparing: false, selected }, { replace: true });
  }
}

function loadStateFromUrl() {
  const resolved = resolveState(data, readState(new URL(location.href)));
  state = resolved.state;
  linkNotices = resolved.notices;
}

function installHandlers() {
  for (const view of ["models", "providers"]) {
    go($(`${view}-tab`), () => update(tabState(view)));
  }
  $("filters").addEventListener("submit", event => event.preventDefault());
  $("filter-toggle").addEventListener("click", event => {
    const toggle = event.currentTarget;
    toggle.setAttribute("aria-expanded", String(toggle.getAttribute("aria-expanded") === "false"));
  });
  search.addEventListener("input", () => update({ q: search.value, page: 1 }, { replace: true }));
  for (const filter of ["provider", "price", "capability"]) {
    $(filter).addEventListener("change", event => update({ [filter]: event.target.value, page: 1 }));
  }
  $("sort").addEventListener("change", event => {
    const sort = event.target.value;
    update({ sort, order: defaultOrder(sort), page: 1 });
  });
  $("sort-order").addEventListener("change", event => update({ order: event.target.value, page: 1 }));
  $("page-size").addEventListener("change", event =>
    update({ pageSize: Number(event.target.value), page: 1 }, { focus: focusResults }));
  $("clear").addEventListener("click", () =>
    update({ ...tabState(state.view) }, { focus: () => search.focus() }));
  document.addEventListener("keydown", event => {
    const typing = event.target instanceof HTMLElement &&
      (event.target.matches("input, select, textarea") || event.target.isContentEditable);
    if (!dialog.open && (event.key === "/" && !typing || event.key.toLowerCase() === "k" && (event.metaKey || event.ctrlKey))) {
      event.preventDefault();
      search.focus();
      search.select();
    }
  });
  window.addEventListener("popstate", () => {
    loadStateFromUrl();
    if (closingSelection) {
      const selected = closingSelection;
      closingSelection = undefined;
      update({ selected, comparing: state.comparing && selected.length >= 2 }, { replace: true });
    } else {
      render();
    }
  });
  $("close-detail").addEventListener("click", () => closeDetail());
  dialog.addEventListener("cancel", event => {
    event.preventDefault();
    closeDetail();
  });
  dialog.addEventListener("close", () => {
    if (!dialog.open) (focusControl(returnFocus) ?? search).focus();
  });
}

async function load() {
  try {
    const response = await fetch(new URL("./catalog.json", import.meta.url), { redirect: "error" });
    if (!response.ok) throw new Error("Catalog data unavailable");
    data = prepare(await response.json());
    loadStateFromUrl();
    const labels = { demo: "Synthetic demo", draft: "Draft catalog", public: "Public preview" };
    $("dataset").textContent = labels[data.mode];
    $("dataset").hidden = false;
    if (brandMarks.length) {
      const attribution = $("mark-attribution");
      const links = new Map(brandMarks.map(brand => [brand.owner, brand.reference]));
      $("mark-sources").replaceChildren(...[...links].sort(([a], [b]) => a.localeCompare(b, "en"))
        .map(([owner, url]) => el("li", "", external(url, owner))));
      attribution.hidden = false;
    }
    if (data.mode === "public") {
      $("public-notice").textContent = `Sources reviewed ${data.reviewedOn} · Access varies by route`;
      $("public-notice").hidden = false;
      $("corrections").hidden = false;
    }
    $("stats").replaceChildren(...[
      [data.models.size, "model routes"],
      [data.providers.size, "providers"],
    ].map(([count, label]) => el("div", "hero-stat", el("dt", "", label), el("dd", "", format(count)))));
    $("stats").hidden = false;
    configureOptions($("provider"), "All providers", [...data.providers.values()]
      .sort((a, b) => a.name.localeCompare(b.name, "en"))
      .map(provider => [provider.id, provider.name]));
    configureOptions($("price"), "All pricing", Object.entries(priceNames));
    configureOptions($("capability"), "All capabilities",
      Object.entries(capabilityFilters).map(([value, [label]]) => [value, label]));
    $("sort").replaceChildren(...Object.entries(sorts).map(([value, label]) => new Option(label, value)));
    $("page-size").replaceChildren(...pageSizes.map(size => new Option(String(size))));
    installHandlers();
    render();
    $("filters").hidden = false;
    $("result-bar").hidden = false;
    $("loading").hidden = true;
  } catch {
    $("loading").replaceChildren("The catalog could not load. ", action("Reload page", "text-button", () => location.reload()));
  }
}

void load();
