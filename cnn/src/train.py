import argparse, json, os, yaml
import tensorflow as tf
import matplotlib.pyplot as plt

from src.utils.common import set_seed, ensure_dir, has_gpu
from src.data.loader import load_chnsenticorp
from src.models.textcnn import build_textcnn


def plot_curve(history, out_dir):
    # accuracy
    plt.figure()
    plt.plot(history.history.get("accuracy", []), label="train_acc")
    plt.plot(history.history.get("val_accuracy", []), label="val_acc")
    plt.xlabel("epoch"); plt.ylabel("accuracy"); plt.legend()
    plt.title("Training Accuracy")
    plt.savefig(os.path.join(out_dir, "train_accuracy.png"), dpi=200, bbox_inches="tight")
    plt.close()

    # loss
    plt.figure()
    plt.plot(history.history.get("loss", []), label="train_loss")
    plt.plot(history.history.get("val_loss", []), label="val_loss")
    plt.xlabel("epoch"); plt.ylabel("loss"); plt.legend()
    plt.title("Training Loss")
    plt.savefig(os.path.join(out_dir, "train_loss.png"), dpi=200, bbox_inches="tight")
    plt.close()


def main(cfg_path: str):
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    set_seed(cfg.get("seed", 42))
    out_dir = cfg.get("output_dir", "outputs")
    ensure_dir(out_dir)

    print("[Info] GPU available:", has_gpu())

    # 加载数据与向量化器（vec 在 main 作用域内）
    train_ds, val_ds, test_ds, vec, (_tr, _va, _te), (_ytr, _yva, _yte), _meta = load_chnsenticorp(
        dataset_name=cfg.get("dataset_name", "lansinuote/ChnSentiCorp"),
        vocab_size=cfg.get("vocab_size", 30000),
        max_len=cfg.get("max_len", 128),
        batch_size=cfg.get("batch_size", 64),
    )

    # 构建与训练 TextCNN
    model = build_textcnn(
        vocab_size=cfg.get("vocab_size", 30000),
        emb_dim=cfg.get("emb_dim", 128),
        max_len=cfg.get("max_len", 128),
        filters=cfg.get("filters", 128),
        kernel_sizes=tuple(cfg.get("kernel_sizes", [3, 4, 5])),
        dropout=cfg.get("dropout", 0.5),
        dense_units=cfg.get("dense_units", 128),
        lr=cfg.get("lr", 1e-3),
    )
    model.summary()

    ckpt_path = os.path.join(out_dir, cfg.get("save_best_name", "textcnn_best.keras"))
    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            ckpt_path, monitor="val_accuracy", mode="max", save_best_only=True, verbose=1
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_accuracy", mode="max", patience=cfg.get("patience", 20), restore_best_weights=True
        ),
        # 学习率自适应（可选，稳一点）
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss", factor=0.5, patience=20, verbose=1
        ),
    ]

    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=cfg.get("epochs", 50),
        callbacks=callbacks,
    )

    # 保存训练日志与曲线
    with open(os.path.join(out_dir, "history.json"), "w", encoding="utf-8") as f:
        json.dump(history.history, f, ensure_ascii=False, indent=2)
    plot_curve(history, out_dir)

    # === 构建“字符串 -> TextVectorization -> TextCNN”的一体化模型，并以 .keras 形式保存 ===
    string_inp = tf.keras.Input(shape=(1,), dtype=tf.string, name="raw_text")
    x = vec(string_inp)       # 原始中文 -> int 序列
    out = model(x)            # 喂给已训练好的 TextCNN
    full_model = tf.keras.Model(string_inp, out, name="textcnn_with_textvectorization")

    savedmodel_path = os.path.join(out_dir, cfg.get("savedmodel_dir", "textvec_savedmodel"))
    # 兼容：若用户配置里没写扩展名，则自动补 .keras
    if not (savedmodel_path.endswith(".keras") or savedmodel_path.endswith(".h5")):
        savedmodel_path += ".keras"
    full_model.save(savedmodel_path)
    print("[Info] Saved full pipeline model to:", savedmodel_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/config.yaml")
    args = parser.parse_args()
    main(args.config)
