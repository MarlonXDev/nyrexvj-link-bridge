# NyrexVJ integration and distribution notes

**Host:** NyrexVJ (MIT). **Optional external process:** nyrexvj-link-bridge (GPL-2.0-or-later). **Dependency of bridge:** Ableton Link (GPL-2.0-or-later).

Recommended implementation:

- Use a documented, versioned protocol over loopback or stdio with messages for `status`, `tempo`, `beat`, `phase`, `quantum`, `peer_count`, `play_state`, and optional explicit tempo/start-stop updates.
- Negotiate protocol versions; bound message size and rate; validate every field; avoid exposing a network listener by default.
- Detect disconnects and fall back safely to NyrexVJ's internal clock. Never let a stalled bridge block the render thread.
- Keep host adapter independently implemented under MIT; no GPL source/header copied into host.
- Distribute bridge releases from its own repository with binaries, corresponding source, checksums and GPL notices.
- In NyrexVJ show source, license and download origin before optional installation. Verify downloaded artifacts.

This layout is an engineering proposal, not a legal determination that the programs are separate works. Ask qualified counsel to assess the concrete implementation and distribution model if license isolation is essential.
