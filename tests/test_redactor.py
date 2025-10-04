"""Tests for the secret redaction system."""

import pytest
import json
from pathlib import Path
from redactor import SecretRedactor, redact_text, restore_text, redact_data, restore_data


@pytest.fixture
def temp_redactor(tmp_path):
    """Create a temporary redactor instance for testing."""
    storage_path = tmp_path / "test_secrets.json"
    redactor = SecretRedactor(storage_path)
    yield redactor
    # Cleanup
    if storage_path.exists():
        storage_path.unlink()


class TestBasicRedaction:
    """Test basic redaction functionality."""
    
    def test_md5_hash_redaction(self, temp_redactor):
        """Test MD5 hash (32 hex) detection and redaction."""
        text = "File hash: 5d41402abc4b2a76b9719d911017c592"
        redacted, count = temp_redactor.redact(text)
        
        assert count == 1
        assert "5d41402abc4b2a76b9719d911017c592" not in redacted
        assert "CR_TOKEN_" in redacted
    
    def test_sha1_hash_redaction(self, temp_redactor):
        """Test SHA1 hash (40 hex) detection and redaction."""
        text = "Commit: 356a192b7913b04c54574d18c28d46e6395428ab"
        redacted, count = temp_redactor.redact(text)
        
        assert count == 1
        assert "356a192b7913b04c54574d18c28d46e6395428ab" not in redacted
        assert "CR_TOKEN_" in redacted
    
    def test_sha256_hash_redaction(self, temp_redactor):
        """Test SHA256 hash (64 hex) detection and redaction."""
        text = "Checksum: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        redacted, count = temp_redactor.redact(text)
        
        assert count == 1
        assert "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" not in redacted
        assert "CR_TOKEN_" in redacted
    
    def test_multiple_hashes_in_text(self, temp_redactor):
        """Test redaction of multiple different hashes in one text."""
        text = "MD5: 5d41402abc4b2a76b9719d911017c592 SHA1: 356a192b7913b04c54574d18c28d46e6395428ab"
        redacted, count = temp_redactor.redact(text)
        
        assert count == 2
        assert "5d41402abc4b2a76b9719d911017c592" not in redacted
        assert "356a192b7913b04c54574d18c28d46e6395428ab" not in redacted
        assert redacted.count("CR_TOKEN_") == 2
    
    def test_no_hash_in_text(self, temp_redactor):
        """Test that normal text without hashes is unchanged."""
        text = "This is just normal text without any hash values"
        redacted, count = temp_redactor.redact(text)
        
        assert count == 0
        assert redacted == text
    
    def test_partial_hex_not_matched(self, temp_redactor):
        """Test that partial hex strings shorter than MD5 are not matched."""
        text = "Short hex: abc123 and 1234567890abcdef should not be redacted"
        redacted, count = temp_redactor.redact(text)
        
        assert count == 0
        assert redacted == text
    
    def test_case_insensitive_hex(self, temp_redactor):
        """Test that both uppercase and lowercase hex are detected."""
        text_lower = "Lower: 5d41402abc4b2a76b9719d911017c592"
        text_upper = "Upper: 5D41402ABC4B2A76B9719D911017C592"
        
        redacted_lower, count_lower = temp_redactor.redact(text_lower)
        redacted_upper, count_upper = temp_redactor.redact(text_upper)
        
        assert count_lower == 1
        assert count_upper == 1
        assert "CR_TOKEN_" in redacted_lower
        assert "CR_TOKEN_" in redacted_upper


class TestRestoration:
    """Test restoration functionality."""
    
    def test_bidirectional_restoration(self, temp_redactor):
        """Test that redacted values can be restored correctly."""
        original = "Hash: 5d41402abc4b2a76b9719d911017c592"
        
        # Redact
        redacted, r_count = temp_redactor.redact(original)
        assert r_count == 1
        assert "CR_TOKEN_" in redacted
        
        # Restore
        restored, s_count = temp_redactor.restore(redacted)
        assert s_count == 1
        assert restored == original
    
    def test_restore_multiple_tokens(self, temp_redactor):
        """Test restoring multiple different tokens."""
        text = "A: 5d41402abc4b2a76b9719d911017c592 B: 356a192b7913b04c54574d18c28d46e6395428ab"
        
        redacted, _ = temp_redactor.redact(text)
        restored, count = temp_redactor.restore(redacted)
        
        assert count == 2
        assert restored == text
    
    def test_restore_without_tokens(self, temp_redactor):
        """Test that text without tokens passes through unchanged."""
        text = "No tokens here"
        restored, count = temp_redactor.restore(text)
        
        assert count == 0
        assert restored == text


class TestIdempotency:
    """Test idempotent behavior (same hash -> same token)."""
    
    def test_same_hash_gets_same_token(self, temp_redactor):
        """Test that identical hashes get the same placeholder key."""
        hash_value = "5d41402abc4b2a76b9719d911017c592"
        text1 = f"First: {hash_value}"
        text2 = f"Second: {hash_value}"
        
        redacted1, _ = temp_redactor.redact(text1)
        redacted2, _ = temp_redactor.redact(text2)
        
        # Extract the tokens
        token1 = redacted1.split("First: ")[1]
        token2 = redacted2.split("Second: ")[1]
        
        assert token1 == token2, "Same hash should get same token"
    
    def test_different_hashes_get_different_tokens(self, temp_redactor):
        """Test that different hashes get different tokens."""
        text = "A: 5d41402abc4b2a76b9719d911017c592 B: 356a192b7913b04c54574d18c28d46e6395428ab"
        redacted, _ = temp_redactor.redact(text)
        
        # Extract tokens
        tokens = [word for word in redacted.split() if word.startswith("CR_TOKEN_")]
        
        assert len(tokens) == 2
        assert tokens[0] != tokens[1], "Different hashes should get different tokens"
    
    def test_repeated_hash_in_same_text(self, temp_redactor):
        """Test that same hash repeated in same text gets same token."""
        hash_val = "5d41402abc4b2a76b9719d911017c592"
        text = f"Start {hash_val} middle {hash_val} end {hash_val}"
        
        redacted, count = temp_redactor.redact(text)
        
        assert count == 3
        tokens = [word for word in redacted.split() if word.startswith("CR_TOKEN_")]
        assert len(set(tokens)) == 1, "All occurrences should use same token"


class TestNestedStructures:
    """Test handling of nested data structures."""
    
    def test_dict_redaction(self, temp_redactor):
        """Test redaction of dictionary structures."""
        data = {
            "file": "test.txt",
            "hash": "5d41402abc4b2a76b9719d911017c592",
            "metadata": {
                "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
            }
        }
        
        redacted, count = temp_redactor.redact_dict(data)
        
        assert count == 2
        assert "5d41402abc4b2a76b9719d911017c592" not in str(redacted)
        assert "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" not in str(redacted)
        assert "CR_TOKEN_" in redacted["hash"]
        assert "CR_TOKEN_" in redacted["metadata"]["sha256"]
    
    def test_dict_restoration(self, temp_redactor):
        """Test restoration of dictionary structures."""
        original = {
            "hash": "5d41402abc4b2a76b9719d911017c592",
            "nested": {
                "sha1": "356a192b7913b04c54574d18c28d46e6395428ab"
            }
        }
        
        redacted, _ = temp_redactor.redact_dict(original)
        restored, _ = temp_redactor.restore_dict(redacted)
        
        assert restored == original
    
    def test_list_redaction(self, temp_redactor):
        """Test redaction of list structures."""
        data = [
            "5d41402abc4b2a76b9719d911017c592",
            {"hash": "356a192b7913b04c54574d18c28d46e6395428ab"},
            "plain text"
        ]
        
        redacted, count = temp_redactor.redact_dict(data)
        
        assert count == 2
        assert isinstance(redacted, list)
        assert len(redacted) == 3
        assert "CR_TOKEN_" in redacted[0]
        assert "CR_TOKEN_" in redacted[1]["hash"]
    
    def test_deeply_nested_structure(self, temp_redactor):
        """Test deeply nested data structures."""
        data = {
            "level1": {
                "level2": {
                    "level3": {
                        "hash": "5d41402abc4b2a76b9719d911017c592"
                    }
                }
            }
        }
        
        redacted, count = temp_redactor.redact_dict(data)
        assert count == 1
        
        restored, _ = temp_redactor.restore_dict(redacted)
        assert restored == data
    
    def test_mixed_types_in_structure(self, temp_redactor):
        """Test structures with mixed types."""
        data = {
            "string": "test",
            "number": 42,
            "float": 3.14,
            "bool": True,
            "none": None,
            "hash": "5d41402abc4b2a76b9719d911017c592",
            "list": [1, 2, "356a192b7913b04c54574d18c28d46e6395428ab"]
        }
        
        redacted, count = temp_redactor.redact_dict(data)
        assert count == 2
        
        # Primitives should be unchanged
        assert redacted["number"] == 42
        assert redacted["float"] == 3.14
        assert redacted["bool"] is True
        assert redacted["none"] is None


class TestPersistence:
    """Test persistent storage functionality."""
    
    def test_persistence_across_instances(self, tmp_path):
        """Test that mappings persist across redactor instances."""
        storage_path = tmp_path / "persist_test.json"
        
        # First instance - create mappings
        redactor1 = SecretRedactor(storage_path)
        text = "Hash: 5d41402abc4b2a76b9719d911017c592"
        redacted1, _ = redactor1.redact(text)
        
        # Second instance - should load saved mappings
        redactor2 = SecretRedactor(storage_path)
        restored, _ = redactor2.restore(redacted1)
        
        assert restored == text
    
    def test_storage_file_format(self, tmp_path):
        """Test that storage file has correct format."""
        storage_path = tmp_path / "format_test.json"
        redactor = SecretRedactor(storage_path)
        
        # Create a mapping
        redactor.redact("Hash: 5d41402abc4b2a76b9719d911017c592")
        
        # Check file format
        assert storage_path.exists()
        with open(storage_path, 'r') as f:
            data = json.load(f)
        
        assert 'version' in data
        assert 'mappings' in data
        assert 'total_mappings' in data
        assert isinstance(data['mappings'], dict)
    
    def test_corrupted_file_recovery(self, tmp_path):
        """Test that corrupted storage file is handled gracefully."""
        storage_path = tmp_path / "corrupted.json"
        
        # Write corrupted JSON
        storage_path.write_text("{ invalid json }")
        
        # Should not crash, but start fresh
        redactor = SecretRedactor(storage_path)
        assert len(redactor.key_to_hash) == 0


class TestGlobalFunctions:
    """Test global convenience functions."""
    
    def test_redact_text_function(self):
        """Test global redact_text function."""
        text = "Hash: 5d41402abc4b2a76b9719d911017c592"
        redacted, count = redact_text(text)
        
        assert count >= 1
        assert "CR_TOKEN_" in redacted
    
    def test_restore_text_function(self):
        """Test global restore_text function."""
        text = "Hash: 5d41402abc4b2a76b9719d911017c592"
        redacted, _ = redact_text(text)
        restored, _ = restore_text(redacted)
        
        assert restored == text
    
    def test_redact_data_function(self):
        """Test global redact_data function."""
        data = {"hash": "5d41402abc4b2a76b9719d911017c592"}
        redacted, count = redact_data(data)
        
        assert count >= 1
        assert "CR_TOKEN_" in redacted["hash"]
    
    def test_restore_data_function(self):
        """Test global restore_data function."""
        data = {"hash": "5d41402abc4b2a76b9719d911017c592"}
        redacted, _ = redact_data(data)
        restored, _ = restore_data(redacted)
        
        assert restored == data


class TestEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_empty_string(self, temp_redactor):
        """Test empty string handling."""
        redacted, count = temp_redactor.redact("")
        assert count == 0
        assert redacted == ""
    
    def test_none_value(self, temp_redactor):
        """Test None value handling."""
        result, count = temp_redactor.redact_dict(None)
        assert count == 0
        assert result is None
    
    def test_empty_dict(self, temp_redactor):
        """Test empty dictionary."""
        redacted, count = temp_redactor.redact_dict({})
        assert count == 0
        assert redacted == {}
    
    def test_empty_list(self, temp_redactor):
        """Test empty list."""
        redacted, count = temp_redactor.redact_dict([])
        assert count == 0
        assert redacted == []
    
    def test_very_long_text(self, temp_redactor):
        """Test handling of very long text with multiple hashes."""
        hashes = [
            "5d41402abc4b2a76b9719d911017c592",
            "356a192b7913b04c54574d18c28d46e6395428ab",
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        ]
        
        # Create long text with many hash occurrences
        text = " ".join(hashes * 100)
        
        redacted, count = temp_redactor.redact(text)
        assert count == 300  # 3 unique hashes * 100 repetitions
        
        restored, _ = temp_redactor.restore(redacted)
        assert restored == text


class TestStatistics:
    """Test statistics and utility functions."""
    
    def test_get_stats(self, temp_redactor):
        """Test statistics retrieval."""
        # Create some mappings
        temp_redactor.redact("A: 5d41402abc4b2a76b9719d911017c592")
        temp_redactor.redact("B: 356a192b7913b04c54574d18c28d46e6395428ab")
        
        stats = temp_redactor.get_stats()
        
        assert 'total_mappings' in stats
        assert 'storage_path' in stats
        assert 'storage_exists' in stats
        assert stats['total_mappings'] == 2
    
    def test_clear_function(self, temp_redactor):
        """Test clearing all mappings."""
        # Create mappings
        temp_redactor.redact("Hash: 5d41402abc4b2a76b9719d911017c592")
        assert len(temp_redactor.key_to_hash) > 0
        
        # Clear
        temp_redactor.clear()
        
        assert len(temp_redactor.key_to_hash) == 0
        assert len(temp_redactor.hash_to_key) == 0
        assert not temp_redactor.storage_path.exists()

