from app.services.live_sources import _scrape_daraz_live, _scrape_jumia_live, _scrape_flipkart_live_http, _scrape_flipkart_live
for fn in (_scrape_daraz_live, _scrape_jumia_live, _scrape_flipkart_live_http, _scrape_flipkart_live):
    print('---', fn.__name__, '---')
    try:
        items = fn('iphone case', 2)
        print('count', len(items))
        for i, item in enumerate(items[:2], 1):
            print(i, item.get('title'), item.get('link'))
    except Exception as e:
        print('ERROR', fn.__name__, type(e).__name__, e)
