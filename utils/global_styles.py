BASE_CSS = """
<style>
    :root, .stApp {
        color-scheme: __SCHEME__ !important;
        --primary-color: __BG_BANNER__ !important;
        --background-color: __BG_MAIN__ !important;
        --secondary-background-color: __BG_CONTAINER__ !important;
        --text-color: __TEXT_MAIN__ !important;

        --hub-bg-main: __BG_MAIN__;
        --hub-bg-banner: __BG_BANNER__;
        --hub-bg-banner-btn: __BG_BANNER_BTN__;
        --hub-bg-container: __BG_CONTAINER__;
        --hub-bg-card: __BG_CARD__;
        --hub-bg-input: __BG_INPUT__;
        --hub-border-main: __BORDER_MAIN__;
        --hub-border-accent: __BORDER_ACCENT__;
        --hub-border-card: __BORDER_CARD__;
        --hub-text-main: __TEXT_MAIN__;
        --hub-text-muted: __TEXT_MUTED__;
        --hub-text-banner: __TEXT_BANNER__;
        --hub-text-banner-sub: __TEXT_BANNER_SUB__;
        --hub-text-accent: __TEXT_ACCENT__;
        --hub-shadow: __SHADOW__;
    }

    .stApp {
        filter: brightness(__BRIGHTNESS__) !important;
        transition: filter 0.15s ease, background-color 0.2s ease !important;
    }

    html, body, .stApp, [data-testid="stAppViewContainer"], .stMainBlockContainer, .block-container {
        background-color: var(--hub-bg-main) !important;
        color: var(--hub-text-main) !important;
    }

    /* Top Header & Navigation Tabs */
    [data-testid="stHeader"] {
        background-color: var(--hub-bg-main) !important;
        color: var(--hub-text-main) !important;
        border-bottom: 1px solid var(--hub-border-main) !important;
    }
    [data-testid="stHeader"] a,
    [data-testid="stHeader"] span,
    [data-testid="stHeader"] p,
    [data-testid="stHeader"] button,
    [data-testid="stTopNavLink"],
    [data-testid="stTopNavLink"] span,
    [data-testid="stTopNavLink"] p {
        color: var(--hub-text-main) !important;
    }
    [data-testid="stTopNavLink"][aria-current="page"] {
        background-color: var(--hub-bg-banner) !important;
        border: 1px solid var(--hub-border-accent) !important;
        border-radius: 8px !important;
    }
    [data-testid="stTopNavLink"][aria-current="page"] span,
    [data-testid="stTopNavLink"][aria-current="page"] p {
        color: var(--hub-text-banner) !important;
        font-weight: 700 !important;
    }

    /* Global Headings, Captions & Labels */
    h1, h2, h3, h4, h5, h6,
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label {
        color: var(--hub-text-main) !important;
    }

    .stMainBlockContainer, .block-container {
        max-width: 100% !important;
        width: 100% !important;
        padding-top: calc(3.25rem + env(safe-area-inset-top, 0px)) !important;
        padding-bottom: 0.75rem !important;
        padding-left: 1.5rem;
        padding-right: 1.5rem;
    }
    hr {
        margin: 0.45rem 0 !important;
        border-color: var(--hub-border-main) !important;
    }
    iframe[height="0"] {
        display: none !important;
    }

    /* Global Expanders (Forest Green Banner Cards) */
    [data-testid="stExpander"], [data-testid="stExpander"] > details,
    [data-testid="stExpander"] summary, [data-testid="stExpander"] [data-testid="stExpanderDetails"] {
        background-color: var(--hub-bg-banner) !important;
        color: var(--hub-text-banner) !important;
    }
    [data-testid="stExpander"] {
        border: 1px solid var(--hub-border-accent) !important;
        border-radius: 10px !important;
        margin-bottom: 8px !important;
    }
    [data-testid="stExpander"] span, [data-testid="stExpander"] div,
    [data-testid="stExpander"] p, [data-testid="stExpander"] a, [data-testid="stExpander"] svg {
        color: var(--hub-text-banner) !important;
        fill: var(--hub-text-banner) !important;
    }

    /* Global Popovers & Buttons */
    [data-testid="stPopover"] button,
    [data-testid="stPopoverButton"] {
        background-color: var(--hub-bg-card) !important;
        color: var(--hub-text-accent) !important;
        border: 1px solid var(--hub-border-accent) !important;
        font-weight: 600 !important;
    }
    [data-testid="stPopover"] button span,
    [data-testid="stPopover"] button p,
    [data-testid="stPopover"] button div,
    [data-testid="stPopover"] button svg,
    [data-testid="stPopoverButton"] span,
    [data-testid="stPopoverButton"] p,
    [data-testid="stPopoverButton"] div,
    [data-testid="stPopoverButton"] svg {
        color: var(--hub-text-accent) !important;
        fill: var(--hub-text-accent) !important;
    }
    [data-testid="stPopover"] button:hover,
    [data-testid="stPopoverButton"]:hover {
        opacity: 0.88 !important;
        border-color: var(--hub-text-accent) !important;
    }
    [data-testid="stPopoverBody"] {
        background-color: var(--hub-bg-card) !important;
        color: var(--hub-text-main) !important;
        border: 1px solid var(--hub-border-accent) !important;
    }
    [data-testid="stBaseButton-primary"],
    [data-testid="stBaseButton-primaryFormSubmit"] {
        background-color: var(--hub-bg-banner) !important;
        border-color: var(--hub-border-accent) !important;
        color: var(--hub-text-banner) !important;
    }
    [data-testid="stBaseButton-primary"] p,
    [data-testid="stBaseButton-primary"] span,
    [data-testid="stBaseButton-primaryFormSubmit"] p,
    [data-testid="stBaseButton-primaryFormSubmit"] span {
        color: var(--hub-text-banner) !important;
    }
    [data-testid="stBaseButton-secondary"],
    [data-testid="stBaseButton-secondaryFormSubmit"] {
        background-color: var(--hub-bg-card) !important;
        border-color: var(--hub-border-main) !important;
        color: var(--hub-text-main) !important;
    }
    [data-testid="stBaseButton-secondary"] p,
    [data-testid="stBaseButton-secondary"] span {
        color: var(--hub-text-main) !important;
    }
    [data-testid="stBaseButton-secondary"]:hover,
    [data-testid="stBaseButton-secondaryFormSubmit"]:hover {
        border-color: var(--hub-border-accent) !important;
    }
    [data-testid="stBaseButton-secondaryFormSubmit"]:hover {
        background-color: #c94a4a !important;
        border-color: #c94a4a !important;
        color: #ffffff !important;
    }
    [data-testid="stBaseButton-secondaryFormSubmit"]:hover p,
    [data-testid="stBaseButton-secondaryFormSubmit"]:hover span {
        color: #ffffff !important;
    }

    /* Pills & Segmented Controls (Trading View) */
    [data-testid="stButtonGroup"] button {
        background-color: var(--hub-bg-card) !important;
        color: var(--hub-text-main) !important;
        border: 1px solid var(--hub-border-main) !important;
    }
    [data-testid="stButtonGroup"] button p,
    [data-testid="stButtonGroup"] button span {
        color: var(--hub-text-main) !important;
    }
    [data-testid="stButtonGroup"] button[aria-checked="true"],
    [data-testid="stButtonGroup"] button[aria-pressed="true"],
    [data-testid="stButtonGroup"] button[kind="pillsActive"] {
        background-color: var(--hub-bg-banner) !important;
        border-color: var(--hub-border-accent) !important;
        color: var(--hub-text-banner) !important;
    }
    [data-testid="stButtonGroup"] button[aria-checked="true"] p,
    [data-testid="stButtonGroup"] button[aria-checked="true"] span,
    [data-testid="stButtonGroup"] button[aria-pressed="true"] p,
    [data-testid="stButtonGroup"] button[aria-pressed="true"] span,
    [data-testid="stButtonGroup"] button[kind="pillsActive"] p,
    [data-testid="stButtonGroup"] button[kind="pillsActive"] span {
        color: var(--hub-text-banner) !important;
        font-weight: 700 !important;
    }

    /* Global Inputs & Dropdowns */
    [data-testid="stTextInput"] input {
        background-color: var(--hub-bg-input) !important;
        color: var(--hub-text-main) !important;
        -webkit-text-fill-color: var(--hub-text-main) !important;
        border: 1px solid var(--hub-border-accent) !important;
    }
    [data-testid="stTextInput"] input::placeholder {
        color: var(--hub-text-muted) !important;
        -webkit-text-fill-color: var(--hub-text-muted) !important;
        opacity: 1 !important;
    }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        background-color: var(--hub-bg-input) !important;
        color: var(--hub-text-main) !important;
        border: 1px solid var(--hub-border-accent) !important;
    }

    /* Global Bordered Containers (Peach in Light Mode / Charcoal in Dark Mode) */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: var(--hub-bg-container) !important;
        border: 1px solid var(--hub-border-card) !important;
        border-radius: 10px !important;
        padding: 12px 14px !important;
        box-shadow: var(--hub-shadow) !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] label,
    [data-testid="stVerticalBlockBorderWrapper"] p,
    [data-testid="stVerticalBlockBorderWrapper"] span,
    [data-testid="stVerticalBlockBorderWrapper"] div,
    [data-testid="stVerticalBlockBorderWrapper"] h4 {
        color: var(--hub-text-main) !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] a {
        color: var(--hub-text-accent) !important;
        font-weight: 700 !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] code {
        background-color: var(--hub-bg-card) !important;
        color: var(--hub-text-accent) !important;
        border: 1px solid var(--hub-border-accent) !important;
    }

    /* Global Metrics */
    [data-testid="stMetricValue"] {
        color: var(--hub-text-accent) !important;
    }
    [data-testid="stMetricLabel"] {
        color: var(--hub-text-main) !important;
    }

    /* Global Checkboxes */
    [data-testid="stCheckbox"] {
        padding: 0 !important;
        min-height: 1.5rem !important;
    }
    [data-testid="stCheckbox"] label > span,
    [data-testid="stCheckbox"] label > div:not(:has([data-testid="stMarkdownContainer"])):not([data-testid="stMarkdownContainer"]),
    [data-testid="stCheckbox"] [role="checkbox"] {
        background-color: var(--hub-bg-card) !important;
        border: 1.5px solid var(--hub-border-accent) !important;
        border-radius: 4px !important;
    }
    [data-testid="stCheckbox"] label:has(input:checked) > span,
    [data-testid="stCheckbox"] label:has(input:checked) > div:not(:has([data-testid="stMarkdownContainer"])):not([data-testid="stMarkdownContainer"]),
    [data-testid="stCheckbox"] [role="checkbox"][aria-checked="true"] {
        background-color: var(--hub-bg-banner) !important;
        border-color: var(--hub-border-accent) !important;
    }
    [data-testid="stCheckbox"] svg {
        color: #ffffff !important;
        fill: #ffffff !important;
    }
    [data-testid="stCheckbox"] p {
        font-size: 0.88rem !important;
        line-height: 1.25 !important;
        color: var(--hub-text-main) !important;
    }

    /* Compact Display Bar at top-right */
    .st-key-display_bar {
        margin-bottom: 4px !important;
    }

    @media (max-width: 640px) {
        .stMainBlockContainer, .block-container {
            padding-top: calc(3.2rem + env(safe-area-inset-top, 0px)) !important;
            padding-left: 0.65rem !important;
            padding-right: 0.65rem !important;
        }
    }
</style>
"""


def get_global_styles(dark_mode: bool = False, brightness: int = 100) -> str:
    if dark_mode:
        tokens = {
            "__SCHEME__": "dark",
            "__BG_MAIN__": "#0f1419",
            "__BG_BANNER__": "#1b3328",
            "__BG_BANNER_BTN__": "#264738",
            "__BG_CONTAINER__": "#182026",
            "__BG_CARD__": "#222b33",
            "__BG_INPUT__": "#1e262d",
            "__BORDER_MAIN__": "#2d3b45",
            "__BORDER_ACCENT__": "#528a6e",
            "__BORDER_CARD__": "#32414d",
            "__TEXT_MAIN__": "#f1f5f9",
            "__TEXT_MUTED__": "#94a3b8",
            "__TEXT_BANNER__": "#f4f9f4",
            "__TEXT_BANNER_SUB__": "#a8d5ba",
            "__TEXT_ACCENT__": "#81b29a",
            "__SHADOW__": "0 2px 8px rgba(0, 0, 0, 0.35)",
        }
    else:
        tokens = {
            "__SCHEME__": "light",
            "__BG_MAIN__": "#e8f1f8",
            "__BG_BANNER__": "#2d4f3e",
            "__BG_BANNER_BTN__": "#3d6b54",
            "__BG_CONTAINER__": "#ffe8d6",
            "__BG_CARD__": "#ffffff",
            "__BG_INPUT__": "#ffffff",
            "__BORDER_MAIN__": "#c8d9e6",
            "__BORDER_ACCENT__": "#81b29a",
            "__BORDER_CARD__": "#f0cbb0",
            "__TEXT_MAIN__": "#1f2421",
            "__TEXT_MUTED__": "#4b5563",
            "__TEXT_BANNER__": "#ffffff",
            "__TEXT_BANNER_SUB__": "#a8d5ba",
            "__TEXT_ACCENT__": "#2d4f3e",
            "__SHADOW__": "0 2px 6px rgba(24, 43, 33, 0.14)",
        }

    brightness_val = max(50, min(120, int(brightness))) / 100.0
    tokens["__BRIGHTNESS__"] = f"{brightness_val:.2f}"

    css = BASE_CSS
    for key, value in tokens.items():
        css = css.replace(key, value)
    return css
