from flask import Flask, render_template, request, jsonify
import socket
import time
import threading
from queue import Queue

app = Flask(__name__)

class PortScanner:
    def __init__(self):
        self.open_ports = []
        self.print_lock = threading.Lock()
    
    def scan_port(self, host, port, timeout=1):
        """
        Scan a single port
        """
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((host, port))
            sock.close()
            
            if result == 0:
                with self.print_lock:
                    self.open_ports.append(port)
                return True
            return False
        except:
            return False
    
    def worker(self, host, timeout):
        """
        Worker thread function
        """
        while True:
            port = self.port_queue.get()
            self.scan_port(host, port, timeout)
            self.port_queue.task_done()
    
    def scan_ports(self, host, start_port, end_port, num_threads=100, timeout=1):
        """
        Multithreaded port scanning
        """
        self.open_ports = []
        self.port_queue = Queue()
        
        # Start worker threads
        for _ in range(num_threads):
            thread = threading.Thread(target=self.worker, args=(host, timeout))
            thread.daemon = True
            thread.start()
        
        # Add ports to queue
        for port in range(start_port, end_port + 1):
            self.port_queue.put(port)
        
        # Wait for completion
        self.port_queue.join()
        
        return sorted(self.open_ports)

scanner = PortScanner()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/input', methods=['POST'])
def handle_input():
    host = request.form['host']
    range_low = int(request.form['range_low'])
    range_high = int(request.form['range_high'])
    
    start_time = time.time()
    open_ports = scanner.scan_ports(host, range_low, range_high)
    end_time = time.time()
    
    total_time = round(end_time - start_time, 2)
    
    return render_template('index.html', 
                         host=host, 
                         range_low=range_low, 
                         range_high=range_high,
                         portnum=open_ports,
                         total=total_time)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)