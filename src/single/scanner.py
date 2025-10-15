import socket
import time

def port_scanner(host, start_port, end_port, timeout=1):
    """
    Simple port scanner without multithreading (Python3 compatible)
    """
    open_ports = []
    start_time = time.time()
    
    print(f"Scanning {host} from port {start_port} to {end_port}")
    
    for port in range(start_port, end_port + 1):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((host, port))
            
            if result == 0:
                print(f"Port {port}: Open")
                open_ports.append(port)
            
            sock.close()
            
        except KeyboardInterrupt:
            print("Scan interrupted by user")
            break
        except socket.gaierror:
            print("Hostname could not be resolved")
            break
        except socket.error:
            print("Couldn't connect to server")
            break
    
    end_time = time.time()
    scan_time = end_time - start_time
    
    print(f"\nScan completed in {scan_time:.2f} seconds")
    print(f"Found {len(open_ports)} open ports")
    
    return open_ports, scan_time

def main():
    host = input("Enter the host to scan: ")
    start_port = int(input("Enter the start port: "))
    end_port = int(input("Enter the end port: "))
    
    open_ports, scan_time = port_scanner(host, start_port, end_port)
    
    if open_ports:
        print("\nOpen ports:")
        for port in open_ports:
            print(f"  Port {port}")

if __name__ == "__main__":
    main()