"""Validate FP01 examples independently of either compiler."""
import argparse
import json
from pathlib import Path

FORMATS = {"f16": (16, 10), "f32": (32, 23), "f64": (64, 52), "f128": (128, 112)}


def check(actual, expected, case):
    if actual != expected:
        raise ValueError(f"{case}: got {actual!r}, expected {expected!r}")


def layout(args):
    starts = []
    lane = 0
    for kind in args:
        if kind == "ptr":
            lane += lane % 2
        elif kind not in FORMATS and kind != "u64":
            raise ValueError(kind)
        starts.append(lane)
        lane += 2 if kind in ("ptr", "f128") else 1
        if lane > 8:
            return {"args": args, "reject": "overflow"}
    return {"args": args, "starts": starts}


def encode_integer(kind, number):
    """Round an exact integer directly to the requested precision."""
    width, fraction = FORMATS[kind]
    bias = (1 << (width - fraction - 2)) - 1
    if not number:
        return 0
    exponent = abs(number).bit_length() - 1
    scale = 1 << exponent
    significand, rem = divmod(abs(number) << fraction, scale)
    if rem * 2 > scale or (rem * 2 == scale and significand & 1):
        significand += 1
    # The implicit bit contributes one exponent unit, including carry.
    magnitude = ((exponent + bias - 1) << fraction) + significand
    infinity = (2 * bias + 1) << fraction
    return ((number < 0) << (width - 1)) | min(magnitude, infinity)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirror", type=Path)
    args = parser.parse_args()
    docs = Path(__file__).resolve().parents[1] / "docs"
    if args.mirror:
        for name in ("Floating-point-roadmap.md", "FP01-soft-float-abi.md", "FP01-vectors.json", "FP03-runtime-imports.md"):
            if (docs / name).read_bytes() != (args.mirror / name).read_bytes():
                raise ValueError(f"mirror differs for {name}")
    vectors = json.loads((docs / "FP01-vectors.json").read_text())
    check(vectors["profile"], "anka64-soft-float-v1", "profile")
    for case in vectors["calls"]:
        actual = layout(case["args"])
        if "starts" in actual:
            result = case["result"]
            count = {"void": 0, "f16": 1, "f32": 1, "f64": 1, "f128": 2}[result]
            actual.update(result=result, returns=list(range(count)))
        check(actual, case, "call")
    for kind, bits, words in vectors["transport"]:
        width, _ = FORMATS[kind]
        check(len(bits), width // 4, kind)
        data = int(bits, 16).to_bytes(width // 8, "little")
        lanes = [int.from_bytes(data[i:i+8], "little") for i in range(0, len(data), 8)]
        check([f"{lane:016x}" for lane in lanes], words, kind)
    for kind, number, bits in vectors["integer_to_float"]:
        value = encode_integer(kind, int(number))
        check(f"{value:0{FORMATS[kind][0] // 4}x}", bits, (kind, number))
    for group in ("calls", "transport", "integer_to_float"):
        if not vectors[group]:
            raise ValueError(f"empty group {group}")
        print(f"FP01 {group}: {len(vectors[group])} passed")


if __name__ == "__main__":
    main()
