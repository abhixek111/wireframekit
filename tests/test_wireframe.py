import unittest
import subprocess
import sys
from wireframe import crc16, cobs_encode, cobs_decode, encode, decode, Decoder, MAX_PAYLOAD

class WireframeTests(unittest.TestCase):
    def test_fixed_vectors(self):
        self.assertEqual(crc16(b"123456789"), 0x29b1)
        self.assertEqual(cobs_encode(b"\x00a\x00"), b"\x01\x02a\x01")
        self.assertEqual(encode(b"").hex(), "03ffff00")

    def test_roundtrip(self):
        for p in [b"", b"\0", bytes(range(256)), b"\xff"*MAX_PAYLOAD]:
            self.assertEqual(decode(encode(p)), p)
            self.assertEqual(cobs_decode(cobs_encode(p)), p)

    def test_invalid(self):
        for data in [b"", b"\x02", b"\x02\x00", b"\x01"]:
            with self.assertRaises(ValueError):
                decode(data+b"\0")
        with self.assertRaises(ValueError):
            encode(b"x"*(MAX_PAYLOAD+1))

    def test_stream_resync(self):
        d = Decoder()
        data = encode(b"abc") + b"\x02\0" + encode(b"def")
        result = []
        for byte in data:
            result.extend(d.feed(bytes([byte])))
        self.assertEqual(result, [b"abc", b"def"])
        self.assertEqual(d.rejected, 1)
        self.assertEqual(d.feed(b"x"*3000+b"\0"+encode(b"ok")), [b"ok"])
        self.assertEqual(d.rejected, 2)

    def test_crc_error(self):
        data = bytearray(encode(b"abc"))
        data[2] ^= 1
        with self.assertRaises(ValueError):
            decode(data)

    def test_cli(self):
        frame = subprocess.check_output([sys.executable,"-m","wireframe","encode","--hex","006162"],text=True).strip()
        self.assertEqual(subprocess.check_output([sys.executable,"-m","wireframe","decode","--hex",frame],text=True).strip(),"006162")

if __name__ == '__main__':
    unittest.main()
