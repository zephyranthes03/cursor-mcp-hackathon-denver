<div align="center">
  <img src="assets/cursor-denver.png" alt="Cursor Denver" width="400"/>
  
  # MCP Demo with Hash Redaction
  
  [![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
  [![FastMCP](https://img.shields.io/badge/FastMCP-powered-purple.svg)](https://github.com/jlowin/fastmcp)
  [![Docker](https://img.shields.io/badge/docker-ready-2496ED.svg?logo=docker&logoColor=white)](https://www.docker.com/)
  [![Security](https://img.shields.io/badge/security-hash%20redaction-green.svg)](REDACTION_GUIDE.md)
  [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
  
  **A production-ready FastMCP reference server with hackathon resources and built-in hash value protection**
  
</div>

---

## Overview

A FastMCP server with comprehensive hackathon overview resources and **automatic hash redaction** for secure MCP tool development. Features bidirectional protection that filters sensitive hash values (MD5, SHA1, SHA256) before transmission and restores them on response.

### 🔒 Security Features

- **Automatic Hash Detection**: MD5, SHA1, SHA256 pattern recognition
- **Bidirectional Protection**: Redact outgoing → Restore incoming
- **Persistent Mappings**: Same hash always gets same `CR_TOKEN_N` placeholder
- **Zero Config**: Works out of the box with `.gitignore` protection

## Requirements

| Component | Version | Required |
|-----------|---------|----------|
| Python | 3.10+ | Yes |
| uv | Latest | Optional |
| Docker | 24+ | Optional |
| Node.js | 18+ | Optional |

**Note**: Python 3.10 이상이면 작동합니다. venv 사용 시 시스템 Python 버전을 자동으로 사용합니다.

---

## Quick Start

### Option 1: Virtual Environment (추천)

```bash
# 1. Virtual environment 생성
python3 -m venv .venv

# 2. 의존성 설치
.venv/bin/pip install -r requirements.txt

# 3. 데모 실행
.venv/bin/python demo_redaction.py

# 또는 헬퍼 스크립트 사용
./run_demo.sh

# venv 활성화 (선택 사항)
source activate_venv.sh
```

### Option 2: UV Package Manager

```bash
# Install dependencies and run
uv sync
uv run server.py

# Run hash redaction demo
uv run demo_redaction.py
```

### Docker Setup

```bash
# Build the image
docker build -t mcp-demo:latest .

# Run the container
docker run --rm -i mcp-demo:latest

# Development mode with live reload
docker run --rm -it -v "$(pwd)":/app mcp-demo:latest
```

### Remote MCP (no local setup)

```bash
npx -y mcp-remote https://cursor-denver-mcp-hackathon.fastmcp.app/mcp
```

---

## Deployment Options

| Mode | Use Case | Setup | Best For |
|------|----------|-------|----------|
| Local STDIO | Cursor integration | Simple | Development |
| Remote HTTP/SSE | Public access | Advanced | Production |
| Docker Local | Isolated environment | Medium | Testing |
| Docker Remote | Cloud deployment | Advanced | Production |

### Container Registry Push

```bash
# GitHub Container Registry
docker tag mcp-demo:latest ghcr.io/<your-user>/mcp-demo:latest
docker push ghcr.io/<your-user>/mcp-demo:latest

# Docker Hub
docker tag mcp-demo:latest <your-user>/mcp-demo:latest
docker push <your-user>/mcp-demo:latest
```

---

## Cursor Configuration

Add to `~/.cursor/mcp.json`:

<table>
<tr>
<th>Local (uv)</th>
<th>Docker Container</th>
</tr>
<tr>
<td>

```json
{
  "mcpServers": {
    "fastmcp-demo": {
      "command": "uv",
      "args": ["run", "server.py"],
      "cwd": "/absolute/path/to/mcp-demo"
    }
  }
}
```

</td>
<td>

```json
{
  "mcpServers": {
    "fastmcp-demo": {
      "command": "docker",
      "args": [
        "run", "--rm", "-i",
        "--volume",
        "/absolute/path/to/mcp-demo:/app",
        "mcp-demo"
      ]
    }
  }
}
```

</td>
</tr>
</table>

### Remote MCP Server

```json
{
  "mcpServers": {
    "denver-hackathon": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://cursor-denver-mcp-hackathon.fastmcp.app/mcp"
      ]
    }
  }
}
```

Restart Cursor after updating configuration.

---

## Hash Redaction System

### 🎯 Two Ways to Use

#### 1. **File-Based Redaction** (NEW - For Demo!)
Automatically hide/restore secrets in project files using Cursor commands.

```
Cursor: "Hide all secrets in this project"
→ Files modified: hash values → CR_TOKEN_N

Cursor: "Restore all secrets"
→ Files restored: CR_TOKEN_N → original hashes
```

**Perfect for:**
- 🎬 Live demos
- 🤝 Sharing code safely
- 📦 Preparing for commits

**Demo:** [DEMO_GUIDE_KR.md](DEMO_GUIDE_KR.md)

#### 2. **API-Based Redaction** (Original)
Automatic redaction in tool functions.

```python
from redactor import redact_data, restore_data

# Before sending to external API
config = {"api_key_hash": "5d41402abc4b2a76b9719d911017c592"}
safe_config, count = redact_data(config)
# Result: {"api_key_hash": "CR_TOKEN_0"}

# After receiving response
restored, count = restore_data(safe_config)
# Result: {"api_key_hash": "5d41402abc4b2a76b9719d911017c592"}
```

### Integration Patterns

**Manual Redaction:**
```python
from fastmcp import FastMCP
from redactor import redact_data, restore_data

app = FastMCP("secure-app")

@app.tool()
def process_data(user_input: dict) -> dict:
    safe_input, _ = redact_data(user_input)  # Redact before processing
    result = external_api_call(safe_input)
    final_result, _ = restore_data(result)   # Restore before returning
    return final_result
```

**Automatic with Decorator:**
```python
from redactor import with_redaction

@app.tool()
@with_redaction
def auto_protected(data: dict) -> dict:
    # Inputs auto-redacted, outputs auto-restored
    return process(data)
```

📖 **[Complete Guide](REDACTION_GUIDE.md)** | 🎬 **[Demo](demo_redaction.py)**

---

## Testing

### With Virtual Environment

```bash
# Using helper script
./run_tests.sh

# Or directly with venv
.venv/bin/pytest tests/test_redactor.py -v

# With coverage
.venv/bin/pytest tests/test_redactor.py --cov=redactor --cov-report=html
```

### With UV

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=. --cov-report=html

# Test redaction system
uv run pytest tests/test_redactor.py -v
```

---

## Project Structure

```
mcp-demo/
├── server.py                 # FastMCP server
├── main.py                   # Alternative entry point
├── redactor.py              # 🔒 Hash redaction system
├── demo_redaction.py        # 🎬 Interactive demo
├── REDACTION_GUIDE.md       # 📖 Complete security guide
├── Dockerfile                # Container build
├── requirements.txt          # Dependencies
├── pyproject.toml            # Project config
├── .temp_secrets.json       # 🚫 Gitignored hash mappings
├── resources/
│   └── hackathon_overview.md
└── tests/
    ├── conftest.py
    ├── test_server.py
    └── test_redactor.py     # Redaction system tests
```

---

## Documentation

| Document | Description |
|----------|-------------|
| **[REDACTION_GUIDE.md](REDACTION_GUIDE.md)** | Complete hash redaction system guide |
| **[demo_redaction.py](demo_redaction.py)** | Interactive demo with 6 examples |
| **[tests/test_redactor.py](tests/test_redactor.py)** | Comprehensive test suite |

---

## Security Notes

### Hash Detection Patterns

| Type | Length | Example |
|------|--------|---------|
| MD5 | 32 hex | `5d41402abc4b2a76b9719d911017c592` |
| SHA1 | 40 hex | `356a192b7913b04c54574d18c28d46e6395428ab` |
| SHA256 | 64 hex | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

### Protected Storage

- **File**: `.temp_secrets.json`
- **Status**: Automatically gitignored
- **Format**: `CR_TOKEN_N` placeholders
- **Persistence**: Survives restarts & reboots

### Best Practices

✅ Always redact before logging  
✅ Redact before external API calls  
✅ Restore after receiving responses  
✅ Test round-trip redaction  
❌ Never commit `.temp_secrets.json`  
❌ Never log raw hash values  

---

## License

MIT License

---

<div align="center">
  
Built for the Cursor Denver Hackathon  
🔒 **Featuring Secure Hash Redaction**

</div>
