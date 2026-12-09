STYLES = """
<style>
    /* Top To-Do Box */
    .st-key-todo_box {
        background-color: var(--hub-bg-banner) !important;
        color: var(--hub-text-banner) !important;
        border: 1px solid var(--hub-border-accent) !important;
        border-left: 5px solid var(--hub-border-accent) !important;
        border-radius: 10px !important;
        padding: 10px 16px !important;
        margin: 0.1rem 0 6px !important;
        max-height: 24vh !important;
        overflow-y: auto !important;
        box-shadow: var(--hub-shadow) !important;
    }
    .st-key-todo_box label,
    .st-key-todo_box p,
    .st-key-todo_box span,
    .st-key-todo_box div {
        color: var(--hub-text-banner) !important;
    }
    .todo-title {
        font-family: 'Georgia', serif;
        font-size: 1.2rem;
        font-weight: bold;
        color: var(--hub-text-banner) !important;
        border-bottom: 2px solid var(--hub-border-accent);
        padding-bottom: 4px;
        margin-bottom: 6px;
        text-align: center;
    }
    .todo-col-title {
        font-family: 'Georgia', serif;
        font-size: 1rem;
        font-weight: bold;
        color: var(--hub-text-banner-sub) !important;
        border-bottom: 1px solid var(--hub-border-accent);
        padding-bottom: 3px;
        margin-bottom: 5px;
    }
    .todo-line {
        font-family: 'Courier New', monospace;
        font-size: 0.92rem;
        color: var(--hub-text-banner) !important;
        padding: 2px 0;
        border-bottom: 1px dashed var(--hub-border-accent);
        word-wrap: break-word;
    }
    .st-key-todo_box [data-testid="stHorizontalBlock"]:has(button):not(:has(.todo-col-title)) [data-testid="stColumn"] {
        align-self: center !important;
    }
    .st-key-todo_box [data-testid="stBaseButton-secondary"],
    .st-key-todo_box button {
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
    .st-key-todo_box [data-testid="stBaseButton-secondary"]:hover,
    .st-key-todo_box button:hover {
        background-color: #c94a4a !important;
        border-color: #e07a5f !important;
        color: #ffffff !important;
    }

    /* Centered Clear List button below To-Do box */
    .st-key-clear_todo_btn {
        margin-bottom: 4px !important;
    }
    .st-key-clear_todo_btn button {
        background-color: var(--hub-bg-banner) !important;
        color: #ffffff !important;
        border: 1px solid var(--hub-border-accent) !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    .st-key-clear_todo_btn button:hover {
        background-color: #c94a4a !important;
        border-color: #e07a5f !important;
        color: #ffffff !important;
    }

    /* Expander action buttons */
    [data-testid="stExpander"] .st-key-gcal_actions button,
    [data-testid="stExpander"] .st-key-gcal_show_all_wrap button {
        background-color: var(--hub-bg-card) !important;
        color: var(--hub-text-accent) !important;
        border: 1px solid var(--hub-border-accent) !important;
        font-weight: 600 !important;
    }
    [data-testid="stExpander"] .st-key-gcal_actions button span,
    [data-testid="stExpander"] .st-key-gcal_actions button p,
    [data-testid="stExpander"] .st-key-gcal_actions button div,
    [data-testid="stExpander"] .st-key-gcal_show_all_wrap button span,
    [data-testid="stExpander"] .st-key-gcal_show_all_wrap button p,
    [data-testid="stExpander"] .st-key-gcal_show_all_wrap button div {
        color: var(--hub-text-accent) !important;
        fill: var(--hub-text-accent) !important;
    }

    /* Interactive Mini Calendar inside Expander */
    [data-testid="stExpander"] .st-key-cal_grid {
        max-width: 340px !important;
        background-color: var(--hub-bg-card) !important;
        border: 1.5px solid var(--hub-border-accent) !important;
        border-radius: 10px !important;
        padding: 8px 10px !important;
        box-shadow: var(--hub-shadow) !important;
    }
    [data-testid="stExpander"] .st-key-cal_grid .cal-month-title {
        text-align: center;
        font-family: 'Georgia', serif;
        font-weight: 700;
        font-size: 1.05rem;
        color: var(--hub-text-accent) !important;
        padding-top: 2px;
        white-space: nowrap;
    }
    [data-testid="stExpander"] .st-key-cal_grid .cal-dow {
        text-align: center;
        font-size: 0.82rem;
        font-weight: 700;
        color: var(--hub-text-muted) !important;
        padding-bottom: 2px;
    }
    .sched-empty-center {
        text-align: center;
        color: var(--hub-text-banner-sub) !important;
        font-size: 0.94rem;
        padding: 0 0 0.7rem 0;
    }
    [data-testid="stExpander"] .st-key-cal_grid [data-testid="stVerticalBlock"] {
        gap: 0.18rem !important;
    }
    [data-testid="stExpander"] .st-key-cal_grid [data-testid="stHorizontalBlock"] {
        gap: 0.22rem !important;
    }
    [data-testid="stExpander"] .st-key-gcal_actions {
        max-width: 340px !important;
        margin-top: 5px !important;
    }
    [data-testid="stExpander"] .st-key-gcal_actions button {
        min-height: 1.75rem !important;
        height: 1.75rem !important;
        padding: 0 6px !important;
        font-size: 0.82rem !important;
    }
    [data-testid="stExpander"] .st-key-cal_grid button[data-testid="stBaseButton-secondary"],
    [data-testid="stExpander"] .st-key-cal_grid button[kind="secondary"] {
        background-color: var(--hub-bg-input) !important;
        color: var(--hub-text-main) !important;
        border: 1px solid var(--hub-border-accent) !important;
        border-radius: 5px !important;
        padding: 0 2px !important;
        min-height: 1.6rem !important;
        height: 1.6rem !important;
        line-height: 1 !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
    }
    [data-testid="stExpander"] .st-key-cal_grid button[data-testid="stBaseButton-secondary"] p,
    [data-testid="stExpander"] .st-key-cal_grid button[data-testid="stBaseButton-secondary"] span,
    [data-testid="stExpander"] .st-key-cal_grid button[kind="secondary"] p,
    [data-testid="stExpander"] .st-key-cal_grid button[kind="secondary"] span {
        color: var(--hub-text-main) !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
    }
    [data-testid="stExpander"] .st-key-cal_grid button[data-testid="stBaseButton-primary"],
    [data-testid="stExpander"] .st-key-cal_grid button[kind="primary"] {
        background-color: var(--hub-bg-banner) !important;
        color: #ffffff !important;
        border: 1.5px solid var(--hub-border-accent) !important;
        border-radius: 5px !important;
        padding: 0 2px !important;
        min-height: 1.6rem !important;
        height: 1.6rem !important;
        line-height: 1 !important;
        font-size: 0.85rem !important;
        font-weight: 700 !important;
    }
    [data-testid="stExpander"] .st-key-cal_grid button[data-testid="stBaseButton-primary"] p,
    [data-testid="stExpander"] .st-key-cal_grid button[data-testid="stBaseButton-primary"] span,
    [data-testid="stExpander"] .st-key-cal_grid button[kind="primary"] p,
    [data-testid="stExpander"] .st-key-cal_grid button[kind="primary"] span {
        color: #ffffff !important;
        font-size: 0.85rem !important;
        font-weight: 700 !important;
    }

    /* Scheduled event list container & badges */
    [data-testid="stExpander"] .st-key-sched_list_box {
        max-height: 195px !important;
        overflow-y: auto !important;
        padding-right: 4px !important;
        margin-bottom: 6px !important;
    }
    [data-testid="stExpander"] .st-key-sched_list_box [data-testid="stVerticalBlock"] {
        gap: 0.25rem !important;
    }
    [data-testid="stExpander"] .st-key-sched_list_box button {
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
    [data-testid="stExpander"] .st-key-sched_list_box button:hover {
        background-color: #c94a4a !important;
        border-color: #e07a5f !important;
    }
    .sched-row {
        font-size: 0.9rem;
        padding: 3px 0;
        border-bottom: 1px dashed var(--hub-border-accent);
        color: var(--hub-text-banner) !important;
    }
    [data-testid="stExpander"] .sched-badge,
    [data-testid="stExpander"] .sched-badge-gcal {
        display: inline-block;
        background-color: var(--hub-bg-card) !important;
        color: var(--hub-text-main) !important;
        border: 1px solid var(--hub-border-accent) !important;
        font-weight: 700;
        font-size: 0.76rem;
        padding: 1px 8px;
        border-radius: 999px;
        margin-right: 6px;
    }

    /* Bottom task catalog */
    .st-key-catalog_box {
        background-color: var(--hub-bg-container) !important;
        border: 1px solid var(--hub-border-card) !important;
        border-radius: 10px !important;
        padding: 12px 14px !important;
        margin-top: 2px !important;
        box-shadow: var(--hub-shadow) !important;
    }
    .st-key-catalog_box > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] {
        align-items: flex-start !important;
    }
    .st-key-catalog_box > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        align-self: flex-start !important;
    }
    .category-header {
        font-size: 1.02rem;
        font-weight: 700;
        color: var(--hub-text-accent);
        border-bottom: 2px solid var(--hub-border-accent);
        padding-bottom: 3px;
        margin-top: 2px;
        margin-bottom: 6px;
    }
</style>
"""

LIVE_FILTER_JS = """
<script>
(function() {
    const doc = window.parent.document;
    function applyFilter(query) {
        const q = (query || "").trim().toLowerCase();

        const schedRows = doc.querySelectorAll('.sched-item-row');
        schedRows.forEach(row => {
            const txt = (row.innerText || "").toLowerCase();
            row.style.display = (!q || txt.includes(q)) ? "" : "none";
        });

        const catalogBox = doc.querySelector('.st-key-catalog_box');
        if (!catalogBox) return;
        const catCols = catalogBox.querySelectorAll(':scope > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]');
        catCols.forEach(col => {
            const header = col.querySelector('.category-header');
            const catName = header ? (header.innerText || "").toLowerCase() : "";
            const catMatch = q && catName.includes(q);
            const items = col.querySelectorAll('[data-testid="stCheckbox"]');
            let anyVisible = false;
            items.forEach(item => {
                const label = (item.innerText || "").toLowerCase();
                const show = !q || catMatch || label.includes(q);
                item.style.display = show ? "" : "none";
                if (show) anyVisible = true;
            });
            col.style.display = anyVisible ? "" : "none";
        });
    }

    function bindInput() {
        const input = doc.querySelector('input[aria-label="Search Tasks"]');
        if (!input) return;
        if (!input.dataset.liveBound) {
            input.dataset.liveBound = "1";
            input.addEventListener("input", function() {
                applyFilter(this.value);
            });
        }
        applyFilter(input.value);
    }

    bindInput();
    setTimeout(bindInput, 150);
})();
</script>
"""
