import socket
import threading
from queue import Queue
import time

# This is the Python3 compatible version of IP Scanner
# Original Python2 code has been converted to work with Python3

print_lock = threading.Lock()
target = ''  # set your target IP here

def portscan(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)  # 1 second timeout
    
    try:
        con = s.connect((target, port))
        with print_lock:
            print('Port', port, 'is open!')
        con.close()
    except (socket.timeout, ConnectionRefusedError):
        pass
    finally:
        s.close()

def threader():
    while True:
        worker = q.get()
        portscan(worker)
        q.task_done()

# Create queue and thread pool
q = Queue()

# Number of threads to use
num_threads = 100

for x in range(num_threads):
    t = threading.Thread(target=threader)
    t.daemon = True
    t.start()

# Ports to scan (example range)
start_port = 1
end_port = 1000

start_time = time.time()

for worker in range(start_port, end_port + 1):
    q.put(worker)

q.join()

print('Scan completed in:', time.time() - start_time, 'seconds')