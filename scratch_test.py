import requests

url = 'https://api.eol.cn/gkcx/api/'
params = {
    'request_type': 1,
    'size': 20,
    'page': 1,
    'uri': 'apidata/api/gk/school/lists'
}
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

response = requests.get(url, params=params, headers=headers)
data = response.json()
if data.get('code') == '0000':
    items = data.get('data', {}).get('item', [])
    for item in items:
        print(f'{{"id": "{item.get("school_id")}", "name": "{item.get("name")}"}},')
else:
    print("Failed to fetch:", data.get('message'))
