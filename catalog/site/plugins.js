// The ePiframe plugin search: reads plugins.json, filters and sorts the table.
// No libraries; the data is only ever put into the page as text (textContent),
// links only with https:// addresses (catalog.py checks them too).
"use strict";

// the same types as TYPES in catalog.py
const TYPES = {
	overlay: "Overlay",
	tile: "Tile",
	effect: "Photo effect",
	source: "Photo source",
	website: "Website",
	action: "Action",
	api: "API",
	thread: "Service thread",
};
const LABELS = ["Plugin", "Author", "Description", "Type", "External services", "ePiframe"];
const FILTERS = ["q", "name", "author", "description", "type", "services", "version"];

const form = document.getElementById("filters");
const body = document.querySelector("#plugins tbody");
const count = document.getElementById("count");
const empty = document.getElementById("empty");
const sortButtons = document.querySelectorAll("th button[data-sort]");

let plugins = [];
let sort = { key: "", ascending: true };

const field = (name) => form.elements.namedItem(name);
const lower = (text) => String(text).toLowerCase();

function versionParts(version) {
	return version.split(".").map(Number);
}

function compareVersions(a, b) {
	const [aMajor, aMinor] = versionParts(a);
	const [bMajor, bMinor] = versionParts(b);
	return aMajor - bMajor || aMinor - bMinor;
}

function serviceTerms(service) {
	return (service.paid ? "paid" : "free") + (service.key ? ", API key" : "");
}

// what the global search and the sorting see of each column
function columnText(plugin, key) {
	switch (key) {
		case "types":
			return plugin.types.map((type) => TYPES[type] || type).join(", ");
		case "services":
			return plugin.services.map((service) => `${service.name} ${serviceTerms(service)}`).join(", ") || "none";
		default:
			return String(plugin[key] ?? "");
	}
}

function servicesMatch(plugin, wanted) {
	const services = plugin.services;
	switch (wanted) {
		case "none":
			return services.length === 0;
		case "free":
			return services.every((service) => !service.key && !service.paid);
		case "key":
			return services.some((service) => service.key);
		case "paid":
			return services.some((service) => service.paid);
		default:
			return true;
	}
}

function matches(plugin, filters) {
	const all = ["name", "author", "description", "types", "services", "epiframe"]
		.map((key) => columnText(plugin, key))
		.join(" ");
	return (
		lower(all).includes(filters.q) &&
		["name", "author", "description"].every((key) => lower(plugin[key]).includes(filters[key])) &&
		(!filters.type || plugin.types.includes(filters.type)) &&
		servicesMatch(plugin, filters.services) &&
		(!filters.version || compareVersions(plugin.epiframe, filters.version) <= 0)
	);
}

function compare(a, b) {
	if (sort.key === "epiframe") {
		return compareVersions(a.epiframe, b.epiframe);
	}
	return columnText(a, sort.key).localeCompare(columnText(b, sort.key), undefined, { sensitivity: "base" });
}

// ------------------------------------------------------------------ the rows

function element(tag, text, className) {
	const node = document.createElement(tag);
	if (text !== undefined) {
		node.textContent = text;
	}
	if (className) {
		node.className = className;
	}
	return node;
}

function link(text, url, className) {
	if (typeof url !== "string" || !url.startsWith("https://")) {
		return element("span", text, className);
	}
	const anchor = element("a", text, className);
	anchor.href = url;
	anchor.rel = "noopener";
	return anchor;
}

function servicesCell(services) {
	if (services.length === 0) {
		return element("span", "None", "none");
	}
	const list = element("ul", undefined, "services");
	for (const service of services) {
		const item = element("li");
		item.append(link(service.name, service.url), " ", element("span", `(${serviceTerms(service)})`, "terms"));
		list.append(item);
	}
	return list;
}

function row(plugin) {
	const types = element("span");
	for (const type of plugin.types) {
		types.append(element("span", TYPES[type] || type, "badge"));
	}
	const cells = [
		link(plugin.name, plugin.url, "plugin-name"),
		plugin.author_url ? link(plugin.author, plugin.author_url) : element("span", plugin.author),
		element("span", plugin.description),
		types,
		servicesCell(plugin.services),
		element("span", `${plugin.epiframe}+`),
	];
	const tr = element("tr");
	cells.forEach((content, index) => {
		const td = element("td");
		td.dataset.label = LABELS[index];
		td.append(content);
		tr.append(td);
	});
	return tr;
}

// ------------------------------------------------------------- the filtering

function currentFilters() {
	const filters = {};
	for (const name of FILTERS) {
		const value = field(name).value.trim();
		filters[name] = ["q", "name", "author", "description"].includes(name) ? lower(value) : value;
	}
	return filters;
}

function rememberFilters() {
	const params = new URLSearchParams();
	for (const name of FILTERS) {
		const value = field(name).value.trim();
		if (value) {
			params.set(name, value);
		}
	}
	if (sort.key) {
		params.set("sort", (sort.ascending ? "" : "-") + sort.key);
	}
	const query = params.toString();
	history.replaceState(null, "", query ? `?${query}` : location.pathname);
}

function render() {
	const filters = currentFilters();
	const shown = plugins.filter((plugin) => matches(plugin, filters));
	if (sort.key) {
		shown.sort((a, b) => (sort.ascending ? compare(a, b) : compare(b, a)));
	}
	body.replaceChildren(...shown.map(row));
	count.textContent =
		shown.length === plugins.length
			? `${plugins.length} plugins`
			: `${shown.length} of ${plugins.length} plugins`;
	empty.hidden = shown.length > 0;
	for (const button of sortButtons) {
		const sorted = button.dataset.sort === sort.key;
		button.parentElement.setAttribute("aria-sort", sorted ? (sort.ascending ? "ascending" : "descending") : "none");
	}
	rememberFilters();
}

function addOptions(select, values) {
	for (const [value, label] of values) {
		const option = element("option", label);
		option.value = value;
		select.append(option);
	}
}

function fillChoices() {
	const used = new Set(plugins.flatMap((plugin) => plugin.types));
	addOptions(
		field("type"),
		Object.entries(TYPES).filter(([type]) => used.has(type)),
	);
	const versions = [...new Set(plugins.map((plugin) => plugin.epiframe))].sort(compareVersions);
	addOptions(
		field("version"),
		versions.map((version) => [version, `For ${version}`]),
	);
}

function restoreFilters() {
	const params = new URLSearchParams(location.search);
	for (const name of FILTERS) {
		const value = params.get(name);
		const input = field(name);
		if (value === null) {
			continue;
		}
		if (input.tagName !== "SELECT" || [...input.options].some((option) => option.value === value)) {
			input.value = value;
		}
	}
	const sortBy = params.get("sort") || "";
	const key = sortBy.replace(/^-/, "");
	if ([...sortButtons].some((button) => button.dataset.sort === key)) {
		sort = { key, ascending: !sortBy.startsWith("-") };
	}
}

function start(data) {
	plugins = Array.isArray(data.plugins) ? data.plugins : [];
	fillChoices();
	restoreFilters();
	// the column filters sit in the table (form="filters"): their events don't bubble through the form
	document.addEventListener("input", (event) => {
		if (event.target.form === form) {
			render();
		}
	});
	form.addEventListener("submit", (event) => event.preventDefault());
	form.addEventListener("reset", () => {
		sort = { key: "", ascending: true };
		setTimeout(render); // after the browser has cleared the fields
	});
	for (const button of sortButtons) {
		button.addEventListener("click", () => {
			const key = button.dataset.sort;
			sort = { key, ascending: sort.key === key ? !sort.ascending : true };
			render();
		});
	}
	render();
}

fetch("plugins.json")
	.then((response) => {
		if (!response.ok) {
			throw new Error(`HTTP ${response.status}`);
		}
		return response.json();
	})
	.then(start)
	.catch((error) => {
		count.textContent = `The plugin list could not be loaded (${error.message}).`;
	});
