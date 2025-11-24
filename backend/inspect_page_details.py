import requests
from bs4 import BeautifulSoup
from web_scraper import BASE_URL, HEADERS

html = requests.get(BASE_URL, headers=HEADERS, timeout=15).text
soup = BeautifulSoup(html, 'lxml')

for cls_like in ['product','brand','card','title','name','caption','item']:
    elems = soup.select(f"[class*='{cls_like}']")
    if elems:
        print(f"\n--- Elements with class containing '{cls_like}': {len(elems)} (showing up to 6) ---")
        for e in elems[:6]:
            tag = e.name
            cls = e.get('class')
            txt = ' '.join(e.get_text(separator=' ', strip=True).split())
            print(f"<{tag}> class={cls} text='{txt[:200]}'")

# Also print direct product grid items by common patterns
cards = soup.select('div')
print('\nTotal divs:', len(cards))
# try to find images with alt text suggesting product names
imgs = soup.find_all('img')
print('\nTotal imgs:', len(imgs))
for im in imgs[:20]:
    alt = im.get('alt')
    src = im.get('src')
    if alt and len(alt.strip())>0:
        print('IMG alt:', alt)

# Print a small section of the HTML around the main heading
main = soup.find('h1')
if main:
    parent = main.find_parent()
    print('\nParent of main h1 tag class:', parent.get('class'))
    snippet = str(parent)[:2000]
    print('\nHTML snippet of that parent (truncated):')
    print(snippet)
