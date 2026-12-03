import urllib.request, urllib.parse, json, io, os, sys
from PIL import Image

dest_dir = r"C:\Users\Bharath\.gemini\antigravity\scratch\rec-canteen-connect\frontend\images\food"
os.makedirs(dest_dir, exist_ok=True)

test_items = [
    ("masala-dosa-south-indian", "dosa.jpg"),
    ("south-indian-idli-sambar", "idli.jpg"),
    ("pizza-margherita-basil", "margherita.jpg"),
    ("fresh-mint-mojito", "mint-mojito.jpg"),
    ("filter-coffee-south-indian", "filter-coffee.jpg")
]

for query, filename in test_items:
    url = f"https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrsearch={urllib.parse.quote(query)}&gsrlimit=5&prop=imageinfo&iiprop=url|mime"
    req = urllib.request.Request(url, headers={"User-Agent": "RecCanteenConnect/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        pages = data.get("query", {}).get("pages", {})
        saved = False
        for pid, pdata in pages.items():
            info = pdata.get("imageinfo", [{}])[0]
            mime = info.get("mime", "")
            img_url = info.get("url", "")
            if any(m in mime for m in ["image/jpeg", "image/png", "image/webp"]):
                img_req = urllib.request.Request(img_url, headers={"User-Agent": "RecCanteenConnect/1.0"})
                with urllib.request.urlopen(img_req, timeout=15) as img_resp:
                    img_data = img_resp.read()
                im = Image.open(io.BytesIO(img_data)).convert("RGB")
                w, h = im.size
                if w < 100 or h < 100:
                    continue
                target_ratio = 600.0 / 420.0
                curr_ratio = w / float(h)
                if curr_ratio > target_ratio:
                    new_w = int(h * target_ratio)
                    left = (w - new_w) // 2
                    im = im.crop((left, 0, left + new_w, h))
                else:
                    new_h = int(w / target_ratio)
                    top = (h - new_h) // 2
                    im = im.crop((0, top, w, top + new_h))
                im = im.resize((600, 420), Image.Resampling.LANCZOS)
                out_path = os.path.join(dest_dir, filename)
                im.save(out_path, "JPEG", quality=88)
                print(f"Downloaded & optimized: {filename} from {img_url[:60]}...")
                saved = True
                break
        if not saved:
            print(f"No valid photo found for query: {query}")
    except Exception as e:
        print(f"Error on {filename}: {e}")
