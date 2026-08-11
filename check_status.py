import urllib.request, json, sys

TOKEN = sys.argv[1]
req = urllib.request.Request(
    "http://127.0.0.1:3456/api/admin/v1/accounts?pageSize=33",
    headers={"Authorization": f"Bearer {TOKEN}"}
)
r = json.loads(urllib.request.urlopen(req).read())
for a in r['data']['items']:
    print(a['id'], a['email'], a['authStatus'], a.get('lastError', ''))
