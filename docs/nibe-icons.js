// Optional HA dashboard card. All control actions stay in Home Assistant's more-info dialog.
class NibeIcons extends HTMLElement {
  static colorFor(state) {
    const { state: value, attributes: a } = state;
    const icon = a.icon;
    if (value === "unavailable") return "muted";
    if (icon === "mdi:alarm-light-off-outline") return a.reset_allowed === true ? "amber" : "muted";
    if (value === "unknown" || icon === "mdi:help-circle-outline") return "muted";
    if (icon === "mdi:alarm-light" || icon === "mdi:alarm-light-outline") {
      if (value === "on" || a.raw_value > 0) return "red";
      return value === "off" || a.raw_value === 0 ? "green" : "muted";
    }
    if (icon === "mdi:snowflake-melt") {
      if (value === "on" || [1, 2].includes(a.raw_value)) return "red";
      return value === "off" || a.raw_value === 0 ? "blue" : "muted";
    }
    if (icon === "mdi:thermometer-high") return a.register_address === 1479 ? "violet" : "red";
    if (icon === "mdi:thermometer-low") return [550, 1622].includes(a.register_address) ? "sky" : "blue";
    if (value === "off") return "muted";
    if (icon === "mdi:heat-wave" || icon === "mdi:heating-coil" || icon === "mdi:radiator") return "orange";
    if (icon === "mdi:lightning-bolt-outline" || icon === "mdi:solar-power") return "amber";
    if (icon?.startsWith("mdi:fan")) return "teal";
    if (icon?.startsWith("mdi:water") || icon?.startsWith("mdi:snowflake") ||
        icon === "mdi:waves-arrow-right" || icon === "mdi:pipe-valve") return "blue";
    return "default";
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" }).innerHTML = `
      <style>
        :host { display:block }
        ha-card { padding:8px }
        h2 { font-size:var(--ha-font-size-xl, 20px); font-weight:500; margin:12px 12px 8px }
        button { display:flex; align-items:center; width:100%; min-height:46px; gap:12px;
          color:var(--primary-text-color); font:inherit; border:0; border-radius:10px;
          background:transparent; padding:8px 12px; cursor:pointer; text-align:start }
        button:hover,button:focus-visible { background:var(--secondary-background-color) }
        span { flex:1; overflow-wrap:anywhere }
        strong { max-width:42%; text-align:end; font-weight:500; font-variant-numeric:tabular-nums }
        ha-icon { flex:none; color:var(--primary-color) }
        [data-color=red] { color:var(--red-color,#e53935) }
        [data-color=green] { color:var(--green-color,#43a047) }
        [data-color=sky] { color:var(--light-blue-color,#29b6f6) }
        [data-color=blue] { color:var(--blue-color,#1976d2) }
        [data-color=violet] { color:var(--purple-color,#ab47bc) }
        [data-color=amber] { color:var(--amber-color,#e9a100) }
        [data-color=orange] { color:var(--orange-color,#ef6c00) }
        [data-color=teal] { color:var(--teal-color,#009688) }
        [data-color=muted] { color:var(--disabled-text-color,gray) }
      </style>
      <ha-card><h2></h2><section></section></ha-card>`;
    this.list = this.shadowRoot.querySelector("section");
    this.rows = new Map();
  }

  setConfig(config) {
    const ids = config.entities;
    const valid = id => typeof id === "string" && /^[a-z_]+\.[a-z0-9_]+$/.test(id);
    if (ids !== undefined ? !Array.isArray(ids) || !ids.length || !ids.every(valid)
                          : !valid(config.device_entity)) {
      throw new Error("NIBE: Set device_entity or provide a list of entity IDs in entities.");
    }
    this.config = config;
    this.registry = undefined;
    this.rows.clear();
    this.list.replaceChildren();
    this.render();
  }

  set hass(hass) {
    this.api = hass;
    this.render();
  }

  getCardSize() {
    return Math.max(2, this.rows.size + 1);
  }

  render() {
    const hass = this.api;
    if (!this.config || !hass) return;
    const { device_entity: seed, entities, title } = this.config;
    const device = hass.entities?.[seed]?.device_id;
    const info = hass.devices?.[device];
    const heading = this.shadowRoot.querySelector("h2");
    const name = title ?? info?.name_by_user ?? info?.name ?? "NIBE";
    if (heading.textContent !== name) heading.textContent = name;
    if (device && this.registry !== hass.entities) {
      this.registry = hass.entities;
      this.deviceIds = Object.keys(this.registry).filter(id =>
        this.registry[id].device_id === device && !this.registry[id].hidden
      );
    }
    const label = id => hass.states[id].attributes.friendly_name ?? id;
    const ids = entities ?? (device ? this.deviceIds.filter(id => hass.states[id])
      .sort((a, b) => label(a).localeCompare(label(b))) : [seed]);
    for (const [id, row] of this.rows) {
      if (!ids.includes(id)) {
        row.button.remove();
        this.rows.delete(id);
      }
    }
    ids.forEach((id, index) => {
      let row = this.rows.get(id);
      if (!row) {
        const button = document.createElement("button");
        button.type = "button";
        button.innerHTML = '<ha-icon aria-hidden="true"></ha-icon><span></span><strong></strong>';
        button.onclick = () => this.dispatchEvent(new CustomEvent("hass-more-info", {
          detail: { entityId: id }, bubbles: true, composed: true
        }));
        const [icon, label, value] = button.children;
        row = { button, icon, label, value };
        this.rows.set(id, row);
      }
      const before = this.list.children[index];
      if (row.button !== before) this.list.insertBefore(row.button, before ?? null);
      const state = hass.states[id];
      if (row.state === state && row.locale === hass.locale && row.label.textContent) return;
      row.state = state;
      row.locale = hass.locale;
      row.label.textContent = state?.attributes.friendly_name ?? id;
      row.value.textContent = state ? hass.formatEntityState(state) : "—";
      row.icon.setAttribute("icon", state?.attributes.icon || "mdi:help-circle-outline");
      row.icon.dataset.color = state ? NibeIcons.colorFor(state) : "muted";
    });
  }
}

if (!customElements.get("nibe-icons")) customElements.define("nibe-icons", NibeIcons);
