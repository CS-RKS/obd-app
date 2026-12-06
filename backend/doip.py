"""Read-only DoIP (ISO 13400) client + a local simulator for self-test.

No vehicle programming: only routing activation, UDS ReadDataByIdentifier (0x22)
and ReadDTCInformation (0x19) are implemented. There is deliberately NO write,
WriteDataByIdentifier, RoutineControl, SecurityAccess or ECUReset.
"""
import socket
import struct
import threading
import time

PROTO = 0x02  # ISO 13400-2:2012
TCP_PORT = 13400
UDP_PORT = 13400

# Payload types
PT_VEHICLE_ID_REQ = 0x0001
PT_VEHICLE_ANNOUNCE = 0x0004
PT_ROUTING_ACT_REQ = 0x0005
PT_ROUTING_ACT_RESP = 0x0006
PT_DIAG = 0x8001
PT_DIAG_ACK = 0x8002
PT_DIAG_NACK = 0x8003

# Standard ISO/UDS identification DIDs (not vehicle-specific coding values)
STD_DIDS = {
    0xF190: 'VIN',
    0xF187: 'Spare part number',
    0xF189: 'Software version',
    0xF191: 'Hardware number',
    0xF18C: 'ECU serial number',
    0xF197: 'System / ECU name',
    0xF195: 'Software fingerprint',
    0xF1A2: 'ODX / dataset version',
}


def _frame(ptype, payload=b''):
    return struct.pack('>BBHI', PROTO, 0xFF ^ PROTO, ptype, len(payload)) + payload


def _recvn(sock, n):
    buf = b''
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            break
        buf += chunk
    return buf


def _recv_frame(sock):
    hdr = _recvn(sock, 8)
    if len(hdr) < 8:
        return None, None
    _pv, _ipv, ptype, plen = struct.unpack('>BBHI', hdr)
    payload = _recvn(sock, plen) if plen else b''
    return ptype, payload


def _ascii(data):
    try:
        t = bytes(b for b in data if 31 < b < 127).decode('ascii').strip()
        return t
    except Exception:
        return ''


class DoIPClient:
    def __init__(self, ip, port=TCP_PORT, source=0x0E00, target=0x1001, timeout=5):
        self.ip = ip
        self.port = port
        self.source = source
        self.target = target
        self.timeout = timeout
        self.sock = None
        self.log = []

    def _log(self, direction, text):
        self.log.append({'t': round(time.time(), 3), 'dir': direction, 'msg': text})

    def connect(self):
        self.sock = socket.create_connection((self.ip, self.port), timeout=self.timeout)
        self.sock.settimeout(self.timeout)
        self._log('info', f'TCP connected to {self.ip}:{self.port}')

    def close(self):
        if self.sock:
            try:
                self.sock.close()
            finally:
                self.sock = None

    def routing_activation(self, act_type=0x00):
        payload = struct.pack('>HB', self.source, act_type) + b'\x00\x00\x00\x00'
        self.sock.sendall(_frame(PT_ROUTING_ACT_REQ, payload))
        self._log('tx', f'routing activation (source 0x{self.source:04X})')
        ptype, pl = _recv_frame(self.sock)
        if ptype != PT_ROUTING_ACT_RESP or len(pl) < 5:
            raise RuntimeError(f'Unexpected routing response 0x{ptype:04X}' if ptype else 'No response')
        _client, entity, code = struct.unpack('>HHB', pl[:5])
        self._log('rx', f'routing activation response code 0x{code:02X}, entity 0x{entity:04X}')
        if code != 0x10:
            raise RuntimeError(f'Routing activation refused (code 0x{code:02X})')
        return entity

    def _diag(self, uds):
        payload = struct.pack('>HH', self.source, self.target) + uds
        self.sock.sendall(_frame(PT_DIAG, payload))
        self._log('tx', 'UDS ' + uds.hex().upper())
        for _ in range(5):
            ptype, pl = _recv_frame(self.sock)
            if ptype is None:
                return None
            if ptype == PT_DIAG_ACK:
                self._log('rx', 'diagnostic ack')
                continue
            if ptype == PT_DIAG_NACK:
                raise RuntimeError('Diagnostic negative ack 0x%02X' % (pl[4] if len(pl) > 4 else 0))
            if ptype == PT_DIAG:
                resp = pl[4:]
                self._log('rx', 'UDS ' + resp.hex().upper())
                return resp
        return None

    def read_did(self, did):
        resp = self._diag(b'\x22' + struct.pack('>H', did))
        if not resp:
            return {'did': did, 'ok': False, 'reason': 'no response'}
        if resp[0] == 0x7F:
            nrc = resp[2] if len(resp) > 2 else 0
            return {'did': did, 'ok': False, 'reason': f'negative response NRC 0x{nrc:02X}'}
        if resp[0] == 0x62 and len(resp) >= 3 and struct.unpack('>H', resp[1:3])[0] == did:
            data = resp[3:]
            return {'did': did, 'ok': True, 'hex': data.hex().upper(), 'ascii': _ascii(data)}
        return {'did': did, 'ok': False, 'reason': 'malformed response'}

    def read_identification(self):
        out = {}
        for did, label in STD_DIDS.items():
            r = self.read_did(did)
            out[f'{did:04X}'] = {'label': label, **r}
        return out

    def read_dtc(self):
        # ReadDTCInformation, subfunction 0x02 (reportDTCByStatusMask), mask 0xFF
        resp = self._diag(b'\x19\x02\xFF')
        if not resp or resp[0] != 0x59:
            return {'ok': False, 'raw': resp.hex().upper() if resp else None}
        body = resp[3:]  # skip 59 02 <availabilityMask>
        dtcs = []
        for i in range(0, len(body) - 3, 4):
            code = body[i] << 16 | body[i + 1] << 8 | body[i + 2]
            status = body[i + 3]
            letter = 'PCBU'[(body[i] >> 6) & 3]
            dtcs.append({'code': f'{letter}{(body[i] >> 4) & 3}{body[i] & 0x0F:X}{body[i+1]:02X}', 'status': f'0x{status:02X}', 'raw': f'{code:06X}'})
        return {'ok': True, 'dtcs': dtcs}


# ----------------------------------------------------------------------------
# Local simulator — used only for self-test. It is NOT a real vehicle.
# ----------------------------------------------------------------------------
class DoIPSimulator(threading.Thread):
    def __init__(self, host='127.0.0.1', port=13400, logical=0x1001, dids=None):
        super().__init__(daemon=True)
        self.host = host
        self.port = port
        self.logical = logical
        self.dids = dids or {
            0xF190: b'W1N4N4HB7MJ165584',
            0xF187: b'A2479005112',
            0xF189: b'0396',
            0xF191: b'H19',
            0xF197: b'HU_MBUX_NTG6_SIM',
        }
        self._srv = None
        self.ready = threading.Event()

    def run(self):
        self._srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._srv.bind((self.host, self.port))
        self._srv.listen(1)
        self._srv.settimeout(5)
        self.ready.set()
        try:
            conn, _ = self._srv.accept()
        except socket.timeout:
            return
        with conn:
            conn.settimeout(5)
            while True:
                ptype, pl = _recv_frame(conn)
                if ptype is None:
                    break
                if ptype == PT_ROUTING_ACT_REQ:
                    src = struct.unpack('>H', pl[:2])[0]
                    conn.sendall(_frame(PT_ROUTING_ACT_RESP, struct.pack('>HHB', src, self.logical, 0x10) + b'\x00\x00\x00\x00'))
                elif ptype == PT_DIAG:
                    sa, ta = struct.unpack('>HH', pl[:4])
                    uds = pl[4:]
                    conn.sendall(_frame(PT_DIAG_ACK, struct.pack('>HHB', ta, sa, 0x00)))
                    if uds[0] == 0x22:
                        did = struct.unpack('>H', uds[1:3])[0]
                        if did in self.dids:
                            resp = b'\x62' + uds[1:3] + self.dids[did]
                        else:
                            resp = b'\x7F\x22\x31'  # requestOutOfRange
                    elif uds[0] == 0x19:
                        resp = b'\x59\x02\xFF' + b'\x92\x3F\x00\x08'  # one sample DTC
                    else:
                        resp = b'\x7F' + bytes([uds[0], 0x11])  # serviceNotSupported
                    conn.sendall(_frame(PT_DIAG, struct.pack('>HH', ta, sa) + resp))

    def stop(self):
        if self._srv:
            try:
                self._srv.close()
            except Exception:
                pass
