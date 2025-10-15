#!/usr/bin/env python3
"""Multithreaded port scanner CLI.

This script scans a range of TCP ports on a single host using multiple threads.
It loads configuration from config.json for port range and thread count.
"""
from __future__ import annotations

import socket
import subprocess
import sys
import os
from datetime import datetime
import json
import threading
import builtins
from typing import List
from multi.scanner_thread import split_processing


def clear_screen() -> None:
    """Clear the terminal screen in a cross-platform way."""
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


def get_absolute_path(relative_path: str) -> str:
    """Resolve relative path to absolute path."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    normalized = os.path.normpath(relative_path)
    return os.path.join(base_dir, normalized)


def scan(ports: List[int], range_low: int, range_high: int, remote_ip: str) -> None:
    """Scan ports from range_low to range_high on remote_ip."""
    try:
        for port in range(range_low, range_high):
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)  # Add timeout
            result = sock.connect_ex((remote_ip, port))
            if result == 0:
                print(f"Port {port}: Open")
            sock.close()
    except KeyboardInterrupt:
        print("Scan interrupted by user.")
        sys.exit(130)
    except socket.gaierror:
        print("Hostname could not be resolved. Exiting.")
        sys.exit(1)
    except socket.error:
        print("Couldn't connect to server. Exiting.")
        sys.exit(1)


def main() -> int:
    clear_screen()

    # Ask for input
    remote_server = input("Enter a remote host to scan: ").strip()
    try:
        remote_server_ip = socket.gethostbyname(remote_server)
    except socket.gaierror:
        print("Error: Hostname could not be resolved.")
        return 1

    # Print banner
    print("-" * 60)
    print(f"Please wait, scanning remote host {remote_server} ({remote_server_ip})")
    print("-" * 60)

    # Start time
    t1 = datetime.now()

    # Load config
    try:
        config_path = get_absolute_path('../config.json')
        with open(config_path, 'r', encoding='utf-8') as config_file:
            config = json.load(config_file)
        print(f"Loaded config from {config_path}")
        range_high = int(config['range']['high'])
        range_low = int(config['range']['low'])
        const_num_threads = int(config['thread']['count'])
    except FileNotFoundError:
        print("config.json file not found.")
        return 1
    except (KeyError, ValueError, json.JSONDecodeError) as e:
        print(f"Error reading config.json: {e}")
        return 1

    ports = list(range(range_low, range_high + 1))  # Include range_high

    # Multithreaded scan
    split_processing(ports, const_num_threads, lambda p, rl, rh: scan(p, rl, rh, remote_server_ip), range_low, range_high + 1)

    # End time
    t2 = datetime.now()
    total = t2 - t1
    print(f"Scanning completed in: {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
