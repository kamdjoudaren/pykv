# PyKV — Persistent Key-Value Storage Engine

[![PyKV CI](https://github.com/kamdjoudaren/pykv/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/kamdjoudaren/pykv/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Version](https://img.shields.io/badge/version-0.3.0-blue)
![Status](https://img.shields.io/badge/status-active_development-orange)
![Architecture](https://img.shields.io/badge/architecture-client--server-purple)

A persistent key-value storage engine built from scratch in Python, focusing on database internals, binary storage formats, concurrent networking, data integrity, and failure handling.

PyKV explores the fundamental engineering challenges behind storage systems: persistence, synchronization, binary protocols, corruption detection, and performance trade-offs.

## Key Features

- Append-only binary storage engine
- In-memory index for efficient key lookups
- Automatic index reconstruction on startup
- PUT, GET, and DELETE operations
- Tombstone-based deletion
- TCP client-server architecture
- Custom binary communication protocol
- Length-prefixed message framing
- Multi-threaded client handling
- Thread-safe storage access through synchronization
- CRC32 record integrity validation
- Versioned binary storage format
- Corruption and truncation detection
- Offline storage compaction
- Automated unit and integration testing

## System Architecture

```mermaid
flowchart TD
    A[Client A] --> D[TCP Server]
    B[Client B] --> D
    C[Client N] --> D

    D --> E[Concurrent Request Handlers]
    E --> F[Binary Protocol]
    F --> G[Synchronized Storage Engine]

    G --> H[In-Memory Index]
    G --> I[Append-Only Binary Log]

    I --> J[CRC32 Validation]
    I --> K[Startup Replay]
    I --> L[Offline Compaction]
```

### Storage Engine

PyKV stores records in an append-only binary log.

An in-memory index maps keys to their corresponding file offsets, avoiding a complete sequential scan for every lookup.

On startup, the storage engine reconstructs its index by replaying the log.

### Networking

Clients communicate with the server over TCP using a custom binary request-response protocol.

A four-byte length prefix defines message boundaries over the TCP byte stream.

The server handles concurrent connections using threads, while a shared lock protects storage operations.

## Binary Record Format

Each record contains a fixed-size header followed by variable-length data and an integrity checksum in the current storage format.

| Field | Size | Description |
|---|---:|---|
| Operation | 1 byte | Record operation |
| Key length | 2 bytes | Encoded key size |
| Value length | 4 bytes | Encoded value size |
| Key | Variable | UTF-8 encoded key |
| Value | Variable | UTF-8 encoded value |
| CRC32 | 4 bytes | Record integrity checksum |

The storage format uses little-endian encoding for numeric record fields.

CRC32 validation detects accidental corruption during record reading and replay.

## Project Structure

```text
pykv/
├── pykv/
│   ├── client.py
│   ├── server.py
│   ├── storage.py
│   ├── record.py
│   ├── protocol.py
│   ├── framing.py
│   ├── errors.py
│   └── __init__.py
├── tests/
│   ├── test_storage.py
│   ├── test_protocol.py
│   ├── test_framing.py
│   ├── test_concurrence.py
│   ├── test_crc32.py
│   ├── test_corruption.py
│   ├── test_compaction.py
│   ├── test_crash.py
│   └── test_version.py
├── bench/
├── docs/
├── .github/
├── .gitignore
├── demo_client.py
└── README.md
```

## Getting Started

### Requirements

- Python 3.13
- Git
- pytest for development and testing

### Installation

```bash
git clone https://github.com/kamdjoudaren/pykv.git
cd pykv
```

### Start the Server

```bash
python -m pykv.server
```

The server listens on:

```text
127.0.0.1:9000
```

### Client Usage

```python
from pykv.client import PyKVClient

client = PyKVClient("127.0.0.1", 9000)

# Store a value
client.put("language", "Python")

# Retrieve a value
print(client.get("language"))

# Delete a key
client.delete("language")

# Missing keys return None
print(client.get("language"))
```

Expected output:

```text
Python
None
```

## Engineering Decisions and Trade-offs

| Design Decision | Benefit | Trade-off |
|---|---|---|
| Append-only storage | Sequential writes and simpler replay | Storage growth |
| In-memory index | Efficient key lookups | Memory consumption |
| Binary record format | Explicit and compact representation | Serialization complexity |
| Length-prefixed TCP framing | Reliable message boundaries | Protocol overhead |
| Thread-per-connection | Straightforward concurrent networking | Thread management overhead |
| Shared lock | Simplified synchronization | Lock contention |
| CRC32 | Accidental corruption detection | Checksum computation overhead |
| Offline compaction | Reclaims obsolete storage space | Requires non-concurrent execution |

## Reliability and Failure Handling

PyKV implements several mechanisms for detecting storage failures:

- CRC32 checksum validation
- Truncated record detection
- Invalid record detection
- Versioned storage format
- Fail-fast corruption handling
- Temporary-file-based compaction
- Startup index reconstruction

These mechanisms are supported by tests covering corruption,
compaction, and selected process termination scenarios.

Full crash durability, including zero acknowledged-write loss
under arbitrary failures, has not yet been established.

## Testing

Install pytest:

```bash
python -m pip install pytest==9.0.2
```

Run the complete test suite:

```bash
python -m pytest -v
```

The test suite covers:

- Storage operations
- Persistent storage replay
- Binary record validation
- TCP message framing
- Request-response protocol
- Concurrent client operations
- CRC32 validation
- Data corruption
- Record truncation
- Storage compaction
- Process termination scenarios
- Storage format versioning

The concurrency integration test automatically starts an isolated
TCP server on an available port, executes 20 concurrent client
tasks, verifies the stored values, and shuts down the server.

## Performance Evaluation

Performance evaluation is an ongoing part of the project.

Planned benchmarks include:

| Benchmark | Metrics |
|---|---|
| Write performance | PUT operations per second |
| Read performance | GET operations per second |
| Request latency | p50, p95, p99 |
| Concurrent workload | Throughput across client counts |
| Startup recovery | Index reconstruction time |
| Storage compaction | Execution time and disk space reduction |
| Durability policies | Performance cost of fsync |

Benchmark results will include hardware specifications,
workload configuration, methodology, and reproduction instructions.

## Development History

### v0.1.0 — Storage Engine

- Append-only binary storage
- In-memory index
- Persistent key-value operations
- Startup replay
- Tombstone-based deletion

### v0.2.0 — Networking and Concurrency

- TCP client-server architecture
- Binary communication protocol
- Length-prefixed framing
- Multi-threaded request handling
- Storage synchronization

### v0.3.0 — Data Integrity and Reliability

- CRC32 checksums
- Versioned storage format
- Corruption detection
- Truncation detection
- Offline compaction
- Crash scenario testing
- Autonomous concurrency integration tests
- Improved socket resource management

Versions v0.1.0 and v0.2.0 represent historical local development
milestones prior to public versioning.

## Roadmap

### Storage and Reliability

- [x] Append-only binary storage
- [x] In-memory indexing
- [x] Startup replay
- [x] CRC32 validation
- [x] Corruption detection
- [x] Offline compaction
- [ ] Configurable fsync policies
- [ ] Concurrent compaction
- [ ] Extended crash durability validation
- [ ] Property-based testing

### Networking

- [x] TCP client-server architecture
- [x] Custom binary protocol
- [x] Concurrent client handling
- [x] Network timeouts
- [ ] Persistent client connections
- [ ] Request batching

### Engineering and Performance

- [x] Automated local tests
- [ ] Continuous integration
- [ ] Code coverage reporting
- [ ] Reproducible performance benchmarks
- [ ] C++ binary record reader
- [ ] Docker deployment
- [ ] Stable v1.0.0 release

## Current Limitations

- Single-node architecture
- In-memory index size limited by available RAM
- Non-concurrent compaction
- Shared-lock contention under concurrent workloads
- No authentication or transport encryption
- No distributed replication
- No established production-grade durability guarantees

PyKV is an experimental storage engine under active development
and is not intended for production workloads.

# PyKV Technical Documentation

- [System Design](DESIGN.md)
- [Guarantees and Limitations](GUARANTEES.md)
- [Version History](../CHANGELOG.md)

Performance benchmarks will be documented as measurements
become available.

## Author

**Daren Kamdjou**

Interests: Systems Programming, C++, Low-Latency Engineering,
High-Performance Computing, Distributed Systems, and AI Infrastructure.

GitHub: [kamdjoudaren](https://github.com/kamdjoudaren)