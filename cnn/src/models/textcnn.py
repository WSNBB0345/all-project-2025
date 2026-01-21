# src/models/textcnn.py
import tensorflow as tf
from tensorflow.keras import layers, models

def build_textcnn(vocab_size:int=30000, emb_dim:int=128, max_len:int=128,
                  filters:int=128, kernel_sizes=(3,4,5), dropout:float=0.5,
                  dense_units:int=128, lr:float=1e-3):
    inp = layers.Input(shape=(max_len,), dtype="int64")
    x = layers.Embedding(vocab_size, emb_dim)(inp)

    pools = []
    for k in kernel_sizes:
        c = layers.Conv1D(filters, k, activation="relu", padding="same")(x)
        p = layers.GlobalMaxPooling1D()(c)
        pools.append(p)
    h = layers.Concatenate()(pools) if len(pools) > 1 else pools[0]
    h = layers.Dropout(dropout)(h)
    h = layers.Dense(dense_units, activation="relu")(h)
    out = layers.Dense(1, activation="sigmoid")(h)

    model = models.Model(inp, out)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=lr),
        loss="binary_crossentropy",
        metrics=["accuracy"]
    )
    return model
