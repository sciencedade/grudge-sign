# Contributing to GrudgeSign · 参与贡献

Thanks for helping make **GrudgeSign (记仇翻牌)** even funnier, sturdier, and easier to build!

> **Maintainer Note (GitHub Actions CI & Pages Auto-Deploy)**: Reference workflow templates live in [`docs/github-workflows/`](docs/github-workflows/). To activate them on GitHub, grant `workflow` scope (`gh auth refresh -h github.com -s workflow`) and copy `docs/github-workflows/*.yml` into `.github/workflows/`.

## Ways to Contribute

1. **Submit a New Card / Persona Pack (Zero Code!)**
   - Export your pack from the WebSerial Studio (`Export JSON`) and open an issue using the **Card Pack Submission** template, or add a pack in `studio/src/data/presets.ts`.
2. **Firmware Improvements (`firmware/`)**
   - Keep pure logic in `firmware/lib/grudge_core/` (standard C++17, zero Arduino dependencies) and verify with `test_main.cpp`.
   - Maintain strict pin safety rules in `firmware/include/pins.h` (never use GPIO0, 3, 19/20, 26-37, 45/46).
3. **3D-Printable CAD Mods (`hardware/cad/`)**
   - Edit `params.py` or the Python `build123d` generators rather than modifying `.step`/`.stl` meshes directly, and verify STL watertightness (`trimesh`).

## Running Local Checks

```bash
# WebSerial Studio
cd studio && npm install && npm run test && npm run build

# Python CLI
cd tools/cli && pip install -e . pytest && pytest tests -v

# C++17 Core Tests
g++ -std=c++17 -Wall -Wextra -Ifirmware/lib/grudge_core \
  firmware/lib/grudge_core/*.cpp firmware/test/test_grudge_core/test_main.cpp -o test_core && ./test_core
```
