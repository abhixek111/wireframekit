# WireframeKit

A compact, transparent framing toolkit for debugging binary serial packets between microcontrollers and desktop software. Unlike newline-framed text, packets can contain arbitrary bytes, and a lost/corrupt packet does not prevent parsing subsequent delimiter-terminated packets.

## Protocol v1

1. Payload: 0 to 1,024 bytes.
2. Append the two-byte big-endian CRC-16/CCITT-FALSE of the payload (poly 0x1021, init 0xffff, no reflection, xorout 0).
3. Encode payload + CRC with Consistent Overhead Byte Stuffing (COBS).
4. Append one 0x00 delimiter. All encoded body bytes are nonzero.

Fixed test vectors: CRC of ASCII `123456789` is 0x29b1; empty payload frame is hex `03ffff00`. Maximum encoded frame size is 1,032 bytes, including delimiter. Both implementations accept this conservative upper bound.

CRC detects accidental corruption, not malicious tampering. This is educational software, not a safety/security protocol; it does not guarantee delivery, retries or authenticity.

## Python (3.9+, standard library only)

```bash
python -m wireframe encode --hex 006162
python -m wireframe decode --hex 01056162b86300 # use output of encode
python -m wireframe stream --file capture.bin
python -m unittest discover -s tests -v
```

The `decode` command expects the terminating 00. Stream mode is for raw binary captures and prints each recovered payload in hex plus a rejected-frame count to stderr.

```python
from wireframe import encode, Decoder
packet = encode(b'hello')
decoder = Decoder()
assert decoder.feed(packet[:2]) == []
assert decoder.feed(packet[2:]) == [b'hello']
```

Decoder accepts arbitrary chunk boundaries, drops malformed/CRC-invalid frames, ignores empty delimiters, and discards oversized input until the next delimiter. It keeps at most 1,031 encoded bytes. A missing delimiter may lose the following frame, but the next valid delimiter resets the parser.

## Portable C99

```bash
cc -std=c99 -Wall -Wextra -Werror c/test.c c/wireframe.c -o wf-test
./wf-test
```

Include `c/wireframe.h` and compile `c/wireframe.c` with firmware. The API uses caller-owned buffers, no heap, and returns -1 for invalid inputs or insufficient capacity. Decoder uses 1,026 bytes of temporary stack; check stack budget before using on a small MCU. Collect bytes until a zero, discard oversized frames until a zero, then call `wf_decode`. Never treat a failed frame as data. Buffers must not overlap.

## Status

Initial release. Desktop Python and host C tests cover framing, CRC, malformed input, capacity limits and recovery. No physical ESP32, UART or MCU performance validation yet. Feedback, hardware test reports and reproducible bugs are welcome.

MIT licensed; see LICENSE.
