from networkguard.inventory import merge_scan

def test_merge_scan():
    inv = {}
    scan = [{'ip':'192.168.1.10','mac':'00:1a:11:aa:bb:cc','vendor':'Cisco','hostname':'host1'}]
    inv, summary = merge_scan(inv, scan)
    assert len(summary['new']) == 1
