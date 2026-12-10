  <img src="assets/hero-banner.svg" alt="Vision Gesture Control Banner" width="100%" />

<div align="center">

# Vision Gesture Control

Local 21-joint hand tracking, dwell navigation, and Model Context Protocol (MCP) server with zero runtime dependencies.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)
[![Version](https://img.shields.io/badge/version-2.5.0-green?style=flat-square)](src/vision_gesture_control/__init__.py)
[![Python](https://img.shields.io/badge/python-%3E%3D3.8-yellow?style=flat-square)](pyproject.toml)
[![Tests](https://img.shields.io/badge/tests-pytest-lightgrey?style=flat-square)](tests/)

</div>

| Runtime | Tests | HTTP routes | MCP tools |
| --- | --- | --- | --- |
| Python `>=3.8`, zero deps | `pytest tests/` (13 files) | 10 paths on `127.0.0.1:8089` | 8 via stdio JSON-RPC 2.0 |

## 30-Second Quickstart

```bash
git clone https://github.com/1nc0gn30/vision-gesture-control.git
cd vision-gesture-control
pip install -e .
python3 server.py --port 8089
```

Open `http://127.0.0.1:8089` in a WebGL-capable browser. Frames are processed in local memory and are not uploaded or written to disk.

```mermaid
flowchart LR
    Cam[Webcam / Simulator] --> Web[public/ Studio]
    Web -->|landmarks JSON| API[ui_server :8089]
    API --> CLF[classify / dwell / face]
    CLI[vision-control CLI] --> API
    MCP[mcp_server stdio] --> CLF
```

## CLI & API

| Interface | Command / Route | Purpose |
| --- | --- | --- |
| CLI | `vision-control serve --host 127.0.0.1 --port 8089` | Start Studio server (`public/`) |
| CLI | `vision-control classify [--landmarks-json F]` | Classify 21 hand landmarks |
| CLI | `vision-control dwell --x 0.45 --y 0.50 --zone 0.2,0.2,0.6,0.6` | Dwell progress in a bounding box |
| CLI | `vision-control mcp --tools` | List MCP tool schemas |
| CLI | `vision-control map --preset presentation` | Gesture-to-key maps |
| CLI | `vision-control platform [--extended]` | OS, display, camera diagnostics |
| CLI | `vision-control status --json` / `test` | Status payload / self-tests |
| Node | `node bin/vision-gesture.js [web\|serve\|classify\|...]` | Node wrapper over the CLI |
| `GET` | `/health`, `/api/health` | Health, version, uptime |
| `GET` | `/api/presets`, `/api/mcp/config`, `/api/diagnostics` | Maps, client config, diagnostics |
| `POST` | `/api/classify`, `/api/dwell`, `/api/face` | Landmark, dwell, face classification |
| `GET/POST` | `/api/export-bundle` | Standalone studio `.zip` |
| MCP | `python3 -m vision_gesture_control.mcp_server` | 8 tools: classify, dual-hands, dwell, face, action-map, shaders, solfeggio, diagnostics |

Verify: `PYTHONPATH=src python3 -m pytest -q` or `make test`.

<details>
<summary>Repository tree</summary>

```text
vision-gesture-control/
├── server.py                   # entrypoint, 127.0.0.1:8089
├── bin/vision-gesture.js       # Node CLI wrapper (bin: vision-gesture)
├── public/                     # browser Studio UI
├── src/vision_gesture_control/ # cli, ui_server, mcp_server, gestures, filter_pipeline, trajectory, compat
├── tests/                      # 13 pytest files
├── api/health                  # deploy health check
├── scripts/verify_ui.py        # UI check (npm run test:ui)
├── electron/ Makefile pyproject.toml setup.py
└── LICENSE (MIT)
```

</details>

## License & Attribution

MIT ([LICENSE](LICENSE)). Built by **Neal Frazier Tech** ([@1nc0gn30](https://github.com/1nc0gn30)) on the [NullAI Platform](https://nullai.tech). Repo: [1nc0gn30/vision-gesture-control](https://github.com/1nc0gn30/vision-gesture-control) · Studio: [zoth.nullai.tech](https://zoth.nullai.tech/tools/vision-gesture-control).

## Quick Start

Run `vision-gesture-control --help` or launch the local loopback server.

- **Sub-15ms Latency** local 21-joint hand landmark tracking with 1€ filter smoothing.

Licensed under the **MIT License**.
