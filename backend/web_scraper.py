"""
Fixed scraper for Varun Beverages product page.
Extracts product categories (Beverages / Food) and their items.
"""

import os
import requests
from bs4 import BeautifulSoup
import json
import csv

BASE_URL = "https://www.varunbeverages.com/our-products/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}


def fetch(url):
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.raise_for_status()
    return r.text


def extract_products(html):
    soup = BeautifulSoup(html, "lxml")

    extracted = []

    # New site structure: categories are tabs (nav-pills) and products are images inside tab panes
    # Get category labels from the nav pills
    categories = []
    nav_pills = soup.select('ul.nav-pills li a')
    for a in nav_pills:
        txt = a.get_text(strip=True)
        if txt:
            categories.append(txt)

    # Find tab panes containing product images
    tab_panes = soup.select('div.tab-content .tab-pane')

    # If tabs and panes align, use their order; otherwise fallback to a single 'Products' category
    if tab_panes:
        for idx, pane in enumerate(tab_panes):
            cat_name = categories[idx] if idx < len(categories) else f"Category {idx+1}"
            items = []

            # product containers typically in divs with columns; images hold brand pictures
            imgs = pane.select('img')
            for img in imgs:
                src = img.get('src') or img.get('data-src') or ''
                alt = (img.get('alt') or '').strip()

                # find surrounding anchor for link
                link = ''
                a = img.find_parent('a')
                if a and a.get('href'):
                    link = a.get('href')

                # derive name
                name = None
                if alt:
                    name = alt
                elif src:
                    import os
                    base = os.path.basename(src.split('?')[0])
                    name_noext = os.path.splitext(base)[0]
                    name = name_noext.replace('_', ' ').replace('-', ' ').title()

                if name:
                    name = ' '.join(name.split())
                    items.append({"name": name, "image": src, "link": link, "alt": alt})

            # dedupe by lowercased name while preserving order
            seen = set()
            unique_items = []
            for it in items:
                key = it.get('name', '').lower()
                if key and key not in seen:
                    seen.add(key)
                    unique_items.append(it)

            if unique_items:
                extracted.append({"category": cat_name, "items": unique_items})

    else:
        # fallback: try finding any images that look like products site-wide
        imgs = soup.select('img')
        items = []
        for img in imgs:
            alt = (img.get('alt') or '').strip()
            src = img.get('src') or img.get('data-src') or ''
            if alt:
                items.append(alt)
            elif src:
                import os
                base = os.path.basename(src.split('?')[0])
                name = os.path.splitext(base)[0].replace('_', ' ').replace('-', ' ').title()
                items.append(name)

        if items:
            # dedupe
            seen = set()
            unique_items = []
            for it in items:
                if it.lower() not in seen:
                    seen.add(it.lower())
                    unique_items.append(it)
            extracted.append({"category": "Products", "items": unique_items})

    return extracted


def save_json(data, path="products.json"):
    # Wrap categories under a top-level key for clearer structure
    payload = {"categories": data}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print("Saved JSON:", path)


def save_csv(data, path="products.csv"):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["category", "item", "image", "link"])

        for entry in data:
            for item in entry["items"]:
                # item may be a dict with keys name, image, link or a plain string (legacy)
                if isinstance(item, dict):
                    writer.writerow([entry["category"], item.get("name"), item.get("image"), item.get("link")])
                else:
                    writer.writerow([entry["category"], item, "", ""])

    print("Saved CSV:", path)


def main():
    print("Fetching:", BASE_URL)
    html = fetch(BASE_URL)

    data = extract_products(html)

    save_json(data)
    save_csv(data)

    print("Done. Extracted categories:", len(data))

    # Print categories and their items to console for quick inspection
    for entry in data:
        cat = entry.get('category')
        print(f"\nCategory: {cat} — {len(entry.get('items', []))} items")
        for it in entry.get('items', []):
            if isinstance(it, dict):
                print(f"  - {it.get('name')} (image: {it.get('image')}, link: {it.get('link')})")
            else:
                print(f"  - {it}")


if __name__ == "__main__":
    main()


# --- Helper: provide a simple scraper object and fallback products for app.py ---
def _load_fallback_products():
    # Try backend/products.json first
    here = os.path.dirname(__file__)
    p1 = os.path.join(here, 'products.json')
    p2 = os.path.join(here, '..', 'varun_products_full.json')

    def _flatten_from_categories(obj):
        out = []
        cats = obj.get('categories') if isinstance(obj, dict) else None
        if cats:
            for cat in cats:
                cat_name = cat.get('category')
                for it in cat.get('items', []):
                    if isinstance(it, dict):
                        out.append({
                            'name': it.get('name'),
                            'image': it.get('image'),
                            'url': it.get('link') or it.get('url',''),
                            'category': cat_name
                        })
        return out

    try:
        if os.path.exists(p1):
            with open(p1, 'r', encoding='utf-8') as f:
                obj = json.load(f)
                flattened = _flatten_from_categories(obj)
                if flattened:
                    return flattened
    except Exception:
        pass

    try:
        p2 = os.path.abspath(os.path.join(here, '..', 'varun_products_full.json'))
        if os.path.exists(p2):
            with open(p2, 'r', encoding='utf-8') as f:
                obj = json.load(f)
                # assume list of product dicts
                if isinstance(obj, list):
                    return obj
    except Exception:
        pass

    return []


FALLBACK_PRODUCTS = _load_fallback_products()


class SimpleScraper:
    def get_all_products(self):
        try:
            html = fetch(BASE_URL)
            cats = extract_products(html)
            products = []
            for cat in cats:
                cat_name = cat.get('category')
                for it in cat.get('items', []):
                    if isinstance(it, dict):
                        products.append({
                            'name': it.get('name'),
                            'image': it.get('image'),
                            'url': it.get('link') or it.get('url',''),
                            'category': cat_name
                        })
                    else:
                        products.append({'name': it, 'image': '', 'url': '', 'category': cat_name})

            if not products:
                return FALLBACK_PRODUCTS
            return products
        except Exception:
            return FALLBACK_PRODUCTS


def get_scraper():
    return SimpleScraper()
