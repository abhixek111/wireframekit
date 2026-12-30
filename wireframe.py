"""Dependency-free COBS packet framing with CRC-16/CCITT-FALSE."""
import argparse
import sys

MAX_PAYLOAD = 1024
MAX_RAW = MAX_PAYLOAD + 2
MAX_ENCODED = MAX_RAW + MAX_RAW // 254 + 1

def crc16(data):
    crc = 0xFFFF
    for value in data:
        crc ^= value << 8
        for _ in range(8):
            crc = ((crc << 1) ^ (0x1021 if crc & 0x8000 else 0)) & 0xFFFF
    return crc

def cobs_encode(data):
    out = bytearray([0])
    index = 0
    code = 1
    for value in data:
        if value == 0:
            out[index] = code
            index = len(out)
            out.append(0)
            code = 1
        else:
            out.append(value)
            code += 1
            if code == 255:
                out[index] = code
                index = len(out)
                out.append(0)
                code = 1
    out[index] = code
    return bytes(out)

def cobs_decode(data):
    if not data or 0 in data:
        raise ValueError("invalid COBS body")
    out = bytearray()
    pos = 0
    while pos < len(data):
        code = data[pos]
        pos += 1
        end = pos + code - 1
        if end > len(data):
            raise ValueError("truncated COBS block")
        out.extend(data[pos:end])
        pos = end
        if code != 255 and pos < len(data):
            out.append(0)
    return bytes(out)

def encode(payload):
    payload = bytes(payload)
    if len(payload) > MAX_PAYLOAD:
        raise ValueError("payload exceeds 1024 bytes")
    return cobs_encode(payload + crc16(payload).to_bytes(2, "big")) + b"\0"

def decode(frame):
    frame = bytes(frame)
    if not frame.endswith(b"\0") or len(frame) > MAX_ENCODED + 1:
        raise ValueError("invalid frame size or missing delimiter")
    raw = cobs_decode(frame[:-1])
    if not 2 <= len(raw) <= MAX_RAW:
        raise ValueError("invalid raw size")
    payload, crc = raw[:-2], raw[-2:]
    if crc16(payload) != int.from_bytes(crc, "big"):
        raise ValueError("CRC mismatch")
    return payload

class Decoder:
    """Bounded-memory stream parser; discard bad frame until zero delimiter."""
    def __init__(self):
        self._buffer = bytearray()
        self._discard = False
        self.rejected = 0

    def feed(self, chunk):
        result = []
        for value in chunk:
            if value == 0:
                if not self._discard and self._buffer:
                    try:
                        result.append(decode(self._buffer + b"\0"))
                    except ValueError:
                        self.rejected += 1
                self._buffer.clear()
                self._discard = False
            elif not self._discard:
                if len(self._buffer) >= MAX_ENCODED:
                    self.rejected += 1
                    self._buffer.clear()
                    self._discard = True
                else:
                    self._buffer.append(value)
        return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("encode", "decode", "stream"))
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--hex", help="input bytes as hexadecimal")
    group.add_argument("--file", help="read raw bytes from a file")
    args = parser.parse_args()
    try:
        if args.hex is not None:
            data = bytes.fromhex(args.hex)
        else:
            with open(args.file, "rb") as source:
                data = source.read()
        if args.command == "encode":
            print(encode(data).hex())
        elif args.command == "decode":
            print(decode(data).hex())
        else:
            decoder = Decoder()
            for payload in decoder.feed(data):
                print(payload.hex())
            print(f"rejected={decoder.rejected}", file=sys.stderr)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"error: {exc}\n")

if __name__ == "__main__":
    main()
