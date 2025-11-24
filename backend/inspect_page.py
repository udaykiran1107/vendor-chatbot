import requests
from bs4 import BeautifulSoup
from web_scraper import BASE_URL, HEADERS

html = requests.get(BASE_URL, headers=HEADERS, timeout=15).text
soup = BeautifulSoup(html, 'lxml')

# Print headings with class and nearby list items count
headings = soup.find_all(['h1','h2','h3','h4'])
print('Found headings:', len(headings))
for i,h in enumerate(headings[:30]):
    cls = h.get('class')
    txt = h.get_text(strip=True)
    parent = h.find_parent()
    li_count = len(parent.find_all('li')) if parent else 0
    print(f'{i+1}. <{h.name}> class={cls} text="{txt[:60]}" li_count={li_count}')

# Count all <li> on page and print some
all_li = soup.find_all('li')
print('\nTotal li:', len(all_li))
for li in all_li[:20]:
    print('-', li.get_text(strip=True)[:120])

# Search for elements that might be product names
for cls_like in ['product','item','title','card','name','brand','caption']:
    elems = soup.select(f"[class*='{cls_like}']")
    if elems:
        print(f"\nElements with class containing '{cls_like}': {len(elems)} (example: '{elems[0].get_text(strip=True)[:80]}')")

# Print small snippet of the page around a known marker
marker = soup.find(text=lambda t: t and 'OUR BRANDS' in t.upper())
if marker:
    print('\nFound marker OUR BRANDS')
    el = marker.parent
    print('Marker parent tag:', el.name, 'class', el.get('class'))
else:
    print('\nNo OUR BRANDS marker found')
