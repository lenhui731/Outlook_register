"""Bulk trigger device code auth for all grok2api Build accounts."""
import urllib.request, json, time

TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhZG1pbklkIjoxLCJzZXNzaW9uSWQiOjEzLCJpc3MiOiJncm9rMmFwaSIsInN1YiI6IjEiLCJleHAiOjE3ODU0MDQ1MDgsImlhdCI6MTc4NTQwMzYwOH0.x-V0o7Bl9CPGPNKz5XOc58pphVYtTtBOB6vcVzwzxPg"

def api(method, path, body=None):
    req = urllib.request.Request(
        f"http://127.0.0.1:3456{path}",
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
        method=method
    )
    return json.loads(urllib.request.urlopen(req).read())

# Get all accounts
accounts = api("GET", "/api/admin/v1/accounts?pageSize=33")['data']['items']

results = []
for a in accounts:
    try:
        r = api("POST", "/api/admin/v1/accounts/device/start", {"accountId": a['id']})
        d = r.get('data', {})
        results.append({
            'id': a['id'],
            'email': a['email'],
            'sessionId': d.get('sessionId', ''),
            'userCode': d.get('userCode', ''),
            'verificationUriComplete': d.get('verificationUriComplete', ''),
            'expiresAt': d.get('expiresAt', ''),
        })
    except Exception as e:
        results.append({'id': a['id'], 'email': a['email'], 'error': str(e)})
    time.sleep(0.3)

# Save results
with open('reauth_results.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

# Print summary
for r in results:
    if 'error' in r:
        print(f"[{r['id']}] {r['email']} ERROR: {r['error']}")
    else:
        print(f"[{r['id']}] {r['email']}")
        print(f"       Code: {r['userCode']}")
        print(f"       URL:  {r['verificationUriComplete']}")
        print(f"       Sess: {r['sessionId']}")
        print()
