#!/usr/bin/env python3
"""Push App Store metadata, screenshots and the latest build to App Store Connect.

Env: ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8 (contents), optional SUPPORT_URL,
PRIVACY_URL, ATTACH_BUILD=1, SKIP_SCREENSHOTS=1.
"""
import hashlib, json, os, sys, time, glob
import jwt, requests

API = "https://api.appstoreconnect.apple.com/v1"
ROOT = os.path.join(os.path.dirname(__file__), "..", "appstore")
meta = json.load(open(os.path.join(ROOT, "metadata.json")))
APP = meta["app_id"]; LOCALE = meta["locale"]
warnings = []


def token():
    now = int(time.time())
    return jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 1100,
                       "aud": "appstoreconnect-v1"}, os.environ["ASC_KEY_P8"], algorithm="ES256",
                      headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"})


def call(method, path, body=None, ok=(200, 201, 204), soft=False):
    url = path if path.startswith("http") else API + path
    r = requests.request(method, url, json=body, headers={"Authorization": "Bearer " + token()})
    if r.status_code not in ok:
        msg = f"{method} {path} -> {r.status_code}: {r.text[:600]}"
        if soft:
            warnings.append(msg); print("WARN", msg); return None
        sys.exit(msg)
    return r.json() if r.text else {}


def log(*a): print("•", *a, flush=True)


# ---- version + localization -------------------------------------------------
vers = call("GET", f"/apps/{APP}/appStoreVersions?filter[platform]=IOS&limit=10")["data"]
editable = {"PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED", "INVALID_BINARY"}
ver = next((v for v in vers if v["attributes"]["appStoreState"] in editable), None)
if not ver:
    sys.exit("No editable App Store version found: " + json.dumps([v["attributes"] for v in vers]))
VID = ver["id"]
log("version", ver["attributes"]["versionString"], ver["attributes"]["appStoreState"])

call("PATCH", f"/appStoreVersions/{VID}", {"data": {"type": "appStoreVersions", "id": VID,
     "attributes": {"copyright": meta["copyright"]}}}, soft=True)

locs = call("GET", f"/appStoreVersions/{VID}/appStoreVersionLocalizations")["data"]
loc = next((l for l in locs if l["attributes"]["locale"] == LOCALE), None)
attrs = {"description": meta["description"], "keywords": meta["keywords"],
         "promotionalText": meta["promotional_text"]}
if os.environ.get("SUPPORT_URL"):
    attrs["supportUrl"] = os.environ["SUPPORT_URL"]
if loc:
    LID = loc["id"]
    call("PATCH", f"/appStoreVersionLocalizations/{LID}",
         {"data": {"type": "appStoreVersionLocalizations", "id": LID, "attributes": attrs}})
else:
    LID = call("POST", "/appStoreVersionLocalizations", {"data": {"type": "appStoreVersionLocalizations",
               "attributes": dict(attrs, locale=LOCALE),
               "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": VID}}}}})["data"]["id"]
log("description, keywords, promo text saved")

# ---- app info: subtitle, privacy URL, categories ----------------------------
infos = call("GET", f"/apps/{APP}/appInfos")["data"]
info = next((i for i in infos if i["attributes"].get("appStoreState") in editable or
             i["attributes"].get("state") in ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED")), infos[0])
IID = info["id"]
ilocs = call("GET", f"/appInfos/{IID}/appInfoLocalizations")["data"]
iloc = next((l for l in ilocs if l["attributes"]["locale"] == LOCALE), None)
iattrs = {"subtitle": meta["subtitle"]}
if os.environ.get("PRIVACY_URL"):
    iattrs["privacyPolicyUrl"] = os.environ["PRIVACY_URL"]
if iloc:
    call("PATCH", f"/appInfoLocalizations/{iloc['id']}",
         {"data": {"type": "appInfoLocalizations", "id": iloc["id"], "attributes": iattrs}}, soft=True)
log("subtitle saved")
call("PATCH", f"/appInfos/{IID}", {"data": {"type": "appInfos", "id": IID, "relationships": {
    "primaryCategory": {"data": {"type": "appCategories", "id": "GAMES"}},
    "primarySubcategoryOne": {"data": {"type": "appCategories", "id": "GAMES_FAMILY"}},
    "secondaryCategory": {"data": {"type": "appCategories", "id": "EDUCATION"}}}}}, soft=True)
log("categories: Games (Family) + Education")

# ---- screenshots ------------------------------------------------------------
SETS = {"APP_IPHONE_67": "iphone", "APP_IPAD_PRO_3GEN_129": "ipad"}
if not os.environ.get("SKIP_SCREENSHOTS"):
    existing = call("GET", f"/appStoreVersionLocalizations/{LID}/appScreenshotSets")["data"]
    for dtype, folder in SETS.items():
        s = next((x for x in existing if x["attributes"]["screenshotDisplayType"] == dtype), None)
        if s:
            for shot in call("GET", f"/appScreenshotSets/{s['id']}/appScreenshots")["data"]:
                call("DELETE", f"/appScreenshots/{shot['id']}")
            SID = s["id"]
        else:
            SID = call("POST", "/appScreenshotSets", {"data": {"type": "appScreenshotSets",
                       "attributes": {"screenshotDisplayType": dtype}, "relationships": {
                       "appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": LID}}}}})["data"]["id"]
        for path in sorted(glob.glob(os.path.join(ROOT, "screenshots", folder, "*.png"))):
            blob = open(path, "rb").read()
            res = call("POST", "/appScreenshots", {"data": {"type": "appScreenshots",
                       "attributes": {"fileName": os.path.basename(path), "fileSize": len(blob)},
                       "relationships": {"appScreenshotSet": {"data": {"type": "appScreenshotSets", "id": SID}}}}})["data"]
            for op in res["attributes"]["uploadOperations"]:
                hdrs = {h["name"]: h["value"] for h in op.get("requestHeaders", [])}
                part = blob[op["offset"]:op["offset"] + op["length"]]
                r = requests.request(op["method"], op["url"], data=part, headers=hdrs)
                if r.status_code >= 300:
                    sys.exit(f"upload part failed {r.status_code} {r.text[:300]}")
            call("PATCH", f"/appScreenshots/{res['id']}", {"data": {"type": "appScreenshots", "id": res["id"],
                 "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(blob).hexdigest()}}})
            log("uploaded", folder, os.path.basename(path))

# ---- attach newest valid build ---------------------------------------------
if os.environ.get("ATTACH_BUILD"):
    builds = call("GET", f"/builds?filter[app]={APP}&sort=-uploadedDate&limit=5")["data"]
    b = next((b for b in builds if b["attributes"]["processingState"] == "VALID"), None)
    if b:
        call("PATCH", f"/appStoreVersions/{VID}/relationships/build",
             {"data": {"type": "builds", "id": b["id"]}}, soft=True)
        log("attached build", b["attributes"]["version"])
    else:
        warnings.append("no VALID build yet: " + ", ".join(
            f"{x['attributes']['version']}={x['attributes']['processingState']}" for x in builds))

# ---- App Review contact (copied from the TestFlight beta review details) ---
REVIEW_NOTES = ("OOPSY — Oops! I’m Learning! is a toddler game app with no accounts, ads, tracking or network use. "
                "Parent-only areas (settings, purchases, gift-code redemption) sit behind a parental gate: "
                "press and hold the small lock button in the top corner for 3 seconds, then answer the maths question. "
                "In-app purchases: 'Free Trial (7 days)' is a free non-consumable that unlocks every game for 7 days; "
                "'Unlock All Games' is a one-time non-consumable purchase. Three games stay free forever. "
                "Swipe left/right to move between games.")
if os.environ.get("REVIEW_DETAILS"):
    beta = call("GET", f"/apps/{APP}/betaAppReviewDetail", soft=True)
    battrs = (beta or {}).get("data", {}).get("attributes", {})
    rattrs = {k: battrs.get(k) for k in ("contactFirstName", "contactLastName", "contactPhone", "contactEmail")}
    rattrs.update({"demoAccountRequired": False, "notes": REVIEW_NOTES})
    print("review contact from beta details:", {k: ("set" if v else "missing") for k, v in rattrs.items()})
    rev = call("GET", f"/appStoreVersions/{VID}/appStoreReviewDetail", soft=True)
    if rev and rev.get("data"):
        call("PATCH", f"/appStoreReviewDetails/{rev['data']['id']}", {"data": {"type": "appStoreReviewDetails",
             "id": rev["data"]["id"], "attributes": rattrs}}, soft=True)
    else:
        call("POST", "/appStoreReviewDetails", {"data": {"type": "appStoreReviewDetails", "attributes": rattrs,
             "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": VID}}}}}, soft=True)
    log("App Review contact + notes saved")

# ---- age rating (owner asked us to answer it): nothing objectionable in the app --
age = call("GET", f"/appInfos/{IID}/ageRatingDeclaration", soft=True)
if os.environ.get("AGE_RATING") and age and age.get("data"):
    AID = age["data"]["id"]
    skip = {"ageRatingOverride", "ageRatingOverrideV2", "koreaAgeRatingOverride", "kidsAgeBand",
            "gracRatingClassificationNumber", "developerAgeRatingInfoUrl"}
    for k in age["data"]["attributes"]:
        if k in skip:
            continue
        options = [True] if k == "parentalControls" else ["NONE", False]
        for val in options:
            r = requests.patch(f"{API}/ageRatingDeclarations/{AID}", headers={"Authorization": "Bearer " + token()},
                               json={"data": {"type": "ageRatingDeclarations", "id": AID, "attributes": {k: val}}})
            if r.status_code < 300:
                break
        else:
            warnings.append(f"age rating {k}: {r.status_code} {r.text[:300]}")
    age = call("GET", f"/appInfos/{IID}/ageRatingDeclaration", soft=True)
if age:
    print("age rating:", json.dumps(age.get("data", {}).get("attributes", {})))

print("\nDONE." + ("\nWarnings:\n- " + "\n- ".join(warnings) if warnings else ""))
