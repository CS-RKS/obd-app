"""Offline self-test: runs the DoIP client against the local simulator.
No vehicle or hardware required. Run: python backend/selftest.py"""
import sys
import time

import doip
import netutil


def test_doip():
    sim = doip.DoIPSimulator(port=13400)
    sim.start()
    sim.ready.wait(3)
    time.sleep(0.2)
    c = doip.DoIPClient('127.0.0.1', port=13400, target=sim.logical)
    c.connect()
    entity = c.routing_activation()
    assert entity == sim.logical, entity
    ids = c.read_identification()
    vin = ids['F190']
    assert vin['ok'] and vin['ascii'] == 'W1N4N4HB7MJ165584', vin
    pn = ids['F187']
    assert pn['ok'] and pn['ascii'] == 'A2479005112', pn
    missing = ids['F1A2']
    assert not missing['ok'], 'absent DID should report not ok'
    dtc = c.read_dtc()
    assert dtc['ok'] and dtc['dtcs'], dtc
    c.close()
    sim.stop()
    return {'routing_entity': f'0x{entity:04X}', 'vin': vin['ascii'], 'part_number': pn['ascii'],
            'absent_did_handled': True, 'dtc_count': len(dtc['dtcs']), 'log_lines': len(c.log)}


def test_net():
    r = netutil.list_adapters()
    assert 'adapters' in r
    bad = netutil.ping('8.8.8.8')
    assert not bad['ok'], 'public target must be rejected'
    good = netutil.ping('127.0.0.1', count=1)
    return {'adapter_source': r['source'], 'adapter_count': len(r['adapters']),
            'public_ping_rejected': not bad['ok'], 'loopback_ping_ok': good.get('ok')}


if __name__ == '__main__':
    d = test_doip()
    n = test_net()
    print('DoIP:', d)
    print('NET :', n)
    print('ALL SELF-TESTS PASSED')
