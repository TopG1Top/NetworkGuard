from networkguard.vendors import load_oui, mac_to_vendor

def test_vendor_lookup():
    oui = load_oui()
    assert mac_to_vendor('00:1A:11:AA:BB:CC', oui) == 'Cisco Systems'
