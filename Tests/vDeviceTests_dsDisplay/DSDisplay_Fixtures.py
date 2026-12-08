"""Deterministic HDMI sink EDIDs for DS Display L3 tests."""


def make_edid(product_code=0x1234, name="DSDISPLAY-A", blocks=2):
    if blocks not in (1, 2, 3):
        raise ValueError("EDID fixtures support one, two, or three blocks")
    data = bytearray(blocks * 128)
    data[:8] = bytes.fromhex("00ffffffffffff00")
    data[8:10] = b"\x4c\x2d"
    data[10:12] = product_code.to_bytes(2, "little")
    data[12:16] = b"\x01\x02\x03\x04"
    data[16:18] = b"\x01\x24"
    data[18:20] = b"\x01\x04"
    data[54:59] = b"\x00\x00\x00\xfc\x00"
    encoded_name = name.encode("ascii")
    if len(encoded_name) > 12:
        raise ValueError("EDID monitor name exceeds descriptor")
    data[59:72] = (encoded_name + b"\x0a").ljust(13, b" ")
    data[126] = blocks - 1
    data[127] = (-sum(data[:127])) & 0xFF
    for extension in range(1, blocks):
        start = extension * 128
        data[start:start + 4] = b"\x02\x03\x0e\x00"
        data[start + 4:start + 8] = b"\x43\x04\x10\x02"
        data[start + 8:start + 14] = b"\x65\x03\x0c\x00\x10\x00"
        data[start + 127] = (-sum(data[start:start + 127])) & 0xFF
    return bytes(data)


EDID_A = make_edid()
EDID_B = make_edid(0x5678, "DSDISPLAY-B")
EDID_128 = make_edid(blocks=1)
EDID_384 = make_edid(blocks=3)
EDID_INVALID_HEADER = b"\x01" + EDID_128[1:]