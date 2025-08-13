import re

def clean_tweet(text):
    text = re.sub(r"http\S+", "", text)  # remove links
    text = re.sub(r"@\w+", "", text)     # remove mentions
    text = re.sub(r"#", "", text)        # remove hashtags
    text = re.sub(r"[^A-Za-z0-9\s]", "", text)  # remove special chars
    return text.strip()
