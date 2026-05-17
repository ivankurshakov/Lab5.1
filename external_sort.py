import csv
import os
import heapq
import time
import tempfile


def _key(row, key_index):
    val = row[key_index]
    try:
        return float(val)
    except ValueError:
        return val.lower()


class _HeapKey:
    __slots__ = ("value", "reverse")

    def __init__(self, value, reverse=False):
        self.value = value
        self.reverse = reverse

    def __lt__(self, other):
        if self.reverse:
            return self.value > other.value
        return self.value < other.value


def external_sort_csv(input_file, output_file, key_index, reverse=False, memory_limit_mb=100):
    chunks = []
    split_start = time.time()
    with open(input_file, "r", encoding="utf-8") as f:
        header = f.readline().strip().split(",")
        reader = csv.reader(f)
        chunk = []
        current_mem = 0
        for row in reader:
            if not row:
                continue
            chunk.append(row)
            current_mem += 64
            if current_mem > memory_limit_mb * 1024 * 1024:
                chunk.sort(key=lambda x: _key(x, key_index), reverse=reverse)
                tmp = tempfile.NamedTemporaryFile(delete=False, mode="w", newline="", encoding="utf-8")
                csv.writer(tmp).writerows(chunk)
                tmp.close()
                chunks.append(tmp.name)
                chunk = []
                current_mem = 0
        if chunk:
            chunk.sort(key=lambda x: _key(x, key_index), reverse=reverse)
            tmp = tempfile.NamedTemporaryFile(delete=False, mode="w", newline="", encoding="utf-8")
            csv.writer(tmp).writerows(chunk)
            tmp.close()
            chunks.append(tmp.name)
    split_time = time.time() - split_start

    merge_start = time.time()
    with open(output_file, "w", newline="", encoding="utf-8") as f_out:
        writer = csv.writer(f_out)
        writer.writerow(header)
        files = [open(c, "r", encoding="utf-8") for c in chunks]
        readers = [csv.reader(f) for f in files]
        heap = []
        for i, r in enumerate(readers):
            try:
                row = next(r)
                heapq.heappush(heap, (_HeapKey(_key(row, key_index), reverse), i, row))
            except StopIteration:
                pass
        while heap:
            _, idx, row = heapq.heappop(heap)
            writer.writerow(row)
            try:
                next_row = next(readers[idx])
                heapq.heappush(heap, (_HeapKey(_key(next_row, key_index), reverse), idx, next_row))
            except StopIteration:
                pass
        for f in files:
            f.close()
        for c in chunks:
            os.remove(c)
    merge_time = time.time() - merge_start
    return split_time, merge_time
