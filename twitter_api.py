import os
import tweepy
import pandas as pd
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get Bearer Token securely from .env
BEARER_TOKEN = os.getenv("BEARER_TOKEN")

# Initialize Twitter client
client = tweepy.Client(bearer_token=BEARER_TOKEN)

def fetch_tweets(query, max_results=50):
    """
    Fetch tweets based on a search query. If no tweets are found, returns sample data.
    
    Args:
        query (str): Keyword or hashtag to search for.
        max_results (int): Number of tweets to fetch (default: 50, max: 100).
        
    Returns:
        DataFrame: A DataFrame containing tweet text and creation date.
    """
    try:
        # Search tweets (include retweets to ensure more data)
        search_query = f"{query} lang:en"
        tweets = client.search_recent_tweets(
            query=search_query,
            max_results=max_results,
            tweet_fields=["created_at", "lang"]
        )

        # ✅ If tweets are found
        if tweets.data:
            data = [{"text": tweet.text, "created_at": tweet.created_at} for tweet in tweets.data]
            return pd.DataFrame(data)
        
        # 🚨 Fallback: Return sample tweets if no results
        else:
            print("⚠ No tweets found. Returning sample data.")
            return get_sample_tweets()

    except Exception as e:
        print(f"❌ Error fetching tweets: {e}")
        return get_sample_tweets()

def get_sample_tweets():
    """Returns sample tweet data for offline/demo use."""
    sample_data = {
        "created_at": pd.date_range("2023-01-01", periods=10),
        "text": [
            "AI is transforming the world!",
            "ChatGPT is amazing for productivity.",
            "Python is my favorite programming language.",
            "AI and ML will shape the future.",
            "Data Science is booming!",
            "Exploring AI trends is so exciting.",
            "Machine learning is powerful.",
            "Chatbots like ChatGPT are the future.",
            "Python is great for AI projects.",
            "AI is changing industries fast!"
        ]
    }
    return pd.DataFrame(sample_data)
