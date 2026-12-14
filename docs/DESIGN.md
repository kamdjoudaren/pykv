# System Design

## Storage Architecture

PyKV uses an append-only binary log combined with an
in-memory index mapping keys to file offsets.

The index is reconstructed by replaying the log at startup.

## Binary Record Format

- Operation: 1 byte
- Key length: 2 bytes
- Value length: 4 bytes
- Key: variable length
- Value: variable length
- CRC32 checksum: 4 bytes in the current format

Numeric record fields use little-endian encoding.

## Networking

PyKV implements a custom binary protocol over TCP.
Messages are framed using a four-byte length prefix.

The server handles connections using multiple threads,
with a shared lock protecting storage operations.

## Design Trade-offs

| Decision | Benefit | Trade-off |
|---|---|---|
| Append-only log | Sequential writes | Disk growth |
| In-memory index | Efficient lookups | RAM consumption |
| Shared lock | Simple synchronization | Lock contention |
| CRC32 | Corruption detection | Computation overhead |
| Thread-per-connection | Simple concurrency | Thread overhead |
| Offline compaction | Disk space recovery | No concurrent compaction |

## Future Improvements

- Configurable durability policies
- Concurrent compaction
- Reduced lock contention
- Persistent TCP connections
- Performance benchmarking