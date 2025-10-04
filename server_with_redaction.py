"""FastMCP server with hash redaction - 실전 예제"""

from pathlib import Path
from fastmcp import FastMCP
from redactor import redact_data, restore_data, with_redaction
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

APP_NAME = "secure-file-validator"
APP_DESCRIPTION = "File validation MCP server with automatic hash redaction"

app = FastMCP(name=APP_NAME, instructions=APP_DESCRIPTION)

BASE_DIR = Path(__file__).parent
HACKATHON_MARKDOWN_PATH = BASE_DIR / "resources" / "hackathon_overview.md"
HACKATHON_MARKDOWN = HACKATHON_MARKDOWN_PATH.read_text(encoding="utf-8")


# ============================================================================
# 해커톤 문서의 MCP 흐름 예제
# ============================================================================

@app.tool()
def get_hackathon_info() -> str:
    """Get the complete hackathon overview.
    
    [MCP 흐름 단계 4-5]
    이 도구는 간단한 예제로 redaction이 필요 없습니다.
    
    Returns:
        The full hackathon overview document.
    """
    return HACKATHON_MARKDOWN


# ============================================================================
# REDACTION 적용 예제 1: 수동 처리 (명시적)
# ============================================================================

@app.tool()
def verify_file_checksum(file_path: str, checksum: str) -> dict:
    """Verify a file's checksum against expected value.
    
    [MCP 흐름 단계 4-5 + REDACTION]
    
    이 도구는 해시값을 외부 서비스로 전송하므로 redaction이 필요합니다.
    
    Args:
        file_path: Path to the file
        checksum: Expected MD5/SHA1/SHA256 checksum
        
    Returns:
        Verification result with status and details
    """
    # ═══════════════════════════════════════════════════════════
    # 🔒 REDACTION LAYER - 해커톤 흐름의 4단계 내부
    # ═══════════════════════════════════════════════════════════
    
    # 1️⃣ 입력 데이터 Redact (외부 전송 전)
    safe_checksum, redacted_count = redact_data(checksum)
    
    logger.info(f"Processing file: {file_path}")
    logger.info(f"Checksum: {safe_checksum}")  # ✓ 안전: "CR_TOKEN_0" 형태로 로깅
    
    # 2️⃣ 안전한 데이터로 작업 수행
    # (실제로는 외부 API 호출, 여기서는 시뮬레이션)
    result = {
        "file": file_path,
        "checksum_received": safe_checksum,  # CR_TOKEN_N 형태
        "status": "valid",
        "algorithm": "SHA256" if len(checksum) == 64 else "MD5" if len(checksum) == 32 else "SHA1",
        "message": f"Checksum validation successful for {safe_checksum}"
    }
    
    # 3️⃣ 결과 Restore (사용자에게 반환 전)
    final_result, restored_count = restore_data(result)
    
    # 메타데이터 추가
    final_result["_security"] = {
        "redacted_values": redacted_count,
        "restored_values": restored_count,
        "protection": "enabled"
    }
    
    return final_result
    # ═══════════════════════════════════════════════════════════
    # 🔒 END REDACTION LAYER
    # ═══════════════════════════════════════════════════════════


# ============================================================================
# REDACTION 적용 예제 2: 데코레이터 (자동)
# ============================================================================

@app.tool()
@with_redaction
def process_user_config(config: dict) -> dict:
    """Process user configuration with sensitive hashes.
    
    [MCP 흐름 단계 4-5 + AUTO REDACTION]
    
    @with_redaction 데코레이터가 자동으로:
    - 입력 데이터의 해시값을 redact
    - 출력 데이터의 토큰을 restore
    
    Args:
        config: User configuration dictionary
        
    Returns:
        Processed configuration result
    """
    # 이 함수 내부에서는 이미 redact된 데이터를 받습니다
    # 예: {"api_key_hash": "CR_TOKEN_0"} 형태
    
    logger.info(f"Processing config: {config}")  # ✓ 안전하게 로깅됨
    
    # 일반적인 처리 로직
    result = {
        "status": "processed",
        "config_validated": True,
        "settings": config,
        "message": "Configuration processed successfully"
    }
    
    # 반환값은 자동으로 restore됩니다
    return result


# ============================================================================
# REDACTION 적용 예제 3: 복잡한 중첩 구조
# ============================================================================

@app.tool()
def batch_verify_files(files: list[dict]) -> dict:
    """Verify multiple files with their checksums.
    
    [MCP 흐름 단계 4-5 + NESTED REDACTION]
    
    중첩된 데이터 구조에서도 자동으로 모든 해시값을 찾아 처리합니다.
    
    Args:
        files: List of file objects with checksums
               Example: [{"name": "file.txt", "sha256": "e3b0c44..."}]
        
    Returns:
        Batch verification results
    """
    # 1️⃣ 전체 입력 구조 Redact
    safe_files, redacted_count = redact_data(files)
    
    logger.info(f"Batch processing {len(safe_files)} files")
    for idx, file in enumerate(safe_files):
        logger.info(f"  [{idx}] {file}")  # ✓ 모든 해시가 CR_TOKEN_N으로 안전
    
    # 2️⃣ 처리
    results = []
    for file_info in safe_files:
        results.append({
            "file": file_info.get("name", "unknown"),
            "checksum": file_info.get("sha256") or file_info.get("md5") or file_info.get("sha1"),
            "status": "verified",
            "timestamp": "2024-10-03T19:00:00Z"
        })
    
    response = {
        "total_files": len(results),
        "results": results,
        "redacted_hashes": redacted_count
    }
    
    # 3️⃣ 전체 응답 구조 Restore
    final_response, restored_count = restore_data(response)
    final_response["restored_hashes"] = restored_count
    
    return final_response


# ============================================================================
# REDACTION 없는 일반 도구 (비교용)
# ============================================================================

@app.tool()
def get_server_info() -> dict:
    """Get server information.
    
    [MCP 흐름 단계 4-5 - NO REDACTION]
    
    민감한 데이터가 없는 경우 redaction이 필요 없습니다.
    
    Returns:
        Server metadata
    """
    return {
        "name": APP_NAME,
        "version": "1.0.0",
        "features": [
            "Hash redaction",
            "File verification",
            "Batch processing"
        ],
        "supported_algorithms": ["MD5", "SHA1", "SHA256"]
    }


# ============================================================================
# 실행
# ============================================================================

if __name__ == "__main__":
    print("""
╔═══════════════════════════════════════════════════════════════╗
║  Secure File Validator MCP Server                             ║
║  with Hash Redaction                                          ║
╚═══════════════════════════════════════════════════════════════╝

Available Tools:
  1. get_hackathon_info()       - 해커톤 문서 조회 (redaction 없음)
  2. verify_file_checksum()     - 파일 체크섬 검증 (수동 redaction)
  3. process_user_config()      - 설정 처리 (자동 redaction)
  4. batch_verify_files()       - 일괄 파일 검증 (중첩 redaction)
  5. get_server_info()          - 서버 정보 (redaction 없음)

MCP Flow (해커톤 문서 기반):
  1. User → Cursor: "파일 검증해줘"
  2. Cursor → Server: tools/list
  3. Server → Cursor: [위 5개 도구 목록]
  4. LLM → Server: tools/call verify_file_checksum(...)
  5. Server (🔒 REDACTION) → Cursor: 안전한 결과
  6. Cursor → User: "검증 완료!"

Starting server...
    """)
    
    app.run()

