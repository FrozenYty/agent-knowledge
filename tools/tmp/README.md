# tmp — disposable scratch and tool-owned caches

`tmp` owns the workspace's regenerable work area: scratch entries, tool-owned caches and
transient probes. It is not a record system: entries exist to be used and discarded, not to be
tracked. The area is gitignored and never backed up. It is also the required home for `update`'s
downloaded snapshots.

## Shape

```text
tmp/
├── index.md              generated: scratch and cache inventory
├── scratch/              disposable entries; one directory per SCR ID
│   └── SCR…/NOTE.md
└── cache/                tool-owned caches, probes and logs
    └── <tool>/           e.g. host, pytest, update
```

- `tmp/` missing is valid: the tool has nothing to do.
- `cache/<tool>/` is the deterministic home for one tool's regenerable output; the key is a
  tool or owner name.
- A scratch entry is created only by `tmp scratch new`; its `SCR…` ID comes from `lib.new_id`.
- `tmp/index.md` is a convenience view, regenerated after scratch changes; it is not a record.

## Commands

```text
python tools/tools.py tmp list
python tools/tools.py tmp index
python tools/tools.py tmp check

python tools/tools.py tmp scratch new --title ... [--note ...]
python tools/tools.py tmp scratch discard <ID>

python tools/tools.py tmp cache clean <key>
python tools/tools.py tmp cache clean --all
```

- `list` prints scratch entries and cache keys; there is no separate list command.
- `scratch new` allocates a `SCR` ID, creates `tmp/scratch/<ID>/NOTE.md` and prints the ID.
- `scratch discard` deletes exactly one ID after validating its directory.
- `cache clean` deletes one named cache or all cache children; it never touches scratch or
  tracked files.
- `check` validates the root layout, scratch IDs, `NOTE.md` H1 and stray root entries.

## Caches and bytecode

All tool-owned caches and transient probes live under `tmp/cache/<tool>/`. Python bytecode is not
written: every tool sets `sys.dont_write_bytecode`, and the kernel does so before importing.
A `__pycache__` under `tools/` is a check failure, not an ignore rule.
