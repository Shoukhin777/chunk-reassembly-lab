# chunk-reassembly-lab

Created and owned by Shoukhin.

Bounded in-memory file reassembly with explicit chunk lengths, SHA-256 verification and out-of-order delivery.

## Usage (Python 3.10+)

```sh
python -m unittest -v
python -m unittest -v
```

Example:

```python
from tool import build_manifest, Receiver
data = b"synthetic transfer example"
manifest = build_manifest(data, 8)
r = Receiver(manifest)
for i in reversed(range(len(manifest["chunks"]))):
    r.accept(i, data[i*8:(i+1)*8])
assert r.finish() == data
```

The receiver accepts a declared total byte size, fixed chunk size, expected ordered chunk SHA-256 digests, and a whole-file digest. It verifies individual chunks and whole-file bytes, accepts identical duplicate deliveries idempotently, rejects conflicting or invalid chunks, and produces data only when complete. The receiver is bounded to 64 MiB and 65536 chunks, with no disk writes, socket access, encryption, retransmission or authentication. The manifest must come from a trusted source; hashes alone do not authenticate a sender. This is a protocol laboratory rather than a production transport. Never publish real file hashes or payloads.

## License
MIT. See LICENSE.
