# Hash Redaction System Guide

## Overview

This redaction system provides **bidirectional protection** for hash values in your MCP tools. It automatically detects hash values (MD5, SHA1, SHA256) and replaces them with safe placeholder tokens (`CR_TOKEN_N`) before external transmission, then restores the original values when needed.

### Key Features

✅ **Automatic Detection**: Recognizes MD5, SHA1, and SHA256 hashes  
✅ **Bidirectional**: Redact outgoing data, restore incoming responses  
✅ **Idempotent**: Same hash always gets same token (consistent across sessions)  
✅ **Persistent**: Mappings survive restarts (stored in `.temp_secrets.json`)  
✅ **Nested Support**: Works with complex data structures (dicts, lists, nested objects)  
✅ **Thread-Safe**: Lock-protected for concurrent use  

---

## Quick Start

### Basic Usage

```python
from redactor import redact_text, restore_text

# Redact hash values
original = "Password hash: 5d41402abc4b2a76b9719d911017c592"
redacted, count = redact_text(original)
# Result: "Password hash: CR_TOKEN_0"

# Restore original values
restored, count = restore_text(redacted)
# Result: "Password hash: 5d41402abc4b2a76b9719d911017c592"
```

### Working with Data Structures

```python
from redactor import redact_data, restore_data

# Redact nested structures
config = {
    "api_key_hash": "5d41402abc4b2a76b9719d911017c592",
    "settings": {
        "token_hash": "356a192b7913b04c54574d18c28d46e6395428ab"
    }
}

safe_config, count = redact_data(config)
# All hashes replaced with CR_TOKEN_N placeholders

# Later: restore the original values
restored_config, count = restore_data(safe_config)
# All placeholders converted back to original hashes
```

---

## Integration Patterns

### Pattern 1: Manual Redaction in Tools

```python
from fastmcp import FastMCP
from redactor import redact_data, restore_data

app = FastMCP("secure-app")

@app.tool()
def process_sensitive_data(user_input: dict) -> dict:
    """Process data that may contain hash values."""
    
    # Step 1: Redact before processing/logging
    safe_input, redacted_count = redact_data(user_input)
    print(f"Safe input: {safe_input}")  # Safe to log
    
    # Step 2: Process with redacted data
    result = external_api_call(safe_input)
    
    # Step 3: Restore before returning
    final_result, restored_count = restore_data(result)
    
    return final_result
```

### Pattern 2: Decorator Pattern

```python
from fastmcp import FastMCP
from redactor import with_redaction

app = FastMCP("secure-app")

@app.tool()
@with_redaction
def auto_protected_tool(data: dict) -> dict:
    """This tool automatically redacts inputs and restores outputs."""
    
    # All hash values in 'data' are already redacted
    # Work with the data safely
    result = process(data)
    
    # Return value will be automatically restored
    return result
```

### Pattern 3: Custom Redactor Instance

```python
from pathlib import Path
from redactor import SecretRedactor

# Use custom storage location
custom_redactor = SecretRedactor(Path("/secure/location/secrets.json"))

data = {"hash": "5d41402abc4b2a76b9719d911017c592"}
redacted, count = custom_redactor.redact_dict(data)
restored, count = custom_redactor.restore_dict(redacted)
```

---

## Security Workflow Example

### Before: Unsafe Logging

```python
# ❌ UNSAFE: Hash values exposed in logs
config = {
    "api_key_hash": "5d41402abc4b2a76b9719d911017c592"
}
logger.info(f"Sending config: {config}")  # Hash leaked!
response = api.post(config)
```

### After: Safe with Redaction

```python
# ✅ SAFE: Hash values protected
from redactor import redact_data, restore_data

config = {
    "api_key_hash": "5d41402abc4b2a76b9719d911017c592"
}

# Redact before logging/sending
safe_config, _ = redact_data(config)
logger.info(f"Sending config: {safe_config}")  # Logs: CR_TOKEN_0
response = api.post(safe_config)

# Restore in response
final_response, _ = restore_data(response)
```

---

## Supported Hash Types

| Type | Length | Example |
|------|--------|---------|
| **MD5** | 32 hex chars | `5d41402abc4b2a76b9719d911017c592` |
| **SHA1** | 40 hex chars | `356a192b7913b04c54574d18c28d46e6395428ab` |
| **SHA256** | 64 hex chars | `e3b0c44298fc1c149afbf4c8996fb924...` |

Hashes are detected case-insensitively with word boundaries to avoid partial matches.

---

## API Reference

### Functions

#### `redact_text(text: str) -> Tuple[str, int]`

Redact hash values in a string.

**Parameters:**
- `text`: Input string

**Returns:**
- `(redacted_text, count)`: Redacted string and number of hashes replaced

**Example:**
```python
text = "Hash: 5d41402abc4b2a76b9719d911017c592"
redacted, count = redact_text(text)
# redacted: "Hash: CR_TOKEN_0"
# count: 1
```

---

#### `restore_text(text: str) -> Tuple[str, int]`

Restore CR_TOKEN placeholders to original hash values.

**Parameters:**
- `text`: String with CR_TOKEN placeholders

**Returns:**
- `(restored_text, count)`: Restored string and number of tokens replaced

**Example:**
```python
text = "Hash: CR_TOKEN_0"
restored, count = restore_text(text)
# restored: "Hash: 5d41402abc4b2a76b9719d911017c592"
# count: 1
```

---

#### `redact_data(data: Any) -> Tuple[Any, int]`

Recursively redact hash values in nested data structures.

**Parameters:**
- `data`: Any data structure (dict, list, str, primitives)

**Returns:**
- `(redacted_data, count)`: Redacted data and total redaction count

**Example:**
```python
data = {
    "hash": "5d41402abc4b2a76b9719d911017c592",
    "nested": {
        "hashes": ["356a192b7913b04c54574d18c28d46e6395428ab"]
    }
}
redacted, count = redact_data(data)
# count: 2
```

---

#### `restore_data(data: Any) -> Tuple[Any, int]`

Recursively restore CR_TOKEN placeholders in nested data structures.

**Parameters:**
- `data`: Data structure with CR_TOKEN placeholders

**Returns:**
- `(restored_data, count)`: Restored data and restoration count

---

#### `get_redaction_stats() -> Dict[str, Any]`

Get statistics about current redaction mappings.

**Returns:**
Dictionary with:
- `total_mappings`: Number of unique hash->token mappings
- `storage_path`: Path to storage file
- `storage_exists`: Whether storage file exists

**Example:**
```python
stats = get_redaction_stats()
print(f"Total mappings: {stats['total_mappings']}")
```

---

### Decorator

#### `@with_redaction`

Decorator for automatic input redaction and output restoration.

**Usage:**
```python
@app.tool()
@with_redaction
def my_tool(data: dict) -> dict:
    # Inputs are automatically redacted
    # Outputs are automatically restored
    return process(data)
```

---

## Class API

### `SecretRedactor`

Main class for managing redaction/restoration.

#### Constructor

```python
redactor = SecretRedactor(storage_path: Path)
```

#### Methods

##### `redactor.redact(text: str) -> Tuple[str, int]`
Redact hash values in text.

##### `redactor.restore(text: str) -> Tuple[str, int]`
Restore placeholders to original values.

##### `redactor.redact_dict(data: Any) -> Tuple[Any, int]`
Recursively redact data structures.

##### `redactor.restore_dict(data: Any) -> Tuple[Any, int]`
Recursively restore data structures.

##### `redactor.get_stats() -> Dict[str, Any]`
Get current statistics.

##### `redactor.clear() -> None`
Clear all mappings and delete storage file.

---

## Storage and Persistence

### Storage File: `.temp_secrets.json`

Mappings are automatically saved to `.temp_secrets.json` in the project root. This file is **gitignored** by default.

**File Format:**
```json
{
  "version": "1.0",
  "description": "Hash value redaction mappings - DO NOT COMMIT",
  "total_mappings": 2,
  "mappings": {
    "CR_TOKEN_0": "5d41402abc4b2a76b9719d911017c592",
    "CR_TOKEN_1": "356a192b7913b04c54574d18c28d46e6395428ab"
  }
}
```

### Persistence Guarantees

✅ **Survives restarts**: Mappings persist across Python process restarts  
✅ **Survives reboots**: Mappings persist across system reboots  
✅ **Thread-safe**: Protected by locks for concurrent access  
⚠️ **Not replicated**: File is local only (not synced to git)  

### Clearing Mappings

```python
# Option 1: Programmatically
from redactor import redactor
redactor.clear()

# Option 2: Command line
python -c "from redactor import redactor; redactor.clear()"

# Option 3: Manual deletion
rm .temp_secrets.json
```

---

## Testing

Run the comprehensive test suite:

```bash
# Run all redaction tests
pytest tests/test_redactor.py -v

# Run with coverage
pytest tests/test_redactor.py --cov=redactor --cov-report=html

# Run specific test class
pytest tests/test_redactor.py::TestBasicRedaction -v
```

---

## Demo

Run the interactive demo to see all features:

```bash
python demo_redaction.py
```

The demo shows:
1. ✅ Basic text redaction
2. ✅ Bidirectional restoration
3. ✅ Idempotent mapping (same hash → same token)
4. ✅ Nested data structure handling
5. ✅ Persistent mappings across sessions
6. ✅ Real-world security workflow

---

## Best Practices

### ✅ Do

- **Always redact before logging**: Never log raw hash values
- **Redact before external calls**: Protect hashes before API calls
- **Use for sensitive hashes**: API keys, passwords, tokens, checksums
- **Test restoration**: Verify round-trip redact→restore works
- **Monitor stats**: Check `get_redaction_stats()` periodically

### ❌ Don't

- **Don't commit `.temp_secrets.json`**: Already gitignored
- **Don't rely on token format**: Token format may change
- **Don't store raw hashes in code**: Use environment variables
- **Don't skip restoration**: Always restore before returning to user

---

## Troubleshooting

### Problem: Hash not detected

**Cause**: Hash doesn't match MD5/SHA1/SHA256 patterns  
**Solution**: Check hash length (must be exactly 32/40/64 hex chars)

```python
# ❌ Won't match: too short
"abc123"

# ✅ Will match: valid MD5
"5d41402abc4b2a76b9719d911017c592"
```

---

### Problem: Token not restored

**Cause**: Token not in mappings (maybe from different session/file)  
**Solution**: Ensure `.temp_secrets.json` is present and not corrupted

```python
# Check current mappings
from redactor import get_redaction_stats
stats = get_redaction_stats()
print(stats)
```

---

### Problem: Performance issues

**Cause**: Processing very large data structures  
**Solution**: Redact only sensitive parts, not entire payloads

```python
# ❌ Slow: redacting entire large payload
redacted_all, _ = redact_data(huge_payload)

# ✅ Fast: redact only sensitive fields
sensitive = {"hash": payload["hash"]}
redacted_sensitive, _ = redact_data(sensitive)
payload["hash"] = redacted_sensitive["hash"]
```

---

## Integration Checklist

- [ ] Import redaction functions in your tool modules
- [ ] Add `@with_redaction` decorator or manual redact/restore calls
- [ ] Verify `.temp_secrets.json` is in `.gitignore`
- [ ] Test with real hash values (MD5/SHA1/SHA256)
- [ ] Verify logs don't contain raw hashes
- [ ] Add error handling for corrupted storage file
- [ ] Document which tools use redaction in your README

---

## Examples

### Example 1: Database Tool

```python
from fastmcp import FastMCP
from redactor import redact_data, restore_data

app = FastMCP("database-tool")

@app.tool()
def query_user_by_hash(password_hash: str) -> dict:
    """Query user by password hash (protected)."""
    
    # Redact before logging
    safe_hash, _ = redact_data(password_hash)
    logger.info(f"Querying with hash: {safe_hash}")  # Safe!
    
    # Use original for actual query
    result = db.query(f"SELECT * FROM users WHERE password_hash = '{password_hash}'")
    
    # Redact any hashes in result before logging
    safe_result, _ = redact_data(result)
    logger.info(f"Query result: {safe_result}")
    
    return result
```

### Example 2: File Integrity Tool

```python
from fastmcp import FastMCP
from redactor import with_redaction

app = FastMCP("file-integrity")

@app.tool()
@with_redaction
def verify_checksums(files: list) -> dict:
    """Verify file checksums (auto-protected)."""
    
    results = []
    for file in files:
        # file['sha256'] is already redacted
        # Safe to send to external verification service
        status = verify_service.check(file)
        results.append(status)
    
    # Return value will be auto-restored
    return {"verified": results}
```

### Example 3: Configuration Validator

```python
from fastmcp import FastMCP
from redactor import redact_data, restore_data

app = FastMCP("config-validator")

@app.tool()
def validate_config(config: dict) -> dict:
    """Validate configuration safely."""
    
    # Redact sensitive hashes before sending to validator
    safe_config, redacted_count = redact_data(config)
    
    # Send safe version to external validator
    validation_result = external_validator.validate(safe_config)
    
    # Restore any hashes in the response
    final_result, restored_count = restore_data(validation_result)
    
    return {
        "valid": final_result["valid"],
        "errors": final_result.get("errors", []),
        "redacted_values": redacted_count,
        "restored_values": restored_count
    }
```

---

## Advanced Usage

### Custom Storage Location

```python
from pathlib import Path
from redactor import SecretRedactor

# Use custom storage path
redactor = SecretRedactor(Path("/secure/vault/secrets.json"))
```

### Multiple Redactor Instances

```python
from pathlib import Path
from redactor import SecretRedactor

# Separate redactors for different security contexts
public_redactor = SecretRedactor(Path(".public_secrets.json"))
private_redactor = SecretRedactor(Path(".private_secrets.json"))

# Use appropriate redactor for each context
public_data, _ = public_redactor.redact_dict(data)
private_data, _ = private_redactor.redact_dict(sensitive_data)
```

### Monitoring Redaction Activity

```python
from redactor import get_redaction_stats

def monitor_redaction():
    """Monitor redaction usage."""
    stats = get_redaction_stats()
    
    if stats['total_mappings'] > 1000:
        print("Warning: Large number of mappings!")
    
    if not stats['storage_exists']:
        print("Warning: Storage file missing!")
```

---

## Migration Guide

If you have existing code with hash values:

### Before (Unsafe)

```python
@app.tool()
def process_data(config: dict) -> dict:
    logger.info(f"Config: {config}")  # ❌ Leaks hashes
    result = api.post(config)  # ❌ Exposes hashes
    return result
```

### After (Safe)

```python
from redactor import redact_data, restore_data

@app.tool()
def process_data(config: dict) -> dict:
    safe_config, _ = redact_data(config)
    logger.info(f"Config: {safe_config}")  # ✅ Protected
    result = api.post(safe_config)  # ✅ Safe
    final, _ = restore_data(result)
    return final
```

---

## License

MIT License - See LICENSE file for details.

---

## Support

For issues or questions:
1. Check this guide
2. Run `python demo_redaction.py` to see examples
3. Check test cases in `tests/test_redactor.py`
4. Review the source code comments in `redactor.py`

---

**Remember**: The goal is to **never expose raw hash values** in logs, external APIs, or anywhere they could be intercepted. Always redact outgoing data and restore incoming data.

