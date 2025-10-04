"""Demo: Hash Redaction System

This demo shows how the redaction system works in practice.
Run this file to see examples of:
1. Basic text redaction
2. Nested data structure handling
3. Bidirectional restoration
4. Persistent mappings across sessions
"""

from redactor import (
    redact_text, 
    restore_text,
    redact_data, 
    restore_data,
    get_redaction_stats,
    redactor
)


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60 + "\n")


def demo_basic_text():
    """Demo 1: Basic text redaction."""
    print_section("Demo 1: Basic Text Redaction")
    
    examples = [
        "File MD5: 5d41402abc4b2a76b9719d911017c592",
        "Commit SHA1: 356a192b7913b04c54574d18c28d46e6395428ab",
        "Checksum SHA256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    ]
    
    for i, text in enumerate(examples, 1):
        print(f"Example {i}:")
        print(f"  Original: {text}")
        
        redacted, count = redact_text(text)
        print(f"  Redacted: {redacted}")
        print(f"  Count: {count} hash(es) replaced\n")


def demo_restoration():
    """Demo 2: Bidirectional restoration."""
    print_section("Demo 2: Bidirectional Restoration")
    
    original = "Password hash: 5d41402abc4b2a76b9719d911017c592"
    print(f"1. Original text:")
    print(f"   {original}\n")
    
    # Redact
    redacted, r_count = redact_text(original)
    print(f"2. After redaction ({r_count} replaced):")
    print(f"   {redacted}\n")
    
    # Restore
    restored, s_count = restore_text(redacted)
    print(f"3. After restoration ({s_count} restored):")
    print(f"   {restored}\n")
    
    # Verify
    match = original == restored
    print(f"4. Verification: {'✓ PASS' if match else '✗ FAIL'}")
    print(f"   Original matches restored: {match}")


def demo_idempotency():
    """Demo 3: Same hash gets same token (idempotent)."""
    print_section("Demo 3: Idempotent Mapping")
    
    hash_value = "5d41402abc4b2a76b9719d911017c592"
    
    texts = [
        f"First occurrence: {hash_value}",
        f"Second occurrence: {hash_value}",
        f"Third occurrence: {hash_value}",
    ]
    
    print(f"Testing with hash: {hash_value}\n")
    
    tokens = []
    for i, text in enumerate(texts, 1):
        redacted, _ = redact_text(text)
        # Extract the token
        token = redacted.split(": ")[1]
        tokens.append(token)
        print(f"{i}. {redacted}")
    
    print(f"\n✓ All occurrences map to same token: {len(set(tokens)) == 1}")
    print(f"  Token used: {tokens[0]}")


def demo_nested_structures():
    """Demo 4: Nested data structure handling."""
    print_section("Demo 4: Nested Data Structures")
    
    data = {
        "user": "john_doe",
        "files": [
            {
                "name": "document.pdf",
                "md5": "5d41402abc4b2a76b9719d911017c592",
                "sha1": "356a192b7913b04c54574d18c28d46e6395428ab",
            },
            {
                "name": "image.png",
                "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
            }
        ],
        "metadata": {
            "checksum": "5d41402abc4b2a76b9719d911017c592",  # Same as first MD5
            "description": "Important files"
        }
    }
    
    print("Original data structure:")
    print_dict(data)
    
    # Redact
    redacted, count = redact_data(data)
    print(f"\nRedacted data ({count} hash(es) replaced):")
    print_dict(redacted)
    
    # Restore
    restored, r_count = restore_data(redacted)
    print(f"\nRestored data ({r_count} hash(es) restored):")
    print_dict(restored)
    
    # Verify
    print(f"\n✓ Data integrity maintained: {data == restored}")


def demo_multiple_sessions():
    """Demo 5: Persistence across sessions."""
    print_section("Demo 5: Persistent Mappings")
    
    hash1 = "5d41402abc4b2a76b9719d911017c592"
    hash2 = "356a192b7913b04c54574d18c28d46e6395428ab"
    
    print("Step 1: Redact some hashes")
    text1 = f"Hash A: {hash1}"
    redacted1, _ = redact_text(text1)
    print(f"  {text1}")
    print(f"  → {redacted1}")
    
    text2 = f"Hash B: {hash2}"
    redacted2, _ = redact_text(text2)
    print(f"  {text2}")
    print(f"  → {redacted2}\n")
    
    # Show stats
    stats = get_redaction_stats()
    print("Step 2: Current mappings stored")
    print(f"  Total mappings: {stats['total_mappings']}")
    print(f"  Storage file: {stats['storage_path']}")
    print(f"  File exists: {stats['storage_exists']}\n")
    
    print("Step 3: These mappings persist across:")
    print("  • Script restarts")
    print("  • Python process restarts")
    print("  • System reboots")
    print("\n  Try running this demo again - same hashes will get same tokens!")


def demo_security_workflow():
    """Demo 6: Real-world security workflow."""
    print_section("Demo 6: Security Workflow Example")
    
    print("Scenario: Sending config to external API\n")
    
    # Original config with sensitive hashes
    config = {
        "api_endpoint": "https://api.example.com",
        "auth": {
            "api_key_hash": "5d41402abc4b2a76b9719d911017c592",
            "user_token_hash": "356a192b7913b04c54574d18c28d46e6395428ab"
        },
        "settings": {
            "timeout": 30,
            "retry": 3
        }
    }
    
    print("1. Original config (contains sensitive hashes):")
    print_dict(config)
    
    # Redact before sending
    safe_config, r_count = redact_data(config)
    print(f"\n2. Safe config for external API ({r_count} hashes protected):")
    print_dict(safe_config)
    print("\n   → This version is safe to log/transmit")
    
    # Simulate API response
    api_response = {
        "status": "success",
        "validated_hash": "CR_TOKEN_0",  # API echoes back the token
        "message": "Configuration validated"
    }
    
    print("\n3. API response (contains tokens):")
    print_dict(api_response)
    
    # Restore in response handler
    restored_response, s_count = restore_data(api_response)
    print(f"\n4. Restored response ({s_count} tokens converted back):")
    print_dict(restored_response)
    print("\n   → Original values restored for internal use")


def print_dict(d: dict, indent: int = 0):
    """Pretty print a dictionary."""
    for key, value in d.items():
        if isinstance(value, dict):
            print("  " * indent + f"{key}:")
            print_dict(value, indent + 1)
        elif isinstance(value, list):
            print("  " * indent + f"{key}:")
            for i, item in enumerate(value):
                if isinstance(item, dict):
                    print("  " * (indent + 1) + f"[{i}]:")
                    print_dict(item, indent + 2)
                else:
                    print("  " * (indent + 1) + f"[{i}]: {item}")
        else:
            print("  " * indent + f"{key}: {value}")


def main():
    """Run all demos."""
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 10 + "HASH REDACTION SYSTEM DEMO" + " " * 22 + "║")
    print("╚" + "═" * 58 + "╝")
    
    demos = [
        ("Basic Text", demo_basic_text),
        ("Restoration", demo_restoration),
        ("Idempotency", demo_idempotency),
        ("Nested Data", demo_nested_structures),
        ("Persistence", demo_multiple_sessions),
        ("Security Workflow", demo_security_workflow),
    ]
    
    try:
        for name, demo_func in demos:
            demo_func()
        
        # Final stats
        print_section("Final Statistics")
        stats = get_redaction_stats()
        print(f"Total unique hashes redacted: {stats['total_mappings']}")
        print(f"Storage location: {stats['storage_path']}")
        print(f"\n✓ Demo completed successfully!")
        print("\nNote: Mappings are saved to .temp_secrets.json (gitignored)")
        print("      Run 'python -c \"from redactor import redactor; redactor.clear()\"' to reset\n")
        
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
    except Exception as e:
        print(f"\n\n✗ Error during demo: {e}")
        raise


if __name__ == "__main__":
    main()

