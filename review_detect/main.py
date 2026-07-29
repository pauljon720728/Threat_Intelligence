import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from data_preprocessing import preprocess_data
from models import build_bilstm_model, build_cnn_model, build_dense_model
from train_evaluate import train_model, evaluate_model

# 1. Generate Synthetic Dataset
print("Generating synthetic dataset...")
np.random.seed(42)
num_samples = 1000

# Generating some fake texts
fake_texts = [
    "This product is absolutely amazing and changed my life!",
    "Do not buy this, it is a complete scam and waste of money.",
    "Best purchase ever, I will recommend this to everyone I know.",
    "Worst experience, customer service was terrible.",
    "Five stars, flawless execution and perfect quality."
] * (num_samples // 10)

genuine_texts = [
    "The item is okay, but it has some minor flaws in the stitching.",
    "Arrived on time, works as expected but nothing special.",
    "Decent value for the price, though the battery life could be better.",
    "It does the job, I've been using it for a week without major issues.",
    "Good product overall, fits perfectly and looks exactly like the picture."
] * (num_samples // 10)

all_texts = fake_texts + genuine_texts
# 1 for Fake, 0 for Genuine
labels = np.array([1] * len(fake_texts) + [0] * len(genuine_texts))

# Add some randomness
df = pd.DataFrame({'text': all_texts, 'label': labels})
df = df.sample(frac=1).reset_index(drop=True)

print(f"Dataset size: {len(df)}")

# 2. Preprocess Data
print("Preprocessing text and extracting sentiment...")
max_words = 1000
max_len = 20
padded_seqs, sentiments, tokenizer = preprocess_data(df['text'].values, max_words=max_words, max_len=max_len)
y = df['label'].values

# Split data
X_train_seq, X_temp_seq, y_train, y_temp = train_test_split(padded_seqs, y, test_size=0.3, random_state=42)
X_train_sent, X_temp_sent, _, _ = train_test_split(sentiments, y, test_size=0.3, random_state=42)

X_val_seq, X_test_seq, y_val, y_test = train_test_split(X_temp_seq, y_temp, test_size=0.5, random_state=42)
X_val_sent, X_test_sent, _, _ = train_test_split(X_temp_sent, y_temp, test_size=0.5, random_state=42)

train_data = (X_train_seq, X_train_sent, y_train)
val_data = (X_val_seq, X_val_sent, y_val)
test_data = (X_test_seq, X_test_sent, y_test)

# 3. Build and Train Models
vocab_size = min(max_words, len(tokenizer.word_index) + 1)
print(f"Vocab size: {vocab_size}")

epochs = 5
batch_size = 16

# Bi-LSTM
print("\n--- Training Bi-LSTM ---")
bilstm_model = build_bilstm_model(vocab_size, max_len)
train_model(bilstm_model, train_data, val_data, epochs=epochs, batch_size=batch_size)

# CNN
print("\n--- Training CNN ---")
cnn_model = build_cnn_model(vocab_size, max_len)
train_model(cnn_model, train_data, val_data, epochs=epochs, batch_size=batch_size)

# Dense NN
print("\n--- Training Dense NN ---")
dense_model = build_dense_model(vocab_size, max_len)
train_model(dense_model, train_data, val_data, epochs=epochs, batch_size=batch_size)

# 4. Evaluate Models
results = []
results.append(evaluate_model(bilstm_model, test_data, "Bi-LSTM"))
results.append(evaluate_model(cnn_model, test_data, "CNN"))
results.append(evaluate_model(dense_model, test_data, "Dense_NN"))

# 5. Final Report
print("\n================ FINAL REPORT ================")
for res in results:
    print(f"Model: {res['model']}")
    print(f"  Accuracy:  {res['accuracy']:.4f}")
    print(f"  Precision: {res['precision']:.4f}")
    print(f"  Recall:    {res['recall']:.4f}")
    print(f"  F1-Score:  {res['f1_score']:.4f}")
    print("-" * 30)

print("\nConfusion matrices have been saved in the 'results' directory.")
