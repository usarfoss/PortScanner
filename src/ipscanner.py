#!/usr/bin/env python3
"""Multithreaded IP scanner CLI.

This script scans a range of IP addresses in a subnet to find live hosts using multiple threads.
It loads configuration from config.json for IP range and thread count.
"""
from __future__ import annotations

import socket
from datetime import datetime
import json
import os
import sys
from typing import List
from multi.scanner_thread import split_processing


def get_absolute_path(relative_path: str) -> str:
    """Resolve relative path to absolute path."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    normalized = os.path.normpath(relative_path)
    return os.path.join(base_dir, normalized)


def scan(addr: str, port: int = 135, timeout: float = 1.0) -> bool:
    """Return True if addr:port accepts a TCP connection (host is live)."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((addr, port))
        sock.close()
        return result == 0
    except Exception:
        return False


def run1(ips: List[str], start: int, end: int, net_prefix: str) -> None:
    """Scan a subset of IPs (ips[start:end]) for live hosts."""
    for i in range(start, end):
        addr = f"{net_prefix}{ips[i]}"
        if scan(addr):
            print(f"{addr} is live")


def main() -> int:
    # Ask for input
    net1 = input("Enter the IP address (e.g., 192.168.1.1): ").strip()
    net2 = net1.split('.')
    if len(net2) != 4:
        print("Please enter a valid IPv4 address.")
        return 1

    # Build prefix like "192.168.1."
    net_prefix = f"{net2[0]}.{net2[1]}.{net2[2]}."

    # Print banner
    print("-" * 60)
    print(f"Please wait, scanning IP addresses: {net_prefix}XXX")
    print("-" * 60)

    # Start time
    td1 = datetime.now()

    # Load config
    try:
        config_path = get_absolute_path('../config.json')
        with open(config_path, 'r', encoding='utf-8') as config_file:
            config = json.load(config_file)
        range_low = int(config['ipRange']['low'])
        range_high = int(config['ipRange']['high'])
        const_num_threads = int(config['thread']['count'])
    except FileNotFoundError:
        print("config.json file not found.")
        return 1
    except (KeyError, ValueError, json.JSONDecodeError) as e:
        print(f"Error reading config.json: {e}")
        return 1

    # Generate IP list (as strings for the last octet)
    ips = [str(i) for i in range(range_low, range_high + 1)]

    # Multithreaded scan
    split_processing(ips, const_num_threads, lambda p, s, e: run1(p, s, e, net_prefix), 0, len(ips))

    # End time
    td2 = datetime.now()
    total = td2 - td1
    print("-" * 60)
    print(f"Scanning completed in {total}")
    print("-" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
