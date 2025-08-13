import streamlit as st
import plotly.express as px
from twitter_api import fetch_tweets, get_sample_tweets
from sentiment_analysis import get_sentiment
from data_cleaning import clean_tweet
from utils import generate_wordcloud
import time
import re
from collections import Counter
import pandas as pd

# Streamlit Page Config
st.set_page_config(page_title="Twitter Sentiment Dashboard", layout="wide", page_icon="📊")

# Custom CSS for better UI
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stTextInput > div > div > input { font-size: 18px; }
    .stButton>button { width: 100%; background: #007bff; color: white; font-size: 18px; }
    .stMarkdown h1 { text-align: center; color: #2c3e50; }
    </style>
""", unsafe_allow_html=True)

# Title
st.markdown("## 📊 Twitter Sentiment Analysis Dashboard")

# Auto-refresh every 5 min
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = time.time()
if time.time() - st.session_state.last_refresh > 300:
    st.session_state.last_refresh = time.time()
    st.experimental_rerun()

# Sidebar
with st.sidebar:
    st.header("🔧 Controls")
    query = st.text_input("Enter a keyword or hashtag", "AI")
    count = st.slider("Number of tweets to fetch", min_value=10, max_value=100, step=10, value=50)
    st.info("🔄 Auto-refresh every 5 min")

if st.button("🔍 Analyze Tweets"):
    st.subheader(f"📥 Fetching tweets for: **{query}**...")

    df = fetch_tweets(query, max_results=count)
    is_sample = df.equals(get_sample_tweets())  # Check if fallback data used

    if not df.empty:
        # Clean & analyze
        df["cleaned_text"] = df["text"].apply(clean_tweet)
        df["sentiment"] = df["cleaned_text"].apply(get_sentiment)

        if is_sample:
            st.warning("⚠ No live tweets found. Showing **Sample Data**.")

        # KPI Metrics
        total = len(df)
        pos = len(df[df["sentiment"] == "Positive"])
        neu = len(df[df["sentiment"] == "Neutral"])
        neg = len(df[df["sentiment"] == "Negative"])

        # Sentiment Percentages
        pos_pct = (pos / total) * 100
        neu_pct = (neu / total) * 100
        neg_pct = (neg / total) * 100

        # KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Tweets", total)
        col2.metric("😊 Positive", pos)
        col3.metric("😐 Neutral", neu)
        col4.metric("😡 Negative", neg)

        # Sentiment Progress Bars
        st.markdown("### 📈 Sentiment Percentage Comparison")
        st.write(f"😊 Positive: {pos_pct:.2f}%")
        st.progress(int(pos_pct))
        st.write(f"😐 Neutral: {neu_pct:.2f}%")
        st.progress(int(neu_pct))
        st.write(f"😡 Negative: {neg_pct:.2f}%")
        st.progress(int(neg_pct))

        # Sentiment Distribution Pie
        st.markdown("### 📊 Sentiment Distribution")
        fig = px.pie(df, names="sentiment", title="Sentiment Breakdown", color="sentiment",
                     color_discrete_map={"Positive": "green", "Neutral": "gray", "Negative": "red"})
        st.plotly_chart(fig, use_container_width=True)

        # Sentiment Trend Over Time
        st.markdown("### ⏳ Sentiment Trend Over Time")
        df["created_at"] = df["created_at"].dt.tz_localize(None)
        sentiment_trend = df.groupby([df["created_at"].dt.date, "sentiment"]).size().reset_index(name="count")
        line_fig = px.line(sentiment_trend, x="created_at", y="count", color="sentiment", markers=True,
                           title="Sentiment Trend Over Time")
        st.plotly_chart(line_fig, use_container_width=True)

        # Word Cloud
        st.markdown("### ☁ Word Cloud")
        st.pyplot(generate_wordcloud(df["cleaned_text"]))

        # 🔥 Hashtag Frequency Analysis
        st.markdown("### 🔥 Top Hashtags Used")
        hashtags = []
        for text in df["cleaned_text"]:
            hashtags.extend(re.findall(r"#\w+", text))  # Extract hashtags

        if hashtags:
            hashtag_counts = Counter(hashtags).most_common(10)
            hashtag_df = pd.DataFrame(hashtag_counts, columns=["Hashtag", "Count"])
            bar_fig = px.bar(hashtag_df, x="Hashtag", y="Count", text="Count",
                             title="Top 10 Hashtags", color="Count", color_continuous_scale="Blues")
            st.plotly_chart(bar_fig, use_container_width=True)
        else:
            st.info("No hashtags found in the fetched tweets.")

        # Top Positive & Negative Tweets
        st.markdown("### 🌟 Top Positive Tweets")
        for tweet in df[df["sentiment"] == "Positive"].head(3)["text"]:
            st.success(f"✅ {tweet}")

        st.markdown("### ⚠ Top Negative Tweets")
        for tweet in df[df["sentiment"] == "Negative"].head(3)["text"]:
            st.error(f"❌ {tweet}")

        # Data Table
        st.markdown("### 📄 All Tweets Data")
        st.dataframe(df[["created_at", "sentiment", "text"]], use_container_width=True)

        # CSV Download
        st.download_button("📥 Download Data as CSV", df.to_csv(index=False), "tweets_sentiment.csv")

    else:
        st.warning("❌ No tweets found for this keyword. Try another search.")
