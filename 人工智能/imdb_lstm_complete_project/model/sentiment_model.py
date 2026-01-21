from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, Dense, Dropout, Bidirectional

def create_model(input_length, vocab_size=20000, embed_size=128, lstm_units=128, dropout=0.5):
    model = Sequential([
        Embedding(input_dim=vocab_size, output_dim=embed_size, input_length=input_length),
        Bidirectional(LSTM(lstm_units)),
        Dropout(dropout),
        Dense(1, activation='sigmoid')
    ])
    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    return model
