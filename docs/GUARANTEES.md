# Guarantees and Limitations

## Implemented Mechanisms

- Persistent append-only storage
- Startup index reconstruction
- CRC32 integrity validation
- Corruption and truncation detection
- Synchronized storage access
- Non-concurrent compaction

## Testing Strategy

The test suite covers storage operations, binary protocols,
network framing, concurrent clients, corruption, compaction,
storage versioning and selected process termination scenarios.

The concurrency test uses an isolated temporary database
and automatically starts and stops its TCP server.

## Current Limitations

PyKV does not currently guarantee:

- Zero acknowledged-write loss under arbitrary crashes
- Full power-loss durability
- Concurrent compaction safety
- Distributed consistency
- Production-grade availability
- Authentication or transport encryption

## Planned Validation

- Repeated crash experiments
- Property-based testing against a reference model
- Fault injection during compaction
- Configurable fsync policies
- Reproducible latency and throughput measurements