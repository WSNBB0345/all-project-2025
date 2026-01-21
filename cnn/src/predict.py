# src/predict.py
import argparse
import os
import sys
import tensorflow as tf

def load_any_model(ckpt_path: str) -> tf.keras.Model:
    """
    兼容三种情况：
    1) .keras  文件（Keras v3 原生）
    2) .h5     文件（旧H5格式）
    3) SavedModel 目录（用 TFSMLayer 包装）
    """
    if ckpt_path.endswith(".keras") or ckpt_path.endswith(".h5"):
        return tf.keras.models.load_model(ckpt_path)

    if os.path.isdir(ckpt_path):
        # Keras 3 读取 SavedModel 需用 TFSMLayer
        layer = tf.keras.layers.TFSMLayer(ckpt_path, call_endpoint="serving_default")
        inp = tf.keras.Input(shape=(1,), dtype=tf.string, name="raw_text")
        out = layer(inp)
        # 有些导出签名会返回 dict，这里统一成张量
        if isinstance(out, dict):
            out = list(out.values())[0]
        return tf.keras.Model(inp, out)

    raise ValueError(f"不支持的模型路径：{ckpt_path}")

def read_texts_from_file(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def main():
    ap = argparse.ArgumentParser(description="TextCNN 一体化模型预测（含 TextVectorization）")
    ap.add_argument("--ckpt", default="outputs/textvec_savedmodel.keras",
                    help="模型路径：.keras/.h5 文件 或 SavedModel 目录")
    ap.add_argument("--file", default=None, help="从文件读取文本（UTF-8，每行一句）")
    ap.add_argument("--thres", type=float, default=0.5, help="正类判定阈值，默认0.5")
    ap.add_argument("texts", nargs="*", help="直接在命令行传入的中文句子")
    args = ap.parse_args()

    # 取文本
    texts = args.texts
    if args.file:
        texts = read_texts_from_file(args.file)

    if not texts:
        print("请通过命令行参数或 --file 提供待预测的中文句子。示例：")
        print('  python -m src.predict --ckpt outputs/textvec_savedmodel.keras "服务很好，体验不错" "隔音太差了"')
        print('  python -m src.predict --ckpt outputs/textvec_savedmodel.keras --file examples.txt')
        sys.exit(0)

    # 加载模型
    model = load_any_model(args.ckpt)

    # ✅ 正确的输入类型与形状：(batch, 1) 的 tf.string
    arr = tf.constant(texts, dtype=tf.string)[:, tf.newaxis]

    # 预测
    probs = model.predict(arr, verbose=0).ravel()  # sigmoid 概率，越大越偏“正面”
    for t, p in zip(texts, probs):
        label = "正面" if p >= args.thres else "负面"
        print(f"{t} => {label} (pos={p:.4f}, thres={args.thres})")

if __name__ == "__main__":
    main()
