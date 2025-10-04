# Virtual Environment 설정 가이드

## 빠른 시작

### 1. Virtual Environment 생성

```bash
cd /Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver
python3 -m venv .venv
```

### 2. 의존성 설치

```bash
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
```

### 3. 사용

#### 방법 A: venv 없이 직접 실행

```bash
# 데모 실행
.venv/bin/python demo_redaction.py

# 테스트 실행
.venv/bin/pytest tests/test_redactor.py -v

# 서버 실행
.venv/bin/python server.py
```

#### 방법 B: venv 활성화 후 실행

```bash
# 활성화
source .venv/bin/activate

# 이제 python 명령이 venv의 Python을 사용합니다
python demo_redaction.py
pytest tests/test_redactor.py -v
python server.py

# 비활성화
deactivate
```

#### 방법 C: 헬퍼 스크립트 사용 (가장 간편)

```bash
# 데모 실행
./run_demo.sh

# 테스트 실행
./run_tests.sh

# venv 활성화
source activate_venv.sh
```

---

## 헬퍼 스크립트

프로젝트에 포함된 편의 스크립트:

### `run_demo.sh`
```bash
./run_demo.sh
```
데모를 자동으로 실행합니다.

### `run_tests.sh`
```bash
./run_tests.sh              # 모든 테스트
./run_tests.sh -v           # Verbose 모드
./run_tests.sh -k test_md5  # 특정 테스트만
```
테스트를 자동으로 실행합니다.

### `activate_venv.sh`
```bash
source activate_venv.sh
```
Virtual environment를 활성화하고 Python 버전을 표시합니다.

---

## Python 버전 확인

### 시스템 Python

```bash
python3 --version
# Python 3.10.17 (또는 다른 버전)
```

### venv Python

```bash
.venv/bin/python --version
# Python 3.10.17 (시스템과 동일)
```

---

## 문제 해결

### 문제: `python3: command not found`

**해결:**
```bash
# macOS - Homebrew로 설치
brew install python@3.10

# 또는 pyenv 사용
pyenv install 3.10.17
pyenv local 3.10.17
```

### 문제: 의존성 설치 실패

**해결:**
```bash
# pip 업그레이드
.venv/bin/pip install --upgrade pip

# 의존성 재설치
.venv/bin/pip install -r requirements.txt --force-reinstall
```

### 문제: venv가 생성되지 않음

**해결:**
```bash
# venv 모듈이 없는 경우
python3 -m pip install --user virtualenv
python3 -m virtualenv .venv

# 또는
sudo apt-get install python3-venv  # Ubuntu/Debian
```

---

## Cursor MCP 설정

### venv를 사용한 MCP 서버 설정

`~/.cursor/mcp.json`에 추가:

```json
{
  "mcpServers": {
    "hash-redaction-demo": {
      "command": "/Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver/.venv/bin/python",
      "args": ["server.py"],
      "cwd": "/Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver"
    }
  }
}
```

**주의사항:**
- `command`에 **절대 경로**로 venv의 Python을 지정
- `cwd`도 **절대 경로**로 프로젝트 디렉토리를 지정
- Cursor 재시작 필요

---

## .gitignore 확인

`.venv` 디렉토리가 gitignore에 포함되어 있는지 확인:

```bash
cat .gitignore | grep venv
# .venv
```

이미 추가되어 있어 git에 커밋되지 않습니다.

---

## 요약

| 작업 | 명령 |
|------|------|
| venv 생성 | `python3 -m venv .venv` |
| 의존성 설치 | `.venv/bin/pip install -r requirements.txt` |
| 데모 실행 | `./run_demo.sh` 또는 `.venv/bin/python demo_redaction.py` |
| 테스트 실행 | `./run_tests.sh` 또는 `.venv/bin/pytest tests/` |
| venv 활성화 | `source .venv/bin/activate` |
| venv 비활성화 | `deactivate` |

---

## 다음 단계

1. ✅ venv 설정 완료
2. ✅ 의존성 설치 완료
3. ▶️ 데모 실행: `./run_demo.sh`
4. ▶️ 테스트 확인: `./run_tests.sh`
5. ▶️ 자신의 MCP 도구에 통합

자세한 사용법은 [QUICKSTART.md](QUICKSTART.md)를 참고하세요.

