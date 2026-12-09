import streamlit as st
import plotly.graph_objects as go
from utils.news_fetcher import (
    FEEDS,
    TICKER_RULES,
    fetch_all_articles,
    fetch_fear_and_greed,
    fetch_futures_data,
)


@st.cache_data(ttl=600, show_spinner=False)
def get_cached_feed():
    return fetch_all_articles()


@st.cache_data(ttl=600, show_spinner=False)
def get_cached_fg():
    return fetch_fear_and_greed()


@st.cache_data(ttl=300, show_spinner=False)
def get_cached_futures():
    return fetch_futures_data()


def build_fear_greed_dial(score: float, rating: str, delta: float | None, dark_mode: bool = False) -> go.Figure:
    text_color = "#f1f5f9" if dark_mode else "#1f2421"
    sub_color = "#94a3b8" if dark_mode else "#4b5563"
    needle_color = "#f1f5f9" if dark_mode else "#0f172a"
    bar_color = "rgba(241, 245, 249, 0.85)" if dark_mode else "rgba(15, 23, 42, 0.85)"

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number+delta" if delta is not None else "gauge+number",
            value=score,
            domain={"x": [0.02, 0.98], "y": [0.0, 0.86]},
            number={"font": {"size": 17, "color": text_color}},
            delta={
                "reference": round(score - delta, 1),
                "increasing": {"color": "#22c55e"},
                "decreasing": {"color": "#ef4444"},
                "font": {"size": 9},
            }
            if delta is not None
            else None,
            title={
                "text": (
                    f"<b style='color:{text_color}'>CNN Fear & Greed</b>"
                    f"<span style='font-size:10px;color:{sub_color}'> · {rating}</span>"
                ),
                "font": {"size": 11, "color": text_color},
            },
            gauge={
                "axis": {
                    "range": [0, 100],
                    "tickmode": "array",
                    "tickvals": [0, 25, 45, 55, 75, 100],
                    "ticktext": ["0", "25", "45", "55", "75", "100"],
                    "tickwidth": 1,
                    "tickcolor": sub_color,
                    "tickfont": {"size": 7, "color": sub_color},
                },
                "bar": {"color": bar_color, "thickness": 0.2},
                "bgcolor": "rgba(0,0,0,0)",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 25], "color": "#ef4444"},
                    {"range": [25, 45], "color": "#f97316"},
                    {"range": [45, 55], "color": "#eab308"},
                    {"range": [55, 75], "color": "#84cc16"},
                    {"range": [75, 100], "color": "#22c55e"},
                ],
                "threshold": {
                    "line": {"color": needle_color, "width": 2.5},
                    "thickness": 0.85,
                    "value": score,
                },
            },
        )
    )
    fig.update_layout(
        height=96,
        margin=dict(l=4, r=4, t=30, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=text_color),
    )
    return fig


def build_candlestick_chart(df, label: str, name: str, dark_mode: bool = False) -> go.Figure:
    title_color = "#cbd5e1" if dark_mode else "#2d4f3e"
    tick_color = "#94a3b8" if dark_mode else "#4b5563"

    fig = go.Figure(
        data=[
            go.Candlestick(
                x=df.index,
                open=df["Open"],
                high=df["High"],
                low=df["Low"],
                close=df["Close"],
                increasing_line_color="#22c55e",
                decreasing_line_color="#ef4444",
                name=label,
            )
        ]
    )
    fig.update_layout(
        height=175,
        margin=dict(l=5, r=10, t=24, b=5),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis_rangeslider_visible=False,
        xaxis=dict(
            type="category",
            showticklabels=False,
            showgrid=False,
        ),
        yaxis=dict(
            side="right",
            showgrid=True,
            gridcolor="rgba(148, 163, 184, 0.2)",
            tickfont=dict(size=11, color=tick_color),
        ),
        title=dict(
            text=f"{label} — {name} (15m Intraday)",
            font=dict(size=12, color=title_color),
            x=0.01,
            y=0.95,
        ),
    )
    return fig


def main():
    dark_mode = st.session_state.get(
        "hub_settings", {}).get("dark_mode", False)

    # Inject Refresh button into the top-left global Settings Gear
    gear_slot = st.session_state.get("page_settings_slot")
    if gear_slot is not None:
        with gear_slot:
            st.divider()
            if st.button("🔄 Refresh Market Data", key="trade_gear_refresh_btn", use_container_width=True):
                get_cached_feed.clear()
                get_cached_fg.clear()
                get_cached_futures.clear()
                st.rerun()

    # Header row: Market & Futures Wire on left + wider, scaled-down CNN Fear & Greed dial beside it
    hdr_left, hdr_fg = st.columns([1.85, 1.65], vertical_alignment="bottom")
    with hdr_left:
        st.title("Market & Futures Wire")
        st.caption(
            "Popup-free headlines from MarketWatch, Yahoo Finance, FT & CME Group"
        )

    with hdr_fg:
        st.markdown('<div style="height: 0.45rem;"></div>', unsafe_allow_html=True)
        fg = get_cached_fg()
        if fg:
            dial_fig = build_fear_greed_dial(
                fg["score"],
                fg["rating"],
                fg["delta"],
                dark_mode=dark_mode,
            )
            st.plotly_chart(
                dial_fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )
        else:
            st.metric(label="CNN Fear & Greed", value="Unavailable")

    # Candlestick & Futures Ticker Box directly underneath header + dial
    futures_data = get_cached_futures()
    with st.container(border=True):
        if futures_data:
            metric_cols = st.columns(len(futures_data))
            for idx, (label, info) in enumerate(futures_data.items()):
                dec = info["decimals"]
                price_fmt = f"{info['price']:,.{dec}f}"
                delta_fmt = f"{info['pct_change']:+.2f}%"
                with metric_cols[idx]:
                    st.metric(
                        label=label,
                        value=price_fmt,
                        delta=delta_fmt,
                    )

            chart_choice = st.segmented_control(
                "Select Candlestick Chart",
                options=list(futures_data.keys()),
                default=list(futures_data.keys())[0],
                label_visibility="collapsed",
                key="trade_candle_choice",
            )
            if chart_choice and chart_choice in futures_data:
                selected_info = futures_data[chart_choice]
                candle_fig = build_candlestick_chart(
                    selected_info["candles"],
                    chart_choice,
                    selected_info["name"],
                    dark_mode=dark_mode,
                )
                st.plotly_chart(
                    candle_fig,
                    use_container_width=True,
                    config={"displayModeBar": False},
                )
        else:
            st.caption("Live futures quotes temporarily unavailable.")

    # Controls section relocated directly beneath the candlestick box
    ctrl_col, _ = st.columns([1.2, 3.8])
    with ctrl_col:
        with st.popover("⚙️ Controls", use_container_width=True):
            selected_outlets = st.multiselect(
                "Outlets",
                options=list(FEEDS.keys()),
                default=list(FEEDS.keys()),
                key="trade_outlets_select",
            )
            custom_keyword = st.text_input(
                "Extra Keyword / Acronym",
                placeholder="e.g. FOMC, CPI, COMEX",
                key="trade_keyword_input",
            ).strip()

            st.divider()
            st.subheader("Tracked Contracts")
            for sym, info in TICKER_RULES.items():
                st.markdown(f"**{sym}** — {info['label']}")

    st.divider()

    articles, errors = get_cached_feed()

    ticker_options = ["All News (Badges On)", "All Watchlist Matches"] + [
        f"{sym} ({info['label']})" for sym, info in TICKER_RULES.items()
    ]

    selected_filter = st.pills(
        "Filter by Contract / View Mode",
        options=ticker_options,
        default="All News (Badges On)",
        key="trade_ticker_pills",
    )

    filtered = [a for a in articles if a["outlet"] in selected_outlets]

    if selected_filter == "All Watchlist Matches":
        filtered = [a for a in filtered if a["tickers"]]
    elif selected_filter and selected_filter != "All News (Badges On)":
        target_sym = selected_filter.split(" ")[0]
        filtered = [a for a in filtered if target_sym in a["tickers"]]

    if custom_keyword:
        kw = custom_keyword.lower()
        filtered = [
            a for a in filtered
            if kw in a["title"].lower() or kw in a["summary"].lower()
        ]

    st.caption(f"Showing **{len(filtered)}** stories")

    if not filtered:
        st.info(
            "No headlines matched those filters right now. Try switching back to 'All News (Badges On)'."
        )
    else:
        for item in filtered:
            with st.container(border=True):
                badges = " ".join([f"`{t}`" for t in item["tickers"]])
                meta_line = f"**{item['outlet']}** · {item['published_str']}"
                if badges:
                    meta_line += f"  |  {badges}"
                st.markdown(meta_line)
                st.markdown(f"#### [{item['title']}]({item['link']})")
                if item["summary"]:
                    st.write(item["summary"])

    if errors:
        with st.expander("Feed connection notices"):
            for err in errors:
                st.caption(err)


main()
