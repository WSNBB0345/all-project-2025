# IMDb Sentiment Classification (LSTM, TensorFlow 2.x)

A complete, runnable project for text sentiment classification on IMDb reviews using an LSTM network.

## Features
- Data prep from the original `aclImdb` folder to CSV (`utils/generate_imdb_csv.py`)
- Clean preprocessing (`data/preprocess.py`): tokenize, pad, train/val split
- LSTM model (`model/sentiment_model.py`)
- Training with curves saved to `outputs/` (`model/train.py`)
- Evaluation with classification report + confusion matrix (`model/evaluate.py`)
- Single entrypoint: `main.py` (supports `train`, `evaluate`, `predict "text here"`)

## Environment
- Python ≥ 3.9
- TensorFlow 2.20.0 (or compatible 2.x)
- See `requirements.txt`

## Quickstart

1. **Install deps**
```bash
pip install -r requirements.txt
```

2. **Prepare data**
- If you already have `data/imdb_reviews_train.csv` and `data/imdb_reviews_test.csv`, skip to step 3.
- Otherwise, download the IMDb ACL dataset and extract to `data/aclImdb` (it should contain `train/pos`, `train/neg`, `test/pos`, `test/neg` with `.txt` files).
- Then run:
```bash
python utils/generate_imdb_csv.py
```
This will create:
```
data/imdb_reviews_train.csv
data/imdb_reviews_test.csv
```

3. **Train**
```bash
python main.py train
```

Artifacts:
- Best model: `model/sentiment_model.h5`
- Plots: `outputs/loss_acc_curves.png`

4. **Evaluate**
```bash
python main.py evaluate
```

5. **Predict a custom sentence**
```bash
python main.py predict "This movie is absolutely fantastic with great acting."
```

## Notes
- Tokenizer is fitted on training texts and saved to `data/tokenizer.json`. Evaluation/predict will reuse it.
- Adjust hyper-parameters in `model/sentiment_model.py` and `model/train.py`.
