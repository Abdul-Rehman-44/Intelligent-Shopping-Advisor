import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
}
url = f'https://www.flipkart.com/search?q={quote_plus("headphones")}'
resp = requests.get(url, headers=headers, timeout=20)
print('status', resp.status_code)
print('len', len(resp.text))
soup = BeautifulSoup(resp.text, 'html.parser')
print('title', soup.title.string if soup.title else 'no')
links = soup.select('a[href*="/p/"]')
print('links count', len(links))
for i, a in enumerate(links[:10], 1):
    print(i, a.get('href')[:200], '| title=', (a.get('title') or a.get_text(strip=True))[:100])
