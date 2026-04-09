import sys
sys.path.insert(0, 'backend')
from app.main import app
from fastapi.testclient import TestClient
client = TestClient(app)
queries = ['earbuds','best wireless earbuds','nike air max shoes','gaming laptop under 1000','cheap phone','blender','coffee maker']
for q in queries:
    res = client.post('/recommend', json={'query': q, 'max_results': 5})
    print('QUERY:', q)
    print('STATUS', res.status_code)
    if res.status_code != 200:
        print(res.text)
        continue
    data = res.json()
    print('category', data['parsed_preferences'].get('category'))
    print('search_term', data['parsed_preferences'].get('search_term'))
    print('returned', len(data['recommendations']))
    for item in data['recommendations']:
        print(' -', item['product']['title'], item['product'].get('platform'), item['product'].get('category'), item['product'].get('price'))
    print('---')
