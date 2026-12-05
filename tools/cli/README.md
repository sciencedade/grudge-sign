# grudge-cli

Python USB CDC serial companion CLI and `296×128` 1-bit E-Ink bitmap renderer for **GrudgeSign**.

```bash
pip install -e .
grudge-cli --port COM5 status
grudge-cli --port COM5 push-card DO_NOT_DISTURB_2 --title "别烦" --subtitle "在改Bug" --kaomoji "(╬ಠ益ಠ)"
grudge-cli --mock status
```
