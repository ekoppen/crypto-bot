# Smart PyTorch Monitor voor macOS

Een slimme menubalk-monitor voor macOS waarmee je kunt zien wanneer AI-processen actief zijn op je machine.

Ondersteunt onder andere:

- PyTorch
- Ollama
- FastAPI / Uvicorn
- ComfyUI
- Jupyter
- custom AI-services

Features:

- Menubalk indicator
- Detectie van remote clients
- CPU/RAM monitoring
- macOS notificaties
- Configuratie via JSON
- Realtime procesdetectie

---

# Menubalk status

| Status | Betekenis |
|---|---|
| ⚪ | Geen actieve processen |
| 🟠 | Lokale inference / lichte activiteit |
| 🌐 | Remote client verbonden |
| 🔴 | Zware training / hoge CPU load |

---

# Installatie

## 1. Maak projectmap

```bash
mkdir pytorch_monitor
cd pytorch_monitor
```

---

## 2. Maak virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

---

## 3. Installeer dependencies

Gebruik altijd:

```bash
python -m pip install --upgrade pip
python -m pip install rumps psutil
```

Niet:

```bash
pip install ...
pip3 install ...
```

---

## 4. Start monitor

```bash
python smart_pytorch_monitor.py
```

Je krijgt nu een indicator in de macOS menubalk.

---

# Configuratie

Maak een bestand:

```text
monitor_config.json
```

Voorbeeld:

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

# Alleen specifieke services monitoren

## Alleen PyTorch

```json
{
  "keywords": ["torch", "pytorch"],
  "ports": [],
  "cpu_training_threshold": 250,
  "ignored_ips": ["127.0.0.1"]
}
```

---

## Alleen Ollama

```json
{
  "keywords": ["ollama"],
  "ports": [11434],
  "cpu_training_threshold": 200,
  "ignored_ips": ["127.0.0.1"]
}
```

---

## Alleen ComfyUI

```json
{
  "keywords": ["comfyui"],
  "ports": [8188],
  "cpu_training_threshold": 250,
  "ignored_ips": ["127.0.0.1"]
}
```

---

## Alleen FastAPI / Uvicorn

```json
{
  "keywords": ["uvicorn", "fastapi"],
  "ports": [8000],
  "cpu_training_threshold": 150,
  "ignored_ips": ["127.0.0.1"]
}
```

---

# Config integreren in het script

Voeg bovenin toe:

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

# Slimmere procesfiltering

Vervang:

```python
return any(k in cmd for k in KEYWORDS)
```

Door:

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

# CPU threshold configureerbaar maken

Vervang:

```python
if total_cpu > 250:
```

Door:

```python
if total_cpu > CPU_THRESHOLD:
```

---

# Mogelijke uitbreidingen

- Apple Silicon GPU monitoring
- Logging naar bestand
- SQLite historie
- Grafieken
- Slack / Discord notificaties
- Whitelist van vertrouwde IPs
- Auto-start bij login
- Per-service iconen
- Process kill buttons
- Realtime throughput monitoring
- YAML configs
- GUI instellingen

---

# Tips

## Controleer actieve Python-processen

```bash
ps aux | grep python
```

---

## Controleer netwerkverbindingen

```bash
lsof -i -P | grep python
```

---

## Bekijk CPU usage live

```bash
top
```

Of:

```bash
htop
```

---

# Mogelijke problemen

## "externally-managed-environment"

Gebruik:

```bash
python -m pip install ...
```

in plaats van:

```bash
pip install ...
```

---

## "pip not found"

Gebruik:

```bash
python -m pip
```

Dat werkt ook wanneer er geen `pip` executable aanwezig is.

---

# Aanbevolen volgende stap

Het project kan later eenvoudig omgezet worden naar:

- native Swift menubalk app
- launchd background service
- volledige AI observability dashboard
- remote cluster monitor

