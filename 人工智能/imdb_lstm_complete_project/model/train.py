import os
import matplotlib.pyplot as plt
from tensorflow.keras.callbacks import ModelCheckpoint, ReduceLROnPlateau
from data.preprocess import load_data, preprocess_data, split_data, MAX_LEN
from model.sentiment_model import create_model

EPOCHS = 20
BATCH_SIZE = 64
TRAIN_CSV = 'data/imdb_reviews_train.csv'
MODEL_PATH = 'model/sentiment_model.h5'
PLOTS_DIR = 'outputs'

def plot_history(history):
    os.makedirs(PLOTS_DIR, exist_ok=True)
    plt.figure(figsize=(12,4))
    # loss
    plt.subplot(1,2,1)
    plt.plot(history.history['loss'], label='Training Loss')
    plt.plot(history.history['val_loss'], label='Validation Loss')
    plt.title('Loss Curve'); plt.xlabel('Epochs'); plt.ylabel('Loss'); plt.legend()
    # acc
    plt.subplot(1,2,2)
    plt.plot(history.history['accuracy'], label='Training Accuracy')
    plt.plot(history.history['val_accuracy'], label='Validation Accuracy')
    plt.title('Accuracy Curve'); plt.xlabel('Epochs'); plt.ylabel('Accuracy'); plt.legend()
    out = os.path.join(PLOTS_DIR, 'loss_acc_curves.png')
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    print(f'Saved plot: {out}')
    plt.close()

def train_model():
    # load train csv
    reviews, sentiments = load_data(TRAIN_CSV)
    # fit tokenizer on training texts
    X, y, tok = preprocess_data(reviews, sentiments, fit_tokenizer=True)
    X_train, X_val, y_train, y_val = split_data(X, y, test_size=0.2)

    model = create_model(input_length=X_train.shape[1])

    callbacks = [
        ModelCheckpoint(MODEL_PATH, monitor='val_loss', mode='min', save_best_only=True, verbose=1),
        ReduceLROnPlateau(monitor='val_loss', patience=3, factor=0.5, verbose=1, min_lr=1e-6),
    ]

    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        verbose=1,
        callbacks=callbacks
    )
    plot_history(history)
    print(f'Best model saved to: {MODEL_PATH}')

if __name__ == '__main__':
    train_model()
