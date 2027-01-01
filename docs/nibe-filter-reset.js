// Optional dashboard control. The integration checks the alarm again on press.
class NibeFilterReset extends HTMLElement {
  constructor() {
    super();
    const root = this.attachShadow({ mode: "open" });
    root.innerHTML = `
      <style>
        section { display:flex; align-items:center; gap:14px; padding:16px; flex-wrap:wrap }
        div { flex:1 1 155px; font-weight:500 }
        small { display:block; font-weight:400; margin-top:4px; color:var(--secondary-text-color) }
        button { border:0; border-radius:20px; font:inherit; font-weight:500;
          background:var(--primary-color); color:var(--text-primary-color); padding:10px 18px; cursor:pointer }
        button:disabled { background:var(--secondary-background-color);
          color:var(--disabled-text-color, gray); cursor:default }
        output { flex-basis:100%; color:var(--error-color) }
        output:empty { display:none }
      </style>
      <ha-card><section>
        <ha-icon icon="mdi:alarm-light-off-outline"></ha-icon>
        <div>Alarm Filterwechsel zurücksetzen<small></small></div>
        <button type="button" disabled>Drücken</button>
        <output role="alert"></output>
      </section></ha-card>`;
    this.button = root.querySelector("button");
    this.status = root.querySelector("small");
    this.error = root.querySelector("output");
    this.button.onclick = async () => {
      if (this.button.disabled || this.pending) return;
      this.pending = true;
      this.error.textContent = "";
      this.render();
      try {
        await this.api.callService("button", "press", { entity_id: this.entity });
      } catch (error) {
        this.error.textContent = error.message || "Bitte die Alarme am Regler prüfen.";
      } finally {
        this.pending = false;
        this.render();
      }
    };
  }

  setConfig(config) {
    if (!config.entity?.startsWith("button.")) throw new Error("NIBE-Filtertaster auswählen.");
    this.entity = config.entity;
    this.render();
  }

  set hass(hass) {
    this.api = hass;
    this.render();
  }

  render() {
    const state = this.api?.states[this.entity];
    const codes = state?.attributes.alarm_registers;
    const valid = state && state.state !== "unavailable" &&
      Number.isInteger(codes?.["1975"]) && Number.isInteger(codes?.["1976"]);
    const allowed = valid && state.attributes.reset_allowed === true;
    this.button.disabled = !allowed || !!this.pending;
    this.status.textContent = !valid ? "Alarmdaten fehlen" :
      this.pending ? "Reset läuft" : allowed ? "Filterwechsel fällig" :
      codes["1975"] === 0 && codes["1976"] === 0 ? "Kein Filteralarm" : "Reset gesperrt";
  }
}

if (!customElements.get("nibe-filter-reset")) {
  customElements.define("nibe-filter-reset", NibeFilterReset);
}
