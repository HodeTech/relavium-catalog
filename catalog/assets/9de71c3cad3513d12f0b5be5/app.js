import {
  comparisonLeaders, defaultOrder, matchModels, number, pageSizes, prepare, priceNames, readState, resolveModelKey, sorts, stateUrl,
} from "./catalog.js";
const brandMarks = [{"developer":"Alibaba Cloud","file":"alibaba-cloud.png","owner":"Alibaba Cloud","reference":"https://www.alibabacloud.com/"},{"file":"alibaba-model-studio.png","owner":"Alibaba Cloud Model Studio","provider":"alibaba","provider_name":"Alibaba Cloud Model Studio (Singapore Token Plan)","reference":"https://www.alibabacloud.com/product/modelstudio"},{"developer":"Amazon","file":"amazon.png","owner":"Amazon","reference":"https://www.aboutamazon.com/"},{"file":"amazon-bedrock.png","owner":"AWS","provider":"amazon-bedrock","provider_name":"Amazon Bedrock (US West Oregon)","reference":"https://aws.amazon.com/architecture/icons/"},{"developer":"Anthropic","file":"anthropic.png","owner":"Anthropic","provider":"anthropic","provider_name":"Anthropic","reference":"https://www.anthropic.com/press-kit"},{"file":"deepinfra.png","owner":"DeepInfra","provider":"deepinfra","provider_name":"DeepInfra","reference":"https://deepinfra.com/media-center"},{"developer":"DeepSeek","file":"deepseek.png","owner":"DeepSeek","provider":"deepseek","provider_name":"DeepSeek","reference":"https://api-docs.deepseek.com/"},{"file":"evren.png","owner":"EVREN","provider":"evren","provider_name":"EVREN","reference":"https://evren.ssyz.org.tr/llm/models"},{"file":"fireworks-ai.png","owner":"Fireworks AI","provider":"fireworks-ai","provider_name":"Fireworks AI","reference":"https://fireworks.ai/"},{"file":"gemini.png","owner":"Google Gemini","provider":"gemini","provider_name":"Google Gemini API","reference":"https://gemini.google.com/"},{"developer":"Google","file":"google.png","owner":"Google","reference":"https://about.google/products/"},{"developer":"Meta","file":"meta.png","owner":"Meta","provider":"meta","provider_name":"Meta Model API","reference":"https://www.meta.com/brand/resources/meta/company-brand/"},{"developer":"MiniMax","file":"minimax.png","owner":"MiniMax","provider":"minimax","provider_name":"MiniMax","reference":"https://platform.minimax.io/docs/guides/models-intro"},{"developer":"Mistral AI","file":"mistral-ai.png","owner":"Mistral AI","reference":"https://mistral.ai/brand/"},{"file":"kimi.png","owner":"Moonshot AI (Kimi)","provider":"moonshotai","provider_name":"Moonshot AI (Kimi API)","reference":"https://www.kimi.com/"},{"developer":"Moonshot AI","file":"moonshot.png","owner":"Moonshot AI","reference":"https://www.moonshot.cn/"},{"developer":"NVIDIA","file":"nvidia.png","owner":"NVIDIA","provider":"nvidia","provider_name":"NVIDIA NIM","reference":"https://build.nvidia.com/"},{"developer":"OpenAI","file":"openai.png","owner":"OpenAI","provider":"openai","provider_name":"OpenAI","reference":"https://openai.com/brand/#usage-terms"},{"developer":"SubQ","file":"subq.png","owner":"SubQ","provider":"subq","provider_name":"SubQ","reference":"https://subq.ai/"},{"developer":"Tencent","file":"tencent.png","owner":"Tencent","reference":"https://www.tencent.net.cn/newsroom/media-resources/logos/"},{"file":"tencent-cloud.png","owner":"Tencent Cloud","provider":"tencent-tokenhub","provider_name":"Tencent Cloud TokenHub (Singapore)","reference":"https://cloud.tencent.com/"},{"file":"together-symbol.png","owner":"Together AI","provider":"togetherai","provider_name":"Together AI","reference":"https://www.together.ai/press"},{"developer":"xAI","file":"spacexsi-symbol.svg","owner":"SpaceX Super Intelligence","provider":"xai","provider_name":"xAI (Grok API)","reference":"https://spacexsi.com/brand"},{"developer":"Xiaomi","file":"xiaomi.png","owner":"Xiaomi","reference":"https://www.mi.com/global/"},{"file":"xiaomi-mimo.png","owner":"Xiaomi MiMo","provider":"xiaomi","provider_name":"Xiaomi MiMo","reference":"https://mimo.mi.com/"},{"developer":"Z.ai","file":"zai.png","owner":"Z.AI","provider":"zai","provider_name":"Z.AI","reference":"https://chat.z.ai/"}];
const providerBrands = new Map(brandMarks.filter(mark => mark.provider).map(mark => [mark.provider, mark]));
const developerBrands = new Map(brandMarks.filter(mark => mark.developer).map(mark => [mark.developer, mark]));

const $ = id => document.getElementById(id);
const search = $("search");
const dialog = $("detail");
const results = $("results");
const tray = $("compare-tray");
const format = value => value == null ? "Not recorded" : number.format(typeof value === "string" ? BigInt(value) : value);
const meterNames = {
  input_tokens: "Input",
  output_tokens: "Output",
  reasoning_tokens: "Reasoning",
  cache_read_tokens: "Cache read",
  cache_write_tokens: "Cache write",
  cache_storage: "Cache storage",
};
let data;
let state = readState(new URL(location.href));
let returnFocus;
let dialogKey;
let closingSelection;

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
  update({ model: model.key }, { modal: true, openerFocus: `model:${model.key}` });
}

function tabState(view) {
  return { view, q: "", provider: "", price: "", sort: "name", order: "asc", page: 1, model: "", comparing: false };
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
  search.placeholder = modelsView ? "Search models, providers, or developers" : "Search providers";
  $("search-label").textContent = modelsView ? "Search models" : "Search providers";
  for (const field of ["provider", "price", "sort"]) {
    $(field).value = state[field];
    $(field).closest("label").hidden = !modelsView;
  }
  $("sort-order").closest(".sort-controls").hidden = !modelsView;
  $("sort-order").value = state.order;
  $("page-size").value = String(state.pageSize);
  $("price-basis").hidden = !modelsView;
  $("clear").hidden = !state.q && (!modelsView ||
    (!state.provider && !state.price && state.sort === "name" && state.order === "asc"));
  const active = document.activeElement;
  const control = active instanceof HTMLElement ? active.dataset.restoreFocus : null;
  if (modelsView) renderModels();
  else renderProviders();
  renderTray();
  if (control && !active.isConnected) {
    const fromTray = control === "compare" || control === "clear-compare" || control.startsWith("remove:");
    (focusControl(control) ?? (fromTray ? tray.querySelector("button") : null) ?? search).focus();
  }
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
  const button = action(compact ? (selected ? "✓" : "+") : (selected ? "Remove from comparison" : "Add to comparison"),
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
  if (compact) button.setAttribute("aria-label", `Compare ${model.name} from ${data.providers.get(model.provider).name}`);
  if (compact) button.title = selected ? "Remove from comparison" : full ? "Comparison is full" : "Add to comparison";
  button.setAttribute("aria-pressed", String(selected));
  if (full) button.setAttribute("aria-disabled", "true");
  return button;
}

function modelRow(model) {
  const provider = data.providers.get(model.provider);
  const link = internal(model.name, "model-link", { model: model.key }, () => showModel(model));
  link.dataset.restoreFocus = `model:${model.key}`;
  const id = el("code", "model-id", model.id);
  const providerLink = internal(provider.name, "provider-link",
    { ...tabState("models"), provider: provider.id }, () => setProvider(provider.id));
  const creator = model.developer ? el("span", "model-developer", model.developer) : "";
  const routeLabel = provider.routes.length > 1 ? el("span", "model-developer", model.route) : "";
  const modelMark = model.developer ? brandFrame(developerBrands.get(model.developer)) : "";
  const modelCell = td("Model", el("div", "model-cell", modelMark,
    el("div", "model-identity", link, el("div", "model-metadata", id, creator, routeLabel))), "model-col");
  const providerCell = td("Provider", el("div", "provider-cell", providerMark(provider), providerLink), "provider-col");
  const contextCell = td("Context", contextValue(model), "numeric context-col");
  const inputCell = td("Input", model.price.pair ? exactUsd(model.price.pair[0])
    : el("span", "price-status", priceNames[model.price.status]), "numeric input-col");
  const outputCell = td("Output", model.price.pair ? exactUsd(model.price.pair[1]) : el("span", "muted", "—"), "numeric output-col");
  const row = el("tr", "", modelCell, providerCell, contextCell, inputCell, outputCell,
    td("Compare", comparisonToggle(model, true), "select-col"));
  row.setAttribute("role", "row");
  return row;
}

function modelTable(rows) {
  const headers = [
    ["Model", "name"], ["Provider", "provider"], ["Context", "context"],
    ["Input", "input"], ["Output", "output"], ["Compare", null],
  ].map(([heading, key]) => {
    const cell = el("th", key ? "" : "select-head");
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
    "Model routes and comparable USD prices per million tokens"), head, body);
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
    ? `${number.format(offset + 1)}–${number.format(offset + visible.length)} of ${number.format(all.length)} models`
    : `${format(all.length)} ${all.length === 1 ? "model" : "models"}`;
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
  const query = state.q.trim().toLowerCase();
  const providers = [...data.providers.values()].filter(provider =>
    `${provider.name} ${provider.id}`.toLowerCase().includes(query))
    .sort((a, b) => a.name.localeCompare(b.name, "en", { sensitivity: "base" }));
  $("results-count").textContent = `${format(providers.length)} ${providers.length === 1 ? "provider" : "providers"}`;
  $("table-footer").hidden = true;
  results.replaceChildren(providers.length ? el("div", "provider-grid", ...providers.map(provider => {
    const link = internal(provider.name, "model-link", { ...tabState("models"), provider: provider.id }, () => setProvider(provider.id));
    const count = provider.models.length;
    return el("article", "provider-card", el("div", "provider-card-title", providerMark(provider),
      el("div", "", el("h2", "", link), el("p", "muted", provider.id))),
    el("div", "provider-card-foot", el("span", "", `${format(count)} ${count === 1 ? "model" : "models"}`),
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
  const compare = action("Compare models", "button primary", () =>
    update({ comparing: true, model: "" }, { modal: true, openerFocus: "compare" }));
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
  const rates = observation.rates.map(rate => term(meterNames[rate.meter] ?? rate.meter, el("span", "",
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

function showDetail(model) {
  const provider = data.providers.get(model.provider);
  const route = provider.routes.find(item => item.id === model.route);
  $("detail-kicker").textContent = provider.name;
  $("detail-title").textContent = model.name;
  const limitReferences = new Set(Object.values(model.limitSources ?? {}));
  const records = (model.modelSources ?? []).filter(ref => !limitReferences.has(ref)).map(ref => data.sources[ref]).filter(Boolean);
  const modelSources = records.map(record => el("li", "",
    external(record.sourceUrl, new URL(record.sourceUrl).hostname),
    record.retrievedAt ? el("span", "muted", ` · Observed ${record.retrievedAt.slice(0, 10)}`) : ""));
  return [
    el("div", "api-id", el("div", "", el("p", "term-label", "API model ID"), el("code", "", model.id)),
      action("Copy ID", "button secondary", event => copy(model.id, "Model ID", event.currentTarget))),
    el("dl", "facts", model.developer ? term("Model developer", model.developer) : "",
      term("Provider route", route.id), term("API protocol", route.protocol),
      term("Context window", contextValue(model)), term("Maximum output", format(model.limits.max_output_tokens))),
    ...(model.limits.context_label ? [el("p", "limit-sources muted", "The provider reports a rounded context limit.")] : []),
    ...(limitReferences.size ? [el("p", "limit-sources", ...[...limitReferences].map(ref =>
      external(data.sources[ref]?.sourceUrl, ref === model.limitSources.context ?
        (ref === model.limitSources.output ? "Token limits source" : "Context source") : "Maximum output source")))] : []),
    el("div", "detail-actions", comparisonToggle(model),
      action("Copy link", "button secondary", event => copy(stateUrl({ ...state, ...tabState("models"),
        model: model.key, selected: [] }, location.href).href, "Model link", event.currentTarget)),
      external(provider.docs, "Provider documentation")),
    ...(modelSources.length ? [el("section", "detail-sources", el("h3", "", "Model sources"),
      el("ul", "", ...modelSources))] : []),
    el("section", "detail-prices", el("h3", "", "Prices and evidence"),
      model.pricingIncomplete ? el("p", "muted", "Some tariff evidence is pending publication review.") : "",
      ...(model.prices.length ? model.prices.map(tariff) : model.pricingIncomplete ? [] :
        [el("p", "muted", "No price has been recorded for this route.")])),
  ];
}

function comparison() {
  const selected = state.selected.map(key => data.models.get(key));
  $("detail-kicker").textContent = `${selected.length} model routes`;
  $("detail-title").textContent = "Compare models";
  const headings = selected.map((model, index) => {
    const provider = data.providers.get(model.provider);
    const open = action(model.name, "model-link", () => update({ comparing: false, model: model.key },
      { modal: true, parentDialog: "compare" }));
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
    const heading = el("th", "comparison-model", open, el("span", "comparison-provider",
      provider.routes.length > 1 ? `${provider.name} · ${model.route}` : provider.name), remove);
    heading.scope = "col";
    return heading;
  });
  const first = el("th", "comparison-key", "Model");
  first.scope = "col";
  const priceValue = index => model => model.price.pair ? exactUsd(model.price.pair[index]) :
    el("span", "muted", priceNames[model.price.status]);
  const fields = [
    ...(selected.some(model => model.developer) ? [{ label: "Model developer", value: model => model.developer ?? "Unknown" }] : []),
    { label: "Context window", value: contextValue, amount: model => model.limits.context_tokens,
      leader: "Largest exact", descending: true },
    { label: "Maximum output", value: model => format(model.limits.max_output_tokens) },
    { label: "Input / 1M tokens", value: priceValue(0), amount: model => model.price.pair?.[0], leader: "Lowest shown" },
    { label: "Output / 1M tokens", value: priceValue(1), amount: model => model.price.pair?.[1], leader: "Lowest shown" },
    { label: "Provider route", value: model => model.route },
    { label: "Protocol", value: model => data.providers.get(model.provider).routes.find(route => route.id === model.route).protocol },
  ];
  const rows = fields.map(({ label, value, amount, leader, descending = false }) => {
    const rowHeading = el("th", "comparison-key", label);
    rowHeading.scope = "row";
    const leaders = amount ? comparisonLeaders(selected.map(amount), descending) : [];
    const cells = selected.map((model, index) => el("td", leaders.includes(index) ? "comparison-leader" : "",
      value(model), leaders.includes(index) ? el("span", "leader-label", leader) : ""));
    return el("tr", "", rowHeading, ...cells);
  });
  const matrix = el("table", "comparison-matrix",
    el("caption", "visually-hidden", "Selected model routes, limits and comparable token prices"),
    el("thead", "", el("tr", "", first, ...headings)), el("tbody", "", ...rows));
  const scroll = el("div", "comparison-scroll", matrix);
  scroll.dataset.count = String(selected.length);
  if (selected.length === 3) {
    scroll.tabIndex = 0;
    scroll.setAttribute("role", "region");
    scroll.setAttribute("aria-label", "Comparison columns");
    scroll.addEventListener("focusin", event => {
      const column = event.target.closest(".comparison-model");
      if (!column || scroll.scrollWidth <= scroll.clientWidth) return;
      const regionLeft = scroll.getBoundingClientRect().left + scroll.clientLeft;
      const visibleLeft = regionLeft + first.offsetWidth;
      const visibleRight = regionLeft + scroll.clientWidth;
      const box = column.getBoundingClientRect();
      if (box.left < visibleLeft) scroll.scrollLeft += Math.floor(box.left - visibleLeft);
      else if (box.right > visibleRight) scroll.scrollLeft += Math.ceil(box.right - visibleRight);
    });
  }
  return [
    el("p", "comparison-intro", "Prices are in USD. Open a model to see tariff conditions and sources."),
    ...(selected.length === 3 ? [el("p", "compare-scroll-hint", "Scroll sideways to see all models.")] : []),
    scroll,
    el("div", "detail-actions", action("Copy comparison link", "button secondary", event => copy(stateUrl({
      ...state, ...tabState("models"), comparing: true,
    }, location.href).href, "Comparison link", event.currentTarget))),
  ];
}

function renderDialog() {
  const model = data.models.get(state.model);
  const comparing = state.comparing && state.selected.length >= 2;
  if (!model && !comparing) {
    if (dialog.open) {
      dialog.close();
      $("detail-announcement").textContent = "";
      (focusControl(returnFocus) ?? search).focus();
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
  (choice ?? $("detail-title")).focus();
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

function sanitizeState() {
  if (state.provider && !data.providers.has(state.provider)) state.provider = "";
  state.selected = [...new Set(state.selected.map(key => resolveModelKey(data, key)).filter(Boolean))];
  if (state.model) {
    const resolved = resolveModelKey(data, state.model);
    if (resolved) state.model = resolved;
    else {
      state.model = "";
      announce("This model link is missing or ambiguous. Choose its exact route from the catalog.");
    }
  }
  if (state.comparing && state.selected.length < 2) {
    state.comparing = false;
    announce("Select at least two available models to compare.");
  }
}

function installHandlers() {
  for (const view of ["models", "providers"]) {
    go($(`${view}-tab`), () => update(tabState(view)));
  }
  $("filters").addEventListener("submit", event => event.preventDefault());
  search.addEventListener("input", () => update({ q: search.value, page: 1 }, { replace: true }));
  for (const filter of ["provider", "price"]) {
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
    state = readState(new URL(location.href));
    sanitizeState();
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
}

async function load() {
  try {
    const response = await fetch(new URL("./catalog.json", import.meta.url), { redirect: "error" });
    if (!response.ok) throw new Error("Catalog data unavailable");
    data = prepare(await response.json());
    sanitizeState();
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
      $("public-notice").textContent = `Sources reviewed ${data.reviewedOn}. Account access varies by provider.`;
      $("public-notice").hidden = false;
      $("corrections").hidden = false;
    }
    $("stats").replaceChildren(...[
      [data.models.size, "model routes"],
      [data.providers.size, "providers"],
      [[...data.models.values()].filter(model => model.prices.length).length, "with price evidence"],
    ].map(([count, label]) => el("div", "hero-stat", el("strong", "", format(count)), el("span", "", label))));
    $("stats").hidden = false;
    configureOptions($("provider"), "All providers", [...data.providers.values()]
      .sort((a, b) => a.name.localeCompare(b.name, "en"))
      .map(provider => [provider.id, provider.name]));
    configureOptions($("price"), "All price records", Object.entries(priceNames));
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
