# Quick Start Guide - Hash Redaction System

## 🚀 5분 안에 시작하기

### 1단계: 데모 실행

```bash
# 프로젝트 클론 또는 이동
cd cursor-mcp-hackathon-denver

# 의존성 설치 (처음 한 번만)
uv sync

# 데모 실행
python demo_redaction.py
```

**무엇을 볼 수 있나요?**
- ✅ 6가지 실전 예제
- ✅ 텍스트 redaction/restoration
- ✅ 중첩된 데이터 구조 처리
- ✅ 영구 매핑 (같은 해시 = 같은 토큰)
- ✅ 실제 보안 워크플로우

---

## 2단계: 첫 번째 도구에 적용

### 방법 A: 수동 Redaction (추천 - 명시적)

```python
from fastmcp import FastMCP
from redactor import redact_data, restore_data

app = FastMCP("my-app")

@app.tool()
def my_tool(user_input: dict) -> dict:
    """사용자 입력을 안전하게 처리하는 도구"""
    
    # 1. 외부로 보내기 전에 redact
    safe_input, _ = redact_data(user_input)
    print(f"Safe input: {safe_input}")  # 로그에 안전!
    
    # 2. 안전한 데이터로 작업
    result = process_data(safe_input)
    
    # 3. 반환 전에 restore
    final_result, _ = restore_data(result)
    
    return final_result
```

### 방법 B: 자동 Decorator (간편함)

```python
from fastmcp import FastMCP
from redactor import with_redaction

app = FastMCP("my-app")

@app.tool()
@with_redaction
def my_tool(user_input: dict) -> dict:
    """자동으로 보호되는 도구"""
    
    # 입력은 이미 redact됨
    # 출력은 자동으로 restore됨
    return process_data(user_input)
```

---

## 3단계: 테스트

```bash
# 모든 테스트 실행
pytest

# Redaction 시스템만 테스트
pytest tests/test_redactor.py -v

# 커버리지 확인
pytest tests/test_redactor.py --cov=redactor --cov-report=html
```

---

## 실행 순서 요약

```
1. 설치 및 확인
   └─> uv sync
   └─> python demo_redaction.py

2. 자신의 도구에 통합
   └─> from redactor import redact_data, restore_data
   └─> 외부 전송 전: redact_data()
   └─> 응답 수신 후: restore_data()

3. 검증
   └─> pytest tests/test_redactor.py -v
   └─> 로그에 해시가 노출되지 않는지 확인

4. 배포
   └─> .temp_secrets.json이 .gitignore에 있는지 확인
   └─> 프로덕션에서 매핑이 유지되는지 확인
```

---

## 지원되는 해시 타입

| 타입 | 길이 | 예시 |
|------|------|------|
| **MD5** | 32 hex | `5d41402abc4b2a76b9719d911017c592` |
| **SHA1** | 40 hex | `356a192b7913b04c54574d18c28d46e6395428ab` |
| **SHA256** | 64 hex | `e3b0c44298fc1c149afbf4c8996fb924...` |

---

## 일반적인 사용 사례

### 케이스 1: API 키 해시 보호

```python
from redactor import redact_text

api_config = "API Key Hash: 5d41402abc4b2a76b9719d911017c592"
safe_config, _ = redact_text(api_config)
logger.info(safe_config)  # "API Key Hash: CR_TOKEN_0"
```

### 케이스 2: 파일 체크섬 검증

```python
from redactor import redact_data, restore_data

file_info = {
    "filename": "data.zip",
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
}

# 외부 검증 서비스로 전송 전
safe_info, _ = redact_data(file_info)
verification = external_service.verify(safe_info)

# 응답 복원
result, _ = restore_data(verification)
```

### 케이스 3: 사용자 비밀번호 해시

```python
from redactor import redact_dict, restore_dict

user_data = {
    "username": "john_doe",
    "password_hash": "5d41402abc4b2a76b9719d911017c592",
    "settings": {
        "token_hash": "356a192b7913b04c54574d18c28d46e6395428ab"
    }
}

# 로깅 전 redact
safe_data, count = redact_dict(user_data)
logger.info(f"User login: {safe_data}")  # 안전!
```

---

## 문제 해결

### 문제: 해시가 감지되지 않음

**원인:** 해시가 MD5/SHA1/SHA256 패턴과 일치하지 않음

**해결:**
```python
# ❌ 감지 안됨: 너무 짧음
"abc123"

# ✅ 감지됨: 정확히 32자 hex (MD5)
"5d41402abc4b2a76b9719d911017c592"
```

### 문제: 토큰이 복원되지 않음

**원인:** `.temp_secrets.json` 파일이 없거나 손상됨

**해결:**
```bash
# 현재 매핑 확인
python -c "from redactor import get_redaction_stats; print(get_redaction_stats())"

# 매핑 초기화 (주의!)
python -c "from redactor import redactor; redactor.clear()"
```

### 문제: 성능 이슈

**원인:** 거대한 데이터 구조를 전체 redact

**해결:**
```python
# ❌ 느림: 전체 페이로드 redact
redacted_all, _ = redact_data(huge_payload)

# ✅ 빠름: 민감한 필드만 redact
sensitive = {"hash": payload["hash"]}
redacted_sensitive, _ = redact_data(sensitive)
payload["hash"] = redacted_sensitive["hash"]
```

---

## 다음 단계

1. 📖 **[완전한 가이드](REDACTION_GUIDE.md)** - 모든 기능과 고급 사용법
2. 🎬 **[데모 실행](demo_redaction.py)** - 6가지 실전 예제
3. 🧪 **[테스트 코드](tests/test_redactor.py)** - 사용 패턴 참고
4. 📝 **[API 레퍼런스](REDACTION_GUIDE.md#api-reference)** - 함수 상세 설명

---

## 체크리스트

배포 전 확인사항:

- [ ] `python demo_redaction.py` 성공적으로 실행됨
- [ ] 자신의 도구에 redaction 통합 완료
- [ ] `.temp_secrets.json`이 `.gitignore`에 포함됨
- [ ] `pytest tests/test_redactor.py -v` 모든 테스트 통과
- [ ] 로그에 원본 해시값이 노출되지 않음
- [ ] Round-trip (redact→restore) 테스트 완료

---

## 지원

- 💬 질문: 이 가이드와 [REDACTION_GUIDE.md](REDACTION_GUIDE.md) 참고
- 🐛 버그: `tests/test_redactor.py` 참고하여 재현 가능한 테스트 작성
- 📖 문서: 소스 코드 `redactor.py`의 docstring 참고

---

**핵심 원칙:** 외부로 나가는 모든 데이터는 redact → 들어오는 모든 데이터는 restore

