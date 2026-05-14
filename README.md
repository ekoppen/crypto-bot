# Smart PyTorch Monitor for macOS

A smart macOS menu bar monitor that shows when AI processes are active on your machine.

Supports among others:

- PyTorch
- Ollama
- FastAPI / Uvicorn
- ComfyUI
- Jupyter
- Custom AI services

Features:

- Menu bar indicator
- Remote client detection
- CPU / RAM monitoring
- macOS notifications
- JSON-based configuration
- Real-time process detection

---

# Menu bar status

| Status | Meaning |
|---|---|
| ⚪ | No active processes |
| 🟠 | Local inference / light activity |
| 🌐 | Remote client connected |
| 🔴 | Heavy training / high CPU load |

---

# Installation

## 1. Clone the repo

```bash
git clone https://github.com/ekoppen/pytorch-monitor.git
cd pytorch-monitor
```

---

## 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

---

## 3. Install dependencies

Always use:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Not:

```bash
pip install ...
pip3 install ...
```

---

## 4. Start the monitor

```bash
python smart_pytorch_monitor.py
```

You will now see an indicator in the macOS menu bar.

---

# Configuration

The repo ships with a default `monitor_config.json`. Edit it to match your setup.

Example:

```json
{
  "keywords": [
    "torch",
    "pytorch"
  ],

  "ports": [
    8000,
    7860
  ],

  "cpu_training_threshold": 250,

  "ignored_ips": [
    "127.0.0.1",
    "::1"
  ]
}
```

---

# Monitor only specific services

## PyTorch only

```json
{
  "keywords": ["torch", "pytorch"],
  "ports": [],
  "cpu_training_threshold": 250,
  "ignored_ips": ["127.0.0.1"]
}
```

---

## Ollama only

```json
{
  "keywords": ["ollama"],
  "ports": [11434],
  "cpu_training_threshold": 200,
  "ignored_ips": ["127.0.0.1"]
}
```

---

## ComfyUI only

```json
{
  "keywords": ["comfyui"],
  "ports": [8188],
  "cpu_training_threshold": 250,
  "ignored_ips": ["127.0.0.1"]
}
```

---

## FastAPI / Uvicorn only

```json
{
  "keywords": ["uvicorn", "fastapi"],
  "ports": [8000],
  "cpu_training_threshold": 150,
  "ignored_ips": ["127.0.0.1"]
}
```

---

# How the configuration is loaded

At the top of the script:

```python
import json

with open("monitor_config.json") as f:
    CONFIG = json.load(f)

KEYWORDS = CONFIG["keywords"]

MONITOR_PORTS = CONFIG["ports"]

CPU_THRESHOLD = CONFIG["cpu_training_threshold"]

IGNORED_IPS = CONFIG["ignored_ips"]
```

---

# Process filtering logic

A process is considered relevant when either its command line matches a keyword or it listens on a monitored port:

```python
keyword_match = any(k in cmd for k in KEYWORDS)

port_match = False

try:
    for conn in proc.net_connections(kind='inet'):
        if conn.laddr:
            if conn.laddr.port in MONITOR_PORTS:
                port_match = True
except Exception:
    pass

return keyword_match or port_match
```

---

# Configurable CPU threshold

The CPU threshold that flips the indicator to 🔴 is read from the config:

```python
if total_cpu > CPU_THRESHOLD:
```

---

# Possible extensions

- Apple Silicon GPU monitoring
- File-based logging
- SQLite history
- Charts
- Slack / Discord notifications
- Whitelist of trusted IPs
- Auto-start at login
- Per-service icons
- Process kill buttons
- Real-time throughput monitoring
- YAML configs
- Settings GUI

---

# Tips

## Check active Python processes

```bash
ps aux | grep python
```

---

## Check network connections

```bash
lsof -i -P | grep python
```

---

## Watch CPU usage live

```bash
top
```

Or:

```bash
htop
```

---

# Common issues

## "externally-managed-environment"

Use:

```bash
python -m pip install ...
```

instead of:

```bash
pip install ...
```

---

## "pip not found"

Use:

```bash
python -m pip
```

This works even when no `pip` executable is on your `PATH`.

---

# Suggested next steps

The project can later be evolved into:

- A native Swift menu bar app
- A `launchd` background service
- A full AI observability dashboard
- A remote cluster monitor
