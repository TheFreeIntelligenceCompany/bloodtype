"""A WebSocket server on 127.0.0.1 that takes a set number of connections and prints each one.

argv: certificate file, highest TLS version (1.2 or 1.3), `none`, `http` or `https` (a CONNECT
proxy in front, on the same port), what to do after the opening handshake, connections to take.
"""
import base64, hashlib, os, socket, ssl, sys, time

cert, version, proxy, mode, count = sys.argv[1:6]
HERE = os.path.dirname(os.path.abspath(__file__))
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain(os.path.join(HERE, cert))
ctx.maximum_version = ssl.TLSVersion.TLSv1_2 if version == '1.2' else ssl.TLSVersion.TLSv1_3
# Every byte value, and lines that `openssl s_client` would take as commands.
BINARY = b'\nQ\nR\nB\n' + bytes(range(256)) * 200


class Raw:
    def __init__(self, s): self.s = s
    def recv(self): return self.s.recv(65536)
    def send(self, b): self.s.sendall(b)


class Tls:
    def __init__(self, below):
        self.below = below
        self.inp, self.out = ssl.MemoryBIO(), ssl.MemoryBIO()
        self.obj = ctx.wrap_bio(self.inp, self.out, server_side=True)
        self.run(self.obj.do_handshake)
        print('tls', self.obj.version(), self.obj.cipher()[0].split('-')[0].split('_')[0])
    def push(self):
        b = self.out.read()
        if b: self.below.send(b)
    def run(self, f):
        while True:
            try:
                r = f()
                self.push()
                return r
            except ssl.SSLWantReadError:
                self.push()
                b = self.below.recv()
                if not b: raise EOFError()
                self.inp.write(b)
            except ssl.SSLError:
                self.push()
                raise
    def recv(self): return self.run(lambda: self.obj.read(65536))
    def send(self, b): self.run(lambda: self.obj.write(b))


class Buffered:
    def __init__(self, io): self.io, self.buf = io, b''
    def need(self, n):
        while len(self.buf) < n:
            b = self.io.recv()
            if not b: raise EOFError()
            self.buf += b
    def head(self):
        while b'\r\n\r\n' not in self.buf: self.need(len(self.buf) + 1)
        h, self.buf = self.buf.split(b'\r\n\r\n', 1)
        return h.decode().split('\r\n')
    def frame(self):
        self.need(2)
        first, n, at = self.buf[0], self.buf[1] & 127, 2
        if n >= 126:
            at = 4 if n == 126 else 10
            self.need(at)
            n = int.from_bytes(self.buf[2:at], 'big')
        self.need(at + 4 + n)
        mask = self.buf[at:at + 4]
        body = bytes(x ^ mask[i & 3] for i, x in enumerate(self.buf[at + 4:at + 4 + n]))
        self.buf = self.buf[at + 4 + n:]
        return first, body


def frame(first, body):
    n = len(body)
    head = bytes([first, n]) if n < 126 else bytes([first, 126]) + n.to_bytes(2, 'big')
    return head + body


def talk(conn, first):
    io = Raw(conn)
    if mode == 'no-cipher' and first:
        # A server too old to read `supported_versions` knows none of TLS 1.3's cipher suites.
        io.recv()
        io.send(bytes([21, 3, 3, 0, 2, 2, 40]))
        print('no cipher')
        return
    if proxy == 'https': io = Tls(io)
    if proxy != 'none':
        print(Buffered(io).head())
        io.send(b'HTTP/1.1 200 Connection Established\r\n\r\n')
    io = Tls(io)
    peer = Buffered(io)
    head = {l.split(': ', 1)[0].lower(): l.split(': ', 1)[1] for l in peer.head()[1:]}
    print('authorization', head.get('authorization'))
    accept = base64.b64encode(hashlib.sha1((head['sec-websocket-key'] + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode()
    io.send(('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: %s\r\n\r\n' % accept).encode())
    if mode == 'silent':
        # Only the end of the connection comes back.
        try: print(peer.frame())
        except EOFError: print('closed')
        return
    if mode == 'cut': return
    for turn in range(2):
        first, body = peer.frame()
        print('turn', hex(first), len(body), body == BINARY)
        io.send(frame(0x89, b'ping') + frame(0x82, body))
        first, body = peer.frame()
        print(hex(first), body)
    print(hex(peer.frame()[0]))


listener = socket.socket()
listener.bind(('127.0.0.1', 0))
listener.listen(8)
listener.settimeout(20)
print(listener.getsockname()[1], flush=True)
for i in range(int(count)):
    conn, _ = listener.accept()
    conn.settimeout(10)
    try:
        talk(conn, i == 0)
    except ssl.SSLError as e:
        # OpenSSL's versions put different words before the alert's name.
        print('refused', e.reason.split('ALERT_')[-1])
    except (EOFError, OSError) as e:
        print('lost', type(e).__name__)
    conn.close()
