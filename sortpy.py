import os
import sys
import csv
import heapq
import time

INPUT_FILE = "data.csv"
OUTPUT_FILE = "sorted.txt"
TEMP_DIR = "temp"

field_index = int(sys.argv[1]) if len(sys.argv) > 1 else 0
is_numeric = field_index in {0, 1, 4}

def get_key(row):
    return float(row[field_index]) if is_numeric else row[field_index]

def split_phase():
    os.makedirs(TEMP_DIR, exist_ok=True)
    temp_files = []

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)

        chunk = []
        count = 0
        index = 0

        for row in reader:
            chunk.append(row)
            count += 1

            if count >= 300000:
                chunk.sort(key=get_key)
                name = f"{TEMP_DIR}/chunk_{index}.tmp"
                with open(name, "w", newline='', encoding="utf-8") as tmp:
                    csv.writer(tmp).writerows(chunk)
                temp_files.append(name)
                chunk, count = [], 0
                index += 1

        if chunk:
            chunk.sort(key=get_key)
            name = f"{TEMP_DIR}/chunk_{index}.tmp"
            with open(name, "w", newline='', encoding="utf-8") as tmp:
                csv.writer(tmp).writerows(chunk)
            temp_files.append(name)

    return temp_files, header

def merge_phase(temp_files, header):
    files = [open(f, "r", encoding="utf-8") for f in temp_files]
    readers = [csv.reader(f) for f in files]

    heap = []
    for i, r in enumerate(readers):
        try:
            row = next(r)
            heap.append((get_key(row), row, i))
        except StopIteration:
            pass

    heapq.heapify(heap)

    with open(OUTPUT_FILE, "w", newline='', encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(header)

        while heap:
            _, row, i = heapq.heappop(heap)
            writer.writerow(row)
            try:
                next_row = next(readers[i])
                heapq.heappush(heap, (get_key(next_row), next_row, i))
            except StopIteration:
                pass

    for f in files:
        f.close()

if __name__ == "__main__":
    try:
        start = time.time()

        temps, header = split_phase()
        merge_phase(temps, header)

        for t in temps:
            os.remove(t)
        os.rmdir(TEMP_DIR)

        total_time = time.time() - start
        print(f"TOTAL_TIME={total_time:.2f}")

    except Exception as e:
        print(f"ERROR={e}")
        sys.exit(1)
