"""Merge one SharePoint list item (JSON in the issue body) into assets.json."""
import json, os, datetime

# SharePoint internal name -> page field name
MAP = {
    "ID": "SharePoint ID",
    "Title": "Asset ID",
    "AssetCategory": "Asset Category",
    "DeviceType": "Device Type",
    "Brand": "Brand",
    "ModelDescription": "Model Description",
    "SerialNumber": "Serial Number",
    "Location": "Location",
    "SiteorArea": "Site or Area",
    "LocationCode": "Location Code",
    "Department": "Department",
    "DeptCode": "Dept Code",
    "AssetNumber": "Asset Number",
    "AssignedTo": "Assigned To",
    "UserRole": "User Role",
    "Status": "Status",
    "PurchaseDate": "Purchase Date",
    "PurchaseCostNGN": "Purchase Cost NGN",
    "Supplier": "Supplier",
    "WarrantyExpiry": "Warranty Expiry",
    "UsefulLifeYears": "Useful Life Years",
    "FirstRepairDate": "First Repair Date",
    "FirstRepairDetails": "First Repair Details",
    "FirstRepairCostNGN": "First Repair Cost NGN",
    "SecondRepairDate": "Second Repair Date",
    "SecondRepairDetails": "Second Repair Details",
    "SecondRepairCostNGN": "Second Repair Cost NGN",
    "ThirdRepairDate": "Third Repair Date",
    "ThirdRepairDetails": "Third Repair Details",
    "ThirdRepairCostNGN": "Third Repair Cost NGN",
    "LatestRepairDate": "Latest Repair Date",
    "LatestRepairDetails": "Latest Repair Details",
    "LatestRepairCostNGN": "Latest Repair Cost NGN",
    "AssignmentHistory": "Assignment History",
    "Notes": "Notes",
    "LegacyAssetCode": "Legacy Asset Code",
    "LastVerifiedDate": "Last Verified Date",
    "VerifiedBy": "Verified By"
}

raw = os.environ.get("ISSUE_BODY", "").strip()
start, end = raw.find("{"), raw.rfind("}")
item = json.loads(raw[start:end + 1])

def val(v):
    if isinstance(v, dict):
        v = v.get("Value", v.get("Url", ""))
    if isinstance(v, str) and len(v) >= 10 and v[4:5] == "-" and "T" in v:
        try:
            d = datetime.datetime.fromisoformat(v.replace("Z", "+00:00")) + datetime.timedelta(hours=1)
            return d.strftime("%Y-%m-%d")
        except ValueError:
            pass
    return v

rec = {}
for k, name in MAP.items():
    if k in item:
        v = val(item[k])
        if v not in (None, ""):
            rec[name] = v
if not rec.get("Asset ID"):
    raise SystemExit("No Asset ID in payload")

with open("assets.json", encoding="utf-8") as f:
    data = json.load(f)
assets = [a for a in data["assets"] if a.get("Asset ID") != rec["Asset ID"]]
assets.append(rec)
assets.sort(key=lambda a: (int(a.get("Asset Number") or 0), a["Asset ID"]))
data["assets"] = assets
data["updated"] = datetime.date.today().isoformat()
with open("assets.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
print("Updated", rec["Asset ID"])
