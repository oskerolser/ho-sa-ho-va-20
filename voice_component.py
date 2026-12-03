from pathlib import Path
import streamlit as st

HTML='''<div class="voice"><button type="button" class="mic">🎙️ Lytt til kast</button><button type="button" class="cancel" hidden>Avbryt</button><div class="status" role="status" aria-live="polite"></div></div>'''
CSS='''button {font:inherit;color:var(--st-text-color);background:var(--st-secondary-background-color);border:1px solid var(--st-border-color,#888);padding:.65rem 1rem;border-radius:.5rem;cursor:pointer} button:disabled{opacity:.5;cursor:default} .status{font-size:.85rem;margin-top:.35rem} .voice{padding:.25rem 0} .cancel{margin-left:.5rem}'''
component=st.components.v2.component('ho20_voice',html=HTML,css=CSS,js=Path(__file__).with_name('voice_frontend.js').read_text(encoding='utf-8'))
