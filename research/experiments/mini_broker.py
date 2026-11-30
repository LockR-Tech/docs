"""A minimal MQTT 3.1.1 / 5 broker for the laboratory runs (asyncio, loopback only).

It implements only what the two clients under test use: CONNECT, SUBSCRIBE (+ and # wildcards), PUBLISH at QoS 0/1
with MQTT 5 properties passed through unchanged, PING, DISCONNECT. It is NOT Mosquitto: results obtained with it
describe the clients (bridge, cabinet controller), not the throughput of the production broker.
"""
from __future__ import annotations

import asyncio
import struct
import threading


def _varint(n: int) -> bytes:
    out = b""
    while True:
        b, n = n % 128, n // 128
        out += bytes([b | 0x80 if n else b])
        if not n:
            return out


def _read_varint(buf: bytes, i: int):
    mult, val = 1, 0
    while True:
        b = buf[i]
        i += 1
        val += (b & 0x7F) * mult
        if not b & 0x80:
            return val, i
        mult *= 128


def _matches(flt: str, topic: str) -> bool:
    f, t = flt.split("/"), topic.split("/")
    for i, part in enumerate(f):
        if part == "#":
            return True
        if i >= len(t) or part not in ("+", t[i]):
            return False
    return len(f) == len(t)


class _Client:
    def __init__(self, writer):
        self.writer = writer
        self.subs: dict = {}
        self.v5 = True
        self.pid = 0

    def send(self, data: bytes):
        if not self.writer.is_closing():
            self.writer.write(data)

    def deliver(self, topic: bytes, props: bytes, payload: bytes, qos: int):
        body = struct.pack(">H", len(topic)) + topic
        if qos:
            self.pid = self.pid % 65535 + 1
            body += struct.pack(">H", self.pid)
        if self.v5:
            body += _varint(len(props)) + props
        body += payload
        self.send(bytes([0x30 | qos << 1]) + _varint(len(body)) + body)


class MiniBroker:
    """start() / stop() may be called repeatedly; stop() drops every connection, like a broker outage."""

    def __init__(self, host: str = "127.0.0.1", port: int = 18830):
        self.host, self.port = host, port
        self._clients: set = set()
        self._loop = asyncio.new_event_loop()
        self._server = None
        threading.Thread(target=self._loop.run_forever, name="mini-broker", daemon=True).start()

    def _call(self, coro):
        return asyncio.run_coroutine_threadsafe(coro, self._loop).result(10)

    def start(self):
        async def go():
            self._server = await asyncio.start_server(self._serve, self.host, self.port)
        self._call(go())
        return self

    def stop(self):
        async def go():
            self._server.close()
            for c in list(self._clients):
                c.writer.transport.abort()
            self._clients.clear()
            await asyncio.sleep(0)
        self._call(go())

    async def _serve(self, reader, writer):
        c = _Client(writer)
        self._clients.add(c)
        try:
            while True:
                head = (await reader.readexactly(1))[0]
                mult, length = 1, 0
                while True:
                    b = (await reader.readexactly(1))[0]
                    length += (b & 0x7F) * mult
                    if not b & 0x80:
                        break
                    mult *= 128
                body = await reader.readexactly(length) if length else b""
                kind = head >> 4
                if kind == 1:                                              # CONNECT
                    n = struct.unpack(">H", body[:2])[0]
                    c.v5 = body[2 + n] == 5
                    c.send(b"\x20\x03\x00\x00\x00" if c.v5 else b"\x20\x02\x00\x00")
                elif kind == 3:                                            # PUBLISH
                    qos = head >> 1 & 3
                    n = struct.unpack(">H", body[:2])[0]
                    topic, i = body[2:2 + n], 2 + n
                    if qos:
                        c.send(b"\x40\x02" + body[i:i + 2])                # PUBACK
                        i += 2
                    props = b""
                    if c.v5:
                        m, i = _read_varint(body, i)
                        props, i = body[i:i + m], i + m
                    name = topic.decode()
                    for other in list(self._clients):
                        best = max((q for f, q in other.subs.items() if _matches(f, name)), default=None)
                        if best is not None:
                            other.deliver(topic, props, body[i:], min(qos, best))
                elif kind == 8:                                            # SUBSCRIBE
                    pid, i = body[:2], 2
                    if c.v5:
                        m, i = _read_varint(body, i)
                        i += m
                    codes = b""
                    while i < len(body):
                        n = struct.unpack(">H", body[i:i + 2])[0]
                        flt = body[i + 2:i + 2 + n].decode()
                        c.subs[flt] = body[i + 2 + n] & 3
                        codes += bytes([c.subs[flt]])
                        i += 3 + n
                    ack = pid + (b"\x00" if c.v5 else b"") + codes
                    c.send(b"\x90" + _varint(len(ack)) + ack)
                elif kind == 10:                                           # UNSUBSCRIBE
                    ack = body[:2] + (b"\x00\x00" if c.v5 else b"")
                    c.send(b"\xb0" + _varint(len(ack)) + ack)
                elif kind == 12:                                           # PINGREQ
                    c.send(b"\xd0\x00")
                elif kind == 14:                                           # DISCONNECT
                    break
                await writer.drain()
        except (asyncio.IncompleteReadError, ConnectionError, OSError):
            pass
        finally:
            self._clients.discard(c)
            writer.close()
