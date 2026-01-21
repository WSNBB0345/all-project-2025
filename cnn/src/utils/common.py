import os
import random
import numpy as np
import tensorflow as tf

def set_seed(seed:int=42):
    random.seed(seed)
    np.random.seed(seed)
    tf.random.set_seed(seed)

def ensure_dir(d:str):
    os.makedirs(d, exist_ok=True)

def has_gpu()->bool:
    gpus = tf.config.list_physical_devices('GPU')
    return len(gpus) > 0
