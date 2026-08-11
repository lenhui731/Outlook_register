import urllib.request, json, sys

TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhZG1pbklkIjoxLCJzZXNzaW9uSWQiOjEzLCJpc3MiOiJncm9rMmFwaSIsInN1YiI6IjEiLCJleHAiOjE3ODU0MDQ1MDgsImlhdCI6MTc4NTQwMzYwOH0.x-V0o7Bl9CPGPNKz5XOc58pphVYtTtBOB6vcVzwzxPg"

req = urllib.request.Request(
    "http://127.0.0.1:3456/api/admin/v1/accounts?pageSize=33",
    headers={"Authorization": f"Bearer {TOKEN}"}
)
r = json.loads(urllib.request.urlopen(req).read())
for a in r['data']['items']:
    print(a['id'], a['email'])
