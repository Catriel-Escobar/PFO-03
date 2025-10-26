import socket
import json
import uuid

HOST = "127.0.0.1" 
PORT = 5000        

def send_task(expression):
    task_id = str(uuid.uuid4())
    task = {"id": task_id, "data": expression}
    data = json.dumps(task)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        s.sendall(data.encode())
        response = s.recv(1024).decode()
        print("Respuesta del servidor:", response)

if __name__ == "__main__":
    print("=== Cliente de tareas matemáticas ===")
    print("Escriba 'salir' en cualquier momento para terminar.\n")

    while True:
        entrada = input("Presione Enter para enviar una operación o escriba 'salir': ").strip().lower()
        if entrada == "salir":
            print("Saliendo del cliente...")
            break

        try:
            num1 = float(input("Ingrese el primer número: "))
            num2 = float(input("Ingrese el segundo número: "))
            operador = "+"

            expression = f"{num1} {operador} {num2}"
            send_task(expression)
            send_task(expression)
            send_task(expression)

        except ValueError:
            print(" Error: debe ingresar números válidos.\n")
        except ConnectionRefusedError:
            print(" No se pudo conectar al servidor. Asegúrese de que esté en ejecución.\n")
        except Exception as e:
            print(f" Ocurrió un error: {e}\n")
