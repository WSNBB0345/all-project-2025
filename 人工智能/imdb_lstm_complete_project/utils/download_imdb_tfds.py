# utils/download_imdb_tfds.py
import os
import pandas as pd

def main():
    # 延迟导入，避免未安装时报错信息不清晰
    try:
        import tensorflow_datasets as tfds
    except Exception as e:
        raise RuntimeError(
            "需要先安装 tensorflow-datasets：\n"
            "    pip install tensorflow-datasets\n"
            f"原始错误：{e}"
        )

    out_train = 'data/imdb_reviews_train.csv'
    out_test = 'data/imdb_reviews_test.csv'
    os.makedirs('data', exist_ok=True)

    # 下载 + 载入 TFDS 的原始文本数据
    # 注意：as_supervised=False 才能拿到 {'text':..., 'label':...}
    ds_train, ds_test = tfds.load(
        'imdb_reviews',
        split=['train', 'test'],
        as_supervised=False
    )

    def to_csv(ds, out_path):
        rows = []
        for ex in tfds.as_numpy(ds):
            text = ex['text']
            if isinstance(text, bytes):
                text = text.decode('utf-8', errors='ignore')
            label = int(ex['label'])
            rows.append((text, label))
        df = pd.DataFrame(rows, columns=['review', 'sentiment'])
        df.to_csv(out_path, index=False)
        print(f"Saved {out_path} with {len(df)} rows")

    to_csv(ds_train, out_train)
    to_csv(ds_test, out_test)
    print("Done. 现在可以直接运行：python main.py train / evaluate")

if __name__ == '__main__':
    main()
