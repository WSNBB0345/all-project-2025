import os
import json
import numpy as np                     # ★ 新增
import pandas as pd
from sklearn.model_selection import train_test_split
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences

TOKENIZER_PATH = 'data/tokenizer.json'
MAX_VOCAB = 20000
MAX_LEN = 200
TEST_SIZE = 0.2
RANDOM_STATE = 42

def load_data(csv_path):
    # 基本清洗，避免 NaN / 异常标签
    df = pd.read_csv(csv_path)
    df = df.dropna(subset=['review', 'sentiment'])
    # 统一类型：文本 -> str，标签 -> 0/1 的 int
    reviews = df['review'].astype(str).tolist()
    sentiments = df['sentiment'].astype(int).clip(0, 1).tolist()
    return reviews, sentiments

def _save_tokenizer(tokenizer):
    tok_json = tokenizer.to_json()
    with open(TOKENIZER_PATH, 'w', encoding='utf-8') as f:
        f.write(tok_json)

def _load_tokenizer():
    if not os.path.exists(TOKENIZER_PATH):
        return None
    from tensorflow.keras.preprocessing.text import tokenizer_from_json
    with open(TOKENIZER_PATH, 'r', encoding='utf-8') as f:
        tok_json = f.read()
    return tokenizer_from_json(tok_json)

def fit_or_load_tokenizer(texts):
    tok = _load_tokenizer()
    if tok is None:
        tok = Tokenizer(num_words=MAX_VOCAB, oov_token='<UNK>')
        tok.fit_on_texts(texts)
        _save_tokenizer(tok)
    return tok

def texts_to_padded(texts, tokenizer):
    sequences = tokenizer.texts_to_sequences(texts)
    # ★ 关键：指定 dtype，避免返回 object 数组
    return pad_sequences(
        sequences,
        maxlen=MAX_LEN,
        padding='post',
        truncating='post',
        dtype='int32'                # ★ 显式 int32，Embedding 的期望类型
    )

def preprocess_data(reviews, sentiments, fit_tokenizer=False):
    # 拟合或加载 tokenizer
    if fit_tokenizer:
        tokenizer = fit_or_load_tokenizer(reviews)
    else:
        tokenizer = _load_tokenizer()
        if tokenizer is None:
            tokenizer = fit_or_load_tokenizer(reviews)

    # 文本 -> 序列（int32），标签 -> float32
    X = texts_to_padded(reviews, tokenizer)                    # int32
    y = np.asarray(sentiments, dtype='float32')                # ★ 显式 float32

    return X, y, tokenizer

def split_data(X, y, test_size=TEST_SIZE):
    # 分层划分，保持 0/1 比例
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=test_size, random_state=RANDOM_STATE, stratify=y
    )
    # ★ 再保险：强制 dtype，避免中间过程变回 object
    X_train = np.asarray(X_train, dtype='int32')
    X_val   = np.asarray(X_val,   dtype='int32')
    y_train = np.asarray(y_train, dtype='float32')
    y_val   = np.asarray(y_val,   dtype='float32')
    return X_train, X_val, y_train, y_val
