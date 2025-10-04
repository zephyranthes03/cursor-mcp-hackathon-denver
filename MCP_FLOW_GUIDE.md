# MCP 동작 흐름 완전 가이드

## 📖 해커톤 문서 vs 실제 구현

### 해커톤 문서의 MCP 흐름 (6단계)

```
1. User interacts in Cursor
   ↓
2. Cursor discovers tools (tools/list)
   ↓
3. LLM decides to use a tool
   ↓
4. Tool execution (tools/call)
   ↓
5. Results returned
   ↓
6. Cursor displays results
```

### 🔒 Redaction이 추가된 실제 흐름

```
1. User interacts in Cursor
   "이 파일 hash 검증해줘: 5d41402abc4b2a76b9719d911017c592"
   ↓
2. Cursor → MCP Server
   Request: { method: "tools/list" }
   ↓
3. MCP Server → Cursor
   Response: {
     tools: [
       {
         name: "verify_file_checksum",
         description: "Verify file checksum...",
         inputSchema: { ... }
       }
     ]
   }
   ↓
4. LLM decides
   "verify_file_checksum을 호출하자"
   ↓
5. Cursor → MCP Server
   Request: {
     method: "tools/call",
     params: {
       name: "verify_file_checksum",
       arguments: {
         file_path: "data.txt",
         checksum: "5d41402abc4b2a76b9719d911017c592"
       }
     }
   }
   ↓
6. 🔒 MCP Server (Tool 내부에서 REDACTION)
   
   [Tool 함수 실행]
   ┌─────────────────────────────────────────┐
   │ @app.tool()                             │
   │ def verify_file_checksum(...):          │
   │                                          │
   │   # Step A: REDACT                      │
   │   safe_checksum, _ = redact_data(       │
   │       "5d41402abc4b2a76b9719d911017c592"│
   │   )                                      │
   │   # → "CR_TOKEN_0"                      │
   │                                          │
   │   # Step B: 안전한 처리                  │
   │   logger.info(f"Processing {safe_...}") │
   │   # 로그: "Processing CR_TOKEN_0" ✓     │
   │                                          │
   │   result = external_api.verify(         │
   │       safe_checksum                     │
   │   )                                      │
   │   # 네트워크로 "CR_TOKEN_0" 전송 ✓      │
   │                                          │
   │   # Step C: RESTORE                     │
   │   final, _ = restore_data(result)      │
   │   # "CR_TOKEN_0" → "5d41402abc..."     │
   │                                          │
   │   return final                          │
   └─────────────────────────────────────────┘
   ↓
7. MCP Server → Cursor
   Response: {
     content: [
       {
         type: "text",
         text: JSON.stringify({
           status: "valid",
           checksum_received: "5d41402abc...",
           message: "Checksum validation successful"
         })
       }
     ]
   }
   ↓
8. Cursor → User
   "✓ 파일 체크섬이 유효합니다!
    체크섬: 5d41402abc4b2a76b9719d911017c592
    알고리즘: MD5"
```

---

## 🔧 실제 코드로 보는 3가지 통합 방식

### 방법 1: 수동 Redaction (명시적 제어)

```python
@app.tool()
def verify_file_checksum(file_path: str, checksum: str) -> dict:
    """파일 체크섬 검증"""
    
    # 1️⃣ Redact: 외부 전송 전
    safe_checksum, _ = redact_data(checksum)
    logger.info(f"Checksum: {safe_checksum}")  # ✓ 안전
    
    # 2️⃣ 처리
    result = external_api.verify(safe_checksum)
    
    # 3️⃣ Restore: 반환 전
    final, _ = restore_data(result)
    
    return final
```

**장점:** 명시적, 세밀한 제어  
**단점:** 코드가 조금 더 김  
**사용 시기:** 특정 필드만 redact하고 싶을 때

---

### 방법 2: 자동 Decorator (가장 편함)

```python
@app.tool()
@with_redaction
def process_user_config(config: dict) -> dict:
    """사용자 설정 처리"""
    
    # 입력은 자동으로 redact됨
    # 출력은 자동으로 restore됨
    
    logger.info(f"Config: {config}")  # ✓ 자동으로 안전
    return {"status": "processed", "config": config}
```

**장점:** 코드 간결, 자동 처리  
**단점:** 전체 입출력에 적용됨  
**사용 시기:** 대부분의 경우 (추천)

---

### 방법 3: Redaction 없음 (민감 데이터 없을 때)

```python
@app.tool()
def get_server_info() -> dict:
    """서버 정보 조회"""
    
    # 해시값이 없으면 redaction 불필요
    return {
        "name": "my-server",
        "version": "1.0.0"
    }
```

**장점:** 오버헤드 없음  
**단점:** 없음  
**사용 시기:** 민감한 데이터가 전혀 없을 때

---

## 🖥️ Cursor 설정 방법

### 1. MCP 설정 파일 생성/편집

파일 위치: `~/.cursor/mcp.json`

```json
{
  "mcpServers": {
    "secure-validator": {
      "command": "/Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver/.venv/bin/python",
      "args": ["server_with_redaction.py"],
      "cwd": "/Users/yongjinchong/dev/test/cursor-mcp-hackathon-denver"
    }
  }
}
```

**중요 포인트:**
- ✅ `command`: venv의 Python **절대 경로**
- ✅ `args`: 서버 스크립트 파일명 (상대 경로)
- ✅ `cwd`: 프로젝트 디렉토리 **절대 경로**

### 2. Cursor 재시작

설정 변경 후 **반드시** Cursor를 완전히 재시작하세요.

### 3. 확인

1. Cursor 명령 팔레트 열기 (Cmd/Ctrl+Shift+P)
2. "MCP" 검색
3. 서버가 로드되었는지 확인

---

## 🧪 테스트 시나리오

### 시나리오 1: 단순 해시 검증

**사용자 입력 (Cursor Chat):**
```
파일 data.txt의 MD5 체크섬을 검증해줘.
체크섬: 5d41402abc4b2a76b9719d911017c592
```

**MCP 흐름:**
```
1. Cursor → Server: tools/list
2. Server → Cursor: [verify_file_checksum, ...]
3. LLM: "verify_file_checksum 사용"
4. Cursor → Server: tools/call
   {
     name: "verify_file_checksum",
     arguments: {
       file_path: "data.txt",
       checksum: "5d41402abc4b2a76b9719d911017c592"
     }
   }
5. Server (내부):
   - redact: "5d41402abc..." → "CR_TOKEN_0"
   - 로그: "Processing CR_TOKEN_0" ✓ 안전
   - restore: "CR_TOKEN_0" → "5d41402abc..."
6. Server → Cursor: 
   {
     status: "valid",
     checksum_received: "5d41402abc4b2a76b9719d911017c592"
   }
7. Cursor → User: "✓ 체크섬 유효함"
```

---

### 시나리오 2: 중첩된 구조

**사용자 입력:**
```
다음 파일들을 일괄 검증해줘:
1. file1.txt - MD5: 5d41402abc4b2a76b9719d911017c592
2. file2.dat - SHA256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

**MCP 흐름:**
```
4. Cursor → Server: tools/call
   {
     name: "batch_verify_files",
     arguments: {
       files: [
         {
           name: "file1.txt",
           md5: "5d41402abc4b2a76b9719d911017c592"
         },
         {
           name: "file2.dat",
           sha256: "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
         }
       ]
     }
   }

5. Server (내부):
   - redact: 전체 구조 스캔
     • "5d41402abc..." → "CR_TOKEN_0"
     • "e3b0c44298..." → "CR_TOKEN_1"
   
   - 로그 출력:
     [0] {name: "file1.txt", md5: "CR_TOKEN_0"}     ✓ 안전
     [1] {name: "file2.dat", sha256: "CR_TOKEN_1"}  ✓ 안전
   
   - restore: 전체 구조 복원
     • "CR_TOKEN_0" → "5d41402abc..."
     • "CR_TOKEN_1" → "e3b0c44298..."

6. Server → Cursor: [원본 해시가 복원된 결과]
```

---

## 🔐 보안이 작동하는 위치

### ✅ 보호되는 곳

1. **로그 파일**
   ```python
   logger.info(f"Processing {safe_checksum}")
   # 출력: "Processing CR_TOKEN_0" ✓
   ```

2. **네트워크 전송**
   ```python
   requests.post(api_url, json={"hash": safe_checksum})
   # 전송: {"hash": "CR_TOKEN_0"} ✓
   ```

3. **외부 서비스**
   ```python
   external_api.verify(safe_checksum)
   # 파라미터: "CR_TOKEN_0" ✓
   ```

4. **디버그 출력**
   ```python
   print(f"Debug: {safe_data}")
   # 출력: {"hash": "CR_TOKEN_0"} ✓
   ```

### ❌ 보호되지 않는 곳 (의도적)

1. **최종 사용자 응답**
   - 사용자에게는 원본 값이 돌아감
   - 이게 정상! (restore 후 반환)

2. **프로젝트 내부 메모리**
   - Tool 함수 내에서는 원본/토큰 모두 접근 가능
   - 필요에 따라 사용

---

## 📊 실행 흐름 타임라인

```
Time  | Who         | Action                              | Data State
------+-------------+-------------------------------------+----------------
T0    | User        | 메시지 입력                         | 원본
T1    | Cursor      | MCP Server에 tools/list 요청       | -
T2    | Server      | 도구 목록 반환                      | -
T3    | LLM         | 도구 선택 결정                      | -
T4    | Cursor      | tools/call 요청                     | 원본
      |             |                                     |
T5    | Server      | 🔒 Redact 시작                      | 원본
T6    | Server      | 🔒 Redact 완료                      | CR_TOKEN_N
T7    | Server      | 로깅 (안전)                         | CR_TOKEN_N
T8    | Server      | 외부 API 호출 (안전)                | CR_TOKEN_N
T9    | Server      | 🔒 Restore 시작                     | CR_TOKEN_N
T10   | Server      | 🔒 Restore 완료                     | 원본
      |             |                                     |
T11   | Server      | Cursor에 응답                       | 원본
T12   | Cursor      | 사용자에게 표시                     | 원본
```

**핵심:** T6~T9 구간에서만 CR_TOKEN_N 형태 → 외부 노출 위험 제거!

---

## 🎯 핵심 정리

### 1. MCP 프로토콜은 해커톤 문서 그대로

```
tools/list → tools/call → response
```

### 2. Redaction은 Tool 내부에서 작동

```
입력 → [🔒 redact → 처리 → 🔒 restore] → 출력
         ↑________________________↑
         이 구간에서만 CR_TOKEN_N
```

### 3. 3가지 통합 방식

- **수동**: `redact_data()` / `restore_data()` 직접 호출
- **자동**: `@with_redaction` 데코레이터
- **없음**: 민감 데이터 없을 때

### 4. 사용자 경험은 동일

```
사용자 → 원본 데이터 → ... → 원본 데이터 ← 사용자
          ↓                      ↑
          [🔒 중간에 보호됨 🔒]
```

---

## 🚀 시작하기

### 1. 서버 실행

```bash
# venv 활성화
source .venv/bin/activate

# Redaction이 통합된 서버 실행
python server_with_redaction.py
```

### 2. Cursor 설정

`~/.cursor/mcp.json` 업데이트 후 Cursor 재시작

### 3. 테스트

Cursor에서 채팅:
```
파일의 체크섬을 검증해줘:
파일: data.txt
MD5: 5d41402abc4b2a76b9719d911017c592
```

### 4. 로그 확인

서버 로그에서 `CR_TOKEN_0` 형태로 출력되는지 확인

---

## 📚 추가 자료

- **해커톤 문서**: [resources/hackathon_overview.md](resources/hackathon_overview.md)
- **Redaction 가이드**: [REDACTION_GUIDE.md](REDACTION_GUIDE.md)
- **빠른 시작**: [QUICKSTART.md](QUICKSTART.md)
- **실전 예제**: [server_with_redaction.py](server_with_redaction.py)

---

**결론:** 해커톤 문서의 MCP 프로토콜을 정확히 따르면서, Tool 실행 단계(4-5)에 보안 레이어를 추가한 것입니다! 🎯

