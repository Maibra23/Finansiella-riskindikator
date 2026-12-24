"""CSS for the map page only. Injected by app/views/startsida.py, so it is gone on every other page."""

from __future__ import annotations

import streamlit as st

from src.config import COLORS

CSS = f"""
<style>
/* Full bleed stage: no sidebar, no page padding. The sidebar still runs (the year
   widget and the tests need it), it is only not shown on this page. */
[data-testid="stSidebar"], [data-testid="stExpandSidebarButton"] {{ display: none !important; }}
[data-testid="stMain"] .block-container {{ padding: 0 !important; margin: 0; width: 100%; max-width: none !important; background: {COLORS["slate"]}; }}
[data-testid="stMain"] .block-container > [data-testid="stVerticalBlock"],
[data-testid="stMain"] .block-container > div > [data-testid="stVerticalBlock"] {{ gap: 0; }}

/* Everything under the map is one white sheet. */
[data-testid="stMain"] .st-key-om_kri {{
  background: {COLORS["card_bg"]}; max-width: 1180px; margin: 0 auto 120px; padding: 40px 48px; border-radius: 2px;
}}

/* View switcher: native page links on a white panel, bottom left on the map. It lives
   inside the stage, so it scrolls away with the map and never covers the sheet below. */
.st-key-atlas_stage {{ position: relative; }}
.st-key-atlas_stage > [data-testid="stLayoutWrapper"]:has(.st-key-vyvaxlare) {{
  position: absolute; z-index: 5; left: 28px; bottom: 28px; width: 220px !important; height: auto;
}}
.st-key-vyvaxlare {{ background: {COLORS["card_bg"]}; border-radius: 2px; box-shadow: 0 8px 24px rgba(0,0,0,.4); }}
.st-key-vyvaxlare > div, .st-key-vyvaxlare [data-testid="stPageLink"], .st-key-vyvaxlare [data-testid="stPageLink"] * {{ width: 100% !important; box-sizing: border-box; }}
.st-key-vyvaxlare [data-testid="stElementContainer"] {{ margin: 0; }}
.st-key-vyvaxlare [data-testid="stPageLink"] a {{ padding: 8px 16px; border-radius: 0; margin: 0; }}
.st-key-vyvaxlare [data-testid="stPageLink"] p {{ color: {COLORS["primary"]}; font-weight: 600; font-size: 14px; }}
.st-key-vyvaxlare > div:first-child a {{ background: {COLORS["primary"]}; }}
.st-key-vyvaxlare > div:first-child p {{ color: {COLORS["on_slate"]}; }}
@media (max-width: 900px) {{
  .st-key-atlas_stage > [data-testid="stLayoutWrapper"]:has(.st-key-vyvaxlare) {{ position: static; width: calc(100% - 32px) !important; margin: 0 16px 24px; }}
  [data-testid="stMain"] .st-key-om_kri {{ padding: 24px 16px; margin-bottom: 40px; }}
}}
</style>
"""


def inject_atlas_css() -> None:
    st.html(CSS)
