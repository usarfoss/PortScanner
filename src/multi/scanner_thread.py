import threading
from typing import Callable, List, Tuple


def split_data(range_low: int, range_high: int, num_splits: int) -> List[Tuple[int, int]]:
    """Split a range into num_splits sub-ranges, returning list of (start, end) tuples."""
    split_size = (range_high - range_low) // num_splits
    splits: List[Tuple[int, int]] = []
    for i in range(num_splits):
        start = range_low + i * split_size
        # Special case for the last chunk to account for uneven splits
        end = range_high if i + 1 == num_splits else range_low + (i + 1) * split_size
        splits.append((start, end))
    return splits


def run_threads(scan_func: Callable, ports, splits: List[Tuple[int, int]]) -> None:
    """Run scan_func in separate threads for each split, passing (ports, start, end)."""
    threads: List[threading.Thread] = []
    for start, end in splits:
        t = threading.Thread(target=scan_func, args=(ports, start, end))
        threads.append(t)
        t.start()
    # Wait for all threads to finish
    for t in threads:
        t.join()


def split_processing(ports, num_splits: int, scan: Callable, range_low: int, range_high: int) -> None:
    """Split processing across multiple threads for the given range."""
    splits = split_data(range_low, range_high, num_splits)
    run_threads(scan, ports, splits)