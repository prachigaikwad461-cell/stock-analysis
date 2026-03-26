import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from ta.momentum import RSIIndicator

st.set_page_config(layout="wide")

st.title("📊 Stock Analysis Dashboard")

col1, col2 = st.columns(2)

with col1:
    ticker = st.text_input("Enter Stock Ticker", "AAPL")

with col2:
    period = st.selectbox("Select Time Period", ["1mo", "3mo", "6mo", "1y"], index=2)

data = yf.download(ticker, period=period)

if not data.empty and isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)

if not data.empty:

    close = data['Close']
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]

    data['SMA'] = close.rolling(20).mean()
    data['EMA'] = close.ewm(span=20).mean()

    rsi = RSIIndicator(close=close, window=14)
    data['RSI'] = rsi.rsi()

    st.subheader("📌 Key Metrics")

    c1, c2, c3 = st.columns(3)
    returns = ((close.iloc[-1] - close.iloc[0]) / close.iloc[0]) * 100

    c1.metric("Return", f"{returns:.2f}%")
    c2.metric("High", f"{data['High'].max():.2f}")
    c3.metric("Low", f"{data['Low'].min():.2f}")

    fig = go.Figure()

    fig.add_trace(go.Candlestick(
        x=data.index,
        open=data['Open'],
        high=data['High'],
        low=data['Low'],
        close=close
    ))

    fig.add_trace(go.Scatter(x=data.index, y=data['SMA'], name='SMA'))
    fig.add_trace(go.Scatter(x=data.index, y=data['EMA'], name='EMA'))

    st.plotly_chart(fig, use_container_width=True)

    fig_rsi = go.Figure()
    fig_rsi.add_trace(go.Scatter(x=data.index, y=data['RSI']))
    fig_rsi.add_hline(y=70)
    fig_rsi.add_hline(y=30)

    st.plotly_chart(fig_rsi, use_container_width=True)

else:
    st.error("Invalid ticker")