
from __future__ import annotations
import ipaddress, re
from typing import List, Dict, Optional
import psutil
from .utils import is_windows, run_cmd, reverse_dns

def _iter_local_cidrs() -> List[str]:
    cidrs = []
    for _, addrs in psutil.net_if_addrs().items():
        for a in addrs:
            if getattr(a.family, "name", "") == "AF_INET" and a.netmask and a.address and not a.address.startswith("127."):
                try:
                    net = ipaddress.IPv4Network(f"{a.address}/{a.netmask}", strict=False)
                    cidrs.append(str(net))
                except Exception:
                    pass
    return list(dict.fromkeys(cidrs))

def _parse_arp_table(text: str) -> Dict[str, str]:
    mapping = {}
    for line in text.splitlines():
        m = re.search(r"(\d{1,3}(?:\.\d{1,3}){3})\s+([0-9a-fA-F:\-]{11,17})", line)
        if m:
            ip, mac = m.group(1), m.group(2)
            mapping[ip] = mac.replace("-", ":").lower()
    return mapping

def _arp_table() -> Dict[str, str]:
    if is_windows():
        rc, out, _ = run_cmd(["arp","-a"], timeout=4.0); return _parse_arp_table(out)
    rc, out, _ = run_cmd(["ip","neigh"], timeout=4.0)
    if rc == 0:
        mapping = {}
        for line in out.splitlines():
            m = re.search(r"(\d{1,3}(?:\.\d{1,3}){3}).*lladdr\s+([0-9a-fA-F:]{17})", line)
            if m: mapping[m.group(1)] = m.group(2).lower()
        if mapping: return mapping
    rc, out, _ = run_cmd(["arp","-n"], timeout=4.0); return _parse_arp_table(out)

def _ping(ip: str, timeout_ms: int = 600) -> bool:
    if is_windows(): rc, _, _ = run_cmd(["ping","-n","1","-w",str(timeout_ms), ip], timeout=(timeout_ms/1000)+1)
    else: rc, _, _ = run_cmd(["ping","-c","1","-W",str(int(timeout_ms/1000)), ip], timeout=(timeout_ms/1000)+1)
    return rc == 0

def _try_scapy_arp(cidr: str):
    try:
        from scapy.all import ARP, Ether, srp, conf
        conf.verb = 0
        ans, _ = srp(Ether(dst="ff:ff:ff:ff:ff:ff")/ARP(pdst=cidr), timeout=2, inter=0.02)
        return [{"ip": rcv.psrc, "mac": rcv.hwsrc.lower()} for snd, rcv in ans]
    except Exception:
        return None

def _fallback_ping_sweep(cidr: str) -> List[Dict]:
    net = ipaddress.ip_network(cidr, strict=False)
    hosts = [str(ip) for ip in net.hosts()]
    alive = []
    from concurrent.futures import ThreadPoolExecutor, as_completed
    with ThreadPoolExecutor(max_workers=64) as ex:
        futs = {ex.submit(_ping, ip): ip for ip in hosts}
        for f in as_completed(futs):
            ip = futs[f]
            try:
                if f.result(): alive.append(ip)
            except Exception: pass
    mac_map = _arp_table()
    return [{"ip": ip, "mac": mac_map.get(ip,"")} for ip in alive]

def discover(cidr: Optional[str] = None) -> List[Dict]:
    cidrs = [cidr] if cidr else _iter_local_cidrs()
    results = []
    for c in cidrs:
        arp = _try_scapy_arp(c)
        devices = arp if arp is not None else _fallback_ping_sweep(c)
        for d in devices:
            d["hostname"] = reverse_dns(d["ip"]) or ""
            d["cidr"] = c
            results.append(d)
    by_ip = {}
    for d in results:
        if d["ip"] not in by_ip or (d.get("mac") and not by_ip[d["ip"]].get("mac")):
            by_ip[d["ip"]] = d
    return list(by_ip.values())
