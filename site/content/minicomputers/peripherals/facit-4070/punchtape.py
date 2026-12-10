#!/usr/bin/env python3
"""
punchtape.py - stream a paper tape image to a serial port.

Sends: <leader nulls> <image bytes> <trailer nulls>

Defaults are aimed at HP 21xx/1000 absolute binary tapes: 600 bps, 8N1, no
flow control, and 80 null frames of leader and trailer (120 octal, which is
what the Diagnostic Configurator's own paper tape dump routine punches).

Requires pyserial:  pip install pyserial

Examples:
    ./punchtape.py /dev/ttyUSB0 24296-80001_1627.bin
    ./punchtape.py /dev/ttyUSB0 tape.bin --leader 200 --trailer 200
    ./punchtape.py --dry-run - tape.bin > padded.bin
"""

import argparse
import sys
import time

BITS_PER_FRAME = 10  # 1 start + 8 data + 1 stop


def parse_args(argv=None):
    p = argparse.ArgumentParser(
        description="Send a paper tape image out a serial port, with null leader/trailer.")
    p.add_argument("port", help="serial device, e.g. /dev/ttyUSB0 (ignored with --dry-run)")
    p.add_argument("image", help="tape image file")
    p.add_argument("--baud", type=int, default=600, help="bit rate (default 600)")
    p.add_argument("--leader", type=int, default=80,
                   help="null frames before the image (default 80 = 120 octal)")
    p.add_argument("--trailer", type=int, default=80,
                   help="null frames after the image (default 80)")
    p.add_argument("--chunk", type=int, default=0,
                   help="write chunk size in frames; default is 1 second's worth")
    p.add_argument("--dtr", action="store_true", help="assert DTR")
    p.add_argument("--rts", action="store_true", help="assert RTS")
    p.add_argument("--dry-run", action="store_true",
                   help="write the padded stream to stdout instead of the port")
    p.add_argument("-q", "--quiet", action="store_true", help="no progress output")
    return p.parse_args(argv)


def load_image(path):
    with open(path, "rb") as f:
        data = f.read()
    if not data:
        raise SystemExit("error: image file is empty")
    return data


def describe(data, leader, trailer, baud, quiet):
    if quiet:
        return
    lead_nulls = len(data) - len(data.lstrip(b"\x00"))
    total = leader + len(data) + trailer
    secs = total * BITS_PER_FRAME / baud
    print(f"image     : {len(data)} frames", file=sys.stderr)
    print(f"leader    : {leader} nulls added "
          f"({lead_nulls} null frames already at the head of the image)", file=sys.stderr)
    print(f"trailer   : {trailer} nulls added", file=sys.stderr)
    print(f"total     : {total} frames, ~{secs:.1f} s at {baud} bps 8N1",
          file=sys.stderr)
    if lead_nulls >= 32:
        print("note      : the image already carries a substantial null leader; "
              "you may not need to add another", file=sys.stderr)


def send_serial(args, payload):
    try:
        import serial
    except ImportError:
        raise SystemExit("error: pyserial not installed (pip install pyserial)")

    chunk = args.chunk or max(1, args.baud // BITS_PER_FRAME)  # ~1 s of tape

    ser = serial.Serial()
    ser.port = args.port
    ser.baudrate = args.baud
    ser.bytesize = serial.EIGHTBITS
    ser.parity = serial.PARITY_NONE
    ser.stopbits = serial.STOPBITS_ONE
    ser.xonxoff = False
    ser.rtscts = False
    ser.dsrdtr = False
    ser.timeout = None
    ser.write_timeout = None
    ser.dtr = args.dtr
    ser.rts = args.rts

    ser.open()
    try:
        ser.reset_output_buffer()
        sent = 0
        started = time.monotonic()
        for i in range(0, len(payload), chunk):
            block = payload[i:i + chunk]
            ser.write(block)
            ser.flush()  # block until the UART has actually drained this block
            sent += len(block)
            if not args.quiet:
                pct = 100.0 * sent / len(payload)
                print(f"\r{sent}/{len(payload)} frames ({pct:5.1f}%)",
                      end="", file=sys.stderr, flush=True)
        ser.flush()
        # Give the last stop bit time to clear before we drop the line.
        time.sleep(2 * BITS_PER_FRAME / args.baud)
        if not args.quiet:
            elapsed = time.monotonic() - started
            print(f"\ndone in {elapsed:.1f} s", file=sys.stderr)
    finally:
        ser.close()


def main(argv=None):
    args = parse_args(argv)
    if args.leader < 0 or args.trailer < 0:
        raise SystemExit("error: leader and trailer must not be negative")

    data = load_image(args.image)
    payload = b"\x00" * args.leader + data + b"\x00" * args.trailer
    describe(data, args.leader, args.trailer, args.baud, args.quiet)

    if args.dry_run:
        sys.stdout.buffer.write(payload)
        sys.stdout.buffer.flush()
        return 0

    send_serial(args, payload)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\ninterrupted - tape is incomplete", file=sys.stderr)
        sys.exit(130)
