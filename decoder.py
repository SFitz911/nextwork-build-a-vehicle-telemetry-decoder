"""Profile-driven decoder for FICTIONAL telemetry frames (teaching data, not a real vehicle protocol)."""
import json
import sys
from pathlib import Path

PROFILES = Path(__file__).with_name("profiles")


class FrameError(ValueError):
    pass


def load_profile(name):
    return json.loads((PROFILES / f"{name}.json").read_text())


def decode_frame(hex_frame, profile):
    hex_frame = hex_frame.strip().replace(" ", "")
    try:
        payload = bytes.fromhex(hex_frame)
    except ValueError:
        raise FrameError(f"not a hex frame: {hex_frame!r}")
    if len(payload) != profile["frame_length"]:
        raise FrameError(f"expected {profile['frame_length']} bytes, got {len(payload)}")
    out = {}
    for sig in profile["signals"]:
        raw = int.from_bytes(payload[sig["offset"]:sig["offset"] + sig.get("length", 1)],
                             profile.get("byte_order", "big"), signed=sig.get("signed", False))
        value = raw * sig["scale"] + sig.get("offset_value", 0)
        if not sig.get("min", value) <= value <= sig.get("max", value):
            raise FrameError(f"{sig['name']}={value} outside {sig['min']}..{sig['max']}")
        out[sig["name"]] = {"value": value, "unit": sig["unit"]}
    return out


def format_readings(readings):
    return "\n".join(f"{n}: {r['value']:g} {r['unit']}" for n, r in readings.items())


def main(argv):
    profile = load_profile(argv[1] if len(argv) > 1 else "demo_a")
    frame = argv[2] if len(argv) > 2 else input("Hex frame: ")
    print(format_readings(decode_frame(frame, profile)))


if __name__ == "__main__":
    main(sys.argv)
