# 把 slides/ 里的 PNG 压成 WebP（可选，能让静态站体积小一个数量级）
# 用法： python tools/shrink.py templates/my-deck/slides
import sys, glob, os
from PIL import Image

total_before = total_after = 0
for folder in sys.argv[1:]:
    for f in sorted(glob.glob(os.path.join(folder, "*.png"))):
        before = os.path.getsize(f)
        Image.open(f).convert("RGB").save(f[:-4] + ".webp", "WEBP", quality=82, method=6)
        total_before += before
        total_after += os.path.getsize(f[:-4] + ".webp")
        os.remove(f)
    n = len(glob.glob(os.path.join(folder, "*.webp")))
    print(folder, "->", n, "webp")

if total_before:
    print("MB %.1f -> %.2f" % (total_before / 1048576, total_after / 1048576))
