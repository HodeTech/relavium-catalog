import {
  capabilityFilters, comparisonLeaders, defaultOrder, matchModels, matchProviders, missingProbeLimits, number, pageSizes, prepare,
  priceNames, readState, resolveState, sorts, stateUrl, tariffStatus, verifiedStream,
} from "./catalog.js";
const brandMarks = [];
const providerBrands = new Map(brandMarks.filter(mark => mark.provider).map(mark => [mark.provider, mark]));
const developerBrands = new Map(brandMarks.filter(mark => mark.developer).map(mark => [mark.developer, mark]));

const $ = id => document.getElementById(id);
const search = $("search");
const dialog = $("detail");
const results = $("results");
const tray = $("compare-tray");
const format = value => value == null ? "Not recorded" : number.format(typeof value === "string" ? BigInt(value) : value);
const lifecycleLabels = { active: "Active", deprecated: "Deprecated", retired: "Retired" };
function lifecycleValue(model) {
  const label = lifecycleLabels[model.lifecycle?.status] ?? "Not recorded";
  const date = model.lifecycle?.retirementDate;
  return date ? `${label} · Scheduled retirement ${date}` : label;
}
const toolCallingLabels = {
  verified: "Verified on this route",
  documented: "Documented by provider",
  advertised: "Listed by provider",
  unsupported: "Unsupported on this route",
};
const shortToolLabels = {
  verified: "Verified", documented: "Documented", advertised: "Reported",
  unsupported: "Unsupported",
};
const capabilityNames = {
  streaming: "Text streaming", reasoning: "Reasoning", parallelTools: "Parallel tool calls", vision: "Image input",
  audioInput: "Audio input", videoInput: "Video input", structuredOutput: "Structured output",
};
const reasoningLabels = {
  no_reasoning_parameter: "No reasoning parameter listed",
  documented: "Documented", advertised: "Provider-reported", no_effort_control: "No adjustable effort",
  unsupported: "Unsupported",
};
const cacheLabels = {
  automatic: "Automatic", explicit: "Explicit", automatic_and_explicit: "Automatic and explicit",
  unsupported: "Unsupported",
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
let modalParent = history.state?.modalParent;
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
      catalogPosition: (history.state?.catalogPosition ?? 0) + (replace ? 0 : 1),
      modalParent: modal ? (history.state?.catalogPosition ?? 0) : replace ? history.state?.modalParent : undefined,
      parentDialog: parentDialog ?? (replace ? history.state?.parentDialog : undefined),
      openerFocus: openerFocus ?? (replace ? history.state?.openerFocus : undefined),
    };
    history[replace ? "replaceState" : "pushState"](entry, "", url);
    modalParent = entry.modalParent;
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
  $("tested-streams").hidden = !modelsView || Boolean(state.capability);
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

function requestFact(guide, fact) {
  if (!guide) return fact;
  return el("span", "feature-value", fact, el("span", "feature-note", guide.note),
    factSource(guide.sourceRef, "Request guidance source"));
}

function toolFact(model, compact = false) {
  const status = model.toolCalling?.status;
  const guide = model.requestGuidance?.toolCalling;
  if (!status && guide) return compact ? "Omit tools" : requestFact(guide, "Start without tools");
  if (!status) return el("span", "muted", "Not listed");
  return el("span", `fact-status ${status}`, compact ? shortToolLabels[status] : toolCallingLabels[status]);
}

function capabilityFact(model, key) {
  const capabilities = model.capabilities;
  if (key === "streaming" && verifiedStream(model)) return "Verified on this route";
  if (capabilities?.[key] === undefined) return "Not listed";
  if (key === "structuredOutput" && capabilities[key] && model.requestGuidance?.structuredOutput) {
    return requestFact(model.requestGuidance.structuredOutput, "Non-streaming JSON Schema");
  }
  if (key === "structuredOutput" && capabilities[key] && model.provider === "fireworks-ai" && model.route === "default") {
    return el("span", "feature-value", "Documented",
      el("span", "feature-note", "JSON schema mode suppresses reasoning output."));
  }
  if (key === "parallelTools" && capabilities[key] && model.routing) {
    return `Provider-reported · ${model.routing.parallelToolEndpoints} of ${model.routing.activeEndpoints} active endpoints`;
  }
  if (capabilities.status === "advertised") return capabilities[key] ? "Provider-reported" : "Provider reports no support";
  return capabilities[key] ? "Documented" : "Unsupported";
}

function routingFact(model) {
  const report = model.routing;
  if (!report) return "Not listed";
  const { activeEndpoints, toolEndpoints, parallelToolEndpoints, structuredEndpoints,
    minContext, maxContext, implicitEndpoints } = report;
  const range = minContext === maxContext ? format(minContext) : `${format(minContext)}–${format(maxContext)}`;
  const note = text => el("span", "feature-note", text);
  return el("span", "feature-value",
    `${activeEndpoints} active ${activeEndpoints === 1 ? "endpoint" : "endpoints"} at review`,
    note(`Context · ${range} tokens`),
    note(`Reported tools · ${toolEndpoints} of ${activeEndpoints}`),
    !parallelToolEndpoints ? note("No endpoint reported parallel tool calls") : "",
    note(`Structured output · ${structuredEndpoints} of ${activeEndpoints}`),
    note(`Implicit cache flag · ${implicitEndpoints} of ${activeEndpoints} ${activeEndpoints === 1 ? "endpoint" : "endpoints"}`),
    model.cache && model.cache.status !== "advertised" && implicitEndpoints < activeEndpoints
      ? note("The guide describes caching controls. Endpoint flags vary and do not predict a cache hit.") : "",
    note("Availability and limits can change with routing."));
}

function reasoningFact(model, compact = false) {
  const controls = model.reasoning;
  const guide = model.requestGuidance?.reasoningControls;
  if (guide) {
    const label = controls?.defaultEnabled === true ? "On by default" : "Use the provider default";
    return requestFact(guide, label);
  }
  const status = reasoningLabels[controls?.status];
  if (!status) return "Not listed";
  if (controls.status === "advertised" && !capabilityFilters.reasoning[1](model) && controls.mandatory === undefined) {
    return "Reasoning reported · controls not listed";
  }
  const values = controls?.effortValues;
  const aliases = Object.entries(controls?.effortAliases ?? {});
  const budget = controls?.budgetTokens;
  const range = controls.effortRange;
  const note = text => el("span", "feature-note", text);
  const details = [
    controls.mandatory === true ? note("Always on") : controls.mandatory === false ? note("Optional") : "",
    controls.defaultEnabled !== undefined && !controls.mandatory
      ? note(controls.defaultEnabled ? "On by default" : "Off by default") : "",
    controls.defaultEffort ? note(`Default effort · ${controls.defaultEffort}`) : "",
    values?.length ? el("span", "effort-values", ...values.map(value => el("code", "", value))) : "",
    !compact && controls.effortSourceRef ? factSource(controls.effortSourceRef, "Effort levels source") : "",
    range ? note(`Integer effort · ${format(range.min)}–${format(range.max)}`) : "",
    controls.toggleEffortValues ? note(`Thinking can be disabled at ${controls.toggleEffortValues.join(", ")} only`)
      : controls.toggle ? note("Thinking toggle") : "",
    controls?.effortForwarded ? note("Adjustable effort · levels unspecified") : "",
    controls.supportsTokenBudget && !budget ? note("Adjustable token budget") : "",
    controls.persistent ? note("Persistent mode available") : "",
    budget ? el("span", "feature-note", budget.max !== undefined
      ? `${format(budget.min)}–${format(budget.max)} reasoning tokens`
      : `From ${format(budget.min)} reasoning tokens`) : "",
    controls.defaultBudgetTokens !== undefined ? note(`Default budget · ${format(controls.defaultBudgetTokens)} tokens`) : "",
    controls.effortBudgetExclusive ? note("Choose either effort or token budget per request") : "",
    !compact && aliases.length ? el("span", "feature-note", "Accepted aliases",
      el("span", "effort-values", ...aliases.map(([alias, value]) => el("code", "", `${alias} → ${value}`)))) : "",
  ];
  return el("span", "feature-value", status, ...details);
}

function cacheFact(model) {
  const guide = model.requestGuidance?.cacheMode;
  if (guide && !model.cache) return requestFact(guide,
    model.capabilities?.promptCache ? "Prompt caching documented" : "Cache behavior");
  if (!model.cache) return capabilityFact(model, "promptCache");
  if (model.cache.mode === "prefix_matching") {
    const example = model.cache.exampleSourceRef;
    return requestFact(guide, el("span", "feature-value", "Matching prompt prefixes",
      el("span", "feature-note", example
        ? "The provider shows a cache hit without a cache setting. Activation rules are unspecified."
        : "Cache hits documented · activation method not listed"),
      example ? factSource(example, "Cache hit example") : ""));
  }
  if (model.cache.mode === "endpoint_dependent") {
    const { implicitEndpoints, activeEndpoints } = model.cache;
    return el("span", "feature-value", "Depends on routing",
      el("span", "feature-note", `${implicitEndpoints} of ${activeEndpoints} active endpoints reported automatic caching`));
  }
  const { mode, status, minPromptTokens, automaticRequiresOptIn } = model.cache;
  const automatic = mode === "automatic";
  const durations = automatic ? model.cache.automaticTtlSeconds : model.cache.explicitTtlSeconds;
  const defaultDuration = automatic ? model.cache.defaultAutomaticTtlSeconds : model.cache.defaultExplicitTtlSeconds;
  const label = cacheLabels[mode];
  if (status === "advertised") return label + " · provider-reported";
  const minimumTtl = model.cache.minExplicitTtlSeconds;
  if (!minPromptTokens && !durations && !automaticRequiresOptIn && !minimumTtl) return label;
  const duration = seconds => seconds % 3600 === 0 ? `${seconds / 3600}h`
    : seconds % 60 === 0 ? `${seconds / 60}m` : `${seconds}s`;
  const options = durations?.map(seconds =>
    duration(seconds) + (seconds === defaultDuration ? " (default)" : ""));
  return el("span", "feature-value", label,
    automaticRequiresOptIn ? el("span", "feature-note", "Automatic caching requires opt-in") : "",
    minPromptTokens ? el("span", "feature-note", `Minimum · ${format(minPromptTokens)} prompt tokens`) : "",
    minimumTtl ? el("span", "feature-note", `Explicit cache retained for at least ${duration(minimumTtl)}`) : "",
    model.capabilities?.featureSources?.promptCache
      ? factSource(model.capabilities.featureSources.promptCache, "Cache activation and threshold") : "",
    options ? el("span", "feature-note", `${automatic ? "Automatic" : "Explicit"} TTL · ${options.join(", ")}`) : "",
    options?.length > 1 ? el("span", "feature-note", "Write rates can vary by TTL") : "");
}

function contextValue(model) {
  return tokenLimit(model.limits.context_tokens, model.limits.context_label);
}

function outputValue(model, includeSetup = true) {
  if (model.limits.default_visible_output_tokens) {
    const budget = format(model.limits.default_visible_output_tokens);
    return el("span", "feature-value", `Default · ${budget}`,
      el("span", "feature-note", "Visible answer only. Larger requests are allowed."));
  }
  if (includeSetup && model.limits.setup_max_output_tokens) {
    return el("span", "feature-value", format(model.limits.max_output_tokens),
      el("span", "feature-note", "Setup limit · " + format(model.limits.setup_max_output_tokens)));
  }
  if (model.limits.output_bound === "remaining_context") {
    const budget = model.limits.default_output_tokens;
    return el("span", "feature-value", "Shared context",
      budget ? el("span", "feature-note", `Default · ${format(budget)} output tokens per request`) : "",
      el("span", "feature-note", budget ? "Input, thinking and output share the window" : "Input and output must fit together"));
  }
  const perMode = model.limits.output_by_thinking;
  const labels = model.limits.output_labels_by_thinking;
  if (labels) {
    return el("span", "feature-value", tokenLimit(null, labels.enabled), " with thinking",
      el("span", "feature-note", tokenLimit(null, labels.disabled), " without thinking"));
  }
  if (perMode) {
    return el("span", "feature-value", `${format(perMode.enabled)} with thinking`,
      el("span", "feature-note", `${format(perMode.disabled)} without thinking`));
  }
  return tokenLimit(model.limits.max_output_tokens, model.limits.output_label);
}

function tokenLimit(tokens, shorthand) {
  if (tokens) return format(tokens);
  if (shorthand) {
    const label = el("abbr", "context-shorthand muted", `~${shorthand}`);
    label.title = "The provider gives a rounded token count";
    return label;
  }
  return el("span", "muted", "Unknown");
}

function accessibleModel(model) {
  const provider = data.providers.get(model.provider);
  const route = provider.routes.length > 1 ? `, ${model.route} route` : "";
  const label = model.name === model.comparisonName ? model.name : `${model.name} · ${model.id}`;
  return `${label} from ${provider.name}${route}`;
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
      announce(`${accessibleModel(model)} ${selected ? "removed from" : "added to"} comparison. ${keys.length} of 3 selected.`);
    });
  button.dataset.restoreFocus = `toggle:${model.key}`;
  if (compact) {
    button.setAttribute("aria-label", `${selected ? "Selected" : "Compare"} ${accessibleModel(model)}`);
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
  link.setAttribute("aria-label", accessibleModel(model));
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
  const stream = verifiedStream(model) ? el("span", "stream-tested", "Stream tested") : "";
  const outsideSetup = model.inSetup === false
    ? el("span", "lifecycle-warning", `Outside setup ${data.setupGeneration}`) : "";
  const accessLabel = model.provider === "amazon-bedrock" && lifecycle === "deprecated"
    ? "Existing customers only" : "Check access";
  const access = model.requestGuidance?.access ? el("span", "lifecycle-warning", accessLabel) : "";
  const modelCell = td("Model", el("div", "model-cell", modelMark,
    el("div", "model-identity", link, el("div", "model-metadata", id, creator, routeLabel, stream, status, access, outsideSetup))), "model-col");
  const providerCell = td("Provider", el("div", "provider-cell", providerMark(provider), providerLink), "provider-col");
  const contextCell = td("Context", contextValue(model), "numeric context-col");
  const outputLimitCell = td("Max output", outputValue(model),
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
  const tested = all.filter(verifiedStream).length;
  $("tested-streams").textContent = `Show tested streams (${format(tested)})`;
  $("tested-streams").disabled = tested === 0;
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
    const name = `${model.comparisonName} · ${provider}`;
    const chip = action(el("span", "tray-chip-label", el("strong", "", model.comparisonName), el("small", "", provider)), "tray-chip", () => {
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
  const status = tariffStatus(observation);
  const label = el("summary", "", el("span", "", observation.scope),
    el("span", "price-status", observation.unit),
    status ? el("span", "price-status", status) : "");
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
  const source = data.sources[ref];
  return external(source?.sourceUrl, source?.requiresAuthentication ? label + " (API key required)" : label);
}

function modelSection(title, text, content) {
  return el("section", "detail-section", el("div", "section-title", el("h3", "", title), text), content);
}

function showDetail(model) {
  const provider = data.providers.get(model.provider);
  const route = provider.routes.find(item => item.id === model.route);
  $("detail-kicker").textContent = [provider.name, provider.routes.length > 1 ? route.id : ""].filter(Boolean).join(" · ");
  $("detail-title").textContent = model.name;
  $("detail-title").setAttribute("aria-label", accessibleModel(model));
  setDialogMark(developerBrands.get(model.developer));
  const limitSources = model.limitSources ?? {};
  const lifecycleRef = model.lifecycle?.evidenceRef;
  const toolSource = model.toolCalling?.sourceRef;
  const capSource = model.capabilities?.sourceRef;
  const reasoningSource = model.reasoning?.sourceRef;
  const cacheSource = model.cache?.sourceRef ?? (model.capabilities?.promptCache !== undefined ? capSource : undefined);
  const cited = new Set([limitSources.context, limitSources.output, limitSources.setup_output, lifecycleRef, toolSource, capSource,
    model.billingBasis?.sourceRef, model.billingBasis?.usageSourceRef,
    ...Object.values(model.requestGuidance ?? {}).map(item => item.sourceRef),
    reasoningSource, model.reasoning?.effortSourceRef, cacheSource, model.cache?.exampleSourceRef, model.routing?.sourceRef,
    ...Object.values(model.capabilities?.featureSources ?? {})]);
  const records = (model.modelSources ?? []).filter(ref => !cited.has(ref)).map(ref => data.sources[ref]).filter(Boolean);
  const modelSources = records.filter(record => record.sourceUrl).map(record => el("li", "",
    external(record.sourceUrl, new URL(record.sourceUrl).hostname + (record.requiresAuthentication ? " (API key required)" : "")),
    record.retrievedAt ? el("span", "muted", ` · Observed ${record.retrievedAt.slice(0, 10)}`) : ""));
  const detailTerm = (label, value, ref) => term(label,
    el("span", "feature-value", value, factSource(ref, `${label} source`)));
  const overview = el("dl", "overview-metrics",
    detailTerm("Context window", contextValue(model), limitSources.context),
    ...(model.limits.default_visible_output_tokens
      ? [detailTerm("Visible output budget", outputValue(model, false), limitSources.output)]
      : model.limits.max_output_tokens || model.limits.output_label || model.limits.output_by_thinking ||
          model.limits.output_labels_by_thinking || model.limits.output_bound
        ? [detailTerm(model.limits.output_bound ? "Output constraint" : "Maximum output", outputValue(model, false), limitSources.output)] : []),
    ...(model.price.pair ? [
      term("Input / 1M tokens", exactUsd(model.price.pair[0])),
      term("Output / 1M tokens", exactUsd(model.price.pair[1])),
    ] : [term("Pricing", priceNames[model.price.status])]));
  const features = el("dl", "detail-facts capability-facts",
    ...(model.limits.setup_max_output_tokens
      ? [detailTerm("Setup output limit", format(model.limits.setup_max_output_tokens), limitSources.setup_output)] : []),
    ...(model.toolCalling ? [detailTerm("Tool calling", toolFact(model), toolSource)]
      : model.requestGuidance?.toolCalling ? [term("Tool calling", toolFact(model))] : []),
    ...(model.routing ? [detailTerm("Endpoint coverage", routingFact(model), model.routing.sourceRef)] : []),
    ...Object.entries(capabilityNames).filter(([key]) => model.capabilities?.[key] !== undefined)
      .map(([key, label]) => {
        const source = key === "parallelTools" && model.routing
          ? model.routing.sourceRef : model.capabilities.featureSources?.[key];
        return source ? detailTerm(label, capabilityFact(model, key), source) : term(label, capabilityFact(model, key));
      }),
    ...(model.reasoning ? [detailTerm("Reasoning controls", reasoningFact(model), reasoningSource)]
      : model.requestGuidance?.reasoningControls ? [term("Reasoning controls", reasoningFact(model))] : []),
    ...(model.cache || model.capabilities?.promptCache !== undefined
      ? [detailTerm("Prompt caching", cacheFact(model), cacheSource)]
      : model.requestGuidance?.cacheMode ? [term("Prompt caching", cacheFact(model))] : []));
  const capabilitySources = capSource ? el("p", "section-source", factSource(capSource, "Source for capability claims")) : "";
  const basis = model.billingBasis;
  const availability = model.requestGuidance?.availability;
  const missing = missingProbeLimits(model);
  const prices = basis ? [el("div", "feature-value", priceNames[basis.kind],
    el("p", "muted", basis.kind === "plan_credits"
      ? "Input, cached and output tokens consume plan credits at model-specific rates. Requests stop when the plan and usage packs run out. There is no automatic switch to pay-as-you-go billing."
      : "NVIDIA Developer Program members can use the hosted API for development and testing at no charge. Production deployments have separate terms."),
    basis.note ? el("p", "muted", basis.note) : "",
    factSource(basis.sourceRef, "Billing terms"),
    basis.usageSourceRef ? el("p", "muted",
      "Use this plan only for interactive coding or agent sessions. Alibaba excludes automated scripts, batch jobs and application backends. ",
      factSource(basis.usageSourceRef, "Token Plan usage rules")) : "")] : model.prices.length ? model.prices.map(tariff) :
    model.pricingIncomplete ? [] : [el("p", "muted", availability
      ? "No current tariff applies to this archived listing." : "No price has been recorded for this route.")];
  const billing = modelSection("Pricing",
    el("p", "muted", model.pricingIncomplete ? "Some tariff evidence is pending publication review."
      : model.prices.length ? "Rates are listed by tariff scope and unit." : ""),
    el("div", "tariffs", ...prices));
  const priceHeading = billing.querySelector("h3");
  priceHeading.tabIndex = -1;
  return [
    availability ? requestFact(availability, "Archived route") : "",
    model.inSetup === false ? el("p", "link-notice",
      `Signed setup ${data.setupGeneration} does not include this route. Check your client's model list before use.`) : "",
    model.requestGuidance?.access ? requestFact(model.requestGuidance.access, "Access requirements") : "",
    !availability && missing.length ? el("p", "link-notice",
      "Before running a CLI text probe on a custom route, check the " + missing.join(" and ") +
      ". This card lacks a fixed token count for " + (missing.length === 2 ? "both limits." : "that limit.")) : "",
    model.requestGuidance?.outputBudget ? requestFact(model.requestGuidance.outputBudget, "Output budget") : "",
    overview,
    el("div", "api-id", el("div", "", el("p", "term-label", "API model ID"), el("code", "", model.id)),
      availability ? "" : action("Copy ID", "button secondary", event => copy(model.id, "Model ID", event.currentTarget))),
    el("div", "detail-actions", comparisonToggle(model),
      action("Copy link", "button secondary", event => copy(stateUrl({ ...state, ...tabState("models"),
        model: model.key, selected: [] }, location.href).href, "Model link", event.currentTarget)),
      model.prices.length || basis ? action(basis ? "View billing ↓" : "View tariffs ↓", "text-button", () => {
        priceHeading.scrollIntoView({ block: "start" });
        priceHeading.focus({ preventScroll: true });
      }) : ""),
    modelSection("Capabilities", "", el("div", "",
      el("p", "muted", verifiedStream(model)
        ? "Relavium observed streamed text on this route. Access depends on your connection."
        : "Check access with your provider before use. A listing alone does not confirm that text will stream."),
      features, capabilitySources,
      el("p", "muted", "Reported features come from provider listings. Verified features passed a test on this exact route."))),
    billing,
    modelSection("Route and sources", external(provider.docs, "Provider documentation"),
      el("div", "", el("dl", "detail-facts route-facts",
        model.developer ? term("Model developer", model.developer) : "",
        term("Route", route.id), term("API protocol", route.protocol),
        model.lifecycle ? detailTerm("Provider-reported lifecycle", lifecycleValue(model), lifecycleRef) : ""),
      modelSources.length ? el("ul", "model-sources", ...modelSources) : "")),
  ];
}

function comparison() {
  const selected = state.selected.map(key => data.models.get(key));
  $("detail-kicker").textContent = `${selected.length} routes selected`;
  $("detail-title").textContent = "Compare models";
  $("detail-title").removeAttribute("aria-label");
  setDialogMark();
  const headings = selected.map((model, index) => {
    const provider = data.providers.get(model.provider);
    const open = action(model.comparisonName, "model-link", () => {
      const surface = $("detail-content").querySelector(".comparison-scroll");
      comparisonOffset = { top: surface.scrollTop, left: surface.scrollLeft, outer: $("detail-content").scrollTop };
      update({ comparing: false, model: model.key }, { modal: true, parentDialog: "compare" });
    });
    open.dataset.restoreFocus = `dialog-model:${model.key}`;
    open.setAttribute("aria-label", accessibleModel(model));
    const remove = action("Remove", "text-button", () => {
      const keys = state.selected.filter(key => key !== model.key);
      if (keys.length < 2) {
        closeDetail(keys);
      } else {
        update({ selected: keys }, { replace: true,
          focus: () => focusControl(`dialog-model:${keys[Math.min(index, keys.length - 1)]}`)?.focus() });
      }
      announce(`${accessibleModel(model)} removed from comparison.`);
    });
    remove.setAttribute("aria-label", `Remove ${model.comparisonName} from the ${provider.name} comparison column`);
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
    { label: "Maximum output", value: outputValue,
      amount: model => model.limits.max_output_tokens, leader: "Largest exact", descending: true },
    ...(selected.some(model => model.requestGuidance?.outputBudget) ? [{ label: "Output budget",
      value: model => requestFact(model.requestGuidance?.outputBudget, model.requestGuidance?.outputBudget ? "Shared context" : "—") }] : []),
  ]], ["Pricing", [
    ...priceFields,
    { label: "Published tariff scope", value: model =>
      model.price.scopes?.length ? el("div", "",
        model.price.status === "scoped" ? el("span", "price-status", "Scope varies · open model for rates") : "",
        el("ul", "comparison-scopes", ...model.price.scopes.map(scope => el("li", "", scope))))
        : el("span", "price-status", priceNames[model.price.status]) },
  ]], ["Capabilities", [
    { label: "Tool calling", value: model => toolFact(model) },
    ...Object.entries(capabilityNames).map(([key, label]) => ({ label, value: model => capabilityFact(model, key) })),
    { label: "Reasoning controls", value: model => reasoningFact(model, true) },
    { label: "Prompt caching", value: cacheFact },
  ]], ["Route details", [
    { label: "API model ID", value: model => el("code", "model-id", model.id) },
    ...(data.setupGeneration ? [{ label: `Signed setup ${data.setupGeneration}`,
      value: model => model.inSetup ? "Included" : "Not included" }] : []),
    ...(selected.some(model => model.requestGuidance?.access) ? [{ label: "Access requirements",
      value: model => model.requestGuidance?.access ? requestFact(model.requestGuidance.access, "Check access") : "—" }] : []),
    ...(selected.some(model => model.routing) ? [{ label: "Endpoint coverage", value: routingFact }] : []),
    ...(selected.some(model => model.developer) ? [{ label: "Model developer", value: model => model.developer ?? "Unknown" }] : []),
    { label: "Provider route", value: model => model.route },
    { label: "API protocol", value: model => data.providers.get(model.provider).routes.find(route => route.id === model.route).protocol },
    ...(selected.some(model => model.lifecycle) ? [{ label: "Provider-reported lifecycle",
      value: lifecycleValue }] : []),
  ]]];
  const sections = groups.map(([name, fields]) => {
    const sectionHeading = el("th", "", el("span", "", name));
    sectionHeading.colSpan = selected.length + 1;
    sectionHeading.scope = "rowgroup";
    const rows = fields.map(({ label, value, amount, leader, descending = false }) => {
      const rowHeading = el("th", "comparison-key", label);
      rowHeading.scope = "row";
      const values = selected.map(value);
      if (name === "Capabilities" && values.every(item =>
        (typeof item === "string" ? item : item.textContent) === "Not listed")) return null;
      const amounts = amount ? selected.map(amount) : [];
      const leaders = comparisonLeaders(amounts, descending);
      const cells = values.map((item, index) => el("td", leaders.includes(index) ? "comparison-leader" : "",
        item, leaders.includes(index) ? el("span", "leader-label", leader) : ""));
      const row = el("tr", "", rowHeading, ...cells);
      const same = new Set(values.map((item, index) => amounts[index]?.replace(/(\.\d*?)0+$/u, "$1").replace(/\.$/u, "")
        ?? (typeof item === "string" ? item : item.textContent))).size === 1;
      return { row, same };
    }).filter(Boolean);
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
    el("p", `compare-scroll-hint count-${selected.length}`, "Scroll sideways to see all models."),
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
  const returnToCompare = !comparing && state.selected.length >= 2 && history.state?.parentDialog === "compare";
  $("close-detail").setAttribute("aria-label", returnToCompare ? "Back to comparison" : "Close dialog");
  $("close-detail").textContent = returnToCompare ? "←" : "×";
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
  if (!dialog.open) {
    returnFocus = history.state?.openerFocus ?? document.activeElement?.dataset.restoreFocus;
    dialog.showModal();
  }
  const choice = comparing && previous?.startsWith("model:") ? focusControl(`dialog-model:${previous.slice(6)}`) : null;
  if (choice && comparisonOffset) {
    content.scrollTop = comparisonOffset.outer;
    content.querySelector(".comparison-scroll").scrollTo(comparisonOffset);
    comparisonOffset = undefined;
    choice.focus({ preventScroll: true });
    choice.scrollIntoView({ block: "nearest", inline: "nearest" });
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
  tray.addEventListener("focusin", event => {
    if (!(event.target instanceof HTMLElement && event.target.matches(".tray-chip:focus-visible"))) return;
    const row = event.target.parentElement;
    const bounds = row.getBoundingClientRect();
    const chip = event.target.getBoundingClientRect();
    if (chip.left < bounds.left) row.scrollLeft += chip.left - bounds.left - 3;
    else if (chip.right > bounds.right) row.scrollLeft += chip.right - bounds.right + 3;
  });
  for (const view of ["models", "providers"]) {
    go($(`${view}-tab`), () => update(tabState(view)));
  }
  $("filters").addEventListener("submit", event => event.preventDefault());
  $("filter-toggle").addEventListener("click", event => {
    const toggle = event.currentTarget;
    toggle.setAttribute("aria-expanded", String(toggle.getAttribute("aria-expanded") === "false"));
  });
  search.addEventListener("input", () => update({ q: search.value, page: 1 }, { replace: true }));
  $("tested-streams").addEventListener("click", () =>
    update({ capability: "verified-stream", page: 1 }, { focus: focusResults }));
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
    // Browser Back from a modal must keep the same edits as Close or Escape.
    // Forward and unrelated history entries still own their URL selections.
    if (dialog.open && modalParent === (history.state?.catalogPosition ?? 0)) closingSelection ??= state.selected;
    modalParent = history.state?.modalParent;
    loadStateFromUrl();
    if (closingSelection) {
      const selected = closingSelection;
      // Removing a column in nested details may leave too few models
      // for the parent comparison. Return to the original list entry.
      if (state.comparing && selected.length < 2 && history.state?.catalogModal && modalParent !== undefined) {
        history.replaceState({ catalogPosition: history.state.catalogPosition }, "",
          stateUrl({ ...state, selected, comparing: false, model: "" }, location.href));
        history.back();
        return;
      }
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
    if (!dialog.open) {
      const remaining = state.selected.length ? focusControl(`remove:${state.selected[0]}`) : undefined;
      const target = focusControl(returnFocus) ?? remaining ?? search;
      target.focus({ preventScroll: tray.contains(target) });
    }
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
      $("public-notice").textContent = `Sources reviewed ${data.reviewedOn} · Check account access before use`;
      $("public-notice").hidden = false;
      $("corrections").hidden = false;
    }
    $("stats").replaceChildren(...[
      [data.models.size, "model routes"],
      [data.providers.size, "providers"],
    ].map(([count, label]) => el("div", "catalog-stat", el("dt", "", label), el("dd", "", format(count)))));
    $("stats").hidden = false;
    configureOptions($("provider"), "All providers", [...data.providers.values()]
      .sort((a, b) => a.name.localeCompare(b.name, "en"))
      .map(provider => [provider.id, provider.name]));
    configureOptions($("price"), "All pricing", Object.entries(priceNames));
    configureOptions($("capability"), "All capabilities",
      Object.entries(capabilityFilters)
        .filter(([value]) => value !== "in-setup" || data.setupGeneration)
        .map(([value, [label]]) => [value, value === "in-setup" ? `${label} ${data.setupGeneration}` : label]));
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
