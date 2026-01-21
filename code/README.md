# DCGAN CIFAR-10 (PyTorch, CUDA-ready)

## Install
```bash
pip install -r requirements.txt
```

## Train (CUDA if available)
```bash
python train_gan.py --epochs 50 --batch_size 128 --device cuda
```

## Outputs
- outputs/samples/samples_epoch_XXX.png
- outputs/curves/loss_curve.png
- outputs/checkpoints/dcgan_cifar10_epoch_XXX.pth
