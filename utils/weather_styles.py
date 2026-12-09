WEATHER_STYLES = """
<style>
    .top-header-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        width: 100%;
        gap: 16px;
        margin-bottom: 14px;
        flex-wrap: wrap;
    }
    .moon-badge-2x {
        display: inline-flex;
        align-items: center;
        gap: 16px;
        background-color: var(--hub-bg-banner);
        color: var(--hub-text-banner);
        border: 1px solid var(--hub-border-accent);
        border-left: 5px solid var(--hub-border-accent);
        border-radius: 14px;
        padding: 10px 20px;
        font-size: 1.4rem;
        line-height: 1.25;
        flex-shrink: 0;
        box-shadow: var(--hub-shadow);
    }
    .moon-badge-2x-icon {
        font-size: 2rem;
    }
    .app-title-right {
        flex: 1;
        margin: 0;
        padding: 0;
        font-family: 'Georgia', serif;
        font-size: 2.2rem;
        font-weight: 700;
        color: var(--hub-text-accent);
        line-height: 1.2;
        text-align: center;
    }
    .location-center {
        text-align: center;
        padding: 6px 16px 14px 16px;
    }
    .location-title {
        margin: 0;
        font-size: 1.6rem;
        font-weight: 700;
        color: var(--hub-text-accent);
        line-height: 1.2;
    }
    .location-cond {
        color: var(--hub-text-muted);
        font-size: 0.92rem;
        font-weight: 600;
        line-height: 1.25;
        margin-top: 3px;
    }
    .space-events-box {
        background-color: var(--hub-bg-container);
        border: 1px solid var(--hub-border-card);
        border-radius: 10px;
        padding: 8px 10px;
        height: 125px;
        display: flex;
        flex-direction: column;
        box-shadow: var(--hub-shadow);
    }
    .space-events-header {
        font-size: 0.85rem;
        font-weight: 700;
        color: var(--hub-text-accent);
        margin-bottom: 6px;
        padding-bottom: 3px;
        border-bottom: 2px solid var(--hub-border-accent);
        flex-shrink: 0;
    }
    .space-events-track {
        display: flex;
        flex-direction: row;
        gap: 8px;
        overflow-x: auto;
        overflow-y: hidden;
        padding-bottom: 3px;
        flex: 1;
    }
    .space-event-chip {
        flex: 0 0 115px;
        background-color: var(--hub-bg-card);
        border: 1px solid var(--hub-border-card);
        border-radius: 7px;
        padding: 5px 6px;
        text-align: center;
    }
    .space-event-icon {
        font-size: 1.05rem;
        line-height: 1.1;
        margin-bottom: 2px;
    }
    .space-event-title {
        font-weight: 700;
        font-size: 0.7rem;
        color: var(--hub-text-accent);
        line-height: 1.15;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .space-event-meta {
        color: var(--hub-text-muted);
        font-size: 0.66rem;
        line-height: 1.15;
        margin-top: 2px;
    }
    .sign-body {
        display: flex;
        align-items: center;
        gap: 10px;
        flex: 1;
        overflow: hidden;
    }
    .sign-hand-icon {
        font-size: 1.85rem;
        line-height: 1;
        flex-shrink: 0;
    }
    .sign-word {
        font-weight: 700;
        font-size: 0.86rem;
        color: var(--hub-text-accent);
        line-height: 1.2;
    }
    .sign-meaning {
        color: var(--hub-text-main);
        font-size: 0.73rem;
        line-height: 1.2;
        margin-top: 2px;
    }
    .forecast-card {
        background-color: var(--hub-bg-card);
        border: 1px solid var(--hub-border-card);
        border-top: 4px solid var(--hub-bg-banner);
        border-radius: 10px;
        padding: 12px 10px;
        text-align: center;
        box-shadow: var(--hub-shadow);
    }
    .forecast-day {
        font-weight: 700;
        font-size: 0.92rem;
        color: var(--hub-text-accent);
        margin-bottom: 4px;
    }
    .forecast-icon {
        font-size: 1.6rem;
        margin: 4px 0;
    }
    .forecast-cond {
        font-size: 0.78rem;
        color: var(--hub-text-muted);
        min-height: 2.2em;
    }
    .forecast-temps {
        font-size: 0.94rem;
        font-weight: 700;
        color: var(--hub-text-main);
        margin-top: 6px;
    }
    .forecast-rain {
        font-size: 0.78rem;
        font-weight: 600;
        color: #60a5fa;
        margin-top: 4px;
    }
    .forecast-moon-divider {
        border-top: 1px solid var(--hub-border-main);
        margin: 8px 0 6px 0;
        padding-top: 6px;
        font-size: 0.76rem;
        color: var(--hub-text-muted);
        font-weight: 600;
    }
    .forecast-moon-icon {
        font-size: 1.15rem;
        display: block;
        margin-bottom: 2px;
    }
</style>
"""
