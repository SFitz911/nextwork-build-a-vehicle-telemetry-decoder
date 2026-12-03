import pytest
from decoder import FrameError, decode_frame, format_readings, load_profile


def test_profile_a_decodes_2D96():
    r = decode_frame("2D96", load_profile("demo_a"))
    assert format_readings(r) == "demo_speed: 90 km/h\ndemo_tank_level: 75 %"


def test_profile_b_reversed_order_gives_same_values():
    assert decode_frame("962D", load_profile("demo_b")) == decode_frame("2D96", load_profile("demo_a"))


@pytest.mark.parametrize("frame", ["2D", "2D9600", "ZZ96", ""])
def test_malformed_frames_rejected(frame):
    with pytest.raises(FrameError):
        decode_frame(frame, load_profile("demo_a"))


def test_out_of_range_rejected():
    with pytest.raises(FrameError):          # 0xFF * 0.5 = 127.5 % tank
        decode_frame("2DFF", load_profile("demo_a"))


def test_secret_mission_temperature_from_json_only():
    r = decode_frame("2D96 82", load_profile("demo_c"))
    assert r["demo_coolant_temp"] == {"value": 90, "unit": "\u00b0C"}
