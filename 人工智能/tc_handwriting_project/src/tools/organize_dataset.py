
import argparse, re, shutil
from pathlib import Path

def parse_label_from_filename(stem: str) -> str:
    m = re.search(r"U\+([0-9A-Fa-f]{4,6})", stem)
    if m:
        try:
            return chr(int(m.group(1), 16))
        except ValueError:
            pass
    return stem[0]

def organize(src_dir: Path, out_dir: Path, move: bool=False) -> int:
    exts = {".png", ".jpg", ".jpeg", ".bmp"}
    assert src_dir.exists(), f"源目录不存在: {src_dir}"
    out_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    for p in src_dir.iterdir():
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        label = parse_label_from_filename(p.stem)
        dst_dir = out_dir/label
        dst_dir.mkdir(parents=True, exist_ok=True)
        dst = dst_dir/p.name
        if move:
            shutil.move(str(p), str(dst))
        else:
            shutil.copy2(str(p), str(dst))
        total += 1
    return total

def main():
    import argparse
    parser = argparse.ArgumentParser(description="将平铺图片整理为 ImageFolder 结构")
    parser.add_argument("--src", type=str, help="原始图片目录；默认 data/cleaned_data(50_50)")
    parser.add_argument("--out", type=str, help="输出目录；默认 data/cleaned_data_imgfolder")
    parser.add_argument("--move", action="store_true", help="是否移动而非复制（默认复制）")
    args = parser.parse_args()

    proj_root = Path(__file__).resolve().parents[2]
    src = Path(args.src) if args.src else proj_root/"data"/"cleaned_data(50_50)"
    out = Path(args.out) if args.out else proj_root/"data"/"cleaned_data_imgfolder"
    n = organize(src, out, move=args.move)
    print(f"✅ 整理完成，共处理图片: {n}")
    print(f"输出目录: {out}")

if __name__ == "__main__":
    main()
