#!/usr/bin/env python3
"""Add the newest processed build to every TestFlight group and submit it for Beta App Review."""
import os, sys, time, json
import jwt, requests

API = "https://api.appstoreconnect.apple.com/v1"
APP = "6841932192"
WHAT = ("New in this build: 5 new learning games (Trace & Learn, Shadow Match, Colour Sort, Where's My Nose?, Feelings), "
        "hand-drawn animated cartoon animals and fruits, a soft new colour for every game, and full iPad support. "
        "Please try every game with your little one and tell us what they loved!")

def token():
    now = int(time.time())
    return jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"},
                      os.environ["ASC_KEY_P8"], algorithm="ES256", headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"})

def call(m, path, body=None):
    r = requests.request(m, API + path, json=body, headers={"Authorization": "Bearer " + token()})
    print(m, path, r.status_code, "" if r.status_code < 300 else r.text[:400])
    return r.json() if r.text and r.status_code < 300 else None

builds = call("GET", f"/builds?filter[app]={APP}&sort=-uploadedDate&limit=5")["data"]
b = next((x for x in builds if x["attributes"]["processingState"] == "VALID"), None)
if not b:
    sys.exit("no processed build yet")
BID = b["id"]
print("build", b["attributes"]["version"])

# What to Test
locs = call("GET", f"/builds/{BID}/betaBuildLocalizations")
if locs and locs["data"]:
    for l in locs["data"]:
        call("PATCH", f"/betaBuildLocalizations/{l['id']}", {"data": {"type": "betaBuildLocalizations", "id": l["id"], "attributes": {"whatsNew": WHAT}}})
else:
    call("POST", "/betaBuildLocalizations", {"data": {"type": "betaBuildLocalizations", "attributes": {"locale": "en-AU", "whatsNew": WHAT},
         "relationships": {"build": {"data": {"type": "builds", "id": BID}}}}})

# Every beta group (internal + external)
groups = call("GET", f"/apps/{APP}/betaGroups")["data"]
for g in groups:
    print("group:", g["attributes"]["name"], "internal" if g["attributes"].get("isInternalGroup") else "external")
    call("POST", f"/betaGroups/{g['id']}/relationships/builds", {"data": [{"type": "builds", "id": BID}]})

# Beta App Review for external testers
call("POST", "/betaAppReviewSubmissions", {"data": {"type": "betaAppReviewSubmissions",
     "relationships": {"build": {"data": {"type": "builds", "id": BID}}}}})
st = call("GET", f"/builds/{BID}/betaAppReviewSubmission")
print("beta review state:", json.dumps((st or {}).get("data", {}).get("attributes", {})))
