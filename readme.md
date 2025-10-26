# Sistema de Tareas Distribuidas

Sistema cliente-servidor donde los clientes envían tareas matemáticas y los workers las procesan.

## Requisitos

- Python 3.x
- SQLite3 (viene incluido con Python)

## Cómo ejecutar

### 1. Iniciar el servidor

```bash
python server.py
```

El servidor iniciará en `127.0.0.1:5000` con 4 workers.

### 2. Ejecutar el cliente

En otra terminal:

```bash
python client.py
```

### 3. Usar la aplicación

1. El cliente pedirá números y operación (actualmente solo suma)
2. La tarea se envía al servidor
3. Un worker procesa la tarea
4. El resultado se muestra en el cliente

## Archivos

- `server.py` - Servidor con workers para procesar tareas
- `client.py` - Cliente que envía tareas
