# One-command example

```bash
pip install 01010101
python -c "from agent_01010101 import TOOLS; print(TOOLS)"
```

Memory round trip shape (caller holds the namespace token at runtime; never embed, store, or log it):

1. `memory_open` - open a namespace, keep the returned token in memory only.
2. `memory_store` - store one record with a receipt.
3. `memory_recall` - recall it and verify the receipt offline.
