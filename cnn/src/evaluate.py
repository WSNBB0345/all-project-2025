import argparse, os, yaml, numpy as np, matplotlib.pyplot as plt
import tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix
from src.data.loader import load_chnsenticorp

def plot_confusion(cm, out_path):
    plt.figure()
    plt.imshow(cm, interpolation="nearest")
    plt.title("Confusion Matrix")
    plt.colorbar()
    tick_marks = np.arange(2)
    plt.xticks(tick_marks, ["Neg(0)","Pos(1)"])
    plt.yticks(tick_marks, ["Neg(0)","Pos(1)"])
    thresh = cm.max() / 2.
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            plt.text(j, i, format(cm[i, j], "d"),
                     horizontalalignment="center")
    plt.ylabel("True label")
    plt.xlabel("Predicted label")
    plt.tight_layout()
    plt.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close()

def main(cfg_path, ckpt_path):
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    out_dir = cfg.get("output_dir", "outputs")
    _, _, test_ds, vec, (tr_txt, va_txt, te_txt), (y_tr, y_va, y_te), meta = load_chnsenticorp(
        dataset_name=cfg.get("dataset_name", "lansinuote/ChnSentiCorp"),
        vocab_size=cfg.get("vocab_size", 30000),
        max_len=cfg.get("max_len", 128),
        batch_size=cfg.get("batch_size", 64),
    )

    model = tf.keras.models.load_model(ckpt_path)
    y_prob = model.predict(test_ds).ravel()
    y_pred = (y_prob >= 0.5).astype(int)

    os.makedirs(out_dir, exist_ok=True)
    report_txt = classification_report(y_te, y_pred, digits=4)
    with open(os.path.join(out_dir, "report.txt"), "w", encoding="utf-8") as f:
        f.write(report_txt)
    print(report_txt)

    cm = confusion_matrix(y_te, y_pred)
    plot_confusion(cm, os.path.join(out_dir, "confusion_matrix.png"))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/config.yaml")
    parser.add_argument("--ckpt", default="outputs/textcnn_best.keras")
    args = parser.parse_args()
    main(args.config, args.ckpt)
