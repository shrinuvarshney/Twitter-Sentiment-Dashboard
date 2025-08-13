from wordcloud import WordCloud
import matplotlib.pyplot as plt

def generate_wordcloud(text_series):
    """Generate a word cloud plot directly without saving to file."""
    text = " ".join(text_series)
    wordcloud = WordCloud(width=800, height=400, background_color="white").generate(text)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(wordcloud, interpolation="bilinear")
    ax.axis("off")
    return fig
