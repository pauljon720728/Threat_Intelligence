import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Embedding, LSTM, Bidirectional, Conv1D, GlobalMaxPooling1D, Dense, Dropout, concatenate

def build_bilstm_model(vocab_size, max_len, embedding_dim=100):
    text_input = Input(shape=(max_len,), name='text_input')
    sentiment_input = Input(shape=(1,), name='sentiment_input')
    
    x = Embedding(input_dim=vocab_size, output_dim=embedding_dim, input_length=max_len)(text_input)
    x = Bidirectional(LSTM(64, return_sequences=False))(x)
    x = Dropout(0.5)(x)
    
    combined = concatenate([x, sentiment_input])
    x = Dense(32, activation='relu')(combined)
    output = Dense(1, activation='sigmoid')(x)
    
    model = Model(inputs=[text_input, sentiment_input], outputs=output)
    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    return model

def build_cnn_model(vocab_size, max_len, embedding_dim=100):
    text_input = Input(shape=(max_len,), name='text_input')
    sentiment_input = Input(shape=(1,), name='sentiment_input')
    
    x = Embedding(input_dim=vocab_size, output_dim=embedding_dim, input_length=max_len)(text_input)
    x = Conv1D(128, 5, activation='relu')(x)
    x = GlobalMaxPooling1D()(x)
    x = Dropout(0.5)(x)
    
    combined = concatenate([x, sentiment_input])
    x = Dense(32, activation='relu')(combined)
    output = Dense(1, activation='sigmoid')(x)
    
    model = Model(inputs=[text_input, sentiment_input], outputs=output)
    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    return model

def build_dense_model(vocab_size, max_len, embedding_dim=100):
    text_input = Input(shape=(max_len,), name='text_input')
    sentiment_input = Input(shape=(1,), name='sentiment_input')
    
    x = Embedding(input_dim=vocab_size, output_dim=embedding_dim, input_length=max_len)(text_input)
    # Average embeddings to get a single vector per document
    from tensorflow.keras.layers import GlobalAveragePooling1D
    x = GlobalAveragePooling1D()(x)
    x = Dropout(0.5)(x)
    
    combined = concatenate([x, sentiment_input])
    x = Dense(64, activation='relu')(combined)
    x = Dense(32, activation='relu')(x)
    output = Dense(1, activation='sigmoid')(x)
    
    model = Model(inputs=[text_input, sentiment_input], outputs=output)
    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    return model
