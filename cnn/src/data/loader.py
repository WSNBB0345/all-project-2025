# src/data/loader.py
from typing import List
import tensorflow as tf
from tensorflow.keras import layers
from datasets import load_dataset
import numpy as np

def _pick_validation_split(raw)->str:
    if "validation" in raw: return "validation"
    if "dev" in raw: return "dev"
    tv = raw["train"].train_test_split(test_size=0.1, seed=42)
    raw["train"], raw["validation"] = tv["train"], tv["test"]
    return "validation"

def _to_pylist(col) -> List[str]:
    # 强制把 HF/Arrow 列转为普通 Python 字符串列表
    return [x if isinstance(x, str) else str(x) for x in col]

def load_chnsenticorp(dataset_name:str="lansinuote/ChnSentiCorp",
                      vocab_size:int=30000, max_len:int=128, batch_size:int=64):
    raw = load_dataset(dataset_name)
    val_key = _pick_validation_split(raw)
    text_col, label_col = "text", "label"

    # ---- 关键：转成普通 list ----
    train_texts = _to_pylist(raw["train"][text_col])
    val_texts   = _to_pylist(raw[val_key][text_col])
    test_texts  = _to_pylist(raw["test"][text_col])

    y_train = np.array(raw["train"][label_col])
    y_val   = np.array(raw[val_key][label_col])
    y_test  = np.array(raw["test"][label_col])

    # 字符级向量化（免分词）
    vec = layers.TextVectorization(
        max_tokens=vocab_size,
        output_mode="int",
        output_sequence_length=max_len,
        split="character",
        standardize=None,
    )
    # ---- 关键：直接用 list 适配，不再用 from_tensor_slices ----
    vec.adapt(train_texts)

    def encode(xs:List[str]):
        # TextVectorization 接受 Tensor，这里把 list 包成 tf.constant
        return vec(tf.constant(xs))

    x_train, x_val, x_test = encode(train_texts), encode(val_texts), encode(test_texts)

    train_ds = tf.data.Dataset.from_tensor_slices((x_train, y_train)).shuffle(2048).batch(batch_size).prefetch(tf.data.AUTOTUNE)
    val_ds   = tf.data.Dataset.from_tensor_slices((x_val, y_val)).batch(batch_size).prefetch(tf.data.AUTOTUNE)
    test_ds  = tf.data.Dataset.from_tensor_slices((x_test, y_test)).batch(batch_size).prefetch(tf.data.AUTOTUNE)

    meta = {
        "text_col": text_col,
        "label_col": label_col,
        "vec": vec,
        "raw": raw
    }
    return train_ds, val_ds, test_ds, vec, (train_texts, val_texts, test_texts), (y_train, y_val, y_test), meta

    x_train, x_val, x_test = encode(train_texts), encode(val_texts), encode(test_texts)

    train_ds = tf.data.Dataset.from_tensor_slices((x_train, y_train)).shuffle(2048).batch(batch_size).prefetch(tf.data.AUTOTUNE)
    val_ds   = tf.data.Dataset.from_tensor_slices((x_val, y_val)).batch(batch_size).prefetch(tf.data.AUTOTUNE)
    test_ds  = tf.data.Dataset.from_tensor_slices((x_test, y_test)).batch(batch_size).prefetch(tf.data.AUTOTUNE)

    meta = {
        "text_col": text_col,
        "label_col": label_col,
        "vec": vec,
        "raw": raw
    }
    return train_ds, val_ds, test_ds, vec, (train_texts, val_texts, test_texts), (y_train, y_val, y_test), meta
