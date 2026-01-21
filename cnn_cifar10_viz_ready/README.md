# CNN CIFAR-10 (with Built-in Visualization)

This is an upgraded version with **built-in visualization**:
- Saves `runs/training_metrics.csv`
- Plots training curves: `runs/loss_curve.png`, `runs/accuracy_curve.png`, `runs/lr_curve.png`
- On eval: prints **classification report**, saves **confusion matrix** (`runs/confusion_matrix.png`)
- Optional: save a grid of top-K misclassified images (`--save-mistakes K` → `runs/top_k_mistakes.png`)

## Quickstart
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Train (auto-downloads CIFAR-10 to ./data)
python main.py --epochs 20 --batch-size 128 --lr 0.1 --plot-curves

# Evaluate best checkpoint + confusion matrix
python main.py --eval --ckpt runs/best.pt

# Evaluate and also save 36 misclassified samples as a grid
python main.py --eval --ckpt runs/best.pt --save-mistakes 36
```
