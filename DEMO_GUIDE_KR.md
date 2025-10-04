# 데모 가이드 - 파일 기반 시크릿 Redaction

## 🎯 핵심 컨셉

**문제:** 코드에 포함된 해시값(API Key Hash, Password Hash 등)을 공유할 때 노출 위험  
**해결:** 파일 내용을 직접 수정하여 해시 → `CR_TOKEN_N` 치환, 필요시 복원

---

## 📋 핵심 프로세스

### 1단계: 숨기기 (Hide)
```
프로젝트 파일 스캔
  ↓
해시값 자동 감지 (MD5, SHA1, SHA256)
  ↓
CR_TOKEN_N으로 치환
  ↓
파일 실제 수정
  ↓
매핑 정보를 .temp_secrets.json에 저장
```

### 2단계: 복원 (Restore)
```
프로젝트 파일 스캔
  ↓
CR_TOKEN_N 발견
  ↓
.temp_secrets.json에서 원본 조회
  ↓
원본 해시로 복원
  ↓
파일 실제 수정
```

---

## 🚀 데모 실행 순서

### 사전 준비

```bash
# 1. venv 활성화
source .venv/bin/activate

# 2. Cursor MCP 설정 (~/.cursor/mcp.json)
{
  "mcpServers": {
    "file-redactor": {
      "command": "//Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver/.venv/bin/python",
      "args": ["server_file_redactor.py"],
      "cwd": "//Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver/cursor-mcp-hackathon-denver"
    }
  }
}

# 3. Cursor 재시작
```

---

## 🎬 데모 시나리오

### 시나리오 1: 미리보기 (안전)

**Cursor 채팅:**
```
"What secrets are in this project?"
```

**MCP Tool 실행:**
```python
preview_secrets_in_project(
    directory=".",
    file_patterns=["*.py", "*.md"]
)
```

**결과:**
```json
{
  "files_scanned": 15,
  "files_with_secrets": 3,
  "total_secrets": 8,
  "files": [
    {"path": "demo_redaction.py", "secrets_count": 3},
    {"path": "README.md", "secrets_count": 2},
    {"path": ".temp_secrets.json", "secrets_count": 3}
  ]
}
```

**설명:** 파일 수정 없이 어떤 시크릿이 있는지만 확인

---

### 시나리오 2: Dry Run (시뮬레이션)

**Cursor 채팅:**
```
"Preview hiding secrets in Python files"
```

**MCP Tool 실행:**
```python
hide_secrets_in_project(
    directory=".",
    file_patterns=["*.py"],
    dry_run=True  # 실제 수정 안함
)
```

**결과:**
```json
{
  "files_scanned": 5,
  "files_modified": 0,  # dry_run이라 0
  "total_secrets_hidden": 3,
  "dry_run": true,
  "note": "DRY RUN: No files were modified."
}
```

**설명:** 어떤 파일이 수정될지 미리 확인 (안전)

---

### 시나리오 3: 실제 숨기기 (주의!)

**Cursor 채팅:**
```
"Hide all secrets in test directory with dry_run=False"
```

**MCP Tool 실행:**
```python
hide_secrets_in_project(
    directory="./test",
    file_patterns=["*.txt"],
    dry_run=False  # 실제로 파일 수정!
)
```

**파일 변화:**
```diff
# test/config.txt (Before)
api_key_hash: 5d41402abc4b2a76b9719d911017c592
password_sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855

# test/config.txt (After)
api_key_hash: CR_TOKEN_0
password_sha256: CR_TOKEN_1
```

**매핑 저장:**
```json
// .temp_secrets.json
{
  "CR_TOKEN_0": "5d41402abc4b2a76b9719d911017c592",
  "CR_TOKEN_1": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
}
```

**설명:** 실제로 파일이 수정됨!

---

### 시나리오 4: 특정 파일 상세보기

**Cursor 채팅:**
```
"Show me secrets in demo_redaction.py"
```

**MCP Tool 실행:**
```python
preview_secrets_in_file("demo_redaction.py")
```

**결과:**
```json
{
  "file": "demo_redaction.py",
  "total_lines": 271,
  "lines_with_secrets": 6,
  "total_secrets": 6,
  "secrets": [
    {
      "line": 45,
      "original": "hash_value = \"5d41402abc4b2a76b9719d911017c592\"",
      "redacted": "hash_value = \"CR_TOKEN_0\"",
      "secrets_count": 1
    },
    // ... more
  ]
}
```

**설명:** 줄 번호와 함께 상세 정보 표시

---

### 시나리오 5: 복원하기

**Cursor 채팅:**
```
"Restore all secrets in test directory"
```

**MCP Tool 실행:**
```python
restore_secrets_in_project(
    directory="./test",
    file_patterns=["*.txt"]
)
```

**파일 변화:**
```diff
# test/config.txt (Before - Redacted)
api_key_hash: CR_TOKEN_0
password_sha256: CR_TOKEN_1

# test/config.txt (After - Restored)
api_key_hash: 5d41402abc4b2a76b9719d911017c592
password_sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

**결과:**
```json
{
  "files_modified": 1,
  "total_secrets_restored": 2
}
```

**설명:** 파일이 원래대로 복원됨

---

### 시나리오 6: 상태 확인

**Cursor 채팅:**
```
"What's the redaction status?"
```

**MCP Tool 실행:**
```python
get_redaction_status()
```

**결과:**
```json
{
  "total_mappings": 5,
  "storage_file": "/path/.temp_secrets.json",
  "storage_exists": true,
  "description": "Each mapping represents a unique hash value"
}
```

**설명:** 현재 저장된 매핑 개수 확인

---

## 🎤 데모 시나리오 (3분)

### 오프닝 (30초)
```
"Have you ever worried about accidentally sharing API key hashes
 or password hashes when sharing code?

I built an MCP server that automatically hides these secrets
in your project files and restores them when needed."
```

### 라이브 데모 (2분)

**1. 미리보기 (20초)**
```
Cursor: "What secrets are in this project?"
→ 보여줌: 3개 파일에 8개 해시 발견
```

**2. 숨기기 (40초)**
```
Cursor: "Hide secrets in test directory with dry_run=False"
→ 파일 열어서 보여줌: 해시 → CR_TOKEN_0
→ .temp_secrets.json 보여줌: 매핑 저장됨
```

**3. 공유 가능 (20초)**
```
"Now I can safely share this code.
 No real hash values are exposed!"
```

**4. 복원 (40초)**
```
Cursor: "Restore all secrets"
→ 파일 다시 보여줌: CR_TOKEN_0 → 원본 해시
→ "Back to original. Perfect for local development!"
```

### 클로징 (30초)
```
"Why it's special:
 1. Automatic detection of MD5/SHA1/SHA256
 2. Works on entire projects
 3. Safe restoration with persistent storage
 4. Simple English commands in Cursor

All built on MCP protocol for seamless IDE integration."
```

---

## 📊 데모 체크리스트

### 사전 준비
- [ ] venv 활성화 확인
- [ ] Cursor MCP 설정 완료
- [ ] 테스트 디렉토리 준비 (test/ 폴더에 샘플 파일)
- [ ] .temp_secrets.json 백업 (있다면)

### 데모 중
- [ ] 터미널과 파일 에디터 화면 공유 준비
- [ ] Cursor 채팅창 잘 보이게 설정
- [ ] 각 단계마다 결과 파일 열어서 보여주기
- [ ] 매핑 파일(.temp_secrets.json) 보여주기

### 데모 후
- [ ] 질문 받기 준비
- [ ] GitHub 링크 공유 준비
- [ ] 추가 설명 자료 준비

---

## 🎯 핵심 메시지

### 문제
```
코드 공유 시 민감한 해시값 노출 위험
→ API Key Hash, Password Hash, Checksum 등
```

### 해결
```
1. 자동 감지: MD5, SHA1, SHA256 패턴 인식
2. 안전 변환: CR_TOKEN_N 플레이스홀더로 치환
3. 파일 수정: 실제 프로젝트 파일 직접 수정
4. 복원 가능: 언제든 원본으로 되돌리기
```

### 차별점
```
✓ MCP 기반 - Cursor에서 자연어로 명령
✓ 프로젝트 단위 - 여러 파일 일괄 처리
✓ 안전장치 - dry_run 모드로 미리 확인
✓ 영구 저장 - .temp_secrets.json에 매핑 보관
```

---

## 🔧 트러블슈팅

### 문제 1: Tool이 Cursor에 안 보임
**원인:** MCP 설정 오류  
**해결:**
1. `~/.cursor/mcp.json` 경로 확인 (절대 경로!)
2. Cursor 완전 재시작
3. Command Palette에서 "MCP" 검색해서 확인

### 문제 2: 파일이 수정 안됨
**원인:** dry_run=True가 기본값  
**해결:**
```
"Hide secrets with dry_run=False"  # 명시적으로 False 지정
```

### 문제 3: 복원이 안됨
**원인:** .temp_secrets.json 파일 없음/손상  
**해결:**
```
"What's the redaction status?"  # 매핑 확인
```

---

## 📚 추가 자료

- **전체 가이드:** [REDACTION_GUIDE.md](REDACTION_GUIDE.md)
- **빠른 시작:** [QUICKSTART.md](QUICKSTART.md)
- **MCP 흐름:** [MCP_FLOW_GUIDE.md](MCP_FLOW_GUIDE.md)
- **프로젝트 요약:** [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

---

## 💡 데모 팁

1. **천천히 설명:** 각 Tool이 뭘 하는지 명확히
2. **파일 변화 보여주기:** Before/After 비교
3. **매핑 파일 강조:** .temp_secrets.json의 역할
4. **실용성 강조:** 실제 프로젝트에서 바로 쓸 수 있음
5. **안전장치 강조:** dry_run으로 안전하게 테스트

---

**핵심:** "Cursor에서 자연어로 명령 → MCP Tool 실행 → 파일 자동 수정/복원" 🎯
