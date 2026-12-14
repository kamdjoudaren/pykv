# Changelog

All notable changes to PyKV are documented in this file.

## [0.3.0] - First Public Release (Planned)

### Added
- CRC32 record integrity validation.
- Versioned binary storage format.
- Corruption and truncation detection.
- Offline storage compaction.
- Process termination tests.
- Autonomous concurrency integration tests.

### Improved
- Socket resource management.
- Network connection and read timeouts.
- Server lifecycle management.
- Test isolation using temporary databases.
- Concurrent client validation.

## [0.2.0] - Local Development Milestone

### Added
- TCP client-server architecture.
- Custom binary request-response protocol.
- Length-prefixed message framing.
- Multi-threaded client handling.
- Lock-based storage synchronization.

## [0.1.0] - Local Development Milestone

### Added
- Append-only binary storage engine.
- In-memory key-to-offset index.
- PUT, GET and DELETE operations.
- Tombstone-based deletion.
- Startup index reconstruction.

---

Versions 0.1.0 and 0.2.0 are historical local development
milestones preceding public Git versioning.