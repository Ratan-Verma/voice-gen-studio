"""Look and feel: the "studio desk" direction.

Script paper on a console desk. Broadcast details: an LED level meter for script length,
a channel-strip readout for the voice, a tally light for results. One teal accent for actions,
signal red only for delete and warnings. Atkinson Hyperlegible was designed for low-vision readers.
"""
import gradio as gr

THEME = gr.themes.Base(
    font=[gr.themes.GoogleFont("Atkinson Hyperlegible"), "Verdana", "Segoe UI", "sans-serif"],
    font_mono=["Cascadia Mono", "Consolas", "monospace"],
    text_size=gr.themes.Size(xxs="13px", xs="14px", sm="15px", md="16px", lg="18px", xl="22px", xxl="28px"),
    radius_size=gr.themes.Size(xxs="4px", xs="6px", sm="8px", md="8px", lg="12px", xl="12px", xxl="16px"),
).set(
    body_background_fill="#E3E8E4",
    body_text_color="#16241C",
    body_text_color_subdued="#4A5A50",
    background_fill_primary="#FFFFFF",
    background_fill_secondary="#F2F5F2",
    border_color_primary="#C7D1CA",
    block_background_fill="#FFFFFF",
    block_border_color="#C7D1CA",
    block_label_text_color="#4A5A50",
    block_title_text_color="#16241C",
    block_shadow="none",
    input_background_fill="#FFFFFF",
    input_border_color="#7A8A7F",
    input_border_color_focus="#1F6B45",
    color_accent="#1F6B45",
    color_accent_soft="#DDEFE3",
    slider_color="#1F6B45",
    link_text_color="#1F6B45",
    button_primary_background_fill="#1F6B45",
    button_primary_background_fill_hover="#17573A",
    button_primary_text_color="#FFFFFF",
    button_secondary_background_fill="#FFFFFF",
    button_secondary_text_color="#16241C",
    checkbox_background_color_selected="#1F6B45",
    checkbox_border_color="#7A8A7F",
    body_background_fill_dark="#17211B",
    body_text_color_dark="#E8F0EA",
    body_text_color_subdued_dark="#AFC0B4",
    background_fill_primary_dark="#1F2C24",
    background_fill_secondary_dark="#1A261F",
    border_color_primary_dark="#344638",
    block_background_fill_dark="#1F2C24",
    block_border_color_dark="#344638",
    block_label_text_color_dark="#AFC0B4",
    block_title_text_color_dark="#E8F0EA",
    input_background_fill_dark="#16201A",
    input_border_color_dark="#7B9182",
    input_border_color_focus_dark="#7CCB97",
    color_accent_soft_dark="#1F3D2B",
    slider_color_dark="#7CCB97",
    link_text_color_dark="#7CCB97",
    button_primary_background_fill_dark="#7CCB97",
    button_primary_background_fill_hover_dark="#9BD9AF",
    button_primary_text_color_dark="#0E2016",
    button_secondary_background_fill_dark="#1F2C24",
    button_secondary_text_color_dark="#E8F0EA",
    checkbox_background_color_selected_dark="#7CCB97",
    checkbox_border_color_dark="#7B9182",
)

_ICONS = {
    "play": "<path d='M7 4.5v15l12-7.5z' stroke-linejoin='round'/>",
    "wave": "<path d='M3 10v4M7.5 6v12M12 3v18M16.5 7v10M21 10v4' stroke-linecap='round'/>",
    "speaker": "<path d='M11 5 6 9H3v6h3l5 4z' stroke-linejoin='round'/><path d='M15.5 9a4.5 4.5 0 0 1 0 6M18.5 6a8.5 8.5 0 0 1 0 12' stroke-linecap='round'/>",
    "edit": "<path d='M4 20h4L19 9l-4-4L4 16z' stroke-linejoin='round'/><path d='M13.5 6.5l4 4'/>",
    "plus": "<path d='M12 5v14M5 12h14' stroke-linecap='round'/>",
    "trash": "<path d='M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v5M14 11v5' stroke-linecap='round' stroke-linejoin='round'/>",
    "upload": "<path d='M12 15V4M7 9l5-5 5 5M5 20h14' stroke-linecap='round' stroke-linejoin='round'/>",
    "pause": "<path d='M9 5v14M15 5v14' stroke-linecap='round'/>",
    "clear": "<path d='M18 6 6 18M6 6l12 12' stroke-linecap='round'/>",
    "folder": "<path d='M3 6.5A1.5 1.5 0 0 1 4.5 5H9l2 2h8.5A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z' stroke-linejoin='round'/>",
    "save": "<path d='M5 4h11l3 3v13H5z' stroke-linejoin='round'/><path d='M8 4v5h7V4M8 20v-6h8v6' stroke-linejoin='round'/>",
    "wand": "<path d='M4 20 15 9M17 3v3M17 10v1M20.5 6.5h-3M13.5 6.5h1' stroke-linecap='round'/>",
    "refresh": "<path d='M20 12a8 8 0 1 1-2.4-5.7L20 8.5M20 4v4.5h-4.5' stroke-linecap='round' stroke-linejoin='round'/>",
    "download": "<path d='M12 4v11M7 10l5 5 5-5M5 20h14' stroke-linecap='round' stroke-linejoin='round'/>",
    "star": "<path d='m12 3.5 2.6 5.4 5.9.8-4.3 4.1 1 5.8L12 16.8l-5.2 2.8 1-5.8-4.3-4.1 5.9-.8z' stroke-linejoin='round'/>",
    "theme": "<circle cx='12' cy='12' r='8.5'/><path d='M12 3.5v17a8.5 8.5 0 0 0 0-17z' fill='black'/>",
    "check": "<path d='M20 6 9 17l-5-5' stroke-linecap='round' stroke-linejoin='round'/>",
    "music": "<path d='M9 18V5l11-2v13' stroke-linejoin='round'/><circle cx='6.5' cy='18' r='2.5'/><circle cx='17.5' cy='16' r='2.5'/>",
}


def _icon_url(name: str) -> str:
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' "
           f"stroke='black' stroke-width='2.3'>{_ICONS[name]}</svg>")
    return f'url("data:image/svg+xml;utf8,{svg}")'


def _icon_css() -> str:
    rules = [f".ic-{n}{{--ic:{_icon_url(n)}}}" for n in _ICONS]
    rules.append(f".chips label.selected,.chips label:has(input:checked){{--ic:{_icon_url('check')}}}")
    return "\n".join(rules)


CSS = r"""
:root {
  --desk: #E3E8E4; --paper: #FFFFFF; --paper-2: #F2F5F2;
  --ink: #16241C; --muted: #4A5A50; --line: #C7D1CA; --line-strong: #7A8A7F;
  --accent: #1F6B45; --accent-hover: #17573A; --accent-ink: #FFFFFF; --accent-soft: #DDEFE3;
  --signal: #C2371F; --signal-soft: #FBEDEA;
  --lvl-ok: #2E7D4F; --lvl-warn: #9A5B00; --lvl-over: #C2371F; --lvl-off: #D3DCD5;
  --band: #173D2C; --band-ink: #EAF5EE; --band-muted: #B9D4C2; --band-line: #4E7A62; --band-lamp: #6FD39A;
  --radius-s: 8px; --radius-m: 12px;
  --space-1: 4px; --space-2: 8px; --space-3: 12px; --space-4: 16px; --space-5: 24px; --space-6: 32px;
  --control-h: 44px; --action-h: 52px;
  --step-0: 16px; --step-1: 18px; --step-2: 22px; --step-3: 28px;
}
.dark {
  --desk: #17211B; --paper: #1F2C24; --paper-2: #1A261F;
  --ink: #E8F0EA; --muted: #AFC0B4; --line: #344638; --line-strong: #7B9182;
  --accent: #7CCB97; --accent-hover: #9BD9AF; --accent-ink: #0E2016; --accent-soft: #1F3D2B;
  --signal: #FF8A73; --signal-soft: #3A2A2C;
  --band: #1F4D35; --band-line: #4E7A62;
  --lvl-ok: #4CC38A; --lvl-warn: #F0A63A; --lvl-over: #FF7A63; --lvl-off: #2C3B31;
}

.gradio-container { max-width: 1360px !important; margin: 0 auto !important; padding: 0 var(--space-5) !important;
  font-size: var(--step-0); }
footer { display: none !important; }

/* ---------- top bar: a deep green band ---------- */
#topbar { align-items: center !important; gap: var(--space-4) !important; flex-wrap: nowrap !important;
  margin-top: var(--space-5) !important; padding: var(--space-4) var(--space-5) !important;
  background: var(--band) !important; border-radius: var(--radius-m) !important; }
#topbar > .block, #topbar > div { border: 0 !important; background: transparent !important; padding: 0 !important; }
.bar { display: flex; align-items: center; justify-content: space-between; gap: var(--space-5); flex-wrap: wrap; }
.brand { display: flex; align-items: center; gap: var(--space-3); }
.brand svg { flex: 0 0 auto; display: block; border-radius: 14px; box-shadow: 0 0 0 2px var(--band-line); }
.brand h1 { margin: 0; font-size: var(--step-2); line-height: 1.15; color: var(--band-ink); }
.brand p { margin: 2px 0 0; color: var(--band-muted); font-size: var(--step-0); }
.status-row { display: flex; gap: var(--space-5); flex-wrap: wrap; }
.status { display: inline-flex; align-items: center; gap: var(--space-2); color: var(--band-ink); font-weight: 700; }
.status small { color: var(--band-muted); font-weight: 400; font-size: var(--step-0); }
.lamp { width: 10px; height: 10px; border-radius: 50%; background: var(--band-lamp); flex: 0 0 10px;
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--band-lamp) 30%, transparent); }
.lamp.off { background: var(--signal); box-shadow: 0 0 0 3px color-mix(in srgb, var(--signal) 30%, transparent); }
.gradio-container button#theme-btn { background: transparent !important; color: var(--band-ink) !important;
  border-color: var(--band-muted) !important; }
.gradio-container button#theme-btn:hover { background: color-mix(in srgb, var(--band-ink) 12%, transparent) !important; }

/* ---------- tabs ---------- */
.tab-wrapper { border-bottom: 1.5px solid var(--line) !important; }
button[role=tab] { font-size: var(--step-0) !important; font-weight: 700 !important; color: var(--muted) !important;
  padding: var(--space-3) var(--space-5) !important; min-height: var(--control-h) !important; }
button[role=tab]:hover { color: var(--ink) !important; }
button[role=tab][aria-selected=true], button[role=tab].selected { color: var(--accent) !important; }
button[role=tab][aria-selected=true]::after, button[role=tab].selected::after { background: var(--accent) !important; height: 3px !important; }

/* ---------- panels: paper on the desk ---------- */
.sheet { background: var(--paper) !important; border: 1.5px solid var(--line) !important;
  border-radius: var(--radius-m) !important; padding: var(--space-5) !important; gap: var(--space-4) !important; }
.sheet .block, .sheet .form { border: 0 !important; background: transparent !important; box-shadow: none !important; }
.sheet .form { gap: var(--space-4) !important; }
.sheet > .block, .sheet .form > .block { padding: 0 !important; }
.sheet .block { overflow: visible !important; }
.sheet .html-container { padding: 0 !important; }
.sheet .row { gap: var(--space-2) !important; }
.sheet .well, .sheet .well.block { border: 1.5px solid var(--line) !important; border-radius: var(--radius-s) !important;
  background: var(--paper-2) !important; padding: var(--space-3) !important; }
.desk-row { gap: var(--space-5) !important; align-items: stretch !important; margin-top: var(--space-5) !important; }
.desk-col { gap: var(--space-5) !important; }
.desk-col > .sheet { flex: 0 0 auto !important; }
.desk-col > .sheet:last-child { flex: 1 1 auto !important; }
.full { margin-top: var(--space-5) !important; }

/* section heading: step number + title + one line of help */
.head { display: flex; align-items: center; gap: var(--space-3); flex-wrap: wrap; }
.head .n { flex: 0 0 30px; height: 30px; border-radius: 50%; display: inline-grid; place-items: center;
  border: 2px solid var(--accent); color: var(--accent); font-weight: 700; font-size: 15px; font-variant-numeric: tabular-nums; }
.head h2 { margin: 0; font-size: var(--step-1); font-weight: 700; color: var(--ink); }
.head .help { color: var(--muted); font-size: var(--step-0); }
.note, .muted { color: var(--muted); font-size: var(--step-0); line-height: 1.55; margin: 0; }
.note b, .muted b { color: var(--ink); }
code { font-size: 15px !important; padding: 1px 6px; border-radius: 4px; background: var(--paper-2);
  border: 1px solid var(--line); color: var(--ink); }

/* ---------- labels & inputs ---------- */
span[data-testid="block-info"] { font-size: var(--step-0) !important; font-weight: 700 !important; color: var(--ink) !important;
  margin-bottom: var(--space-2) !important; }
textarea, input[type=text], input[type=number] { font-size: var(--step-0) !important; color: var(--ink) !important; }
textarea::placeholder, input::placeholder { color: var(--muted) !important; opacity: 1; }
.sheet textarea, .sheet input[type=text], .sheet .wrap-inner { border-radius: var(--radius-s) !important; }
.sheet input[type=text], .sheet .wrap { min-height: var(--control-h); }
/* every typing field gets a clear outline */
.gradio-container input[type=text]:not(.border-none), .gradio-container input[type=number], .gradio-container textarea {
  border: 1.5px solid var(--line-strong) !important; border-radius: var(--radius-s) !important; background: var(--paper) !important; }
.gradio-container .wrap:has(> .wrap-inner) { border: 1.5px solid var(--line-strong) !important;
  border-radius: var(--radius-s) !important; background: var(--paper) !important; min-height: var(--control-h); }
.gradio-container input[type=text]:not(.border-none):focus, .gradio-container textarea:focus,
.gradio-container .wrap:has(> .wrap-inner):focus-within { border-color: var(--accent) !important;
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 25%, transparent) !important; }
#script textarea { font-size: var(--step-1) !important; line-height: 1.75 !important;
  padding: var(--space-4) var(--space-5) !important; min-height: 360px; }
#studio-voice input { font-size: var(--step-1) !important; font-weight: 700 !important; }
input[type=range] { accent-color: var(--accent); }

/* ---------- buttons: one shape, two heights, three kinds ---------- */
.gradio-container button.lg, .gradio-container button.md, .gradio-container button.sm {
  min-height: var(--control-h) !important; height: auto !important; padding: 0 var(--space-3) !important;
  font-size: var(--step-0) !important; font-weight: 700 !important; line-height: 1.2 !important;
  border-radius: var(--radius-s) !important; border: 1.5px solid var(--line-strong) !important;
  gap: var(--space-2) !important; display: inline-flex !important; align-items: center !important;
  justify-content: center !important; flex-wrap: nowrap !important; flex-direction: row !important;
  box-shadow: none !important; transform: none !important;
  transition: background-color .15s ease, border-color .15s ease, color .15s ease; white-space: nowrap; }
.gradio-container button.secondary { background: var(--paper) !important; color: var(--ink) !important; }
.gradio-container button.secondary:hover { background: var(--accent-soft) !important; border-color: var(--accent) !important; }
.gradio-container button.primary { background: var(--accent) !important; border-color: var(--accent) !important;
  color: var(--accent-ink) !important; }
.gradio-container button.primary:hover { background: var(--accent-hover) !important; border-color: var(--accent-hover) !important; }
.gradio-container button.stop { background: var(--paper) !important; border-color: var(--signal) !important; color: var(--signal) !important; }
.gradio-container button.stop:hover { background: var(--signal-soft) !important; }
.gradio-container button.action { min-height: var(--action-h) !important; font-size: var(--step-1) !important; }
.gradio-container button:disabled { opacity: .55; cursor: not-allowed; }
.gradio-container button:focus-visible, .gradio-container [role=tab]:focus-visible,
.gradio-container input:focus-visible, .gradio-container textarea:focus-visible,
.gradio-container label:has(input:focus-visible) { outline: 3px solid var(--accent) !important; outline-offset: 2px !important; }
.btns { gap: var(--space-2) !important; flex-wrap: wrap !important; }
.btns > button, .btns > .block, .btns > div { flex: 1 1 auto !important; min-width: 120px !important; }
.btns.two > button { min-width: 0 !important; }
.toolbar { gap: var(--space-2) !important; flex-wrap: wrap !important; align-items: flex-end !important; }
.toolbar > .block, .toolbar > div { flex: 1 1 220px !important; }
.toolbar > button { flex: 0 0 auto !important; min-width: 0 !important; }

/* line icons drawn with currentColor: they follow text colour in both themes */
.ic::before { content: ""; width: 18px; height: 18px; flex: 0 0 18px; background: currentColor;
  -webkit-mask: var(--ic) center / contain no-repeat; mask: var(--ic) center / contain no-repeat; }
.action.ic::before { width: 20px; height: 20px; flex-basis: 20px; }

/* ---------- choice chips: tone, style, intensity, gender ---------- */
.chips .wrap { gap: var(--space-2) !important; }
.chips label { min-height: var(--control-h); padding: 0 var(--space-4) !important; border-radius: 999px !important;
  border: 1.5px solid var(--line-strong) !important; background: var(--paper) !important; color: var(--ink) !important;
  font-size: var(--step-0) !important; font-weight: 700 !important; cursor: pointer; display: inline-flex !important;
  align-items: center; gap: 6px; box-shadow: none !important; }
.chips label span { color: inherit !important; }
.chips label:hover { border-color: var(--accent) !important; background: var(--accent-soft) !important; }
.chips label.selected, .chips label:has(input:checked) { background: var(--accent) !important;
  border-color: var(--accent) !important; color: var(--accent-ink) !important; }
.chips label.selected::before, .chips label:has(input:checked)::before { content: ""; width: 16px; height: 16px;
  background: currentColor; -webkit-mask: var(--ic) center / contain no-repeat; mask: var(--ic) center / contain no-repeat; }
.chips input[type=radio] { position: absolute; opacity: 0; pointer-events: none; }

/* ---------- pick lists: speakers, my voices ---------- */
.picklist .wrap { display: grid !important; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: var(--space-2) !important; }
.picklist label { min-height: var(--control-h); padding: var(--space-2) var(--space-3) !important;
  border-radius: var(--radius-s) !important; border: 1.5px solid var(--line-strong) !important;
  background: var(--paper) !important; color: var(--ink) !important; font-size: var(--step-0) !important;
  font-weight: 700 !important; cursor: pointer; display: flex !important; align-items: center; box-shadow: none !important; }
.picklist label span { color: var(--ink) !important; }
.picklist label:hover { border-color: var(--accent) !important; }
.picklist label.selected, .picklist label:has(input:checked) { border: 2px solid var(--accent) !important;
  background: var(--accent-soft) !important; box-shadow: inset 5px 0 0 var(--accent) !important; padding-left: var(--space-4) !important; }
.picklist input[type=radio] { position: absolute; opacity: 0; pointer-events: none; }

/* engine switch: two equal halves of one control */
.music-row { flex-wrap: wrap !important; gap: var(--gap, 10px) !important; }
.music-row > * { flex: 1 1 180px !important; min-width: 0 !important; }
.switch .wrap { display: grid !important; grid-template-columns: 1fr 1fr; gap: 0 !important;
  border: 1.5px solid var(--line-strong); border-radius: var(--radius-s); overflow: hidden; }
.switch label { justify-content: center; min-height: var(--control-h); border: 0 !important; border-radius: 0 !important;
  background: var(--paper) !important; color: var(--ink) !important; font-weight: 700 !important;
  font-size: var(--step-0) !important; box-shadow: none !important; cursor: pointer; }
.switch label span { color: inherit !important; }
.switch label + label { border-left: 1.5px solid var(--line-strong) !important; }
.switch label.selected, .switch label:has(input:checked) { background: var(--accent) !important; color: var(--accent-ink) !important; }
.switch input[type=radio] { position: absolute; opacity: 0; pointer-events: none; }

/* ---------- channel strip: the chosen voice's settings ---------- */
.voice-id { display: flex; align-items: baseline; justify-content: space-between; gap: var(--space-3); flex-wrap: wrap;
  margin-bottom: var(--space-3); }
.voice-id strong { font-size: var(--step-2); color: var(--ink); }
.voice-id span { color: var(--muted); }
.tag { display: inline-flex; align-items: center; padding: 2px 10px; border-radius: 999px; border: 1.5px solid var(--accent);
  color: var(--accent); font-weight: 700; font-size: 14px; margin-left: var(--space-2); }
.strip { display: grid; grid-template-columns: repeat(5, auto); gap: 1px; margin: 0;
  background: var(--line); border: 1.5px solid var(--line); border-radius: var(--radius-s); overflow: hidden; }
.strip > div { background: var(--paper-2); padding: var(--space-2) 10px; }
.strip dt { color: var(--muted); font-size: 14px; margin: 0 0 2px; }
.strip dd { margin: 0; font-weight: 700; color: var(--ink); font-size: var(--step-0); font-variant-numeric: tabular-nums;
 }
.alert { padding: var(--space-3) var(--space-4); border-radius: var(--radius-s); border: 1.5px solid var(--signal);
  background: var(--signal-soft); color: var(--ink); }

/* ---------- level meter: script length on a 10 minute scale ---------- */
.meter-top { display: flex; justify-content: space-between; align-items: baseline; gap: var(--space-3); flex-wrap: wrap;
  margin-bottom: var(--space-2); }
.meter-top .big { font-size: var(--step-2); font-weight: 700; color: var(--ink); font-variant-numeric: tabular-nums; }
.meter-top .big small { font-size: var(--step-0); color: var(--muted); font-weight: 400; margin-left: var(--space-2); }
.state { font-weight: 700; }
.state.ok { color: var(--lvl-ok); } .state.warn { color: var(--lvl-warn); } .state.over { color: var(--lvl-over); }
.state.idle { color: var(--muted); }
.meter { display: grid; grid-template-columns: repeat(20, 1fr); gap: 3px; }
.meter i { height: 14px; border-radius: 2px; background: var(--lvl-off); }
.meter i.on { background: var(--lvl-ok); }
.meter i.on.warn { background: var(--lvl-warn); }
.meter i.on.over { background: var(--lvl-over); }
.meter-scale { display: flex; justify-content: space-between; color: var(--muted); font-size: 14px; margin-top: 4px;
  font-variant-numeric: tabular-nums; }
.hint { margin-top: var(--space-3); padding: var(--space-3) var(--space-4); border-radius: var(--radius-s);
  background: var(--accent-soft); border: 1.5px solid var(--accent); color: var(--ink); line-height: 1.5; }

/* ---------- result ---------- */
.result-head { display: flex; align-items: center; gap: var(--space-3); flex-wrap: wrap; }
.result-head h2 { margin: 0; font-size: var(--step-1); color: var(--ink); }
.tally { width: 14px; height: 14px; border-radius: 50%; background: var(--lvl-ok); flex: 0 0 14px;
  box-shadow: 0 0 0 4px color-mix(in srgb, var(--lvl-ok) 25%, transparent); }
.tally.preview { background: var(--lvl-warn); box-shadow: 0 0 0 4px color-mix(in srgb, var(--lvl-warn) 25%, transparent); }
.tally.idle { background: var(--lvl-off); box-shadow: none; }
.result-meta { color: var(--muted); margin: var(--space-2) 0 0; line-height: 1.6; }
.result-meta b { color: var(--ink); }
.kbd { color: var(--muted); font-size: var(--step-0); margin: 0; }
.kbd kbd { font-family: inherit; font-size: 14px; border: 1.5px solid var(--line-strong); border-bottom-width: 3px;
  border-radius: 5px; padding: 0 6px; color: var(--ink); background: var(--paper-2); }
.confirm { align-items: center !important; gap: var(--space-2) !important; padding: var(--space-3) !important;
  border-radius: var(--radius-s) !important; background: var(--signal-soft) !important; border: 1.5px solid var(--signal) !important;
  flex-wrap: wrap !important; }
.confirm > .block, .confirm > div { flex: 1 1 200px !important; }
.confirm > button { flex: 0 0 auto !important; min-width: 120px !important; }
.confirm p { margin: 0; color: var(--ink); font-weight: 700; }

/* ---------- misc ---------- */
.lead { margin-top: var(--space-5); padding: var(--space-3) var(--space-4); border-left: 4px solid var(--accent);
  background: var(--paper); border-radius: 0 var(--radius-s) var(--radius-s) 0; color: var(--ink); line-height: 1.55; }
.figures { display: flex; gap: var(--space-6); flex-wrap: wrap; }
.figures div { display: flex; flex-direction: column; }
.figures strong { font-size: var(--step-2); color: var(--ink); font-variant-numeric: tabular-nums; }
.figures span { color: var(--muted); }
.guide-md { max-height: 680px; overflow-y: auto; padding-right: var(--space-2); }
.gradio-container .prose { font-size: var(--step-0) !important; color: var(--ink); }
.gradio-container .prose p, .gradio-container .prose li, .gradio-container .prose td { line-height: 1.6; }
.app-footer { display: flex; align-items: center; justify-content: center; gap: var(--space-2); color: var(--muted);
  padding: var(--space-6) 0 var(--space-4); }
.gradio-container table, .gradio-container th, .gradio-container td, .gradio-container table input { font-family: inherit !important; font-size: var(--step-0) !important; font-variant-numeric: tabular-nums; }

@media (max-width: 900px) {
  .gradio-container { padding: 0 var(--space-3) !important; }
  #topbar { flex-direction: column !important; align-items: stretch !important; }
  #topbar > * { width: 100% !important; max-width: 100% !important; flex: 1 1 auto !important; }
  #script textarea { min-height: 280px; }
  .tab-container { overflow-x: auto; max-width: 100%; }
  button[role=tab] { padding: var(--space-2) var(--space-3) !important; }
  #theme-btn { width: 100% !important; }
  .sheet { padding: var(--space-4) !important; }
  .strip { grid-template-columns: repeat(3, auto); }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
""" + _icon_css()

ON_LOAD_JS = r"""
() => {
  const saved = localStorage.getItem('vg-theme');
  const dark = saved ? saved === 'dark' : window.matchMedia('(prefers-color-scheme: dark)').matches;
  document.body.classList.toggle('dark', dark);
  document.documentElement.classList.toggle('dark', dark);
  document.documentElement.lang = 'en';
  if (!window.__vgKeys) {
    window.__vgKeys = true;
    document.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        const b = document.querySelector('#gen-btn'); if (b) { e.preventDefault(); b.click(); }
      }
    });
  }
}
"""

TOGGLE_THEME_JS = r"""
() => {
  const dark = !document.body.classList.contains('dark');
  document.body.classList.toggle('dark', dark);
  document.documentElement.classList.toggle('dark', dark);
  localStorage.setItem('vg-theme', dark ? 'dark' : 'light');
}
"""

INSERT_PAUSE_JS = r"""
(seconds) => {
  const ta = document.querySelector('#script textarea');
  if (!ta) return;
  const tag = ` [pause ${seconds || '1s'}] `;
  const s = ta.selectionStart ?? ta.value.length, e = ta.selectionEnd ?? ta.value.length;
  ta.value = ta.value.slice(0, s) + tag + ta.value.slice(e);
  ta.selectionStart = ta.selectionEnd = s + tag.length;
  ta.dispatchEvent(new Event('input', { bubbles: true }));
  ta.focus();
}
"""
