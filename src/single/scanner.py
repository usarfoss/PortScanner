#!/usr/bin/env python3
"""Single-threaded port scanner CLI.

This script scans a range of TCP ports on a single host without using
multithreading. It provides a small CLI to control host, ports and timeout.
"""
from __future__ import annotations

import argparse
import socket
import sys
import time
import os
from datetime import datetime
from typing import Iterable, List, Tuple


def clear_screen() -> None:
    """Clear the terminal screen in a cross-platform way."""
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


def parse_ports(ports: str) -> Iterable[int]:
    """Parse port argument. Accepts single port '80', comma list '22,80', or range '1-1024'."""
    ports = ports.strip()
    if not ports:
        return []
    result = set()
    for part in ports.split(','):
        part = part.strip()
        if '-' in part:
            start_s, end_s = part.split('-', 1)
            start, end = int(start_s), int(end_s)
            if start > end:
                start, end = end, start
            result.update(range(max(1, start), min(65535, end) + 1))
        else:
            p = int(part)
            if 1 <= p <= 65535:
                result.add(p)
    return sorted(result)


def scan_port(host: str, port: int, timeout: float) -> bool:
    """Return True if TCP port is open on host, otherwise False."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(timeout)
            # connect_ex returns 0 on success
            return sock.connect_ex((host, port)) == 0
    except Exception:
        return False


def scan_host(host: str, ports: Iterable[int], timeout: float) -> List[int]:
    """Scan the given ports on host (single-threaded). Returns list of open ports."""
    open_ports: List[int] = []
    for port in ports:
        if scan_port(host, port, timeout):
            print(f"Port {port}: Open")
            open_ports.append(port)
    return open_ports


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Single-threaded TCP port scanner")
    parser.add_argument("host", help="Hostname or IP to scan")
    parser.add_argument("--ports", default="1-1024",
                        help="Ports to scan. Examples: '22', '22,80,443', '1-1024' (default)")
    parser.add_argument("--timeout", type=float, default=0.5,
                        help="Connection timeout in seconds (default: 0.5)")
    parser.add_argument("--no-clear", action="store_true",
                        help="Do not clear the screen before running")

    args = parser.parse_args(argv)

    try:
        remote_ip = socket.gethostbyname(args.host)
    except socket.gaierror:
        print("Error: Hostname could not be resolved.")
        return 2

    if not args.no_clear:
        clear_screen()

    print("-" * 60)
    print(f"Scanning {args.host} ({remote_ip})")
    print("-" * 60)

    try:
        ports = list(parse_ports(args.ports))
        if not ports:
            print("No valid ports to scan. Exiting.")
            return 3

        start_time = datetime.now()
        open_ports = scan_host(remote_ip, ports, args.timeout)
        duration = datetime.now() - start_time

        print("-" * 60)
        print(f"Scan completed in {duration}")
        print(f"Open ports: {len(open_ports)}")
        if open_ports:
            print(", ".join(str(p) for p in open_ports))
        return 0

    except KeyboardInterrupt:
        print("\nScan interrupted by user.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
