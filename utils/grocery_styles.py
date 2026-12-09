STYLES = """
<style>
    /* Top notepad */
    .st-key-notepad_box {
        background-color: var(--hub-bg-banner) !important;
        color: var(--hub-text-banner) !important;
        border: 1px solid var(--hub-border-accent) !important;
        border-left: 5px solid var(--hub-border-accent) !important;
        border-radius: 10px !important;
        padding: 12px 16px !important;
        margin: 0.15rem 0 8px !important;
        max-height: 28vh !important;
        overflow-y: auto !important;
        box-shadow: var(--hub-shadow) !important;
    }
    .st-key-notepad_box label,
    .st-key-notepad_box p,
    .st-key-notepad_box span,
    .st-key-notepad_box div {
        color: var(--hub-text-banner) !important;
    }
    .notepad-title {
        font-family: 'Georgia', serif;
        font-size: 1.25rem;
        font-weight: bold;
        color: var(--hub-text-banner) !important;
        border-bottom: 2px solid var(--hub-border-accent);
        padding-bottom: 4px;
        margin-bottom: 8px;
    }
    .notepad-cat-title {
        font-family: 'Georgia', serif;
        font-size: 0.95rem;
        font-weight: bold;
        color: var(--hub-text-banner-sub) !important;
        border-bottom: 1px solid var(--hub-border-accent);
        padding-bottom: 2px;
        margin-bottom: 4px;
    }
    .notepad-line {
        font-family: 'Courier New', monospace;
        font-size: 0.94rem;
        color: var(--hub-text-banner) !important;
        padding: 2px 0;
        border-bottom: 1px dashed var(--hub-border-accent);
        word-wrap: break-word;
    }
    .st-key-notepad_box [data-testid="stHorizontalBlock"]:has(button):not(:has(.notepad-cat-title)) [data-testid="stColumn"] {
        align-self: center !important;
    }
    .st-key-notepad_box [data-testid="stBaseButton-secondary"],
    .st-key-notepad_box button {
        background-color: var(--hub-bg-banner-btn) !important;
        color: #ffffff !important;
        border: 1px solid var(--hub-border-accent) !important;
        border-radius: 6px !important;
        padding: 0 6px !important;
        min-height: 1.45rem !important;
        height: 1.45rem !important;
        line-height: 1 !important;
        font-size: 0.78rem !important;
    }
    .st-key-notepad_box [data-testid="stBaseButton-secondary"]:hover,
    .st-key-notepad_box button:hover {
        background-color: #c94a4a !important;
        border-color: #e07a5f !important;
        color: #ffffff !important;
    }

    /* Catalog container & top-aligned category columns */
    .st-key-catalog_box {
        height: clamp(220px, 42vh, 460px) !important;
        max-height: 44vh !important;
        overflow-y: auto !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stHorizontalBlock"] {
        align-items: flex-start !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stColumn"] {
        align-self: flex-start !important;
        justify-content: flex-start !important;
    }

    /* Item cards */
    [data-testid="stHorizontalBlock"]:has([data-testid="stCheckbox"]):not(:has([data-testid="stMarkdownContainer"])) {
        background-color: var(--hub-bg-card) !important;
        border: 1px solid var(--hub-border-card) !important;
        border-radius: 7px !important;
        padding: 2px 6px !important;
        margin-bottom: 0.2rem !important;
        align-items: center !important;
        justify-content: space-between !important;
    }
    [data-testid="stHorizontalBlock"]:has([data-testid="stCheckbox"]):not(:has([data-testid="stMarkdownContainer"])) [data-testid="stColumn"] {
        background-color: transparent !important;
        align-self: center !important;
    }
    [data-testid="stCheckbox"] label, [data-testid="stCheckbox"] p, [data-testid="stCheckbox"] span {
        white-space: nowrap !important;
    }

    /* Quantity box */
    [data-testid="stNumberInput"],
    [data-testid="stNumberInputContainer"] {
        width: 2.4rem !important;
        min-width: 2.4rem !important;
        max-width: 2.4rem !important;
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
        min-height: 1.5rem !important;
        padding: 0 2px !important;
        text-align: center !important;
    }
    [data-testid="stNumberInputStepDown"],
    [data-testid="stNumberInputStepUp"] {
        display: none !important;
    }

    @media (max-width: 640px) {
        .st-key-notepad_box {
            padding: 10px 12px !important;
            max-height: 25vh !important;
        }
        .st-key-catalog_box {
            height: clamp(200px, 38vh, 360px) !important;
            max-height: 38vh !important;
        }
        .notepad-title { font-size: 1.15rem; }
        .notepad-line { font-size: 0.9rem; }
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
        const outerRow = catalogBox.querySelector('[data-testid="stHorizontalBlock"]');
        if (!outerRow) return;

        const catCols = Array.from(outerRow.querySelectorAll(':scope > [data-testid="stColumn"]'));
        catCols.forEach(col => {
            const vBlock = col.querySelector('[data-testid="stVerticalBlock"]');
            if (!vBlock) return;

            const groups = [];
            let current = null;
            Array.from(vBlock.children).forEach(child => {
                const strong = child.querySelector('strong');
                if (strong && !child.querySelector('[data-testid="stCheckbox"]')) {
                    current = {
                        header: child,
                        catName: strong.innerText.trim().toLowerCase(),
                        items: []
                    };
                    groups.push(current);
                } else if (current && child.querySelector('[data-testid="stCheckbox"]')) {
                    current.items.push(child);
                }
            });

            let colHasVisible = false;
            groups.forEach(group => {
                const catMatches = !q || group.catName.includes(q);
                let visibleCount = 0;
                group.items.forEach(itemEl => {
                    const chk = itemEl.querySelector('[data-testid="stCheckbox"]');
                    const itemName = (chk ? chk.innerText : '').trim().toLowerCase();
                    const show = catMatches || itemName.includes(q);
                    itemEl.style.display = show ? '' : 'none';
                    if (show) visibleCount++;
                });
                const showGroup = visibleCount > 0;
                group.header.style.display = showGroup ? '' : 'none';
                if (showGroup) colHasVisible = true;
            });

            col.style.display = colHasVisible ? '' : 'none';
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
