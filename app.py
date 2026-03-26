import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

TICKERS = {
    "애플 (AAPL)": "AAPL",
    "테슬라 (TSLA)": "TSLA",
    "마이크로소프트 (MSFT)": "MSFT",
    "엔비디아 (NVDA)": "NVDA",
}

st.set_page_config(page_title="미국 빅테크 주가 대시보드", page_icon="📊", layout="wide")


@st.cache_data(show_spinner=False)
def load_price_data(ticker: str, period: str, interval: str) -> pd.DataFrame:
    df = yf.download(
        ticker,
        period=period,
        interval=interval,
        auto_adjust=False,
        progress=False,
    )
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.reset_index()
    df.columns = [str(col).strip() for col in df.columns]
    return df


@st.cache_data(show_spinner=False)
def load_close_data(tickers: list[str], period: str, interval: str) -> pd.DataFrame:
    close_df = pd.DataFrame()
    for t in tickers:
        stock = yf.download(
            t,
            period=period,
            interval=interval,
            auto_adjust=False,
            progress=False,
        )
        if stock.empty:
            continue
        if isinstance(stock.columns, pd.MultiIndex):
            stock.columns = stock.columns.get_level_values(0)
        close_df[t] = stock["Close"]
    return close_df.dropna(how="all")


st.title("애플 · 테슬라 · MSFT · 엔비디아 주가 대시보드")
st.caption("데이터 출처: Yahoo Finance (`yfinance`)")

with st.sidebar:
    st.header("조회 설정")
    period = st.selectbox("기간", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=3)
    interval = st.selectbox("봉 간격", ["1d", "1wk", "1mo"], index=0)
    selected_label = st.selectbox("상세 보기 종목", list(TICKERS.keys()), index=0)
    compare_labels = st.multiselect(
        "비교 차트 종목",
        options=list(TICKERS.keys()),
        default=list(TICKERS.keys()),
    )

selected_ticker = TICKERS[selected_label]
compare_tickers = [TICKERS[label] for label in compare_labels] or [selected_ticker]

data = load_price_data(selected_ticker, period, interval)
close_data = load_close_data(compare_tickers, period, interval)

if data.empty:
    st.error("상세 종목 데이터를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.")
    st.stop()

latest = data.iloc[-1]
prev_close = data["Close"].iloc[-2] if len(data) > 1 else latest["Close"]
change = latest["Close"] - prev_close
change_pct = (change / prev_close * 100) if prev_close else 0.0
high_price = data["High"].max()
low_price = data["Low"].min()
avg_volume = data["Volume"].mean()

k1, k2, k3, k4 = st.columns(4)
k1.metric("현재가", f"${latest['Close']:,.2f}", f"${change:+,.2f} ({change_pct:+.2f}%)")
k2.metric("시가", f"${latest['Open']:,.2f}")
k3.metric("기간 내 최고가", f"${high_price:,.2f}")
k4.metric("평균 거래량", f"{avg_volume:,.0f}")

st.subheader("종목 비교 (정규화 수익률)")
if close_data.empty:
    st.warning("비교 차트 데이터를 불러오지 못했습니다.")
else:
    norm = close_data / close_data.iloc[0] * 100
    cmp_fig = go.Figure()
    for t in norm.columns:
        cmp_fig.add_trace(go.Scatter(x=norm.index, y=norm[t], mode="lines", name=t))
    cmp_fig.update_layout(
        xaxis_title="날짜",
        yaxis_title="기준일=100",
        template="plotly_white",
        height=360,
    )
    st.plotly_chart(cmp_fig, use_container_width=True)

st.subheader(f"{selected_label} 캔들차트")
candle_fig = go.Figure(
    data=[
        go.Candlestick(
            x=data["Date"],
            open=data["Open"],
            high=data["High"],
            low=data["Low"],
            close=data["Close"],
            name=selected_ticker,
        )
    ]
)
candle_fig.update_layout(
    xaxis_title="날짜",
    yaxis_title="가격(USD)",
    xaxis_rangeslider_visible=False,
    template="plotly_white",
    height=520,
)
st.plotly_chart(candle_fig, use_container_width=True)

st.subheader("거래량")
vol_fig = go.Figure(
    data=[go.Bar(x=data["Date"], y=data["Volume"], name="Volume", marker_color="#4C78A8")]
)
vol_fig.update_layout(
    xaxis_title="날짜",
    yaxis_title="거래량",
    template="plotly_white",
    height=260,
)
st.plotly_chart(vol_fig, use_container_width=True)

with st.expander("원본 데이터 보기"):
    show_cols = ["Date", "Open", "High", "Low", "Close", "Volume"]
    st.dataframe(data[show_cols].sort_values("Date", ascending=False), use_container_width=True)

csv_data = data.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    label=f"{selected_ticker} CSV 다운로드",
    data=csv_data,
    file_name=f"{selected_ticker}_{period}_{interval}.csv",
    mime="text/csv",
)
