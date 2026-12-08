"""Convert rendered covers (tools/.covers/*.png) to WebP at 1200 and 640 wide in public/assets/img/blog/."""
import glob, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(ROOT, "public/assets/img/blog")
os.makedirs(out, exist_ok=True)
n = 0
for fn in glob.glob(os.path.join(ROOT, "tools/.covers/*.png")):
    slug = os.path.basename(fn)[:-4]
    im = Image.open(fn).convert("RGB")
    im.save(os.path.join(out, f"{slug}-1200.webp"), "WEBP", quality=82, method=6)
    im.resize((640, 400), Image.LANCZOS).save(os.path.join(out, f"{slug}-640.webp"), "WEBP", quality=80, method=6)
    n += 1
print("covers converted:", n)
