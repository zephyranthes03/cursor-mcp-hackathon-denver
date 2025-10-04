# Cursor MCP 설정 가이드

## 🔧 파일 기반 Redaction 서버 설정

### 1. 설정 파일 위치

```
~/.cursor/mcp.json
```

또는 프로젝트별로:
```
.cursor/mcp.json
```

### 2. 설정 내용

```json
{
  "mcpServers": {
    "file-redactor": {
      "command": "/Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver/.venv/bin/python",
      "args": ["server_file_redactor.py"],
      "cwd": "/Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver"
    }
  }
}
```

**⚠️ 주의사항:**
- `command`: **절대 경로**로 venv의 python 지정
- `cwd`: **절대 경로**로 프로젝트 디렉토리 지정
- 상대 경로 사용하면 작동 안함!

### 3. 경로 찾기

```bash
# Python 절대 경로 확인
cd /Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver
source .venv/bin/activate
which python
# 출력: /Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver/.venv/bin/python

# 프로젝트 절대 경로 확인
pwd
# 출력: /Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver
```

### 4. 설정 적용

```bash
# 1. mcp.json 저장

# 2. Cursor 완전 종료
# macOS: Cmd+Q
# Windows: Alt+F4

# 3. Cursor 재시작

# 4. 확인
# Command Palette (Cmd/Ctrl+Shift+P) → "MCP" 검색
```

---

## 📋 사용 가능한 명령어

### 미리보기
```
"What secrets are in this project?"
"Show me secrets in test_samples directory"
"Preview secrets in sample_config.txt"
```

### 숨기기 (Dry Run)
```
"Hide secrets in this project with dry_run=True"
"Preview hiding secrets in Python files"
```

### 실제 숨기기
```
"Hide secrets in test_samples with dry_run=False"
"Hide all secrets in this project with dry_run=False"
```

### 복원
```
"Restore all secrets"
"Restore secrets in test_samples"
```

### 상태 확인
```
"What's the redaction status?"
"How many mappings are stored?"
```

---

## 🎯 데모용 빠른 설정

### 옵션 A: 프로젝트별 설정 (추천)

```bash
# 1. 프로젝트에 .cursor 디렉토리 생성
cd /Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver
mkdir -p .cursor

# 2. 설정 파일 생성
cat > .cursor/mcp.json << 'EOF'
{
  "mcpServers": {
    "file-redactor": {
      "command": "/Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver/.venv/bin/python",
      "args": ["server_file_redactor.py"],
      "cwd": "/Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver"
    }
  }
}
EOF

# 3. Cursor 재시작
```

### 옵션 B: 전역 설정

```bash
# 1. 전역 설정 파일 생성/편집
code ~/.cursor/mcp.json
# 또는
nano ~/.cursor/mcp.json

# 2. 위의 JSON 내용 붙여넣기

# 3. Cursor 재시작
```

---

## ✅ 설정 확인 방법

### 1. MCP 서버 리스트 확인

```
Command Palette (Cmd+Ctrl+Shift+P)
→ "MCP: List Servers" 입력
→ "file-redactor" 보이면 성공!
```

### 2. Tool 작동 테스트

```
Cursor 채팅에서:
"What's the redaction status?"

→ 응답이 오면 성공!
```

### 3. 실제 파일 테스트

```
"Preview secrets in test_samples directory"

→ 파일 목록과 시크릿 개수 표시되면 성공!
```

---

## 🚨 문제 해결

### 문제 1: "file-redactor server not found"

**원인:** 설정 파일을 못 찾음

**해결:**
```bash
# 설정 파일 위치 확인
ls -la ~/.cursor/mcp.json

# 없으면 생성
mkdir -p ~/.cursor
nano ~/.cursor/mcp.json
```

### 문제 2: "Command failed to start"

**원인:** Python 경로가 틀림

**해결:**
```bash
# 올바른 Python 경로 확인
source .venv/bin/activate
which python

# mcp.json의 command 경로 수정
```

### 문제 3: "Module not found"

**원인:** 의존성 미설치

**해결:**
```bash
cd /Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver
source .venv/bin/activate
pip install -r requirements.txt
```

### 문제 4: Tool은 보이는데 작동 안함

**원인:** cwd 경로 오류

**해결:**
```bash
# 절대 경로 확인
cd /Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver
pwd

# mcp.json의 cwd 경로 수정
```

### 문제 5: Cursor 재시작 후에도 안보임

**원인:** Cursor가 완전히 종료되지 않음

**해결:**
```bash
# macOS
killall Cursor
open -a Cursor

# 또는 Activity Monitor에서 Cursor 프로세스 강제 종료
```

---

## 📊 설정 검증 스크립트

```bash
#!/bin/bash

echo "=== MCP 설정 검증 ==="

# 1. Python 경로 확인
echo "1. Python 경로:"
which python

# 2. 프로젝트 경로 확인
echo -e "\n2. 프로젝트 경로:"
pwd

# 3. 의존성 확인
echo -e "\n3. FastMCP 설치:"
python -c "import fastmcp; print('✓ OK')" 2>/dev/null || echo "✗ Not installed"

# 4. Redactor 모듈 확인
echo -e "\n4. Redactor 모듈:"
python -c "import redactor; print('✓ OK')" 2>/dev/null || echo "✗ Not found"

# 5. MCP 설정 파일 확인
echo -e "\n5. MCP 설정 파일:"
if [ -f ~/.cursor/mcp.json ]; then
    echo "✓ ~/.cursor/mcp.json exists"
    cat ~/.cursor/mcp.json
elif [ -f .cursor/mcp.json ]; then
    echo "✓ .cursor/mcp.json exists"
    cat .cursor/mcp.json
else
    echo "✗ No mcp.json found"
fi

echo -e "\n=== 검증 완료 ==="
```

저장 후:
```bash
chmod +x check_mcp_setup.sh
./check_mcp_setup.sh
```

---

## 🎬 데모 준비 체크리스트

- [ ] venv 활성화 확인 (`which python`)
- [ ] mcp.json 절대 경로로 설정
- [ ] Cursor 완전 재시작
- [ ] Command Palette에서 "file-redactor" 확인
- [ ] 간단한 명령어로 테스트
- [ ] test_samples 디렉토리에 샘플 파일 준비
- [ ] .temp_secrets.json 백업 (있다면)

---

## 📚 관련 문서

- **데모 가이드:** [DEMO_GUIDE_KR.md](DEMO_GUIDE_KR.md)
- **빠른 시작:** [QUICKSTART.md](QUICKSTART.md)
- **전체 가이드:** [REDACTION_GUIDE.md](REDACTION_GUIDE.md)
- **MCP 흐름:** [MCP_FLOW_GUIDE.md](MCP_FLOW_GUIDE.md)
