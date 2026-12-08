# Protocol between NyrexVJ and nyrexvj-link-bridge

Version 1, in the header `protocol/nyrexvj_link_ipc.h` (MIT, the same file as `plugins/link-bridge-adapter/nyrexvj_link_ipc.h` in the NyrexVJ repository). All numbers are little endian, doubles are IEEE 754.

**Transport.** TCP to `127.0.0.1`. The bridge listens on the loopback interface only and accepts one client at a time. A second client gets a goodbye (busy) and is closed; an existing client that has been silent for 5 s is replaced. There is no authentication: every program on the same computer can connect, change the quantum, and, when the bridge was started with the options, change the tempo and the transport of the Link session. The protection is "loopback only", nothing else.

**Frame.** A 16 byte header and a payload of at most 128 bytes:

| Offset | Size | Field |
| --- | --- | --- |
| 0 | 4 | marker `NVLB` |
| 4 | 2 | protocol version, 1 |
| 6 | 2 | type |
| 8 | 4 | payload length, at most 128 |
| 12 | 4 | sequence number, counted per direction and connection, over all frame types |

A wrong marker, a wrong version or a longer payload ends the connection. A hello with another protocol version or an unreadable hello ends it too (goodbye reason 2). Any other payload that is too short for its type or has an impossible value is dropped as one frame, and the connection stays. Frames with an unknown type are ignored, so a later version can add frames without breaking this one.

**Frames.** Offsets are inside the payload.

| Type | Direction | Payload |
| --- | --- | --- |
| 1 HELLO | both | 48 bytes: protocol u16 at 0, capabilities u32 at 4 (1 tempo, 2 transport; set by the bridge, 0 from the adapter), quantum f64 at 8, name at 16 (32 bytes, zero ended). The bridge sends its hello first, the adapter answers, then the bridge starts to send states |
| 2 STATE | bridge to adapter | 40 bytes, about 100 a second: status u8 at 0 (0 offline, 1 connecting, 2 alone, 3 active), playing u8 at 1, flags u16 at 2 (1 tempo, 2 beat, 4 transport, 8 can set tempo, 16 can set transport), other peers u32 at 4, tempo f64 at 8, beat f64 at 16, quantum f64 at 24, age f64 at 32 |
| 3 SET_QUANTUM | adapter to bridge | quantum f64, 1 to 16 |
| 4 REQUEST_TEMPO | adapter to bridge | tempo f64, 20 to 999, honoured only with `--allow-tempo` |
| 5 REQUEST_PLAYING | adapter to bridge | one byte, 0 or 1, honoured only with `--start-stop` |
| 6 HEARTBEAT | both | none, the adapter sends one a second |
| 7 GOODBYE | both | reason u16: 1 busy, 2 protocol, 3 shutdown, 4 timeout |

**Timing and limits.**

| Rule | Value |
| --- | --- |
| Hello of the bridge, expected by the adapter within | 1 s after the connection |
| Hello of the adapter, expected by the bridge within | 2 s after the connection |
| No frame at all from the other side | the connection is dropped after 3 s (adapter) or 5 s (bridge) |
| Adapter, no state for | more than 0.5 s: status CONNECTING, no flags, no beat. The adapter never extrapolates: it reports the last state it got, with a growing `age`, and nothing after 0.5 s |
| Adapter, protocol version wrong | the connection is closed and tried again after 3 s |
| Adapter, more than 500 frames in 0.25 s | the connection is closed (flood), tried again after 2 s |
| Bridge, more than 500 frames in 0.25 s from the client | the client is dropped |
| Bridge, requests | at most 20 tempo and 20 transport requests a second per client |
| Bridge, a client that does not read | states are skipped while 1 KiB is waiting, the client is dropped after 2 s without progress |
| Frames that go missing | a gap in the sequence is counted, the next state replaces the last. A frame with an older or the same sequence number is ignored, so a duplicate or a replayed state never moves the beat back |
