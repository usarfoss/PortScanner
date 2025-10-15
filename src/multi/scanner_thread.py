import socket
import threading
from queue import Queue
import time

print_lock = threading.Lock()
open_ports = []

def port_scan(host, port, timeout=1):
    """
    Scan a single port on the given host
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        
        if result == 0:
            with print_lock:
                open_ports.append(port)
            return True
        return False
    except Exception as e:
        return False

def scan_worker(host, timeout):
    """
    Worker function for multithreading
    """
    while True:
        port = port_queue.get()
        port_scan(host, port, timeout)
        port_queue.task_done()

def split_processing(host, port_range, num_threads=100, timeout=1):
    """
    Split the port scanning process across multiple threads
    """
    global port_queue, open_ports
    open_ports = []
    
    port_queue = Queue()
    
    # Start worker threads
    for _ in range(num_threads):
        thread = threading.Thread(target=scan_worker, args=(host, timeout))
        thread.daemon = True
        thread.start()
    
    # Add ports to queue
    start_port, end_port = port_range
    for port in range(start_port, end_port + 1):
        port_queue.put(port)
    
    # Wait for all tasks to complete
    port_queue.join()
    
    return sorted(open_ports)