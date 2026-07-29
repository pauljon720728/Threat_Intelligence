import re
import nltk
from textblob import TextBlob
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
import numpy as np

nltk.download('stopwords', quiet=True)
from nltk.corpus import stopwords

stop_words = set(stopwords.words('english'))

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    tokens = text.split()
    tokens = [word for word in tokens if word not in stop_words]
    return ' '.join(tokens)

def extract_sentiment(text):
    blob = TextBlob(text)
    return blob.sentiment.polarity

def preprocess_data(texts, max_words=10000, max_len=100):
    cleaned_texts = [clean_text(t) for t in texts]
    
    # Sentiment features
    sentiments = np.array([extract_sentiment(t) for t in cleaned_texts]).reshape(-1, 1)
    
    # Tokenization and padding
    tokenizer = Tokenizer(num_words=max_words, oov_token='<OOV>')
    tokenizer.fit_on_texts(cleaned_texts)
    sequences = tokenizer.texts_to_sequences(cleaned_texts)
    padded_seqs = pad_sequences(sequences, maxlen=max_len, padding='post', truncating='post')
    
    return padded_seqs, sentiments, tokenizer
