#!/usr/bin/env python3
# coding: utf-8
"""
Split masscan XML output into one host list per open port.

masscan is fast at sweeping huge ranges for a few ports. This turns its
results into simple lists you can hand straight to nmap for a deeper look:

    masscan -p80,443,445 10.0.0.0/8 -oX results.xml
    python3 scanconvert.py results.xml
    nmap -iL results-port445.list -p445 -sV -oA port445

Output files go next to the input file, named <input>-port<N>.list
(UDP ports get <input>-port<N>-udp.list). One IP per line, no duplicates.
"""

import os
import sys
from collections import defaultdict

try:
    from defusedxml.ElementTree import parse
except ImportError:
    print("defusedxml not found, using Python's built-in XML parser instead.")
    print("(Install it with: python3 -m pip install defusedxml)")
    from xml.etree.ElementTree import parse


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python3 scanconvert.py <masscan-output.xml>")
    infile = sys.argv[1]
    if not os.path.exists(infile):
        raise SystemExit("File {} does not exist".format(infile))

    # keep file name (without extension) to use for outputs
    name = os.path.splitext(infile)[0]

    # parse file, extract hosts, map by open port found
    portmap = defaultdict(dict)  # (port, protocol) -> {ip: None}, keeps order, no dupes
    for xhost in parse(infile).getroot().iter("host"):
        address = xhost.find("address")
        if address is None or not address.get("addr"):
            continue
        ip = address.get("addr")
        for port in xhost.iter("port"):
            state = port.find("state")
            if state is not None and state.get("state") != "open":
                continue
            portid = port.get("portid")
            if portid:
                portmap[(portid, port.get("protocol", "tcp"))][ip] = None

    if not portmap:
        print("No open ports found in {}".format(infile))
        return

    # dump to files corresponding to each port
    for (port, proto), hosts in sorted(portmap.items(), key=lambda kv: (int(kv[0][0]), kv[0][1])):
        suffix = "" if proto == "tcp" else "-" + proto
        outname = "{}-port{}{}.list".format(name, port, suffix)
        with open(outname, "w") as ofd:
            for host in hosts:
                ofd.write("{}\n".format(host))
        print("wrote {} ({} hosts)".format(outname, len(hosts)))


if __name__ == "__main__":
    main()
