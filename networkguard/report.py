
from __future__ import annotations
import os, json, glob, pandas as pd, matplotlib.pyplot as plt
from jinja2 import Environment, FileSystemLoader, select_autoescape

def ensure(p): os.makedirs(p, exist_ok=True)
def render_chart_counts(scans_dir, out_path):
    rows = []
    for path in sorted(glob.glob(os.path.join(scans_dir, "scan_*.json"))):
        data = json.load(open(path,"r",encoding="utf-8"))
        rows.append({"timestamp": data.get("timestamp"), "count": len(data.get("devices", []))})
    if not rows: return None
    df = pd.DataFrame(rows)
    fig, ax = plt.subplots()
    ax.plot(pd.to_datetime(df["timestamp"]), df["count"], marker="o")
    ax.set_title("Devices detected over time"); ax.set_xlabel("Scan time"); ax.set_ylabel("Device count")
    fig.autofmt_xdate(); fig.savefig(out_path, bbox_inches="tight"); plt.close(fig); return out_path

def render_report(devices_df, summary, outdir, templates_dir):
    ensure(outdir)
    chart_path = os.path.join(outdir, "device_counts.png")
    render_chart_counts(outdir, chart_path)
    totals = {"total": int(len(devices_df)), "new": int(len(summary.get("new", []))), "offline": int(len(summary.get("offline", [])))}
    env = Environment(loader=FileSystemLoader(templates_dir), autoescape=select_autoescape())
    tpl = env.get_template("report.html.j2")
    html = tpl.render(totals=totals, devices=devices_df.to_dict(orient="records"), summary=summary,
                      chart=os.path.basename(chart_path) if os.path.exists(chart_path) else None)
    open(os.path.join(outdir, "report.html"),"w",encoding="utf-8").write(html)
