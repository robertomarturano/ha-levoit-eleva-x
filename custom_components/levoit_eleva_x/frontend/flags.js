// Required Notice: Copyright © 2026 Roberto Marturano, robertomarturano.it
// Free for noncommercial use under the PolyForm Noncommercial License 1.0.0: see LICENSE.
// Commercial use requires the written permission of the author.
// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0

// The options dialog of this integration: a locally bundled colour flag font for the language
// selector, an icon for each menu entry and a button back to the menu. Home Assistant offers
// neither of the last two; if its dialog changes they go missing and the settings still work.
// No value/label rewriting, native-element patch or global theme override.
const CODES = ["auto", "en", "it", "es", "fr", "de", "nl", "pt"];
export function isLanguageSelector(element) {
  const config=element?.selector?.select;
  if(element?.localName!=="ha-selector-select" || !/^integration_language(?:_lang_(?:en|it|es|fr|de|nl|pt))?$/.test(config?.translation_key || ""))return false;
  const options=config?.options?.map(item=>typeof item==="string"?item:item?.value);
  return options?.length===CODES.length && CODES.every(code=>options.includes(code));
}
export const MENU_ICONS = {
  cloud_registration:"mdi:account-key", polling:"mdi:cloud-sync", alexa:"mdi:microphone-message",
  language:"mdi:translate", support:"mdi:lifebuoy", mapping:"mdi:puzzle-plus",
  release_check:"mdi:update"
};
export const BACK = {en:"Main menu", it:"Menu principale", es:"Menú principal", fr:"Menu principal", de:"Hauptmenü", nl:"Hoofdmenu", pt:"Menu principal"};
function icon(name,slot) {
  const element=document.createElement("ha-icon");
  element.slot=slot;element.setAttribute("icon",name);element.dataset.levoit="";
  return element;
}
function addMenuIcon(row) {
  if(!MENU_ICONS[row.step] || row.getRootNode().host?.localName!=="step-flow-menu" || row.querySelector("ha-icon[data-levoit]"))return;
  const old=row.localName==="ha-list-item"; // Home Assistant 2026.7
  if(old)row.setAttribute("graphic","icon");
  row.prepend(icon(MENU_ICONS[row.step],old?"graphic":"start"));
}
function addBackButton(footer,flow,closed) {
  const form=footer.getRootNode().querySelector?.("step-flow-form");
  if(!form?.step || footer.querySelector("[data-levoit]"))return;
  const {step,hass}=form;
  const language=step.step_id?.match(/_lang_([a-z]{2})$/)?.[1] || (hass?.locale?.language || hass?.language || "en").split("-")[0];
  const button=document.createElement("ha-button");
  button.slot="secondaryAction";button.setAttribute("appearance","plain");button.dataset.levoit="";
  button.append(icon("mdi:arrow-left","start"),BACK[language] || BACK.en);
  button.addEventListener("click",()=>{
    const submit=footer.querySelector('[slot="primaryAction"]');
    if(button.disabled || submit?.loading)return; // Already going back, or the page is being sent.
    button.disabled=form.inert=true;
    if(submit)submit.disabled=true;
    // A new flow opens at the menu; the page left here is closed without saving it.
    const stepPromise=flow.createFlow(hass,step.handler);
    form.dispatchEvent(new CustomEvent("flow-update",{bubbles:true,composed:true,detail:{stepPromise}}));
    const remove=id=>flow.deleteFlow(hass,id).catch(()=>{}); // Home Assistant may have done it.
    stepPromise.then(menu=>{remove(step.flow_id);if(closed())remove(menu.flow_id);}).catch(()=>{});
  });
  footer.prepend(button);
}
export function installLanguageFlags(fontURL) {
  if(!globalThis.FontFace || !document.fonts || !globalThis.MutationObserver)return ()=>{};
  const font=new FontFace("Levoit Country Flags",`url("${fontURL}")`,{unicodeRange:"U+1F1E6-1F1FF",display:"swap"});
  document.fonts.add(font);
  const fontReady=font.load().catch(()=>null); // Form remains fully usable if the asset cannot load.
  const sessions=new Set();
  function begin(event) {
    const detail=event.detail;
    if(detail?.dialogTag!=="dialog-data-entry-flow" || detail.dialogParams?.domain!=="levoit_eleva_x" || detail.dialogParams?.flowConfig?.flowType!=="options_flow")return;
    const flow=detail.dialogParams.flowConfig;
    // Observe only the finite event path while HA lazily appends its flow dialog.
    const roots=new Set(event.composedPath().map(el=>el?.shadowRoot).filter(Boolean));
    const root=document.querySelector("home-assistant")?.shadowRoot;
    if(root)roots.add(root);
    const candidates=[];let timer;let watching=null;let ended=false;
    const stop=()=>{if(ended)return;ended=true;clearTimeout(timer);candidates.forEach(observer=>observer.disconnect());watching?.();sessions.delete(stop);};
    sessions.add(stop);
    function watchDialog(dialog) {
      if(ended || watching)return;
      clearTimeout(timer);candidates.forEach(observer=>observer.disconnect());
      const observers=[];const seen=new WeakSet();const scheduled=new WeakSet();const styleScheduled=new WeakSet();const styled=new WeakSet();const decorated=new WeakSet();
      const close=ev=>{if(ev.target===dialog)stop();};
      dialog.addEventListener("dialog-closed",close);
      watching=()=>{observers.forEach(observer=>observer.disconnect());dialog.removeEventListener("dialog-closed",close);};
      function decorate(selector) {
        if(decorated.has(selector))return;decorated.add(selector);
        const family=(getComputedStyle(selector).fontFamily || "Roboto,Arial,sans-serif").replace(/^"?Levoit Country Flags"?,\s*/,"");
        const stack=`"Levoit Country Flags",${family}`;
        function styleTree(node) {
          if(ended)return;
          if(node.shadowRoot) {
            if(!node.shadowRoot.querySelector("style[data-levoit-country-flags]")) {
              const style=document.createElement("style");
              style.dataset.levoitCountryFlags="true";
              style.textContent=`:host,*{font-family:${stack}!important}`;
              node.shadowRoot.append(style);
            }
            if(!styled.has(node.shadowRoot)) {
              styled.add(node.shadowRoot);
              // Native rerenders can replace a menu/field subtree, including its style.
              const observer=new MutationObserver(()=>styleTree(node));
              observer.observe(node.shadowRoot,{childList:true,subtree:true});observers.push(observer);
            }
          }
          if(node.shadowRoot)Array.from(node.shadowRoot.children).forEach(styleTree);
          if(node.children)Array.from(node.children).forEach(styleTree);
          if(node.updateComplete && !styleScheduled.has(node)) {
            styleScheduled.add(node);Promise.resolve(node.updateComplete).then(()=>{if(!ended)styleTree(node);}).catch(()=>{});
          }
        }
        fontReady.then(loaded=>{if(loaded && !ended && selector.isConnected)styleTree(selector);});
      }
      function scan(node) {
        if(ended || !node)return;
        if(isLanguageSelector(node))decorate(node);
        if(node.step)addMenuIcon(node);
        if(node.localName==="ha-dialog-footer")addBackButton(node,flow,()=>ended);
        if(node.shadowRoot && !seen.has(node.shadowRoot)) {
          seen.add(node.shadowRoot);
          const observer=new MutationObserver(records=>records.forEach(record=>record.addedNodes.forEach(scan)));
          observer.observe(node.shadowRoot,{childList:true,subtree:true});observers.push(observer);
          Array.from(node.shadowRoot.children).forEach(scan);
        }
        if(node.children)Array.from(node.children).forEach(scan);
        if(node.updateComplete && !scheduled.has(node)) {
          scheduled.add(node);Promise.resolve(node.updateComplete).then(()=>{if(!ended)scan(node);}).catch(()=>{});
        }
      }
      scan(dialog);
    }
    function find() {
      for(const parent of roots) {
        const dialog=parent.querySelector("dialog-data-entry-flow");
        if(dialog){watchDialog(dialog);return;}
      }
    }
    for(const parent of roots){const observer=new MutationObserver(find);observer.observe(parent,{childList:true,subtree:true});candidates.push(observer);}
    timer=setTimeout(stop,30000);find();
  }
  document.addEventListener("show-dialog",begin,true);
  return ()=>{document.removeEventListener("show-dialog",begin,true);Array.from(sessions).forEach(stop=>stop());document.fonts.delete(font);};
}
