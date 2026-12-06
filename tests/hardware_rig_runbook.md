# SI06 hardware acceptance: read-only run instructions

This is the operator runbook for `tests/test_serial_interface_hardware.py` (SI06
and the real variant of EX01). It covers SerialInterface only: no SDN
protocol, no motor movement, no application server. See [the module
specification](../ModuleSpec/SerialInterfaceSpec.md#hardware-example-ex01--si06)
for the full required behavior.

## Prerequisites

- An isolated USB-to-RS485 adapter wired as described in the [SerialInterface
  behavior](../ModuleSpec/SerialInterfaceSpec.md#settings-and-connection), with
  no other process or diagnostic view holding the port open.
- An approved, independently captured non-moving request/reply fixture for
  this exact adapter and rig. Do not reuse the placeholder values in
  `tests/rig.hardware.example.json` as a real fixture.
- `pyserial` installed in the environment running the test (already declared
  in `requirements.txt`).

## Create the rig profile

Copy the placeholder and fill in the approved values:

```sh
cp tests/rig.hardware.example.json tests/rig.hardware.json
```

Edit `tests/rig.hardware.json`:

| Field | Value |
| --- | --- |
| `rig_identity` | A short label identifying this physical rig (not a secret). |
| `adapter.port` | The real OS device path, for example `/dev/ttyUSB0` or `COM3`. |
| `adapter.baudrate`/`bytesize`/`parity`/`stopbits` | Normally `4800`/`8`/`odd`/`1`; change only if your approved rig profile differs. |
| `read_only_fixture.request_hex` | The approved non-moving request, as hex bytes with no separators. |
| `read_only_fixture.expected_response_hex` | The independently captured expected reply, as hex bytes. Leave empty only if no fixed reply is expected; the test still requires a nonempty response. |
| `read_only_fixture.timeout_seconds` | A bounded wait for the reply. |

`tests/rig.hardware.json` is not committed; keep it with the rig, not in source control.

## Run the read-only hardware test

```sh
python -m pytest tests/test_serial_interface_hardware.py -q --strict-markers --rig-config tests/rig.hardware.json -m hardware
```

- Without `--rig-config`, this test is **skipped** and reported as not run; no port is opened.
- With `--rig-config` pointing at a missing or invalid file, the session **fails** explicitly; it does not skip or fall back to a mock.
- On success, the test prints the rig identity, UTC timestamp, effective settings, received hex bytes, and elapsed time. Record this output as the SI06 evidence.

## Routine (mock) runs stay hardware-free

```sh
python -m pytest tests -q --strict-markers -m "not hardware"
```

This is the default development command. It never requires a rig profile and never opens a real port.
