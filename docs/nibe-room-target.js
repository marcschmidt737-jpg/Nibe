// Optional Home Assistant dashboard card for NIBE H206.
class NibeRoomTarget extends HTMLElement {
  constructor() {
    super();
    const root = this.attachShadow({ mode: "open" });
    root.innerHTML = `
      <style>
        form { padding: 16px; display: flex; flex-wrap: wrap; gap: 12px; align-items: center }
        label { flex: 1 1 150px; font-weight: 500 }
        small { display: block; color: var(--secondary-text-color); margin-top: 4px }
        input, button { font: inherit; border-radius: 8px; padding: 10px }
        input { width: 5em; border: 1px solid var(--divider-color);
          color: inherit; background: var(--secondary-background-color) }
        button { border: 0; background: var(--primary-color); color: var(--text-primary-color); cursor: pointer }
        :disabled { opacity: .65; cursor: default; color: var(--secondary-text-color);
          background: var(--secondary-background-color) }
        output { flex-basis: 100%; color: var(--error-color) }
        output:empty { display: none }
      </style>
      <ha-card><form>
        <ha-icon icon="mdi:home-thermometer-outline"></ha-icon>
        <label for="target">Raumtemperatur Soll<small></small></label>
        <span><input id="target" type="number" required disabled> <span id="unit"></span></span>
        <button disabled>Setzen</button>
        <output role="alert"></output>
      </form></ha-card>`;
    this.input = root.querySelector("input");
    this.button = root.querySelector("button");
    this.status = root.querySelector("small");
    this.error = root.querySelector("output");
    this.unit = root.querySelector("#unit");
    root.querySelector("form").onsubmit = async (event) => {
      event.preventDefault();
      if (this.input.disabled || !this.input.reportValidity()) return;
      this.pending = true;
      const value = this.input.valueAsNumber;
      this.error.textContent = "";
      this.render();
      try {
        await this.api.callService("number", "set_value", { entity_id: this.entity, value });
      } catch (error) {
        this.error.textContent = error.message || "Änderung fehlgeschlagen. Am Regler prüfen.";
      } finally {
        this.pending = false;
        this.input.value = "";
        this.render();
      }
    };
  }

  setConfig(config) {
    if (!config.entity?.startsWith("number.")) throw new Error("H206 als number-Entität auswählen.");
    this.entity = config.entity;
    this.input.value = "";
    this.render();
  }

  set hass(hass) {
    this.api = hass;
    this.render();
  }

  render() {
    const state = this.api?.states[this.entity];
    const attrs = state?.attributes;
    // An empty command field has the HA state "unknown" even when editable.
    const valid = attrs?.register_address === 206 && state.state !== "unavailable";
    const editable = valid && attrs.editable === true;
    if (!editable) this.input.value = "";
    this.input.disabled = this.button.disabled = !editable || !!this.pending;
    this.status.textContent = editable ? "Heizen mit Raumeinfluss" :
      "Heizen wählen und Raumfühler prüfen";
    if (valid) {
      this.input.min = attrs.min;
      this.input.max = attrs.max;
      this.input.step = attrs.step;
    }
    this.unit.textContent = attrs?.unit_of_measurement || "°C";
  }
}

if (!customElements.get("nibe-room-target")) {
  customElements.define("nibe-room-target", NibeRoomTarget);
}
