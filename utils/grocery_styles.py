STYLES = """
<style>
    /* Minimalist Top Notepad */
    .st-key-notepad_box {
        background-color: var(--hub-bg-banner) !important;
        color: var(--hub-text-banner) !important;
        border: 1px solid var(--hub-border-accent) !important;
        border-left: 5px solid var(--hub-border-accent) !important;
        border-radius: 12px !important;
        padding: 14px 16px !important;
        margin: 0.2rem 0 10px !important;
        box-shadow: var(--hub-shadow) !important;
    }
    .st-key-notepad_box label,
    .st-key-notepad_box p,
    .st-key-notepad_box span,
    .st-key-notepad_box div {
        color: var(--hub-text-banner) !important;
    }
    .notepad-header-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-bottom: 2px solid var(--hub-border-accent);
        padding-bottom: 6px;
        margin-bottom: 10px;
    }
    .notepad-title {
        font-family: 'Georgia', serif;
        font-size: 1.22rem;
        font-weight: 700;
        color: var(--hub-text-banner) !important;
    }
    .notepad-count-pill {
        background-color: var(--hub-bg-card) !important;
        color: var(--hub-text-accent) !important;
        border: 1px solid var(--hub-border-accent) !important;
        border-radius: 999px;
        padding: 2px 10px;
        font-size: 0.78rem;
        font-weight: 700;
    }

    /* Collapsible section expanders inside Notepad & Catalog */
    .st-key-notepad_box [data-testid="stExpander"] {
        background-color: rgba(0, 0, 0, 0.14) !important;
        border: 1px solid var(--hub-border-accent) !important;
        border-radius: 9px !important;
        margin-bottom: 6px !important;
    }
    .st-key-notepad_box [data-testid="stExpander"] summary {
        padding: 4px 10px !important;
        min-height: 2.05rem !important;
    }
    .st-key-catalog_box [data-testid="stExpander"] {
        background-color: var(--hub-bg-card) !important;
        border: 1px solid var(--hub-border-accent) !important;
        border-radius: 9px !important;
        margin-bottom: 6px !important;
    }
    .st-key-catalog_box [data-testid="stExpander"] summary {
        padding: 5px 10px !important;
        min-height: 2.15rem !important;
        font-weight: 700 !important;
    }

    /* KitchenOwl-inspired active item tiles */
    .shop-tile-card {
        background-color: var(--hub-bg-card) !important;
        border: 1px solid var(--hub-border-accent) !important;
        border-radius: 10px;
        padding: 6px 10px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        min-height: 2.35rem;
    }
    .shop-tile-left {
        display: flex;
        align-items: center;
        gap: 7px;
        overflow: hidden;
    }
    .shop-tile-icon {
        font-size: 1.15rem;
        line-height: 1;
        flex-shrink: 0;
    }
    .shop-tile-name {
        font-size: 0.92rem;
        font-weight: 600;
        color: var(--hub-text-main) !important;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .shop-tile-meta {
        display: flex;
        align-items: center;
        gap: 5px;
        flex-shrink: 0;
    }
    .shop-tile-store {
        font-size: 0.7rem;
        padding: 1px 6px;
        border-radius: 999px;
        background-color: var(--hub-bg-input) !important;
        color: var(--hub-text-muted) !important;
        border: 1px solid var(--hub-border-card) !important;
    }
    .shop-tile-qty {
        font-size: 0.78rem;
        font-weight: 700;
        padding: 1px 7px;
        border-radius: 999px;
        background-color: var(--hub-bg-banner) !important;
        color: #ffffff !important;
        border: 1px solid var(--hub-border-accent) !important;
    }

    .st-key-notepad_box [data-testid="stBaseButton-secondary"],
    .st-key-notepad_box button {
        background-color: var(--hub-bg-banner-btn) !important;
        color: #ffffff !important;
        border: 1px solid var(--hub-border-accent) !important;
        border-radius: 8px !important;
        padding: 0 6px !important;
        min-height: 2.15rem !important;
        height: 2.15rem !important;
        line-height: 1 !important;
        font-size: 0.85rem !important;
    }
    .st-key-notepad_box [data-testid="stBaseButton-secondary"]:hover,
    .st-key-notepad_box button:hover {
        background-color: #2e8b57 !important;
        border-color: #66cdaa !important;
        color: #ffffff !important;
    }

    /* Catalog container & clean responsive cards */
    .st-key-catalog_box {
        max-height: 55vh !important;
        overflow-y: auto !important;
        border-radius: 12px !important;
        padding: 10px 12px !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stHorizontalBlock"] {
        align-items: flex-start !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stColumn"] {
        align-self: flex-start !important;
        justify-content: flex-start !important;
    }

    /* Catalog item rows */
    [data-testid="stHorizontalBlock"]:has([data-testid="stCheckbox"]):not(:has([data-testid="stMarkdownContainer"])) {
        background-color: var(--hub-bg-input) !important;
        border: 1px solid var(--hub-border-card) !important;
        border-radius: 8px !important;
        padding: 3px 8px !important;
        margin-bottom: 0.25rem !important;
        align-items: center !important;
        justify-content: space-between !important;
    }
    [data-testid="stHorizontalBlock"]:has([data-testid="stCheckbox"]):not(:has([data-testid="stMarkdownContainer"])) [data-testid="stColumn"] {
        background-color: transparent !important;
        align-self: center !important;
    }
    [data-testid="stCheckbox"] label, [data-testid="stCheckbox"] p, [data-testid="stCheckbox"] span {
        white-space: nowrap !important;
        font-size: 0.9rem !important;
    }

    /* Quantity box */
    [data-testid="stNumberInput"],
    [data-testid="stNumberInputContainer"] {
        width: 2.3rem !important;
        min-width: 2.3rem !important;
        max-width: 2.3rem !important;
    }
    [data-testid="stNumberInputContainer"],
    [data-testid="stNumberInput"] [data-baseweb="input"],
    [data-testid="stNumberInput"] [data-baseweb="base-input"] {
        background-color: var(--hub-bg-input) !important;
        border-color: var(--hub-border-accent) !important;
    }
    [data-testid="stNumberInput"] input {
        background-color: var(--hub-bg-input) !important;
        color: var(--hub-text-main) !important;
        -webkit-text-fill-color: var(--hub-text-main) !important;
        border-color: var(--hub-border-accent) !important;
        min-height: 1.45rem !important;
        padding: 0 2px !important;
        text-align: center !important;
    }
    [data-testid="stNumberInputStepDown"],
    [data-testid="stNumberInputStepUp"] {
        display: none !important;
    }

    @media (max-width: 768px) {
        .st-key-notepad_box {
            padding: 10px 12px !important;
        }
        .shop-tile-store {
            display: none !important;
        }
        [data-testid="stCheckbox"] label, [data-testid="stCheckbox"] p, [data-testid="stCheckbox"] span {
            white-space: normal !important;
        }
    }
</style>
"""

LIVE_FILTER_JS = """
<script>
(function() {
    const doc = window.parent.document;

    function applyFilter() {
        const input = doc.querySelector('input[aria-label="Search Groceries"]');
        const catalogBox = doc.querySelector('.st-key-catalog_box');
        if (!input || !catalogBox) return;

        const q = input.value.trim().toLowerCase();
        const expanders = Array.from(catalogBox.querySelectorAll('[data-testid="stExpander"]'));

        expanders.forEach(exp => {
            const summary = exp.querySelector('summary');
            const catName = summary ? summary.innerText.trim().toLowerCase() : '';
            const catMatches = !q || catName.includes(q);
            const details = exp.querySelector('details');

            const itemRows = Array.from(exp.querySelectorAll('[data-testid="stHorizontalBlock"]:has([data-testid="stCheckbox"])'));
            let visibleCount = 0;

            itemRows.forEach(row => {
                const chk = row.querySelector('[data-testid="stCheckbox"]');
                const itemName = (chk ? chk.innerText : '').trim().toLowerCase();
                const show = catMatches || itemName.includes(q);
                row.style.display = show ? '' : 'none';
                if (show) visibleCount++;
            });

            const showExp = visibleCount > 0;
            exp.style.display = showExp ? '' : 'none';

            // Auto-expand matching sections when actively searching
            if (details && q && showExp) {
                details.open = true;
            }
        });
    }

    function bindInput() {
        const input = doc.querySelector('input[aria-label="Search Groceries"]');
        if (input && !input.dataset.liveFilterBound) {
            input.dataset.liveFilterBound = 'true';
            input.addEventListener('input', applyFilter);
        }
        applyFilter();
    }

    bindInput();
    setTimeout(bindInput, 150);
})();
</script>
"""
