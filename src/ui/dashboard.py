import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.binance_client import BinanceClient
from src.config import Config
from src.logger import TradingLogger
from src.orders.limit_orders import execute_limit_order
from src.orders.market_orders import execute_market_order
from src.advanced.twap import execute_twap_order
from src.advanced.grid import execute_grid_strategy
from src.sentiment.fear_greed import FearGreedIndex


st.set_page_config(page_title="Trading Bot Dashboard", layout="wide")

if 'client' not in st.session_state:
    try:
        config = Config()
        logger = TradingLogger("trading_bot_ui", config.log_dir)
        client = BinanceClient(config, logger)
        st.session_state.client = client
        st.session_state.logger = logger
    except Exception as e:
        st.error(f"Configuration error: {e}")
        st.stop()

client = st.session_state.client
logger = st.session_state.logger

st.title("Trading Bot Operator Console")

try:
    sentiment = FearGreedIndex()
    sentiment_level = sentiment.get_sentiment_name()
    sentiment_value = sentiment.get_index_value()
    risk_modifier = sentiment.get_risk_modifier()
except Exception:
    sentiment_level = "Not Available"
    sentiment_value = None
    risk_modifier = None

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Fear & Greed Index", sentiment_value if sentiment_value else "N/A")
with col2:
    st.metric("Sentiment Level", sentiment_level)
with col3:
    if risk_modifier:
        st.metric("Risk Modifier", f"{risk_modifier:.2f}x")

st.divider()

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Market Order", "Limit Order", "TWAP", "Grid", "Orders"])

with tab1:
    st.header("Market Order")
    with st.form("market_order_form"):
        symbol = st.text_input("Symbol", value="BTCUSDT", key="market_symbol")
        side = st.selectbox("Side", ["BUY", "SELL"], key="market_side")
        quantity = st.text_input("Quantity", key="market_quantity")
        position_side = st.selectbox("Position Side", [None, "LONG", "SHORT", "BOTH"], key="market_position_side")
        reduce_only = st.checkbox("Reduce Only", key="market_reduce_only")
        
        submitted = st.form_submit_button("Execute Market Order")
        if submitted:
            try:
                class Args:
                    def __init__(self):
                        self.symbol = symbol
                        self.side = side
                        self.quantity = quantity
                        self.position_side = position_side if position_side else None
                        self.reduce_only = reduce_only
                
                args = Args()
                logger.info("Market order triggered via UI", context={"symbol": symbol, "side": side})
                execute_market_order(client, logger, args)
                st.success("Market order executed successfully")
            except Exception as e:
                logger.error(f"Market order failed via UI: {e}")
                st.error(f"Error: {e}")

with tab2:
    st.header("Limit Order")
    with st.form("limit_order_form"):
        symbol = st.text_input("Symbol", value="BTCUSDT", key="limit_symbol")
        side = st.selectbox("Side", ["BUY", "SELL"], key="limit_side")
        quantity = st.text_input("Quantity", key="limit_quantity")
        price = st.text_input("Price", key="limit_price")
        time_in_force = st.selectbox("Time in Force", ["GTC", "IOC", "FOK", "GTX"], key="limit_tif")
        position_side = st.selectbox("Position Side", [None, "LONG", "SHORT", "BOTH"], key="limit_position_side")
        reduce_only = st.checkbox("Reduce Only", key="limit_reduce_only")
        
        submitted = st.form_submit_button("Place Limit Order")
        if submitted:
            try:
                class Args:
                    def __init__(self):
                        self.symbol = symbol
                        self.side = side
                        self.quantity = quantity
                        self.price = price
                        self.time_in_force = time_in_force
                        self.position_side = position_side if position_side else None
                        self.reduce_only = reduce_only
                
                args = Args()
                logger.info("Limit order triggered via UI", context={"symbol": symbol, "side": side})
                execute_limit_order(client, logger, args)
                st.success("Limit order placed successfully")
            except Exception as e:
                logger.error(f"Limit order failed via UI: {e}")
                st.error(f"Error: {e}")

with tab3:
    st.header("TWAP Strategy")
    with st.form("twap_form"):
        symbol = st.text_input("Symbol", value="BTCUSDT", key="twap_symbol")
        side = st.selectbox("Side", ["BUY", "SELL"], key="twap_side")
        quantity = st.text_input("Total Quantity", key="twap_quantity")
        duration = st.number_input("Duration (seconds)", min_value=1, value=3600, key="twap_duration")
        intervals = st.number_input("Intervals", min_value=1, value=10, key="twap_intervals")
        position_side = st.selectbox("Position Side", [None, "LONG", "SHORT", "BOTH"], key="twap_position_side")
        use_sentiment = st.checkbox("Use Sentiment Modifiers", key="twap_sentiment")
        
        submitted = st.form_submit_button("Execute TWAP")
        if submitted:
            try:
                class Args:
                    def __init__(self):
                        self.symbol = symbol
                        self.side = side
                        self.quantity = quantity
                        self.duration = int(duration)
                        self.intervals = intervals
                        self.position_side = position_side if position_side else None
                        self.use_sentiment = use_sentiment
                
                args = Args()
                sentiment_modifier = None
                if use_sentiment:
                    try:
                        sentiment_modifier = FearGreedIndex()
                        logger.info("TWAP with sentiment triggered via UI", context={"symbol": symbol})
                    except Exception as e:
                        logger.warning(f"Failed to load sentiment: {e}")
                
                logger.info("TWAP triggered via UI", context={"symbol": symbol, "side": side})
                execute_twap_order(client, logger, args, sentiment_modifier)
                st.success("TWAP execution started")
            except Exception as e:
                logger.error(f"TWAP failed via UI: {e}")
                st.error(f"Error: {e}")

with tab4:
    st.header("Grid Trading Strategy")
    with st.form("grid_form"):
        symbol = st.text_input("Symbol", value="BTCUSDT", key="grid_symbol")
        lower_price = st.text_input("Lower Price", key="grid_lower")
        upper_price = st.text_input("Upper Price", key="grid_upper")
        grid_count = st.number_input("Grid Count", min_value=2, value=10, key="grid_count")
        quantity_per_grid = st.text_input("Quantity per Grid", key="grid_quantity")
        position_side = st.selectbox("Position Side", [None, "LONG", "SHORT", "BOTH"], key="grid_position_side")
        use_sentiment = st.checkbox("Use Sentiment Modifiers", key="grid_sentiment")
        
        submitted = st.form_submit_button("Initialize Grid")
        if submitted:
            try:
                class Args:
                    def __init__(self):
                        self.symbol = symbol
                        self.lower_price = lower_price
                        self.upper_price = upper_price
                        self.grid_count = grid_count
                        self.quantity_per_grid = quantity_per_grid
                        self.position_side = position_side if position_side else None
                        self.use_sentiment = use_sentiment
                
                args = Args()
                sentiment_modifier = None
                if use_sentiment:
                    try:
                        sentiment_modifier = FearGreedIndex()
                        logger.info("Grid with sentiment triggered via UI", context={"symbol": symbol})
                    except Exception as e:
                        logger.warning(f"Failed to load sentiment: {e}")
                
                logger.info("Grid strategy triggered via UI", context={"symbol": symbol})
                execute_grid_strategy(client, logger, args, sentiment_modifier)
                st.success("Grid strategy initialized")
            except Exception as e:
                logger.error(f"Grid strategy failed via UI: {e}")
                st.error(f"Error: {e}")

with tab5:
    st.header("Open Orders")
    if st.button("Refresh Orders"):
        try:
            orders = client.get_open_orders()
            if orders:
                st.dataframe(orders, use_container_width=True)
            else:
                st.info("No open orders")
        except Exception as e:
            logger.error(f"Failed to fetch orders via UI: {e}")
            st.error(f"Error: {e}")

