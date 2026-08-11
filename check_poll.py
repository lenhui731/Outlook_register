import urllib.request, json, time, sys

def login():
    req = urllib.request.Request(
        "http://127.0.0.1:3456/api/admin/v1/auth/login",
        data=json.dumps({"username":"admin","password":"admin123"}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    r = json.loads(urllib.request.urlopen(req).read())
    return r['data']['tokens']['accessToken']

def get_account(token, aid):
    req = urllib.request.Request(
        f"http://127.0.0.1:3456/api/admin/v1/accounts/{aid}",
        headers={"Authorization": f"Bearer {token}"}
    )
    return json.loads(urllib.request.urlopen(req).read())

def poll_device(token, session_id):
    req = urllib.request.Request(
        f"http://127.0.0.1:3456/api/admin/v1/accounts/device/{session_id}/poll",
        data=b'{}',
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST"
    )
    try:
        return json.loads(urllib.request.urlopen(req).read())
    except Exception as e:
        return {"error": str(e)}

token = login()

# Check account 33
a = get_account(token, 33)
print(f"Account 33: authStatus={a['data']['authStatus']}, lastError={a['data'].get('lastError','')}")

# Poll device session
s = poll_device(token, "-Fnael3P1CR9l_UYPDo3Fv1m")
print(f"Device session: {s}")

# Also check account 1
a = get_account(token, 1)
print(f"Account 1: authStatus={a['data']['authStatus']}, lastError={a['data'].get('lastError','')}")
