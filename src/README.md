# Product Source Root Placeholder

In `template-project` itself, this directory is an empty starter placeholder (`[project].identity = "template"`).
To start a new product repository cleanly, run:

```bash
# Default minimal start (AGENTS.md + minimal docs-policy.toml; scripts stay external via --root):
python3 scripts/project.py init --target /path/to/new-repo --name "My Product" --lang en
# Add --full to also scaffold ARCHITECTURE.md, docs/ ledgers, src/, and starter tests:
python3 scripts/project.py init --target /path/to/new-repo --name "My Product" --lang en --full
```

Follow the layered modular pattern shown in [../examples/reference-app/](../examples/reference-app/), keep `[project].identity = "product"` and `[layout].source_roots = ["src"]` in [../docs-policy.toml](../docs-policy.toml), and claim each module's directory in `docs/specs/`.
