# nyrexvj-link-bridge

Standalone Ableton Link bridge for [NyrexVJ](https://github.com/MarlonXDev/NyrexVJ). It joins an Ableton Link session and passes tempo, beat position and play state to NyrexVJ over a connection on `127.0.0.1`. NyrexVJ reads them through its MIT adapter plugin and works without this program.

NyrexVJ can download this program on request: Settings, Sync, Ableton Link. It shows this license first and installs only after you accept it.

## License

This project is licensed under the **GNU General Public License, version 2 or (at your option) any later version** (`GPL-2.0-or-later`). See [LICENSE](LICENSE). Copyright (C) 2026 MarlonXFurry.

The Ableton Link library is separately copyrighted by Ableton AG and available under GPL-2.0-or-later or a separate proprietary license. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The project is independent and is not affiliated with or endorsed by Ableton AG.

Every release has, next to the programs, a source archive with this repository, the Link SDK and asio at exactly the version that was built, and a file `SHA256SUMS.txt`.

**Important:** A separate process and repository do not by themselves guarantee that the host and bridge are separate works under copyright law. This README describes how the project is set up; it is not legal advice.

## Architecture

- This repository contains the standalone bridge process, which uses the Ableton Link library.
- NyrexVJ talks to the bridge over a documented, versioned protocol on the loopback interface ([docs/PROTOCOL.md](docs/PROTOCOL.md)). NyrexVJ does not link to the GPL library.
- The MIT adapter on the NyrexVJ side contains no Ableton Link code. The protocol header in `protocol/` is MIT and shared by both sides.
- More notes: [NYREXVJ_INTEGRATION.md](NYREXVJ_INTEGRATION.md).

## Build

You need CMake 3.16 or newer and a C++17 compiler.

```
git clone --recurse-submodules https://github.com/MarlonXDev/nyrexvj-link-bridge
cmake -S nyrexvj-link-bridge -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
```

The Link SDK comes as the submodule `external/link`. `-DLINK_SDK_DIR=<folder>` uses another copy, `-DLINK_BRIDGE_NO_SDK=ON` builds only the bridge server and its test.

The test `link_bridge_peer_test` starts two real Link instances in one process. If they do not find each other within 12 seconds (for example in a container without multicast), it ends with exit code 77, which CTest reports as skipped. Set `NYREXVJ_LINK_REQUIRE_DISCOVERY=1` to make that a failure.

`link_peer_probe` and `link_peer_script` are real Link peers in a process of their own, built next to the bridge and not run by ctest. `link_peer_script` is what `scripts/link_real_peer.py` of the NyrexVJ repository drives.

## Run

```
nyrexvj-link-bridge [--port N] [--quantum N] [--tempo BPM] [--allow-tempo] [--start-stop] [--quiet]
```

| Option | Meaning |
| --- | --- |
| `--port N` | TCP port on `127.0.0.1`, 1024 to 65535, default 20812 |
| `--quantum N` | Beats per bar until NyrexVJ says otherwise, 1 to 16, default 4 |
| `--tempo BPM` | Tempo if this program starts a new session, 20 to 999, default 120 |
| `--allow-tempo` | Let NyrexVJ change the tempo of the Link session. Off by default |
| `--start-stop` | Take part in Link start and stop sync and let NyrexVJ start and stop the session. Off by default |
| `--quiet` | Print only errors |
| `--version`, `--license`, `--help` | Information, then exit |

Without `--allow-tempo` and `--start-stop` the bridge only listens. It accepts one client at a time and listens on the loopback interface only.

When NyrexVJ starts the bridge, it gives it a random access token through the environment variable `NYREXVJ_LINK_BRIDGE_TOKEN`. Then only a client with this token gets states and may change the quantum, the tempo or the transport ([docs/PROTOCOL.md](docs/PROTOCOL.md), access token). Started by hand without the variable, there is no password: every program on the same computer can connect.

## Platforms

Releases have programs for Windows x64, Linux x64 and macOS (one universal program for Apple silicon and Intel, macOS 11 or newer, signed ad hoc and not notarized). The macOS program is built and its two architectures are checked in CI; it was not run on a Mac by the maintainer. A program downloaded by a browser on macOS gets the quarantine flag and has to be allowed once in System Settings; the download through NyrexVJ does not set it.

Exit codes: 0 normal, 2 wrong options, 3 the port could not be opened.
