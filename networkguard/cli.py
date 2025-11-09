
from __future__ import annotations
import argparse, os, json, datetime as dt, pandas as pd
from .scanner import discover
from .vendors import load_oui, mac_to_vendor
from .inventory import load_inventory, save_inventory, merge_scan
from .report import render_report

def app_main():
    p = argparse.ArgumentParser(prog="networkguard", description="NetworkGuard — LAN device scanner & inventory")
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("scan", help="Scan and update inventory")
    s.add_argument("--cidr", help="CIDR (e.g., 192.168.1.0/24). If omitted, autodetects.")
    s.add_argument("--out", required=True, help="Output dir for reports/inventory")
    s.add_argument("--no-report", action="store_true", help="Skip HTML report")
    s.add_argument("--tag", default="", help="Optional scan tag")
    args = p.parse_args()
    if args.cmd == "scan": run_scan(args.cidr, args.out, not args.no_report, args.tag)
    else: p.print_help()

def run_scan(cidr, outdir, do_report, tag):
    os.makedirs(outdir, exist_ok=True)
    ts = dt.datetime.now().isoformat(timespec="seconds")
    devices = discover(cidr)
    oui = load_oui()
    for d in devices: d["vendor"] = mac_to_vendor(d.get("mac",""), oui)
    raw = {"timestamp": ts, "tag": tag, "devices": devices}
    raw_path = os.path.join(outdir, f"scan_{ts.replace(':','').replace('-','').replace('T','_')}.json")
    json.dump(raw, open(raw_path,"w",encoding="utf-8"), indent=2)
    inv_path = os.path.join(outdir, "devices.json")
    inv = load_inventory(inv_path); inv, summary = merge_scan(inv, devices); save_inventory(inv_path, inv)
    df = pd.DataFrame(inv.values()).sort_values(["vendor","ip"]).reset_index(drop=True)
    df.to_csv(os.path.join(outdir, "devices.csv"), index=False, encoding="utf-8")
    if do_report:
        templates_dir = os.path.join(os.path.dirname(__file__), "templates")
        render_report(df, summary, outdir, templates_dir)
    print(f"[OK] Discovered {len(devices)} devices. Inventory: {len(inv)} devices.")
    print(f"[OK] Saved scan: {raw_path}")
    if do_report: print(f"[OK] Report: {os.path.join(outdir, 'report.html')}")
