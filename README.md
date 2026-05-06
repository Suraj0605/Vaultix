# Vaultix 🔐📦

> Microservices platform for secure identity & object storage – fully Dockerized, built with FastAPI, MongoDB, and MinIO.

---

## Quick Start

```bash
# 1. Clone & start all services
git clone https://github.com/Suraj0605/Vaultix.git
cd Vaultix
docker-compose up --build

# 2. Install the CLI (in a separate terminal)
cd cli-client
pip install -e .

# 3. Use the CLI
vaultix register
vaultix login
vaultix upload ./photo.jpg

```

---

## Architecture

This project is built using a microservices architecture, consisting of three main components:

1. **Identity Service (Port 8000):** Handles user registration, JWT-based authentication, and Role-Based Access Control (RBAC). Uses **MongoDB** for data persistence.
2. **Object Storage Service (Port 8001):** Manages secure file uploads, downloads, and deletions. Uses **MinIO** (S3-compatible storage) to store files securely.
3. **CLI Client (`vaultix`):** A custom command-line interface built with `click` and `rich` to interact seamlessly with the microservices.

---

## Features

- JWT-based Authentication – secure user authentication using JWT tokens
- Role-Based Access Control (RBAC) – Admin vs User permissions
- Secure File Operations – upload, download, list, delete
- MinIO Object Storage – self‑hosted S3‑compatible storage
- Custom CLI Client – full control from the terminal
- Docker & Docker Compose – one‑command environment setup
- Centralized Logging – INFO/DEBUG/WARNING/ERROR across all services, with file rotation
- Swagger UI – interactive API docs for both services

---

## Tech Stack

* **Framework:** FastAPI
* **Database:** MongoDB
* **Object Storage:** MinIO
* **CLI Client:** Python (Click, Requests, Rich)
* **Containerization:** Docker & Docker Compose
* **Logging:** Python logging module

---

## Setup & Installation

### Prerequisites

- Docker & Docker Compose
- Python 3.11+
- Git

---

### 1. Clone the Repository

```bash
git clone https://github.com/Suraj0605/Vaultix.git
cd Vaultix
```

---

### 2. Start All Services

```bash
docker-compose up --build
```

This starts:
- MongoDB
- MinIO
- Identity Service (Port 8000)
- Object Storage Service (Port 8001)

---

### 3. Install the CLI

Open a new terminal window:

```bash
cd cli-client
pip install -e .
```

---

## CLI Usage

After pip install -e ., the command vaultix is available globally.

### Authentication

```bash
vaultix register
vaultix login
```

### File Operations

```bash
vaultix upload <file_path>
vaultix list-files
vaultix download <filename>
vaultix delete <filename>
```

### Admin Commands

```bash
vaultix list-users
vaultix change-role <user_id> <admin|user>
vaultix deactivate-user <user_id>
```

---

## API Documentation

FastAPI automatically generates interactive Swagger documentation for both services.

- **Identity Service Swagger UI:**  
  `http://localhost:8000/docs`

- **Object Storage Service Swagger UI:**  
  `http://localhost:8001/docs`

- **MinIO Console:**  
  `http://localhost:9001`

### MinIO Credentials

```text
Username: minioadmin
Password: minioadmin
```

---

## Logging

All services generate structured logs with rotating log files.

### Log Files

- `identity-service.log`
- `object-storage-service.log`
- `cli-client.log`

### Log Levels

- DEBUG
- INFO
- WARNING
- ERROR

This provides visibility into:
- Authentication events
- File operations
- Inter-service communication
- Errors and debugging information

---

## Author

Suraj Shrivastava