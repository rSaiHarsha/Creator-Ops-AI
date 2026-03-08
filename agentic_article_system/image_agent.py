import requests
from bs4 import BeautifulSoup
import urllib.parse

def fetch_images(image_queries):
    all_images = []
    headers = {"User-Agent": "Mozilla/5.0"}

    for query in image_queries:
        q = urllib.parse.quote(str(query))
        url = f"https://www.google.com/search?tbm=isch&q={q}"

        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        for img in soup.find_all("img"):
            # Google puts real image URL in data-src
            src = img.get("data-src") or img.get("src")

            if src and src.startswith("http") and "gstatic" not in src:
                all_images.append(src)
                break  # one image per section

    return all_images
