#!/usr/bin/env python3
"""
Run sslscan against a list of targets and save the accepted ciphers to a CSV.

Input:  a text file with one target per line (IP or hostname, optionally host:port).
Output: sslscan.csv in the current directory, with columns:
        Target, Protocol, Cipher, Bits

Requires sslscan to be installed and on your PATH.

Usage:  python3 sslscan_csv.py targets.txt
"""

import csv
import re
import subprocess
import sys

# Strips terminal colour codes so the columns line up regardless of sslscan version.
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python3 sslscan_csv.py <targets-file>")
    targets_file = sys.argv[1]

    with open(targets_file) as f:
        targets = [line.strip() for line in f if line.strip()]

    if not targets:
        raise SystemExit(f"No targets found in {targets_file}")

    with open("sslscan.csv", "w", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["Target", "Protocol", "Cipher", "Bits"])

        for target in targets:
            try:
                raw = subprocess.check_output(["sslscan", target])
            except FileNotFoundError:
                raise SystemExit("sslscan is not installed or not on your PATH.")
            except Exception as e:
                print(f"  skipped {target}: {e}")
                continue

            text = ANSI.sub("", raw.decode("utf-8", "replace"))
            found = 0
            for line in text.splitlines():
                if "Accepted" in line:
                    parts = line.split()
                    # Line format: Accepted  <protocol>  <bits> bits  <cipher>  ...
                    if len(parts) >= 5:
                        writer.writerow([target, parts[1], parts[4], parts[2]])
                        found += 1
            print(f"  scanned {target} ({found} accepted ciphers)")

    print("Wrote sslscan.csv")


if __name__ == "__main__":
    main()
