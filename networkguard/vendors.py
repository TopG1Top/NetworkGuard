
from __future__ import annotations
import os, csv
from typing import Dict
_OUI_FILE = os.path.join(os.path.dirname(__file__), "data", "oui_sample.csv")
def load_oui() -> Dict[str, str]:
    mapping = {}
    if os.path.exists(_OUI_FILE):
        with open(_OUI_FILE, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                mapping[row["prefix"].strip().upper()] = row["vendor"].strip()
    return mapping
def mac_to_vendor(mac: str, mapping: Dict[str, str]) -> str:
    if not mac: return "Unknown"
    clean = mac.replace("-", ":").replace(".", ":").upper()
    parts = [p for p in clean.split(":") if p]
    if len(parts) < 3: return "Unknown"
    prefix = ":".join(parts[:3])
    return mapping.get(prefix, "Unknown")
