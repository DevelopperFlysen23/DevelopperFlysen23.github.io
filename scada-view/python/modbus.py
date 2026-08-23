"""Minimal Modbus TCP client (holding register read) using only the
standard library. Builds and parses MBAP + PDU frames over a TCP socket.

Reference: Modbus Application Protocol Specification v1.1b3.
"""

import socket
import struct


class ModbusTcpClient:
    def __init__(self, host, port=502, unit_id=1, timeout=5.0):
        self.host = host
        self.port = port
        self.unit_id = unit_id
        self.timeout = timeout
        self._sock = None
        self._tx_id = 0

    def connect(self):
        self._sock = socket.create_connection((self.host, self.port), self.timeout)

    def close(self):
        if self._sock is not None:
            self._sock.close()
            self._sock = None

    def _next_tx_id(self):
        self._tx_id = (self._tx_id + 1) & 0xFFFF
        return self._tx_id

    def _build_read_request(self, function_code, start_addr, count):
        tx_id = self._next_tx_id()
        proto_id = 0
        unit_id = self.unit_id
        # PDU: function code + start address + quantity.
        pdu = struct.pack(">BHH", function_code, start_addr, count)
        length = len(pdu) + 1  # + unit id
        header = struct.pack(">HHHB", tx_id, proto_id, length, unit_id)
        return tx_id, header + pdu

    def read_holding_registers(self, start_addr, count):
        if not 1 <= count <= 125:
            raise ValueError("count must be in range 1..125")
        tx_id, frame = self._build_read_request(0x03, start_addr, count)
        self._sock.sendall(frame)

        # MBAP header is 7 bytes; read it first.
        header = self._recv_exact(7)
        _, _, length, unit_id = struct.unpack(">HHHB", header)
        body = self._recv_exact(length - 1)

        resp_tx_id, func = body[0], body[1]
        if resp_tx_id != tx_id:
            raise RuntimeError("transaction id mismatch")
        if func == 0x83:
            raise RuntimeError("Modbus exception code: %d" % body[2])
        if func != 0x03:
            raise RuntimeError("unexpected function code: %d" % func)

        byte_count = body[2]
        payload = body[3:3 + byte_count]
        registers = list(struct.unpack(">%dH" % (byte_count // 2), payload))
        return registers

    def _recv_exact(self, n):
        buf = b""
        while len(buf) < n:
            chunk = self._sock.recv(n - len(buf))
            if not chunk:
                raise RuntimeError("connection closed by peer")
            buf += chunk
        return buf


if __name__ == "__main__":
    client = ModbusTcpClient("127.0.0.1", port=502)
    try:
        client.connect()
        values = client.read_holding_registers(0, 10)
        print("registers:", values)
    finally:
        client.close()
