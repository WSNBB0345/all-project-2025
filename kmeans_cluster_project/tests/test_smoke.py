import pandas as pd
import numpy as np
from src.kmeans import fit_kmeans_best_of_n

def test_kmeans_runs():
    df = pd.read_csv("data/kmeans.csv")
    X = df[["x","y"]].to_numpy(float)
    res = fit_kmeans_best_of_n(X, 3, n_init=3, seed=1)
    assert res.labels.shape[0] == X.shape[0]
