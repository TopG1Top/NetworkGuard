
from __future__ import annotations
import os, json, datetime as dt
def _now_iso(): return dt.datetime.now().isoformat(timespec="seconds")
def load_inventory(path: str):
    return json.load(open(path,"r",encoding="utf-8")) if os.path.exists(path) else {}
def save_inventory(path: str, inv):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(inv, open(path,"w",encoding="utf-8"), indent=2)
def merge_scan(inv, scan):
    ts = _now_iso(); current_ips = set([d["ip"] for d in scan])
    summary = {"new": [], "seen": [], "offline": []}
    for d in scan:
        ip = d["ip"]
        if ip not in inv:
            inv[ip] = {"ip": ip, "mac": d.get("mac",""), "vendor": d.get("vendor","Unknown"),
                       "hostname": d.get("hostname",""), "first_seen": ts, "last_seen": ts}
            summary["new"].append(inv[ip])
        else:
            if d.get("mac"): inv[ip]["mac"] = d["mac"]
            if d.get("vendor"): inv[ip]["vendor"] = d["vendor"]
            if d.get("hostname"): inv[ip]["hostname"] = d["hostname"]
            inv[ip]["last_seen"] = ts; summary["seen"].append(inv[ip])
    for ip, item in list(inv.items()):
        if ip not in current_ips: summary["offline"].append(item)
    return inv, summary
