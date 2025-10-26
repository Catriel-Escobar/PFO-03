import socket
import threading
import queue
import json
import sqlite3
import time
import random
import os

HOST = "127.0.0.1"
PORT = 5000
NUM_WORKERS = 4
DB_FILE = "tasks.db"

task_queue = queue.Queue()

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            data TEXT,
            status TEXT,
            result TEXT,
            worker_id TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_task(task_id, data):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        INSERT OR REPLACE INTO tasks (id, data, status, result, worker_id)
        VALUES (?, ?, ?, ?, ?)
    """, (task_id, data, "pending", None, None))
    conn.commit()
    conn.close()

def update_task(task_id, status, result=None, worker_id=None):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        UPDATE tasks
        SET status = ?, result = ?, worker_id = ?
        WHERE id = ?
    """, (status, result, worker_id, task_id))
    conn.commit()
    conn.close()

def load_pending_tasks():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT id, data FROM tasks WHERE status='pending'")
    rows = cur.fetchall()
    conn.close()
    return rows

def handle_client(conn, addr):
    try:
        data = conn.recv(1024).decode()
        if not data:
            return
        task = json.loads(data)
        task_id = task["id"]
        task_data = task["data"]

        print(f"[CLIENTE {addr}] Nueva tarea {task_id} -> {task_data}")

        save_task(task_id, task_data)
        task_queue.put((task_id, task_data, conn))
    except Exception as e:
        print(f"[ERROR CLIENTE] {e}")

def worker(worker_id):
    while True:
        task_id, data, conn = task_queue.get()
        try:
            print(f"[{worker_id}] Procesando {task_id} -> {data}")
            update_task(task_id, "in_progress", worker_id=worker_id)

            t = random.uniform(1.0, 5.0)
            print(f"[{worker_id}] Tarea {task_id} tendrá delay de {t:.2f}s")
            time.sleep(t)

            result = eval(data)
            update_task(task_id, "done", str(result), worker_id=worker_id)

            response = json.dumps({
                "id": task_id,
                "result": result,
                "delay": round(t, 2),
                "worker": worker_id
            })
            conn.sendall(response.encode())

        except Exception as e:
            update_task(task_id, "failed", str(e), worker_id=worker_id)
            conn.sendall(json.dumps({
                "id": task_id,
                "error": str(e),
                "worker": worker_id
            }).encode())

        finally:
            conn.close()
            task_queue.task_done()

def main():
    init_db()

    for task_id, data in load_pending_tasks():
        task_queue.put((task_id, data, None))

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[SERVIDOR ESCUCHANDO] {HOST}:{PORT}")

    for i in range(NUM_WORKERS):
        wid = f"Worker-{i+1}"
        threading.Thread(target=worker, args=(wid,), daemon=True).start()

    try:
        while True:
            conn, addr = server.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\n[SERVER] Deteniendo servidor...")
    finally:
        server.close()
        print("[SERVER] Socket cerrado")


if __name__ == "__main__":
    main()
