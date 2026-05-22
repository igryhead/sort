import random
import os
from datetime import datetime, timedelta

def generate_data(filename="data.csv", target_size_gb=1):
    headers = "id,account_id,date,time,amount,type,status\n"
    target_size_bytes = target_size_gb * 1024**3

    if os.path.exists(filename):
        os.remove(filename)
        print(f"Удалён старый {filename}", flush=True)

    if os.path.exists("sorted.txt"):
        os.remove("sorted.txt")
        print("Удалён старый sorted.txt", flush=True)

    print("Начало генерации...\n", flush=True)

    types = ['transfer', 'deposit']
    statuses = ['True', 'False']

    row_id = 1
    batch_size = 10000
    rows = []
    current_size = 0
    next_report = 10 * 1024 * 1024   

    with open(filename, 'w', buffering=1024*1024, encoding='utf-8') as f:
        f.write(headers)

        while current_size < target_size_bytes:

            acc_id = random.randint(1, 9999999999)
            year = random.randint(2021, 2025)
            dt = datetime(year, 1, 1) + timedelta(days=random.randint(0, 364))
            tm = f"{random.randint(0,23):02}:{random.randint(0,59):02}"
            amount = round(random.uniform(10.0, 10000.0), 2)
            op_type = random.choice(types)
            status = random.choice(statuses)

            row = f"{row_id},{acc_id},{dt.strftime('%Y-%m-%d')},{tm},{amount},{op_type},{status}\n"
            rows.append(row)
            row_id += 1

            if len(rows) >= batch_size:
                f.writelines(rows)
                rows.clear()

                current_size = f.tell()

                if current_size >= next_report:
                    percent = (current_size / target_size_bytes) * 100
                    total_mb = current_size / 1024**2
                    print(f"{total_mb:8.0f} MB | {percent:6.2f}%", flush=True)
                    next_report += 10 * 1024 * 1024

        if rows:
            f.writelines(rows)

if __name__ == "__main__":
    generate_data()