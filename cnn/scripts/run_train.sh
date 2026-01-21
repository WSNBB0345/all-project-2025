#!/usr/bin/env bash
set -e
python -m src.train --config configs/config.yaml
python -m src.evaluate --config configs/config.yaml --ckpt outputs/textcnn_best.keras
python -m src.predict --ckpt outputs/textvec_savedmodel "服务很好，体验不错" "隔音太差了"
