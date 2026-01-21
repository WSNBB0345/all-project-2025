import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from tensorflow.keras.models import load_model
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from data.preprocess import load_data, preprocess_data

TEST_CSV = 'data/imdb_reviews_test.csv'
MODEL_PATH = 'model/sentiment_model.h5'

def plot_confusion_matrix(y_true, y_pred):
    cm = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(6,5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['Negative','Positive'],
                yticklabels=['Negative','Positive'])
    plt.title('Confusion Matrix')
    plt.xlabel('Predicted'); plt.ylabel('True')
    plt.tight_layout()
    plt.show()

def evaluate_model():
    model = load_model(MODEL_PATH)
    reviews, sentiments = load_data(TEST_CSV)
    X, y, tok = preprocess_data(reviews, sentiments, fit_tokenizer=False)

    probs = model.predict(X, verbose=1)
    y_pred = (probs > 0.5).astype(int)

    print("Classification Report:")
    print(classification_report(y, y_pred))
    print("Accuracy:", accuracy_score(y, y_pred))

    plot_confusion_matrix(y, y_pred)

if __name__ == '__main__':
    evaluate_model()
