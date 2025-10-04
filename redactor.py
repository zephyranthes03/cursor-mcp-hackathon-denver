"""Secret redaction system for hash values.

This module provides bidirectional redaction for hash values:
- Outgoing: Replace hash values with CR_TOKEN_[N] placeholders
- Incoming: Restore CR_TOKEN_[N] placeholders to original hash values
- Same values always get the same placeholder key (idempotent)
- Mappings persist across sessions in .temp_secrets.json (gitignored)

Supported Hash Types:
- SHA256 (64 hex characters)
- SHA1 (40 hex characters)
- MD5 (32 hex characters)

Usage:
    from redactor import redact_data, restore_data
    
    # Before sending to external service
    safe_data, count = redact_data({"password_hash": "5d41402a..."})
    
    # After receiving response
    original_data, count = restore_data(safe_data)
"""

import re
import json
from pathlib import Path
from typing import Any, Dict, Tuple
from threading import Lock


class SecretRedactor:
    """Manages bidirectional redaction of hash values with persistent storage."""
    
    # Hash patterns to detect (from longest to shortest to avoid partial matches)
    HASH_PATTERNS = [
        (r'\b[a-fA-F0-9]{64}\b', 'SHA256'),  # SHA256: 64 hex chars
        (r'\b[a-fA-F0-9]{40}\b', 'SHA1'),    # SHA1: 40 hex chars
        (r'\b[a-fA-F0-9]{32}\b', 'MD5'),     # MD5: 32 hex chars
    ]
    
    def __init__(self, storage_path: Path):
        """Initialize redactor with persistent storage.
        
        Args:
            storage_path: Path to JSON file for storing hash<->key mappings
        """
        self.storage_path = storage_path
        self.lock = Lock()
        self.hash_to_key: Dict[str, str] = {}
        self.key_to_hash: Dict[str, str] = {}
        self._load()
    
    def _load(self) -> None:
        """Load existing mappings from storage file."""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.key_to_hash = data.get('mappings', {})
                    # Build reverse mapping
                    self.hash_to_key = {v: k for k, v in self.key_to_hash.items()}
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Failed to load redaction mappings: {e}")
                # If file is corrupted, start fresh
                self.key_to_hash = {}
                self.hash_to_key = {}
    
    def _save(self) -> None:
        """Persist current mappings to storage file."""
        try:
            # Create directory if it doesn't exist
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Save with metadata
            data = {
                'version': '1.0',
                'description': 'Hash value redaction mappings - DO NOT COMMIT',
                'total_mappings': len(self.key_to_hash),
                'mappings': self.key_to_hash
            }
            
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Warning: Failed to save redaction mappings: {e}")
    
    def _generate_key(self, value: str) -> str:
        """Generate or retrieve placeholder key for a hash value.
        
        Same hash always gets same key (idempotent).
        
        Args:
            value: The hash value to redact
            
        Returns:
            Placeholder key string in format CR_TOKEN_[N]
        """
        # Check if we already have a key for this value
        if value in self.hash_to_key:
            return self.hash_to_key[value]
        
        # Generate new unique key with CR_TOKEN_ prefix
        with self.lock:
            key_index = len(self.key_to_hash)
            key = f"CR_TOKEN_{key_index}"
            
            self.hash_to_key[value] = key
            self.key_to_hash[key] = value
            self._save()
        
        return key
    
    def redact(self, text: str) -> Tuple[str, int]:
        """Replace hash values in text with CR_TOKEN_[N] placeholders.
        
        Args:
            text: Input text containing potential hash values
            
        Returns:
            Tuple of (redacted_text, count_of_redactions)
        """
        if not isinstance(text, str):
            return text, 0
        
        result = text
        count = 0
        
        # Process patterns from longest to shortest to avoid partial matches
        for pattern, hash_type in self.HASH_PATTERNS:
            matches = list(re.finditer(pattern, result))
            # Process matches in reverse order to maintain string positions
            for match in reversed(matches):
                original = match.group(0)
                key = self._generate_key(original)
                start, end = match.span()
                result = result[:start] + key + result[end:]
                count += 1
        
        return result, count
    
    def restore(self, text: str) -> Tuple[str, int]:
        """Restore CR_TOKEN_[N] placeholders back to original hash values.
        
        Args:
            text: Text containing CR_TOKEN_[N] placeholders
            
        Returns:
            Tuple of (restored_text, count_of_restorations)
        """
        if not isinstance(text, str):
            return text, 0
        
        result = text
        count = 0
        
        # Replace all known placeholder keys
        for key, original in self.key_to_hash.items():
            if key in result:
                result = result.replace(key, original)
                count += 1
        
        return result, count
    
    def redact_dict(self, data: Any) -> Tuple[Any, int]:
        """Recursively redact hash values in nested data structures.
        
        Args:
            data: Input data (dict, list, str, or primitive)
            
        Returns:
            Tuple of (redacted_data, total_redaction_count)
        """
        total_count = 0
        
        if isinstance(data, str):
            redacted, count = self.redact(data)
            return redacted, count
        elif isinstance(data, dict):
            result = {}
            for key, value in data.items():
                result[key], count = self.redact_dict(value)
                total_count += count
            return result, total_count
        elif isinstance(data, list):
            result = []
            for item in data:
                redacted_item, count = self.redact_dict(item)
                result.append(redacted_item)
                total_count += count
            return result, total_count
        else:
            # Primitives (int, float, bool, None) pass through unchanged
            return data, 0
    
    def restore_dict(self, data: Any) -> Tuple[Any, int]:
        """Recursively restore placeholders in nested data structures.
        
        Args:
            data: Input data with CR_TOKEN_[N] placeholders
            
        Returns:
            Tuple of (restored_data, total_restoration_count)
        """
        total_count = 0
        
        if isinstance(data, str):
            restored, count = self.restore(data)
            return restored, count
        elif isinstance(data, dict):
            result = {}
            for key, value in data.items():
                result[key], count = self.restore_dict(value)
                total_count += count
            return result, total_count
        elif isinstance(data, list):
            result = []
            for item in data:
                restored_item, count = self.restore_dict(item)
                result.append(restored_item)
                total_count += count
            return result, total_count
        else:
            return data, 0
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about current redaction mappings.
        
        Returns:
            Dictionary with mapping statistics
        """
        return {
            'total_mappings': len(self.key_to_hash),
            'storage_path': str(self.storage_path),
            'storage_exists': self.storage_path.exists(),
        }
    
    def clear(self) -> None:
        """Clear all stored mappings (useful for testing or reset)."""
        with self.lock:
            self.hash_to_key.clear()
            self.key_to_hash.clear()
            if self.storage_path.exists():
                self.storage_path.unlink()


# Global singleton instance
BASE_DIR = Path(__file__).parent
STORAGE_FILE = BASE_DIR / ".temp_secrets.json"
redactor = SecretRedactor(STORAGE_FILE)


# Convenience functions for direct use
def redact_text(text: str) -> Tuple[str, int]:
    """Redact hash values in text using global redactor instance.
    
    Args:
        text: Input text
        
    Returns:
        Tuple of (redacted_text, redaction_count)
    """
    return redactor.redact(text)


def restore_text(text: str) -> Tuple[str, int]:
    """Restore hash values in text using global redactor instance.
    
    Args:
        text: Text with CR_TOKEN_ placeholders
        
    Returns:
        Tuple of (restored_text, restoration_count)
    """
    return redactor.restore(text)


def redact_data(data: Any) -> Tuple[Any, int]:
    """Redact hash values in data structure using global redactor instance.
    
    Args:
        data: Any data structure (dict, list, str, primitives)
        
    Returns:
        Tuple of (redacted_data, redaction_count)
    """
    return redactor.redact_dict(data)


def restore_data(data: Any) -> Tuple[Any, int]:
    """Restore hash values in data structure using global redactor instance.
    
    Args:
        data: Data structure with CR_TOKEN_ placeholders
        
    Returns:
        Tuple of (restored_data, restoration_count)
    """
    return redactor.restore_dict(data)


def get_redaction_stats() -> Dict[str, Any]:
    """Get current redaction statistics.
    
    Returns:
        Statistics dictionary
    """
    return redactor.get_stats()


# Decorator for automatic redaction/restoration
def with_redaction(func):
    """Decorator to automatically redact inputs and restore outputs.
    
    Usage:
        @app.tool()
        @with_redaction
        def my_tool(data: dict) -> dict:
            # Work with redacted data (hash values replaced with CR_TOKEN_N)
            result = process(data)
            return result  # Will be automatically restored
    
    Args:
        func: Function to wrap
        
    Returns:
        Wrapped function with automatic redaction/restoration
    """
    def wrapper(*args, **kwargs):
        # Redact all inputs
        redacted_args = []
        for arg in args:
            redacted, _ = redact_data(arg)
            redacted_args.append(redacted)
        
        redacted_kwargs = {}
        for key, value in kwargs.items():
            redacted, _ = redact_data(value)
            redacted_kwargs[key] = redacted
        
        # Call function with redacted data
        result = func(*redacted_args, **redacted_kwargs)
        
        # Restore output
        restored, _ = restore_data(result)
        return restored
    
    return wrapper

