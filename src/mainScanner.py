import socket
import time
import argparse
from src.multi.scanner_thread import split_processing

def resolve_hostname(hostname):
    """
    Resolve hostname to IP address
    """
    try:
        return socket.gethostbyname(hostname)
    except socket.gaierror:
        return None

def main():
    parser = argparse.ArgumentParser(description='Multithreaded Port Scanner')
    parser.add_argument('host', help='Host to scan (IP or hostname)')
    parser.add_argument('-s', '--start', type=int, default=1, help='Start port (default: 1)')
    parser.add_argument('-e', '--end', type=int, default=1000, help='End port (default: 1000)')
    parser.add_argument('-t', '--threads', type=int, default=100, help='Number of threads (default: 100)')
    parser.add_argument('-T', '--timeout', type=float, default=1.0, help='Timeout in seconds (default: 1.0)')
    
    args = parser.parse_args()
    
    # Resolve hostname to IP
    ip_address = resolve_hostname(args.host)
    if not ip_address:
        print(f"Error: Could not resolve hostname '{args.host}'")
        return
    
    print(f"Scanning {args.host} ({ip_address})")
    print(f"Port range: {args.start}-{args.end}")
    print(f"Using {args.threads} threads")
    print("Starting scan...\n")
    
    start_time = time.time()
    
    # Perform multithreaded port scan
    open_ports = split_processing(
        args.host, 
        (args.start, args.end), 
        args.threads, 
        args.timeout
    )
    
    end_time = time.time()
    scan_duration = end_time - start_time
    
    # Display results
    print("\n" + "="*50)
    print("SCAN RESULTS")
    print("="*50)
    print(f"Host: {args.host} ({ip_address})")
    print(f"Open ports: {len(open_ports)}")
    
    if open_ports:
        print("Open ports list:")
        for port in open_ports:
            print(f"  Port {port}: Open")
    else:
        print("No open ports found in the specified range.")
    
    print(f"\nScan completed in {scan_duration:.2f} seconds")

if __name__ == "__main__":
    main()