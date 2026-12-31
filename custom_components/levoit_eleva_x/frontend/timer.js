// Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
// Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
// Commercial use requires the written permission of the author.
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

// Scoped timer dialog. No vendor requests or third-party UI dependencies. The remaining time
// counts down locally only from the cloud-derived end time (timer_ends_at) and realigns on every read.
export const TEXT = {
  en: {title:"Timer", hours:"Hours", minutes:"Minutes", start:"Start", stop:"Stop timer", close:"Close", presets:"Presets", idle:"Choose when the purifier should turn off.", active:"Remaining time reported by the purifier", pending:"Waiting for confirmation…", offline:"Timer unavailable. Check the connection.", off:"Turn on the purifier before starting a timer.", failed:"The timer could not be confirmed. Check its state before trying again."},
  it: {title:"Timer", hours:"Ore", minutes:"Minuti", start:"Avvia", stop:"Ferma timer", close:"Chiudi", presets:"Durate rapide", idle:"Scegli tra quanto spegnere il purificatore.", active:"Tempo residuo comunicato dal purificatore", pending:"In attesa di conferma…", offline:"Timer non disponibile. Controlla la connessione.", off:"Accendi il purificatore prima di avviare il timer.", failed:"Il timer non è stato confermato. Controlla il suo stato prima di riprovare."},
  es: {title:"Temporizador", hours:"Horas", minutes:"Minutos", start:"Iniciar", stop:"Detener temporizador", close:"Cerrar", presets:"Duraciones rápidas", idle:"Elige cuándo se apagará el purificador.", active:"Tiempo restante comunicado por el purificador", pending:"Esperando confirmación…", offline:"Temporizador no disponible. Comprueba la conexión.", off:"Enciende el purificador antes de iniciar el temporizador.", failed:"No se ha confirmado el temporizador. Comprueba su estado antes de volver a intentarlo."},
  fr: {title:"Minuterie", hours:"Heures", minutes:"Minutes", start:"Démarrer", stop:"Arrêter la minuterie", close:"Fermer", presets:"Durées rapides", idle:"Choisissez dans combien de temps arrêter le purificateur.", active:"Temps restant communiqué par le purificateur", pending:"En attente de confirmation…", offline:"Minuterie indisponible. Vérifiez la connexion.", off:"Allumez le purificateur avant de démarrer la minuterie.", failed:"La minuterie n’a pas été confirmée. Vérifiez son état avant de réessayer."},
  de: {title:"Timer", hours:"Stunden", minutes:"Minuten", start:"Start", stop:"Timer stoppen", close:"Schließen", presets:"Schnellauswahl", idle:"Wählen Sie, wann sich der Luftreiniger ausschalten soll.", active:"Vom Luftreiniger gemeldete Restzeit", pending:"Bestätigung wird abgewartet…", offline:"Timer nicht verfügbar. Prüfen Sie die Verbindung.", off:"Schalten Sie den Luftreiniger ein, bevor Sie den Timer starten.", failed:"Der Timer wurde nicht bestätigt. Prüfen Sie seinen Zustand vor einem erneuten Versuch."},
  nl: {title:"Timer", hours:"Uren", minutes:"Minuten", start:"Start", stop:"Timer stoppen", close:"Sluiten", presets:"Snelle keuzes", idle:"Kies wanneer de luchtreiniger moet uitschakelen.", active:"Door de luchtreiniger gemelde resterende tijd", pending:"Wachten op bevestiging…", offline:"Timer niet beschikbaar. Controleer de verbinding.", off:"Zet de luchtreiniger aan voordat u de timer start.", failed:"De timer is niet bevestigd. Controleer de status voordat u het opnieuw probeert."},
  pt: {title:"Temporizador", hours:"Horas", minutes:"Minutos", start:"Iniciar", stop:"Parar temporizador", close:"Fechar", presets:"Durações rápidas", idle:"Escolha quando desligar o purificador.", active:"Tempo restante comunicado pelo purificador", pending:"A aguardar confirmação…", offline:"Temporizador indisponível. Verifique a ligação.", off:"Ligue o purificador antes de iniciar o temporizador.", failed:"O temporizador não foi confirmado. Verifique o estado antes de tentar novamente."}
};
// Home Assistant reads the value in the unit the user chose for the entity.
const UNIT_SECONDS = {d: 86400, h: 3600, min: 60, s: 1, ms: 0.001, "\u03bcs": 0.000001};
export function inUnit(minutes, unit = "min") {
  return minutes * 60 / UNIT_SECONDS[unit];
}
export const PRESETS = [30, 60, 120, 240, 480];
export function durationMinutes(hours, minutes) {
  if (!Number.isInteger(hours) || !Number.isInteger(minutes) || hours < 0 || hours > 23 || minutes < 0 || minutes > 59) return null;
  const total = hours * 60 + minutes;
  return total >= 1 && total <= 1439 ? total : null;
}
export function remainingSeconds(attributes, now = Date.now()) {
  const ends = Date.parse(attributes?.timer_ends_at ?? "");
  if (Number.isFinite(ends)) return Math.max(0, Math.ceil((ends - now) / 1000));
  return Number.isInteger(attributes?.timer_remaining_seconds) ? attributes.timer_remaining_seconds : null;
}
export function timerTarget(entityId, state, detail = {}) {
  return entityId?.startsWith("number.") && state?.attributes?.levoit_native_timer === 1 && !detail.levoitNativeTimerBypass && (!detail.view || detail.view === "info") && (!detail.tab || detail.tab === "info");
}
const CSS = `
:host {font-family:var(--primary-font-family,Roboto,Arial,sans-serif);color:var(--primary-text-color,#202124)}
dialog {box-sizing:border-box;width:min(420px,calc(100vw - 32px));max-height:calc(100dvh - 32px);overflow:auto;border:1px solid var(--divider-color,#ddd);border-radius:24px;padding:26px;background:var(--card-background-color,#fff);color:inherit;box-shadow:0 18px 80px #0004}
dialog::backdrop {background:#0007}
header {display:flex;align-items:center;justify-content:space-between;gap:12px} h2 {font-size:24px;font-weight:500;margin:0} .brand {font-size:12px;letter-spacing:.08em;color:var(--secondary-text-color,#666);margin:0 0 8px}
button,select {font:inherit;box-sizing:border-box} button {cursor:pointer;min-height:44px;border-radius:14px;border:1px solid var(--divider-color,#ddd);background:transparent;color:inherit;padding:10px 14px} button:disabled {cursor:default;opacity:.45} button:focus-visible,select:focus-visible {outline:3px solid var(--primary-color,#03a9f4);outline-offset:3px}
.close {font-size:25px;line-height:1;border:0;width:44px;padding:0} .selectors {display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:24px 0 18px} label {display:grid;gap:8px;font-size:14px;color:var(--secondary-text-color,#666)} select {width:100%;border:1px solid var(--divider-color,#ddd);border-radius:16px;background:var(--secondary-background-color,#f5f6f8);color:var(--primary-text-color,#202124);font-size:32px;padding:14px;min-height:72px} select:disabled {opacity:.5}
.primary {width:100%;background:var(--primary-color,#03a9f4);color:var(--text-primary-color,#fff);border:0;font-weight:600;min-height:50px} .preset-label {font-size:13px;color:var(--secondary-text-color,#666);margin:24px 0 10px} .presets {display:flex;flex-wrap:wrap;gap:8px} .presets button {flex:1;white-space:nowrap;padding:10px} .presets button[aria-pressed=true] {border-color:var(--primary-color,#03a9f4);color:var(--primary-color,#03a9f4)} .status {font-size:14px;line-height:1.5;color:var(--secondary-text-color,#666);min-height:42px;margin:18px 0 0} .remaining {display:block;font-size:36px;font-variant-numeric:tabular-nums;margin:18px 0 0} [hidden] {display:none!important}
@media(max-width:360px) {dialog {padding:20px}.presets button {flex-basis:28%}}
`;
export class LevoitTimerDialog extends HTMLElement {
  constructor() { super(); this.attachShadow({mode:"open"}); this._busy=false; this._awaiting=false; this._connected=true; }
  open(hass, entityId, state, source) {
    this.hass=hass; this.entityId=entityId; this.state=state; this.source=source;
    const preference=state?.attributes?.integration_language;
    const locale=preference && preference !== "auto" ? preference : hass.locale?.language || hass.language || "en";
    const language=locale === "pt-BR" ? "en" : locale.split("-")[0];
    this.text=TEXT[language] || TEXT.en;
    this.shadowRoot.innerHTML=`<style>${CSS}</style><dialog aria-labelledby="title" aria-describedby="status"><p class="brand">LEVOIT ELEVA X</p><header><h2 id="title"></h2><button class="close" type="button">×</button></header><output class="remaining" hidden></output><div class="selectors"><label><span class="hours-label"></span><select id="hours"></select></label><label><span class="minutes-label"></span><select id="minutes"></select></label></div><button class="primary" type="button"></button><p class="preset-label"></p><div class="presets" role="group"></div><p id="status" class="status" role="status" aria-live="polite"></p></dialog>`;
    const q=s=>this.shadowRoot.querySelector(s); this.q=q;
    q("#title").textContent=this.text.title;
    q(".close").setAttribute("aria-label",this.text.close);
    q(".hours-label").textContent=this.text.hours; q(".minutes-label").textContent=this.text.minutes;
    q(".preset-label").textContent=this.text.presets; q(".presets").setAttribute("aria-label",this.text.presets);
    for (const [id,count] of [["hours",24],["minutes",60]]) {
      for(let i=0;i<count;i++) {const option=document.createElement("option"); option.value=String(i); option.textContent=String(i).padStart(2,"0"); q(`#${id}`).append(option);}
      q(`#${id}`).addEventListener("change",()=>this.render());
    }
    q("#minutes").value="30";
    for(const value of PRESETS) {
      const b=document.createElement("button"); b.type="button"; b.dataset.minutes=value;
      b.textContent=value===30?"30 min":`${value/60} h`;
      b.addEventListener("click",()=>{q("#hours").value=String(Math.floor(value/60));q("#minutes").value=String(value%60);this.render();});
      q(".presets").append(b);
    }
    q(".primary").addEventListener("click",()=>this.submit());
    this.dialog=q("dialog"); q(".close").addEventListener("click",()=>this.dialog.close());
    this.dialog.addEventListener("close",()=>this.remove());
    this.dialog.addEventListener("click",e=>{if(e.target===this.dialog){const r=this.dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)this.dialog.close();}});
    if(source) {
      const style=getComputedStyle(source);
      for(const key of ["primary-color","primary-text-color","secondary-text-color","text-primary-color","card-background-color","secondary-background-color","divider-color","primary-font-family"]) {const v=style.getPropertyValue(`--${key}`);if(v)this.style.setProperty(`--${key}`,v);}
    }
    this.style.colorScheme=hass.themes?.darkMode?"dark":"light";
    this._disconnected=()=>{this._connected=false;this.render();};
    this._ready=()=>{this._connected=true;this.update(this.source?.hass?.states?.[this.entityId] || null);};
    hass.connection.addEventListener("disconnected",this._disconnected);
    hass.connection.addEventListener("ready",this._ready);
    const subscription=hass.connection.subscribeEvents(event=>{if(event.data.entity_id===this.entityId)this.update(event.data.new_state);},"state_changed");
    Promise.resolve(subscription).then(unsubscribe=>{if(!this.isConnected)unsubscribe();else this._unsubscribe=unsubscribe;}).catch(()=>{if(this.isConnected){this._connected=false;this.render();}});
    this._tick=setInterval(()=>this.renderRemaining(),1000);
    this.render(); this.dialog.showModal();
  }
  disconnectedCallback() {
    clearInterval(this._tick);
    this._unsubscribe?.(); this._unsubscribe=null;
    this.hass?.connection.removeEventListener("disconnected",this._disconnected);
    this.hass?.connection.removeEventListener("ready",this._ready);
    this.source?.focus?.();
  }
  update(state) {
    this.state=state;
    const a=state?.attributes;
    if(a?.timer_can_stop===true && this._expected===true)this._awaiting=false;
    // Waiting, and then no more: a short timer can be over before the cloud shows it.
    if(this._awaiting && a?.timer_pending===true)this._waited=true;
    if(this._waited && a?.timer_pending===false)this._awaiting=false;
    if(a && !a.timer_pending && ((a.timer_active===this._expected && state.state!=="unavailable" && state.state!=="unknown") || a.timer_confirmation==="not_confirmed"))this._awaiting=false;
    this.render();
  }
  render() {
    const a=this.state?.attributes || {};
    const available=this._connected && this.state && !["unavailable","unknown"].includes(this.state.state) && typeof a.timer_active==="boolean";
    const pending=this._busy || this._awaiting || a.timer_pending;
    const active=a.timer_active===true;
    // Status timers only: the purifier accepted this timer, so Stop need not wait for the status.
    const stoppable=active && a.timer_can_stop===true && !this._busy && !this._awaiting;
    const value=durationMinutes(Number(this.q("#hours").value),Number(this.q("#minutes").value));
    this.q(".primary").textContent=active?this.text.stop:this.text.start;
    this.q(".primary").disabled=!available || (pending && !stoppable) || (!active && (!a.purifier_on || value===null));
    this.shadowRoot.querySelectorAll("select,.presets button").forEach(el=>el.disabled=!available || pending || active);
    this.shadowRoot.querySelectorAll(".presets button").forEach(el=>el.setAttribute("aria-pressed",String(Number(el.dataset.minutes)===value)));
    this._showRemaining=available && active;
    this.renderRemaining();
    this.q("#status").textContent=this._error || (pending?this.text.pending:!available?this.text.offline:a.timer_confirmation==="not_confirmed"?this.text.failed:active?this.text.active:!a.purifier_on?this.text.off:this.text.idle);
  }
  renderRemaining() {
    const remain=this.q?.(".remaining"); if(!remain)return;
    const seconds=this._showRemaining?remainingSeconds(this.state?.attributes):null;
    remain.hidden=!Number.isInteger(seconds);
    if(!remain.hidden)remain.textContent=[Math.floor(seconds/3600),Math.floor(seconds/60)%60,seconds%60].map(v=>String(v).padStart(2,"0")).join(":");
  }
  async submit() {
    if(this.q(".primary").disabled)return;
    const active=this.state.attributes.timer_active;
    const value=active?0:durationMinutes(Number(this.q("#hours").value),Number(this.q("#minutes").value));
    if(value===null)return;
    const sent=inUnit(value,this.state.attributes.unit_of_measurement);
    if(!Number.isFinite(sent)){this._error=this.text.failed;this.render();return;} // unknown unit: never guess
    this._busy=true; this._awaiting=true; this._waited=false; this._expected=!active; this._error=null; this.render();
    try {await this.hass.callService("number","set_value",{entity_id:this.entityId,value:sent});}
    catch {this._awaiting=false;this._error=this.text.failed;}
    finally {this._busy=false;if(this.isConnected)this.render();}
  }
}
if(!customElements.get("levoit-native-timer-dialog")) {
  customElements.define("levoit-native-timer-dialog",LevoitTimerDialog);
  document.addEventListener("hass-more-info",event=>{
    const detail=event.detail || {};
    const source=event.composedPath().find(el=>el?.hass) || document.querySelector("home-assistant");
    const hass=source?.hass; const state=hass?.states?.[detail.entityId];
    if(!timerTarget(detail.entityId,state,detail) || !hass?.connection || !HTMLDialogElement.prototype.showModal)return;
    const dialog=document.createElement("levoit-native-timer-dialog"); document.body.append(dialog);
    try {dialog.open(hass,detail.entityId,state,document.querySelector("home-assistant") || source);}
    catch {dialog.remove();return;} // Keep standard HA more-info if initialization is incompatible.
    event.preventDefault();event.stopImmediatePropagation();
  },true);
}


// The version is derived from the served module URL; no second version constant.
if (/^https?:/.test(import.meta.url)) {
  const match=new URL(import.meta.url).pathname.match(/timer-(.+)\.js$/);
  if(match) {
    const version=encodeURIComponent(match[1]);
    import(new URL(`flags.js?v=${version}`,import.meta.url).href)
      .then(({installLanguageFlags})=>installLanguageFlags(new URL(`flags.woff2?v=${version}`,import.meta.url).href))
      .catch(()=>{}); // Native options still work if the presentation extension fails.
  }
}
