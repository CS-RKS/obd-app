"""Read-only network helpers: adapter listing and ICMP ping.

No configuration is changed on the host. Ping only targets private / link-local
addresses so the local tool cannot be turned into a scanner of public hosts.
"""
import ipaddress
import platform
import re
import subprocess


def is_allowed_target(ip):
    """Only allow the private / link-local ranges a vehicle interface uses."""
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return a.is_private or a.is_link_local or a.is_loopback


def list_adapters():
    """Best-effort adapter inventory. Tries psutil, then OS commands."""
    try:
        import psutil
        import socket as _s
        out = []
        stats = psutil.net_if_stats()
        for name, addrs in psutil.net_if_addrs().items():
            ipv4 = [a.address for a in addrs if a.family == _s.AF_INET]
            mask = [a.netmask for a in addrs if a.family == _s.AF_INET]
            mac = [a.address for a in addrs if getattr(_s, 'AF_LINK', None) and a.family == _s.AF_LINK]
            st = stats.get(name)
            out.append({'name': name, 'up': bool(st and st.isup),
                        'ipv4': ipv4, 'netmask': mask, 'mac': mac[0] if mac else '',
                        'is_usb_ethernet': bool(re.search(r'usb|dub|asix|realtek usb|ethernet', name, re.I))})
        return {'source': 'psutil', 'adapters': out}
    except Exception:
        pass
    system = platform.system()
    try:
        if system == 'Windows':
            txt = subprocess.run(['ipconfig', '/all'], capture_output=True, text=True, timeout=10).stdout
            return {'source': 'ipconfig', 'adapters': _parse_ipconfig(txt)}
        txt = subprocess.run(['ip', '-o', 'addr'], capture_output=True, text=True, timeout=10).stdout
        if not txt:
            txt = subprocess.run(['ifconfig'], capture_output=True, text=True, timeout=10).stdout
        return {'source': 'ip/ifconfig', 'adapters': _parse_iproute(txt)}
    except Exception as exc:
        return {'source': 'none', 'error': str(exc)[:200], 'adapters': []}


def _parse_ipconfig(txt):
    adapters = []
    cur = None
    for line in txt.splitlines():
        m = re.match(r'^([A-Za-z].*adapter.*):\s*$', line)
        if m:
            cur = {'name': m.group(1).strip(), 'ipv4': [], 'netmask': [], 'mac': '',
                   'is_usb_ethernet': bool(re.search(r'ethernet|usb|dub', m.group(1), re.I))}
            adapters.append(cur)
            continue
        if cur is None:
            continue
        m = re.search(r'IPv4 Address[^:]*:\s*([0-9.]+)', line)
        if m:
            cur['ipv4'].append(m.group(1))
        m = re.search(r'Subnet Mask[^:]*:\s*([0-9.]+)', line)
        if m:
            cur['netmask'].append(m.group(1))
        m = re.search(r'Physical Address[^:]*:\s*([0-9A-Fa-f-]+)', line)
        if m:
            cur['mac'] = m.group(1)
    return adapters


def _parse_iproute(txt):
    adapters = {}
    for line in txt.splitlines():
        m = re.search(r'^\d+:\s+(\S+)\s+inet\s+([0-9.]+)/(\d+)', line)
        if m:
            name, ip, pfx = m.group(1), m.group(2), int(m.group(3))
            a = adapters.setdefault(name, {'name': name, 'ipv4': [], 'netmask': [], 'mac': '',
                                           'is_usb_ethernet': bool(re.search(r'eth|usb|enx', name, re.I))})
            a['ipv4'].append(ip)
            a['netmask'].append(str(ipaddress.ip_network(f'0.0.0.0/{pfx}').netmask))
    return list(adapters.values())


def ping(ip, count=4):
    if not is_allowed_target(ip):
        return {'ok': False, 'error': 'Only private / link-local addresses are allowed.'}
    system = platform.system()
    cnt = str(max(1, min(count, 10)))
    cmd = ['ping', '-n', cnt, ip] if system == 'Windows' else ['ping', '-c', cnt, '-W', '2', ip]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        out = p.stdout + p.stderr
        got = len(re.findall(r'(?:ttl|TTL)=', out))
        return {'ok': got > 0, 'replies': got, 'requested': int(cnt), 'output': out[-1500:]}
    except Exception as exc:
        return {'ok': False, 'error': str(exc)[:200]}
