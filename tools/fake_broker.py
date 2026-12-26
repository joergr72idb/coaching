#!/usr/bin/env python3
"""A pretend MQTT broker for unit 11: it listens on 127.0.0.1:18830 (not the real broker's 1883),
prints every byte it receives in decimal - the way the Atari's PUT #1 lines write them - decodes
CONNECT and PUBLISH, answers CONNECT with a CONNACK, and forwards nothing to anybody.

    python3 tools/fake_broker.py            # Ctrl+C to stop
    python3 tools/fake_broker.py --port N
"""
import argparse
import socket
import sys

sys.stdout.reconfigure(line_buffering=True)

NAMES = {1: "CONNECT", 2: "CONNACK", 3: "PUBLISH", 12: "PINGREQ", 14: "DISCONNECT"}


def decode(pkt):
    kind, flags = pkt[0] >> 4, pkt[0] & 15
    body = pkt[2:]
    name = NAMES.get(kind, "type %d" % kind)
    if kind == 1:
        plen = body[0] * 256 + body[1]
        proto = body[2:2 + plen].decode("latin-1")
        i = 2 + plen
        level, cflags, keep = body[i], body[i + 1], body[i + 2] * 256 + body[i + 3]
        i += 4
        fields = []
        while i + 2 <= len(body):
            n = body[i] * 256 + body[i + 1]
            fields.append(body[i + 2:i + 2 + n].decode("latin-1"))
            i += 2 + n
        labels = ["client id"] + (["username"] if cflags & 0x80 else []) + (["password"] if cflags & 0x40 else [])
        extra = ", ".join("%s %r" % (l, v) for l, v in zip(labels, fields))
        return "%s: protocol %r level %d, flags %d (0x%02X), keep-alive %d s, %s" % (
            name, proto, level, cflags, cflags, keep, extra)
    if kind == 3:
        tlen = body[0] * 256 + body[1]
        topic = body[2:2 + tlen].decode("latin-1")
        payload = body[2 + tlen:].decode("latin-1")
        return "%s: topic %r, payload %r, retain %s, QoS %d" % (
            name, topic, payload, "yes" if flags & 1 else "no", (flags >> 1) & 3)
    return name


def serve(port):
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", port))
    srv.listen(1)
    print("fake broker on 127.0.0.1:%d - nothing is forwarded anywhere" % port)
    while True:
        conn, addr = srv.accept()
        print("\n-- connection from %s:%d" % addr)
        buf = b""
        with conn:
            while True:
                data = conn.recv(1024)
                if not data:
                    break
                buf += data
                # one-byte remaining length is enough for these small packets
                while len(buf) >= 2 and len(buf) >= 2 + buf[1]:
                    pkt, buf = buf[:2 + buf[1]], buf[2 + buf[1]:]
                    print("bytes:", ",".join(str(b) for b in pkt))
                    print("  ->", decode(pkt))
                    if pkt[0] >> 4 == 1:
                        conn.sendall(bytes([32, 2, 0, 0]))    # CONNACK, accepted
        if buf:
            print("left over (incomplete packet):", ",".join(str(b) for b in buf))
        print("-- closed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=18830)
    try:
        serve(ap.parse_args().port)
    except KeyboardInterrupt:
        pass
