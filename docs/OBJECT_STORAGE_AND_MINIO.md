# Object Storage & MinIO — Documentation

**Project:** Microservices Architecture with FastAPI, MongoDB, MinIO  

---

## Table of Contents

1. What is Object Storage?
2. Why Object Storage?
3. How Object Storage Works Internally
4. Core Concepts — Buckets, Objects, Metadata
5. Object Storage vs File Storage vs Block Storage
6. Scalability and Distributed Storage
7. Real-World Use Cases
8. What is MinIO?
9. Why MinIO?
10. MinIO Architecture and Internal Flow
11. Integration with Microservices
12. Production Concepts
13. API Reference — Object Storage Service
14. Setup and Running

---

## 1. What is Object Storage?

Object storage is a data storage architecture that manages data as discrete units called **objects**. Each object is a self-contained package consisting of:

- The **data itself** (binary content — a file, an image, a video, a document)
- **Metadata** (descriptive information about the data — content type, size, creation time, custom tags)
- A **unique identifier** (a key used to retrieve the object — no folder hierarchy required)

Unlike traditional file systems where data is organized in directories and subdirectories, object storage is **flat** — all objects live in the same namespace (a bucket) and are accessed by their unique key.

Object storage is the foundation of modern cloud storage. Amazon S3, Google Cloud Storage, and Azure Blob Storage are all object storage systems. MinIO is the self-hosted, open-source implementation of the same concept.

---

## 2. Why Object Storage?

### The Problem with Traditional Storage at Scale

Traditional file systems were designed for single machines. As data grew, their limitations became apparent:

- **Hierarchical structure** — deep folder trees become slow to navigate and hard to manage at billions of files
- **Single machine** — a file system lives on one machine; scaling requires complex distributed file system setups
- **No built-in metadata** — files have basic OS-level attributes (created, modified) but no custom metadata
- **No built-in HTTP access** — you need additional software to serve files over the web

### Why Object Storage Solves These Problems

| Problem | Object Storage Solution |
|---|---|
| Hierarchy complexity | Flat namespace — just bucket + key |
| Single machine limitation | Horizontally scalable across many nodes |
| Limited metadata | Unlimited custom key-value metadata per object |
| No HTTP access | Native HTTP/HTTPS REST API |
| Expensive to scale | Commodity hardware — no specialized storage arrays needed |

### When to Use Object Storage

Object storage is the right choice when:

- You store **unstructured data** — images, videos, documents, backups, logs
- Files are **written once and read many times** (WORM pattern)
- You need **HTTP-based access** directly from browsers or mobile clients
- You need to store **large volumes** of data that will grow unpredictably
- You need **geographic distribution** of data across regions

---

## 3. How Object Storage Works Internally

### The Read Path

When a client requests an object:

```
Client → HTTP GET /bucket/object-key
       → Object Storage System
       → Locate object by key (hash lookup)
       → Retrieve data from storage node(s)
       → Stream response back to client
```

The key-to-location mapping is maintained in an internal index (often a distributed hash table or metadata database). The system resolves the key to a physical storage location and streams the data back.

### The Write Path

When a client uploads an object:

```
Client → HTTP PUT /bucket/object-key + data
       → Object Storage System
       → Validate bucket exists and client has permission
       → Write data to storage node(s)
       → Update metadata index with key → location mapping
       → Return success response (ETag — checksum of object)
```

### Data Integrity

Object storage systems use **checksums (ETags)** to verify data integrity. When an object is stored, a checksum is computed and stored alongside it. On retrieval, the checksum is verified — if it doesn't match, the system knows the data is corrupted and can retrieve it from a replica.

### Eventual Consistency vs Strong Consistency

Traditional object storage systems (like older versions of Amazon S3) used **eventual consistency** — meaning a write might not be immediately visible to all readers. Modern systems including MinIO and newer S3 use **strong consistency** — a write is immediately visible to all subsequent reads.

---

## 4. Core Concepts — Buckets, Objects, Metadata

### Buckets

A **bucket** is the top-level container for objects. Think of it as the equivalent of a root directory — but with no subdirectory support at the storage level.

Key properties of buckets:
- **Globally unique name** within a deployment (or globally unique in AWS S3)
- **Region-specific** in cloud deployments (data stays in the region where the bucket is created)
- **Access control** — permissions are set at the bucket level and can be overridden per object
- **Versioning** — buckets can be configured to retain all versions of every object
- **Lifecycle policies** — rules that automatically move or delete objects after a certain time

In this project, one bucket is used:
```
user-files
```

All uploaded files are stored in this bucket, organized by user ID prefix.

### Objects

An **object** is the fundamental unit of storage. It consists of:

**Data** — the raw binary content. Object storage is content-agnostic — it doesn't care if it's a PDF, a video, or a compiled binary.

**Key** — the unique identifier within a bucket. Keys look like file paths but are actually flat strings:
```
abc123/resume.pdf
abc123/photo.jpg
xyz789/report.docx
```

The `/` in the key is just a character — not a real directory separator. However, object storage systems use it as a **prefix** for organizational and listing purposes. This gives the appearance of folders without the overhead of a real directory structure.

**ETag** — a hash (usually MD5) of the object's content. Used for integrity verification and conditional requests.

### Metadata

Every object has two types of metadata:

**System metadata** — set automatically by the storage system:
- `Content-Type` — MIME type (e.g., `image/jpeg`, `application/pdf`)
- `Content-Length` — size in bytes
- `Last-Modified` — timestamp of last write
- `ETag` — content checksum

**User metadata** — custom key-value pairs set by the application at upload time:
- `x-amz-meta-owner: user_id`
- `x-amz-meta-department: engineering`
- Any arbitrary key-value pair

Metadata is stored separately from data — metadata lookups are fast because they don't require reading the actual object data.

---

## 5. Object Storage vs File Storage vs Block Storage

Understanding the difference between the three storage types is critical for making the right architectural decision.

### File Storage

Data is organized in a **hierarchical tree** of directories and files. The file system manages the tree structure, permissions, and file attributes.

```
/home/
  suraj/
    documents/
      resume.pdf
    images/
      photo.jpg
```

**Strengths:** Familiar interface, POSIX-compatible, good for shared network drives  
**Weaknesses:** Does not scale horizontally, performance degrades at billions of files, no native HTTP access

### Block Storage

Data is stored as fixed-size **blocks** with no inherent structure. The operating system or application imposes structure on top of raw blocks. This is what your laptop's SSD uses.

**Strengths:** Lowest latency, highest performance, ideal for databases and OS volumes  
**Weaknesses:** Expensive, not shareable across multiple machines simultaneously, no metadata support

### Object Storage

Data is stored as **objects** in a flat namespace. Accessed via HTTP REST API.

**Strengths:** Infinitely scalable, cheap commodity hardware, rich metadata, native HTTP, geographic distribution  
**Weaknesses:** Higher latency than block storage, not suitable for frequently updated data, no partial updates (must rewrite entire object)

### Why This Project Uses Object Storage

User-uploaded files (documents, images, reports) are:
- Written once, read many times
- Accessed via HTTP
- Growing in volume unpredictably
- Not requiring in-place updates

Object storage is the correct choice for all these reasons.

---

## 6. Scalability and Distributed Storage

### Horizontal Scaling

Object storage scales **horizontally** — you add more nodes (servers) to increase capacity and throughput. This is fundamentally different from block storage which scales **vertically** (bigger, more expensive hardware).

In a distributed object storage cluster:

```
                    ┌─────────────┐
                    │  Load       │
Client ────────────▶│  Balancer   │
                    └──────┬──────┘
                           │
          ┌────────────────┼────────────────┐
          ▼                ▼                ▼
    ┌───────────┐    ┌───────────┐    ┌───────────┐
    │  Node 1   │    │  Node 2   │    │  Node 3   │
    │  (data)   │    │  (data)   │    │  (data)   │
    └───────────┘    └───────────┘    └───────────┘
```

### Erasure Coding

Production object storage systems use **erasure coding** instead of simple replication to achieve durability efficiently.

Erasure coding splits an object into `N` data shards and `K` parity shards. The object can be reconstructed from any `N` of the `N+K` total shards. This means you can lose `K` nodes and still recover all data.

Example — a 4+2 erasure coding scheme:
- Object is split into 4 data shards + 2 parity shards = 6 total shards
- Distributed across 6 nodes
- Any 2 nodes can fail and data is still fully recoverable
- Storage overhead: 6/4 = 1.5x (vs 3x for triple replication)

MinIO uses erasure coding by default in production deployments.

### Consistent Hashing

Distributed object storage uses **consistent hashing** to determine which node(s) store a given object. The key is hashed to a position on a hash ring, and the node(s) responsible for that position store the object.

Benefits:
- Adding or removing nodes only redistributes a fraction of objects (not everything)
- No central coordinator needed for routing
- Even distribution of data across nodes

---

## 7. Real-World Use Cases

### Media Storage and Delivery

Video files, audio files, and images are stored as objects. Content delivery networks (CDNs) cache these objects at edge locations worldwide. A single video might be stored once as an object and served to millions of concurrent viewers via CDN.

### Backup and Archival

Databases, application state, and configuration are backed up as objects on a schedule. Object versioning means you can restore to any point in time. Lifecycle policies automatically move old backups to cheaper storage tiers.

### Machine Learning Datasets

Training datasets consisting of millions of images or text files are stored as objects. ML frameworks read directly from object storage during training. The flat namespace and parallel access pattern make object storage ideal for ML workloads.

### Static Website Hosting

HTML, CSS, JavaScript, and image files are stored as objects with public read access. The bucket serves as a web server — no compute required. Major frontend applications are deployed this way (S3 + CloudFront).

### Application File Storage (This Project)

User-uploaded files (documents, images, reports) are stored as objects organized by user ID prefix. The Object Storage Service mediates access — enforcing authentication and authorization before serving any file.

---

## 8. What is MinIO?

MinIO is an **open-source, high-performance object storage system** that is API-compatible with Amazon S3. This means any application built for S3 works with MinIO without code changes — just a different endpoint URL.

### Key Properties

**S3-Compatible** — MinIO implements the full S3 API. The same SDK used for Amazon S3 works with MinIO.

**High Performance** — MinIO is written in Go and optimized for throughput. It can saturate 10Gbps network links on commodity hardware.

**Self-Hosted** — runs on your own infrastructure. No dependency on AWS, no data leaving your control, no per-GB storage costs beyond your hardware.

**Kubernetes-Native** — MinIO has a Kubernetes operator and is designed to run in containerized environments. Production MinIO deployments run in Kubernetes clusters.

**Open Source** — licensed under GNU AGPL v3. The source code is publicly available.

### MinIO vs Amazon S3

| Dimension | Amazon S3 | MinIO |
|---|---|---|
| Hosting | AWS managed | Self-hosted |
| Cost model | Per GB + requests | Hardware only |
| API | S3 API | S3-compatible |
| Data control | AWS controls | You control |
| Setup | Instant | Requires infrastructure |
| Scale | Unlimited (AWS) | Limited by your hardware |
| Compliance | AWS certifications | Your responsibility |

### When to Choose MinIO

- **Data sovereignty** — data cannot leave your infrastructure (healthcare, finance, government)
- **Cost optimization** — large volumes of data where S3 costs become prohibitive
- **Air-gapped environments** — no internet connectivity to cloud providers
- **Development and testing** — local S3-compatible storage without AWS costs
- **Hybrid cloud** — on-premise storage with S3-compatible interface for portability

---

## 9. MinIO Architecture and Internal Flow

### Single Node Architecture (Development)

```
┌─────────────────────────────────────────┐
│              MinIO Server               │
│                                         │
│  ┌─────────┐    ┌────────────────────┐  │
│  │  API    │    │   Storage Engine   │  │
│  │ :9000   │───▶│                    │  │
│  └─────────┘    │  /data/            │  │
│                 │    user-files/     │  │
│  ┌─────────┐    │      abc123/       │  │
│  │ Console │    │        file.pdf    │  │
│  │ :9001   │    └────────────────────┘  │
│  └─────────┘                           │
└─────────────────────────────────────────┘
```

In single-node mode (used in this project for development), MinIO stores objects directly on the local filesystem. No erasure coding — data exists on one disk.

### Distributed Architecture (Production)

```
┌──────────────────────────────────────────────────────┐
│                   MinIO Distributed                   │
│                                                       │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐ │
│  │ Node 1  │  │ Node 2  │  │ Node 3  │  │ Node 4  │ │
│  │ Drive 1 │  │ Drive 1 │  │ Drive 1 │  │ Drive 1 │ │
│  │ Drive 2 │  │ Drive 2 │  │ Drive 2 │  │ Drive 2 │ │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘ │
│                                                       │
│  Erasure Coding: 4+2 (4 data + 2 parity shards)      │
│  Any 2 nodes can fail — data still recoverable        │
└──────────────────────────────────────────────────────┘
```

### Internal Request Flow — Upload

```
1. Client sends PUT /user-files/abc123/resume.pdf
2. MinIO validates access key and secret key
3. MinIO checks bucket exists
4. MinIO applies bucket policy (is write allowed?)
5. MinIO receives data stream
6. In distributed mode: erasure encode → distribute shards across nodes
7. In single-node mode: write to local filesystem
8. MinIO updates metadata index (key → location)
9. MinIO computes ETag (MD5 checksum)
10. MinIO returns 200 OK with ETag header
```

### Internal Request Flow — Download

```
1. Client sends GET /user-files/abc123/resume.pdf
2. MinIO validates credentials
3. MinIO looks up key in metadata index → finds storage location
4. In distributed mode: retrieve shards → reconstruct object
5. In single-node mode: read from local filesystem
6. MinIO streams data back to client with Content-Type header
7. Client receives file
```

### MinIO Console

MinIO ships with a web-based administration console at port 9001. It provides:
- Bucket creation and management
- Object browsing and deletion
- Access key management
- Server metrics and health monitoring
- Bucket policy configuration

---

## 10. Integration with Microservices

### Architecture Overview

```
┌─────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  CLI Client │────▶│  Identity Service│     │ Object Storage   │
│  (vaultix)  │      │  FastAPI :8000   │     │ Service          │
│             │────▶│  MongoDB         │     │ FastAPI :8001    │
└─────────────┘     └──────────────────┘      │ MinIO :9000      │
                            │                 └──────────────────┘
                            │ /auth/verify             │
                            └──────────────────────────┘
```

### How the Object Storage Service Uses MinIO

The Object Storage Service acts as a **proxy** between clients and MinIO. Clients never talk to MinIO directly — they always go through the service which enforces:

1. **Authentication** — verify the JWT token with the Identity Service
2. **Authorization** — check the user's role and ownership
3. **Namespacing** — prepend the user's ID to every object key
4. **Error handling** — translate MinIO errors into clean API responses

### The MinIO Python SDK

The Object Storage Service uses the official `minio` Python SDK:

```python
from minio import Minio

client = Minio(
    endpoint="localhost:9000",
    access_key="minioadmin",
    secret_key="minioadmin",
    secure=False
)
```

Key SDK methods used:

| Method | Operation | Used In |
|---|---|---|
| `put_object()` | Upload an object | `upload_file()` |
| `get_object()` | Download an object | `download_file()` |
| `list_objects()` | List objects by prefix | `list_files()` |
| `remove_object()` | Delete an object | `delete_file()` |

### User File Isolation Pattern

Files are namespaced by user ID using a prefix pattern:

```
user-files/
├── abc123/          ← user abc123's files
│   ├── resume.pdf
│   └── photo.jpg
└── xyz789/          ← user xyz789's files
    └── report.docx
```

Object keys follow the pattern: `{user_id}/{filename}`

When listing files for a user, the prefix filter `{user_id}/` ensures they only see their own files. Admins list with an empty prefix — seeing all files from all users.

### Inter-Service Token Verification Flow

```
CLI Client
    │
    │ POST /files/upload (Authorization: Bearer <token>)
    ▼
Object Storage Service
    │
    │ GET /auth/verify (Authorization: Bearer <token>)
    ▼
Identity Service
    │
    │ Returns: {user_id, role, is_active}
    ▼
Object Storage Service
    │
    │ Proceeds with upload using user_id for namespacing
    ▼
MinIO
```

---

## 11. Production Concepts

### Security

**Access Keys** — MinIO uses access key / secret key pairs (similar to AWS IAM credentials). In production:
- Never use the default `minioadmin` credentials
- Create dedicated service accounts with minimal permissions
- Rotate keys regularly
- Store keys in a secrets manager (HashiCorp Vault, AWS Secrets Manager)

**TLS/HTTPS** — in production, MinIO should run with TLS enabled:
```
MINIO_SECURE=True
```
All traffic between the Object Storage Service and MinIO is encrypted.

**Bucket Policies** — fine-grained access control at the bucket and prefix level. Example: a bucket policy that restricts write access to the service account only, and denies all public access.

**Network Isolation** — in a Kubernetes or Docker environment, MinIO should not be exposed on a public port. Only the Object Storage Service should be able to reach MinIO — enforced via network policies.

### Scaling

**Vertical Scaling** — add more CPU and RAM to a single MinIO node. Limited ceiling.

**Horizontal Scaling — Distributed Mode** — run MinIO across multiple nodes with erasure coding. Minimum 4 nodes for erasure coding to be effective. Add nodes to increase capacity and throughput linearly.

**Gateway Mode** — MinIO can act as a gateway to backend storage systems (NAS, HDFS, Azure Blob). The same S3-compatible API fronts different storage backends.

### Deployment

**Docker Compose (this project):**
```yaml
minio:
  image: minio/minio:latest
  command: server /data --console-address ":9001"
  volumes:
    - minio_data:/data
```

**Kubernetes (production):**
MinIO has an official Kubernetes operator (`minio-operator`) that manages distributed MinIO deployments. A `MinIOTenant` custom resource defines the cluster topology, drives per node, and storage class.

**Bare Metal (high performance):**
MinIO on bare metal with NVMe drives achieves the highest throughput — suitable for ML training data, video processing pipelines, and high-frequency backup workloads.

### Persistence

In Docker, MinIO data is persisted using a **named volume**:
```yaml
volumes:
  minio_data:/data
```

Without the volume, all uploaded files are lost when the container restarts. The named volume survives container restarts, image rebuilds, and `docker-compose down` (but not `docker-compose down -v` which explicitly deletes volumes).

In production Kubernetes deployments, MinIO uses **PersistentVolumeClaims (PVCs)** backed by a storage class (e.g., AWS EBS, GCP Persistent Disk, or local NVMe).

### Replication

**Site Replication** — MinIO supports active-active replication across multiple data centers. All buckets, objects, and IAM configurations are synchronized in real time across sites. If one site goes down, the other continues serving traffic with no data loss.

**Bucket Replication** — replicate specific buckets to another MinIO instance or to Amazon S3. Used for disaster recovery, cross-region redundancy, or S3 migration.

### Monitoring

MinIO exposes **Prometheus metrics** at `/minio/v2/metrics/cluster`. Key metrics to monitor in production:

| Metric | What it measures |
|---|---|
| `minio_bucket_usage_object_total` | Number of objects per bucket |
| `minio_bucket_usage_size_bytes` | Storage used per bucket |
| `minio_s3_requests_total` | Request rate by operation type |
| `minio_s3_requests_errors_total` | Error rate |
| `minio_node_disk_free_bytes` | Available disk space per node |

---

## 12. API Reference — Object Storage Service

Base URL: `http://localhost:8001`

All endpoints except `/health` require a valid JWT token in the Authorization header:
```
Authorization: Bearer <token>
```

### `POST /files/upload`

Upload a file to the object storage.

**Auth:** Required (any role)  
**Content-Type:** `multipart/form-data`

**Request:**
```
file: <binary file data>
```

**Response (200):**
```json
{
  "message": "File uploaded successfully",
  "file_name": "abc123/resume.pdf",
  "bucket": "user-files",
  "owner_id": "abc123"
}
```

**Storage:** File is stored in MinIO as `{user_id}/{filename}`

---

### `GET /files/`

List files. Admins see all files. Regular users see only their own.

**Auth:** Required (any role)  
**Response (200):**
```json
[
  {
    "file_name": "abc123/resume.pdf",
    "size": 102400,
    "last_modified": "2026-05-01T09:00:00Z",
    "owner_id": "abc123"
  }
]
```

---

### `GET /files/download/{filename}`

Download a file by filename.

**Auth:** Required (any role — own files only)  
**Response:** Binary file stream with `Content-Disposition: attachment` header  
**Error (404):** File not found

---

### `DELETE /files/{filename}`

Delete a file permanently.

**Auth:** Required (any role — own files only)  
**Response (200):**
```json
{
  "message": "File deleted successfully"
}
```

**Note:** Deletion is permanent. No soft delete for files.

---

### `GET /health`

Service health check. No auth required.

**Response (200):**
```json
{
  "status": "ok",
  "service": "object-storage-service"
}
```

---

## 13. Setup and Running

### Prerequisites

- Python 3.11+
- Docker and Docker Compose
- MongoDB (via Docker)
- MinIO (via Docker)
- Identity Service running on port 8000

### Local Development (Manual)

**Step 1 — Start MinIO:**
```bash
minio.exe server C:\minio\data --console-address ":9001"
```

**Step 2 — Create bucket:**
Open `http://localhost:9001`, login with `minioadmin/minioadmin`, create bucket `user-files`.

**Step 3 — Configure environment:**
```env
MONGO_URL=mongodb://localhost:27017
DB_NAME=file_db
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET_NAME=user-files
MINIO_SECURE=False
IDENTITY_SERVICE_URL=http://127.0.0.1:8000
SECRET_KEY=your-very-secret-key-change-this
ALGORITHM=HS256
```

**Step 4 — Install dependencies:**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**Step 5 — Run the service:**
```bash
uvicorn app.main:app --reload --port 8001
```

### Docker Compose (Recommended)

From the project root:
```bash
docker-compose up --build
```

This starts all services in the correct order:
1. MongoDB
2. MinIO
3. Identity Service
4. Object Storage Service

MinIO console available at `http://localhost:9001`  
Object Storage Service API at `http://localhost:8001`  
Swagger UI at `http://localhost:8001/docs`

### CLI Usage

```bash
# Install CLI
cd cli-client
pip install -e .

# Register and login
vaultix register
vaultix login

# File operations
vaultix upload path/to/file.pdf
vaultix list-files
vaultix download file.pdf
vaultix delete file.pdf
```