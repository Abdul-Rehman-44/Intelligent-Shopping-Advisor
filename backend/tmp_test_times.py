import time
from app.services.live_sources import _scrape_daraz_live, _scrape_jumia_live, _scrape_flipkart_live
for fn in (_scrape_daraz_live, _scrape_jumia_live, _scrape_flipkart_live):
    start=time.time()
    try:
        items=fn('iphone case',1)
        elapsed=time.time()-start
        print(fn.__name__, 'elapsed', round(elapsed,2), 'count', len(items))
    except Exception as e:
        print(fn.__name__, 'ERROR', type(e).__name__, e)
