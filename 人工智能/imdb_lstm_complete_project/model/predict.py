from tensorflow.keras.models import load_model
from data.preprocess import preprocess_data

MODEL_PATH = 'model/sentiment_model.h5'

def predict_text(text: str):
    model = load_model(MODEL_PATH)
    X, y_dummy, tok = preprocess_data([text], [0], fit_tokenizer=False)
    prob = float(model.predict(X, verbose=0)[0][0])
    label = 1 if prob >= 0.5 else 0
    return {'text': text, 'prob_positive': round(prob,4), 'label': int(label)}
