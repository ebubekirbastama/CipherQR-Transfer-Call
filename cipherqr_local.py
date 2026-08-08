#!/usr/bin/env python3
import http.server
import socketserver
import socket
import json
import secrets
import time
import webbrowser
import threading
import uuid
import mimetypes
import shutil
import ssl
import hashlib
import base64
import ipaddress
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse, parse_qs

APP_DIR = Path(__file__).resolve().parent
HTML_PATH = APP_DIR / "index.html"
SECRET_PATH = APP_DIR / ".cipherqr_secret"
PORT = 8765
MAX_BODY = 20 * 1024 * 1024  # JSON + base64 overhead dahil

devices = {}
messages = []
msg_counter = 0
signal_counter = 0
lock = threading.Lock()

FILES_DIR = APP_DIR / "cipherqr_files"
UPLOAD_DIR = APP_DIR / "cipherqr_uploads"
FILES_DIR.mkdir(exist_ok=True)
UPLOAD_DIR.mkdir(exist_ok=True)

uploads = {}
call_signals = []
active_rooms = {}


# ================= HTTPS / LOCAL CA =================
CERT_DIR = APP_DIR / "certs"
CERT_DIR.mkdir(exist_ok=True)
CA_KEY_PATH = CERT_DIR / "cipherqr_root_ca.key"
CA_CERT_PATH = CERT_DIR / "cipherqr_root_ca.crt"
SERVER_KEY_PATH = CERT_DIR / "cipherqr_server.key"
SERVER_CERT_PATH = CERT_DIR / "cipherqr_server.crt"
SERVER_IP_PATH = CERT_DIR / "server_ip.txt"

def _der_len(n):
    if n < 0x80:
        return bytes([n])
    b = n.to_bytes((n.bit_length() + 7)//8, "big")
    return bytes([0x80 | len(b)]) + b

def _der(tag, content):
    return bytes([tag]) + _der_len(len(content)) + content

def _seq(*items): return _der(0x30, b"".join(items))
def _set(*items): return _der(0x31, b"".join(items))
def _int(n):
    if n == 0: b = b"\x00"
    else:
        b = n.to_bytes((n.bit_length()+7)//8, "big")
        if b[0] & 0x80: b = b"\x00" + b
    return _der(0x02, b)
def _oid(oid):
    p = [int(x) for x in oid.split(".")]
    out = bytes([40*p[0] + p[1]])
    for n in p[2:]:
        stack = [n & 0x7f]
        n >>= 7
        while n:
            stack.append(0x80 | (n & 0x7f))
            n >>= 7
        out += bytes(reversed(stack))
    return _der(0x06, out)
def _null(): return b"\x05\x00"
def _utf8(s): return _der(0x0c, s.encode("utf-8"))
def _octet(b): return _der(0x04, b)
def _bitstr(b): return _der(0x03, b"\x00" + b)
def _ctx(n, content, constructed=True):
    return _der((0xa0 if constructed else 0x80) + n, content)
def _utc(dt):
    dt = dt.astimezone(timezone.utc)
    s = dt.strftime("%y%m%d%H%M%SZ").encode()
    return _der(0x17, s)
def _name(cn):
    return _seq(_set(_seq(_oid("2.5.4.3"), _utf8(cn))))

def _pem(label, der):
    b = base64.b64encode(der).decode("ascii")
    lines = "\n".join(b[i:i+64] for i in range(0, len(b), 64))
    return f"-----BEGIN {label}-----\n{lines}\n-----END {label}-----\n"

def _is_probable_prime(n, rounds=24):
    if n < 2: return False
    small = [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47]
    for p in small:
        if n == p: return True
        if n % p == 0: return False
    d, s = n-1, 0
    while d % 2 == 0:
        s += 1; d //= 2
    for _ in range(rounds):
        a = 2 + secrets.randbelow(n-3)
        x = pow(a, d, n)
        if x in (1, n-1): continue
        for __ in range(s-1):
            x = pow(x, 2, n)
            if x == n-1: break
        else:
            return False
    return True

def _gen_prime(bits):
    while True:
        n = secrets.randbits(bits) | (1 << (bits-1)) | 1
        if _is_probable_prime(n):
            return n

def _gen_rsa(bits=2048):
    e = 65537
    while True:
        p = _gen_prime(bits//2)
        q = _gen_prime(bits//2)
        if p == q: continue
        phi = (p-1)*(q-1)
        if math.gcd(e, phi) == 1:
            break
    if p < q: p, q = q, p
    n = p*q
    d = pow(e, -1, phi)
    dp = d % (p-1); dq = d % (q-1); qi = pow(q, -1, p)
    return {"n":n,"e":e,"d":d,"p":p,"q":q,"dp":dp,"dq":dq,"qi":qi}

def _rsa_private_der(k):
    return _seq(_int(0), _int(k["n"]), _int(k["e"]), _int(k["d"]),
                _int(k["p"]), _int(k["q"]), _int(k["dp"]), _int(k["dq"]), _int(k["qi"]))

def _rsa_public_spki(k):
    rsa_pub = _seq(_int(k["n"]), _int(k["e"]))
    alg = _seq(_oid("1.2.840.113549.1.1.1"), _null())
    return _seq(alg, _bitstr(rsa_pub))

def _rsa_sign_sha256(k, data):
    digest = hashlib.sha256(data).digest()
    digest_info = bytes.fromhex("3031300d060960864801650304020105000420") + digest
    klen = (k["n"].bit_length()+7)//8
    ps = b"\xff" * (klen - len(digest_info) - 3)
    em = b"\x00\x01" + ps + b"\x00" + digest_info
    sig = pow(int.from_bytes(em, "big"), k["d"], k["n"])
    return sig.to_bytes(klen, "big")

def _sig_alg():
    return _seq(_oid("1.2.840.113549.1.1.11"), _null())

def _extension(oid, value_der, critical=False):
    parts = [_oid(oid)]
    if critical: parts.append(_der(0x01, b"\xff"))
    parts.append(_octet(value_der))
    return _seq(*parts)

def _make_cert(subject_cn, issuer_cn, subject_key, issuer_key, serial, is_ca=False, ip_san=None, days=3650):
    now = datetime.now(timezone.utc) - timedelta(minutes=5)
    until = now + timedelta(days=days)
    version = _ctx(0, _int(2))
    validity = _seq(_utc(now), _utc(until))
    spki = _rsa_public_spki(subject_key)
    exts = []
    if is_ca:
        exts.append(_extension("2.5.29.19", _seq(_der(0x01,b"\xff")), critical=True))  # CA=TRUE
        exts.append(_extension("2.5.29.15", _bitstr(bytes([0x06])), critical=True))    # keyCertSign + cRLSign
    else:
        exts.append(_extension("2.5.29.19", _seq(), critical=True))
        exts.append(_extension("2.5.29.15", _bitstr(bytes([0xA0])), critical=True))    # digitalSignature + keyEncipherment
        eku = _seq(_oid("1.3.6.1.5.5.7.3.1"))  # serverAuth
        exts.append(_extension("2.5.29.37", eku))
        sans = [_der(0x82, b"localhost")]
        if ip_san:
            sans.append(_der(0x87, ipaddress.ip_address(ip_san).packed))
        exts.append(_extension("2.5.29.17", _seq(*sans)))
    tbs = _seq(
        version, _int(serial), _sig_alg(), _name(issuer_cn), validity,
        _name(subject_cn), spki, _ctx(3, _seq(*exts))
    )
    sig = _rsa_sign_sha256(issuer_key, tbs)
    return _seq(tbs, _sig_alg(), _bitstr(sig))

def _load_rsa_private_pem(path):
    txt = Path(path).read_text(encoding="ascii")
    b64 = "".join(line.strip() for line in txt.splitlines() if not line.startswith("-----"))
    der = base64.b64decode(b64)
    # Minimal DER parser for PKCS#1 integers
    pos = 0
    def read_tlv():
        nonlocal pos
        tag = der[pos]; pos += 1
        ln = der[pos]; pos += 1
        if ln & 0x80:
            n = ln & 0x7f
            ln = int.from_bytes(der[pos:pos+n], "big"); pos += n
        val = der[pos:pos+ln]; pos += ln
        return tag, val
    tag, seq = read_tlv()
    inner = seq
    pos2 = 0
    vals = []
    while pos2 < len(inner):
        tag = inner[pos2]; pos2 += 1
        ln = inner[pos2]; pos2 += 1
        if ln & 0x80:
            n = ln & 0x7f
            ln = int.from_bytes(inner[pos2:pos2+n], "big"); pos2 += n
        val = inner[pos2:pos2+ln]; pos2 += ln
        if tag == 0x02:
            vals.append(int.from_bytes(val, "big"))
    if len(vals) < 9:
        raise ValueError("RSA anahtarı okunamadı")
    _, n,e,d,p,q,dp,dq,qi = vals[:9]
    return {"n":n,"e":e,"d":d,"p":p,"q":q,"dp":dp,"dq":dq,"qi":qi}

def ensure_https_certs(lan_ip):
    # Root CA bir kez oluşturulur.
    if not CA_KEY_PATH.exists() or not CA_CERT_PATH.exists():
        print("Yerel HTTPS kök sertifikası oluşturuluyor (ilk çalıştırmada birkaç saniye sürebilir)...")
        ca_key = _gen_rsa(2048)
        ca_der = _make_cert("CipherQR Local Root CA", "CipherQR Local Root CA",
                            ca_key, ca_key, secrets.randbits(63), is_ca=True, days=3650)
        CA_KEY_PATH.write_text(_pem("RSA PRIVATE KEY", _rsa_private_der(ca_key)), encoding="ascii")
        CA_CERT_PATH.write_text(_pem("CERTIFICATE", ca_der), encoding="ascii")
    else:
        ca_key = _load_rsa_private_pem(CA_KEY_PATH)

    old_ip = SERVER_IP_PATH.read_text(encoding="utf-8").strip() if SERVER_IP_PATH.exists() else ""
    if (not SERVER_KEY_PATH.exists() or not SERVER_CERT_PATH.exists() or old_ip != lan_ip):
        print(f"HTTPS sunucu sertifikası hazırlanıyor: {lan_ip}")
        srv_key = _gen_rsa(2048)
        srv_der = _make_cert(
            f"CipherQR Local {lan_ip}", "CipherQR Local Root CA",
            srv_key, ca_key, secrets.randbits(63), is_ca=False, ip_san=lan_ip, days=825
        )
        SERVER_KEY_PATH.write_text(_pem("RSA PRIVATE KEY", _rsa_private_der(srv_key)), encoding="ascii")
        SERVER_CERT_PATH.write_text(_pem("CERTIFICATE", srv_der), encoding="ascii")
        SERVER_IP_PATH.write_text(lan_ip, encoding="utf-8")

    # Android/Windows kurulum kolaylığı için .cer kopyası.
    cer_path = CERT_DIR / "CipherQR_Local_Root_CA.cer"
    cer_path.write_text(CA_CERT_PATH.read_text(encoding="ascii"), encoding="ascii")
    return cer_path


def get_or_create_token():
    if SECRET_PATH.exists():
        t = SECRET_PATH.read_text(encoding="utf-8").strip()
        if len(t) >= 32:
            return t
    t = secrets.token_urlsafe(32)
    SECRET_PATH.write_text(t, encoding="utf-8")
    return t

TOKEN = get_or_create_token()

def local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"
    finally:
        s.close()

LAN_IP = local_ip()
PAIR_URL = f"https://{LAN_IP}:{PORT}/?pair={TOKEN}&role=phone"
PC_URL = f"https://localhost:{PORT}/?pair={TOKEN}&role=pc"

def clean_devices():
    now = time.time()
    stale = [k for k,v in devices.items() if now - v.get("last_seen", 0) > 20]
    for k in stale:
        devices.pop(k, None)

class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "CipherQRLocal/1.0"

    def log_message(self, fmt, *args):
        return

    def _cors_and_cache_headers(self, content_type="application/json; charset=utf-8"):
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")

    def _send_json(self, obj, status=200):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self._cors_and_cache_headers()
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_text(self, text, status=400):
        data = text.encode("utf-8")
        self.send_response(status)
        self._cors_and_cache_headers("text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _query(self):
        return parse_qs(urlparse(self.path).query)

    def _authorized(self):
        q = self._query()
        return q.get("token", [""])[0] == TOKEN

    def _read_raw(self, max_bytes=5 * 1024 * 1024):
        try:
            n = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ValueError("Geçersiz Content-Length")
        if n < 0 or n > max_bytes:
            raise ValueError("İstek boyutu geçersiz veya çok büyük")
        return self.rfile.read(n)

    def _read_json(self):
        try:
            n = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ValueError("Geçersiz Content-Length")
        if n <= 0 or n > MAX_BODY:
            raise ValueError("İstek boyutu geçersiz veya çok büyük")
        raw = self.rfile.read(n)
        return json.loads(raw.decode("utf-8"))

    def _send_file(self, path, download_name=None, mime=None):
        path = Path(path)
        if not path.exists() or not path.is_file():
            self._send_text("Dosya bulunamadı.", 404)
            return
        size = path.stat().st_size
        self.send_response(200)
        self.send_header("Content-Type", mime or mimetypes.guess_type(str(path))[0] or "application/octet-stream")
        self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "no-store")
        if download_name:
            safe = download_name.replace('"', '')
            self.send_header("Content-Disposition", f'attachment; filename="{safe}"')
        self.end_headers()
        with path.open("rb") as f:
            shutil.copyfileobj(f, self.wfile, length=1024*1024)

    def do_GET(self):
        global messages
        parsed = urlparse(self.path)

        if parsed.path == "/":
            data = HTML_PATH.read_bytes()
            self.send_response(200)
            self._cors_and_cache_headers("text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        if parsed.path == "/ca":
            ca_path = CERT_DIR / "CipherQR_Local_Root_CA.cer"
            if not ca_path.exists():
                self._send_text("CA sertifikası bulunamadı.", 404)
                return
            self._send_file(ca_path, "CipherQR_Local_Root_CA.cer", "application/x-x509-ca-cert")
            return

        if not self._authorized():
            self._send_text("Yetkisiz erişim.", 403)
            return

        if parsed.path == "/api/info":
            self._send_json({
                "pair_url": PAIR_URL,
                "lan_ip": LAN_IP,
                "port": PORT,
                "server_time": time.time()
            })
            return

        if parsed.path == "/api/devices":
            with lock:
                clean_devices()
                out = []
                for d in devices.values():
                    out.append({
                        "device_id": d["device_id"],
                        "name": d["name"],
                        "role": d["role"],
                        "last_seen": d["last_seen"]
                    })
            self._send_json(out)
            return

        if parsed.path == "/api/file/download":
            q = self._query()
            file_id = q.get("file_id", [""])[0]
            meta_path = FILES_DIR / (file_id + ".json")
            data_path = FILES_DIR / (file_id + ".bin")
            if not meta_path.exists() or not data_path.exists():
                self._send_text("Dosya bulunamadı.", 404)
                return
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
            except Exception:
                self._send_text("Dosya metadatası bozuk.", 500)
                return
            self._send_file(data_path, meta.get("name"), meta.get("mime"))
            return

        if parsed.path == "/api/call/rooms":
            now = time.time()
            with lock:
                stale = [rid for rid,room in active_rooms.items()
                         if (not room.get("active")) or now - room.get("last_seen",0) > 12]
                for rid in stale:
                    active_rooms.pop(rid, None)
                out = [{
                    "room_id": room["room_id"],
                    "host_id": room["host_id"],
                    "host_name": room["host_name"],
                    "mode": room["mode"],
                    "participant_count": room.get("participant_count",1),
                    "last_seen": room["last_seen"]
                } for room in active_rooms.values()]
            self._send_json(out)
            return

        if parsed.path == "/api/call/signals":
            q = self._query()
            device = q.get("device", [""])[0]
            try:
                since = int(q.get("since", ["0"])[0])
            except ValueError:
                since = 0
            with lock:
                out = [s for s in call_signals if s["to"] == device and s["id"] > since]
                if len(call_signals) > 1000:
                    del call_signals[:-500]
            self._send_json(out)
            return

        if parsed.path == "/api/messages":
            q = self._query()
            device = q.get("device", [""])[0]
            try:
                since = int(q.get("since", ["0"])[0])
            except ValueError:
                since = 0
            with lock:
                out = [m for m in messages if m["to"] == device and m["id"] > since]
                # RAM kullanımını sınırlamak için eski mesajları tutma.
                if len(messages) > 200:
                    messages = messages[-200:]
            self._send_json(out)
            return

        self._send_text("Bulunamadı.", 404)

    def do_POST(self):
        global msg_counter, messages, signal_counter
        parsed = urlparse(self.path)

        if not self._authorized():
            self._send_text("Yetkisiz erişim.", 403)
            return

        if parsed.path == "/api/file/chunk":
            q = self._query()
            upload_id = q.get("upload_id", [""])[0]
            try:
                part = int(q.get("part", ["-1"])[0])
            except ValueError:
                part = -1
            with lock:
                up = uploads.get(upload_id)
            if not up:
                self._send_text("Yükleme oturumu bulunamadı.", 404)
                return
            if part != up["next_part"]:
                self._send_text("Parça sırası geçersiz.", 409)
                return
            try:
                raw = self._read_raw(5 * 1024 * 1024)
            except Exception as e:
                self._send_text("Parça okunamadı: " + str(e), 400)
                return
            try:
                with open(up["tmp_path"], "ab") as f:
                    f.write(raw)
                with lock:
                    up["received"] += len(raw)
                    up["next_part"] += 1
                    up["last_seen"] = time.time()
                self._send_json({"ok": True, "received": up["received"]})
            except Exception as e:
                self._send_text("Dosya yazılamadı: " + str(e), 500)
            return

        try:
            body = self._read_json()
        except Exception as e:
            self._send_text("JSON hatası: " + str(e), 400)
            return

        if parsed.path == "/api/register":
            device_id = str(body.get("device_id", ""))[:100]
            name = str(body.get("name", "Cihaz"))[:80]
            role = str(body.get("role", "device"))[:20]
            if not device_id:
                self._send_text("device_id gerekli.", 400)
                return
            with lock:
                devices[device_id] = {
                    "device_id": device_id,
                    "name": name,
                    "role": role,
                    "last_seen": time.time()
                }
                clean_devices()
            self._send_json({"ok": True})
            return

        if parsed.path == "/api/file/init":
            sender = str(body.get("from", ""))[:100]
            sender_name = str(body.get("from_name", "Cihaz"))[:80]
            target = str(body.get("to", ""))[:100]
            name = str(body.get("name", "dosya"))[:255]
            mime = str(body.get("mime", "application/octet-stream"))[:150]
            try:
                size = int(body.get("size", 0))
            except Exception:
                size = 0
            if not sender or not target or size < 0:
                self._send_text("Geçersiz dosya bilgisi.", 400)
                return
            upload_id = uuid.uuid4().hex
            tmp_path = UPLOAD_DIR / (upload_id + ".part")
            tmp_path.write_bytes(b"")
            with lock:
                uploads[upload_id] = {
                    "upload_id": upload_id,
                    "from": sender,
                    "from_name": sender_name,
                    "to": target,
                    "name": name,
                    "mime": mime,
                    "size": size,
                    "received": 0,
                    "next_part": 0,
                    "tmp_path": str(tmp_path),
                    "last_seen": time.time()
                }
            self._send_json({"ok": True, "upload_id": upload_id})
            return

        if parsed.path == "/api/file/finish":
            upload_id = str(body.get("upload_id", ""))
            with lock:
                up = uploads.get(upload_id)
            if not up:
                self._send_text("Yükleme oturumu bulunamadı.", 404)
                return
            if up["received"] != up["size"]:
                self._send_text(f"Dosya eksik: {up['received']} / {up['size']} byte", 409)
                return
            file_id = uuid.uuid4().hex
            final_path = FILES_DIR / (file_id + ".bin")
            meta_path = FILES_DIR / (file_id + ".json")
            try:
                Path(up["tmp_path"]).replace(final_path)
                meta = {
                    "file_id": file_id,
                    "name": up["name"],
                    "mime": up["mime"],
                    "size": up["size"],
                    "from": up["from"],
                    "from_name": up["from_name"],
                    "to": up["to"],
                    "ts": time.time()
                }
                meta_path.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
                with lock:
                    msg_counter += 1
                    messages.append({
                        "id": msg_counter,
                        "ts": time.time(),
                        "from": up["from"],
                        "from_name": up["from_name"],
                        "to": up["to"],
                        "envelope": {
                            "mode": "lan-http-v1",
                            "payload": {
                                "kind": "file_server",
                                "file_id": file_id,
                                "name": up["name"],
                                "mime": up["mime"],
                                "size": up["size"]
                            }
                        }
                    })
                    uploads.pop(upload_id, None)
                self._send_json({"ok": True, "file_id": file_id})
            except Exception as e:
                self._send_text("Dosya tamamlanamadı: " + str(e), 500)
            return

        if parsed.path == "/api/call/room/update":
            room_id = str(body.get("room_id",""))[:120]
            host_id = str(body.get("host_id",""))[:100]
            host_name = str(body.get("host_name","Cihaz"))[:80]
            mode = str(body.get("mode","audio"))[:20]
            active = bool(body.get("active", True))
            try:
                participant_count = max(1, int(body.get("participant_count",1)))
            except Exception:
                participant_count = 1
            if not room_id or not host_id:
                self._send_text("Geçersiz oda bilgisi.",400)
                return
            with lock:
                if active:
                    active_rooms[room_id] = {
                        "room_id": room_id,
                        "host_id": host_id,
                        "host_name": host_name,
                        "mode": mode if mode in ("audio","video") else "audio",
                        "participant_count": participant_count,
                        "active": True,
                        "last_seen": time.time()
                    }
                else:
                    active_rooms.pop(room_id, None)
            self._send_json({"ok":True})
            return

        if parsed.path == "/api/call/signal":
            sender = str(body.get("from", ""))[:100]
            sender_name = str(body.get("from_name", "Cihaz"))[:80]
            target = str(body.get("to", ""))[:100]
            signal = body.get("signal")
            if not sender or not target or not isinstance(signal, dict):
                self._send_text("Geçersiz sinyal.", 400)
                return
            with lock:
                signal_counter += 1
                call_signals.append({
                    "id": signal_counter,
                    "ts": time.time(),
                    "from": sender,
                    "from_name": sender_name,
                    "to": target,
                    "signal": signal
                })
            self._send_json({"ok": True, "id": signal_counter})
            return

        if parsed.path == "/api/send":
            sender = str(body.get("from", ""))[:100]
            sender_name = str(body.get("from_name", "Cihaz"))[:80]
            target = str(body.get("to", ""))[:100]
            envelope = body.get("envelope")
            if not sender or not target or not isinstance(envelope, dict):
                self._send_text("Eksik veya geçersiz paket.", 400)
                return

            # V5: Envelope yapısını sunucu değiştirmeden aynen taşır.
            # Böylece hem eski AES paketleri hem de yeni LAN-HTTP paketleri
            # istemciler arasında bozulmadan iletilebilir.
            with lock:
                msg_counter += 1
                msg = {
                    "id": msg_counter,
                    "ts": time.time(),
                    "from": sender,
                    "from_name": sender_name,
                    "to": target,
                    "envelope": envelope
                }
                messages.append(msg)
            self._send_json({"ok": True, "id": msg_counter})
            return

        self._send_text("Bulunamadı.", 404)

class ThreadingServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

def main():
    if not HTML_PATH.exists():
        print("index.html bulunamadı.")
        input("Çıkmak için Enter...")
        return

    ca_path = ensure_https_certs(LAN_IP)

    print("=" * 68)
    print(" CipherQR Local V8 HTTPS")
    print("=" * 68)
    print(f" PC paneli : {PC_URL}")
    print(f" Telefon   : {PAIR_URL}")
    print()
    print(" SES / VIDEO ICIN TELEFONDA 1 KEZ SERTIFIKA KURULUMU GEREKIR:")
    print(f" 1) Telefonda once su adresi acin: https://{LAN_IP}:{PORT}/ca")
    print(" 2) 'CipherQR_Local_Root_CA.cer' dosyasini indirin.")
    print(" 3) Android: Ayarlar > Guvenlik > Sifreleme ve kimlik bilgileri")
    print("    > Sertifika yukle > CA sertifikasi yoluyla yukleyin.")
    print(" 4) Chrome'u tamamen kapatip yeniden acin, sonra QR kodunu okutun.")
    print()
    print("Not: Sertifika yuklu degilse sayfa guvenli baglam sayilmaz;")
    print("mikrofon/kamera acilmaz.")
    print("Kapatmak icin Ctrl+C.")
    print("=" * 68)

    server = ThreadingServer(("0.0.0.0", PORT), Handler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile=str(SERVER_CERT_PATH), keyfile=str(SERVER_KEY_PATH))
    server.socket = context.wrap_socket(server.socket, server_side=True)
    threading.Timer(0.8, lambda: webbrowser.open(PC_URL)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nCipherQR Local kapatılıyor...")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
