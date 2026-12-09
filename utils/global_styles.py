/* Mobile Responsiveness Overrides */
@media (max-width: 768px) {
    /* Reduce excessive default Streamlit top/side padding */
    .block-container {
        padding-top: 1.25rem !important;
        padding-bottom: 1rem !important;
        padding-left: 0.75rem !important;
        padding-right: 0.75rem !important;
        max-width: 100% !important;
    }

    /* Scale down banner titles and headers so they don't wrap awkwardly */
    h1 {
        font-size: 1.5rem !important;
        line-height: 1.2 !important;
    }
    h2 {
        font-size: 1.25rem !important;
    }
    h3 {
        font-size: 1.1rem !important;
    }

    /* Prevent horizontal scrollbars from fixed-width containers or tables */
    [data-testid="stHorizontalBlock"] {
        gap: 0.5rem !important;
    }
    
    /* Make buttons compact and touch-friendly without overflowing */
    .stButton > button {
        padding: 0.35rem 0.6rem !important;
        font-size: 0.85rem !important;
        min-height: 36px !important;
    }
}
