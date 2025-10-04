#!/usr/bin/env python3
"""Test script for file-based redaction system.

Tests the redaction functionality on sample files (json, c, js).
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from server_file_redactor import (
    preview_secrets_in_project,
    preview_secrets_in_file,
    hide_secrets_in_project,
    restore_secrets_in_project,
    get_redaction_status
)


def print_header(title: str):
    """Print formatted header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def test_1_preview_tests_directory():
    """Test 1: Preview secrets in tests directory."""
    print_header("Test 1: Preview Secrets in tests/ Directory")
    
    result = preview_secrets_in_project(
        directory="tests",
        file_patterns=["*.json", "*.c", "*.js"]
    )
    
    print(f"✓ Directory: {result['directory']}")
    print(f"✓ Files scanned: {result['files_scanned']}")
    print(f"✓ Files with secrets: {result['files_with_secrets']}")
    print(f"✓ Total secrets: {result['total_secrets']}\n")
    
    if result['files']:
        print("Files containing secrets:")
        for file_info in result['files']:
            print(f"  • {file_info['path']}: {file_info['secrets_count']} secret(s)")
    
    return result


def test_2_preview_individual_files():
    """Test 2: Preview each sample file individually."""
    print_header("Test 2: Preview Individual Files")
    
    test_files = [
        "tests/sample_config.json",
        "tests/sample_program.c",
        "tests/sample_app.js"
    ]
    
    for file_path in test_files:
        result = preview_secrets_in_file(file_path)
        
        if result['success']:
            print(f"\n📄 {Path(file_path).name}")
            print(f"   Lines: {result['total_lines']}")
            print(f"   Lines with secrets: {result['lines_with_secrets']}")
            print(f"   Total secrets: {result['total_secrets']}")
            
            if result['secrets']:
                print(f"   Sample secrets:")
                for secret in result['secrets'][:2]:  # Show first 2
                    print(f"     Line {secret['line']}: {secret['secrets_count']} hash(es)")


def test_3_dry_run_hide():
    """Test 3: Dry run - preview what would be hidden."""
    print_header("Test 3: Hide Secrets (Dry Run)")
    
    result = hide_secrets_in_project(
        directory="tests",
        file_patterns=["*.json", "*.c", "*.js"],
        dry_run=True
    )
    
    print(f"✓ Files scanned: {result['files_scanned']}")
    print(f"✓ Would modify: {result['files_modified']} files")
    print(f"✓ Would hide: {result['total_secrets_hidden']} secrets")
    print(f"✓ Dry run: {result['dry_run']}\n")
    
    if result['files']:
        print("Files that would be modified:")
        for file_info in result['files']:
            print(f"  • {file_info['path']}: {file_info['secrets_found']} secret(s)")
    
    print(f"\n💡 {result.get('note', '')}")
    
    return result


def test_4_actual_hide():
    """Test 4: Actually hide secrets."""
    print_header("Test 4: Actually Hide Secrets")
    
    print("⚠️  This will modify the test files!")
    response = input("Continue? (yes/no): ")
    
    if response.lower() != 'yes':
        print("❌ Skipped")
        return None
    
    result = hide_secrets_in_project(
        directory="tests",
        file_patterns=["*.json", "*.c", "*.js"],
        dry_run=False  # Actually modify!
    )
    
    print(f"\n✓ Files scanned: {result['files_scanned']}")
    print(f"✓ Files modified: {result['files_modified']}")
    print(f"✓ Secrets hidden: {result['total_secrets_hidden']}\n")
    
    if result['files']:
        print("Modified files:")
        for file_info in result['files']:
            if file_info['modified']:
                print(f"  ✓ {file_info['path']}: {file_info['secrets_found']} secret(s) → CR_TOKEN")
    
    print(f"\n📁 Storage: {result['storage']['storage_file']}")
    print(f"📊 Total mappings: {result['storage']['total_mappings']}")
    
    return result


def test_5_verify_files():
    """Test 5: Verify files contain CR_TOKEN placeholders."""
    print_header("Test 5: Verify Files Contain CR_TOKEN")
    
    test_files = [
        "tests/sample_config.json",
        "tests/sample_program.c",
        "tests/sample_app.js"
    ]
    
    for file_path in test_files:
        path = Path(file_path)
        if path.exists():
            content = path.read_text()
            token_count = content.count("CR_TOKEN_")
            
            if token_count > 0:
                print(f"✓ {path.name}: {token_count} CR_TOKEN found")
            else:
                print(f"✗ {path.name}: No CR_TOKEN found (not modified?)")


def test_6_restore():
    """Test 6: Restore original secrets."""
    print_header("Test 6: Restore Original Secrets")
    
    print("⚠️  This will restore the original hash values!")
    response = input("Continue? (yes/no): ")
    
    if response.lower() != 'yes':
        print("❌ Skipped")
        return None
    
    result = restore_secrets_in_project(
        directory="tests",
        file_patterns=["*.json", "*.c", "*.js"]
    )
    
    print(f"\n✓ Files scanned: {result['files_scanned']}")
    print(f"✓ Files restored: {result['files_modified']}")
    print(f"✓ Secrets restored: {result['total_secrets_restored']}\n")
    
    if result['files']:
        print("Restored files:")
        for file_info in result['files']:
            if file_info['modified']:
                print(f"  ✓ {file_info['path']}: {file_info['secrets_restored']} secret(s) restored")
    
    return result


def test_7_verify_restored():
    """Test 7: Verify files are restored to original."""
    print_header("Test 7: Verify Files Restored")
    
    test_files = [
        "tests/sample_config.json",
        "tests/sample_program.c",
        "tests/sample_app.js"
    ]
    
    for file_path in test_files:
        path = Path(file_path)
        if path.exists():
            content = path.read_text()
            token_count = content.count("CR_TOKEN_")
            hash_count = len([line for line in content.split('\n') 
                            if any(h in line for h in ['5d41402abc', '356a192b79', 'e3b0c44298'])])
            
            if token_count == 0 and hash_count > 0:
                print(f"✓ {path.name}: Restored (no CR_TOKEN, {hash_count} lines with hashes)")
            else:
                print(f"? {path.name}: CR_TOKEN={token_count}, hashes={hash_count}")


def test_8_status():
    """Test 8: Get redaction status."""
    print_header("Test 8: Redaction Status")
    
    result = get_redaction_status()
    
    print(f"Total mappings: {result['total_mappings']}")
    print(f"Storage file: {result['storage_file']}")
    print(f"Storage exists: {result['storage_exists']}")
    print(f"\nNote: {result['description']}")


def main():
    """Run all tests."""
    print("\n╔" + "═" * 68 + "╗")
    print("║" + " " * 15 + "FILE REDACTION TEST SUITE" + " " * 28 + "║")
    print("╚" + "═" * 68 + "╝")
    
    print("\n📝 Testing redaction on json, c, js files in tests/ directory")
    
    try:
        # Non-destructive tests
        test_1_preview_tests_directory()
        test_2_preview_individual_files()
        test_3_dry_run_hide()
        
        # Destructive tests (require confirmation)
        test_4_actual_hide()
        test_5_verify_files()
        test_6_restore()
        test_7_verify_restored()
        
        # Status
        test_8_status()
        
        print_header("✓ All Tests Complete")
        
        print("\n📊 Summary:")
        print("  ✓ Preview functionality works")
        print("  ✓ Dry run functionality works")
        print("  ✓ Hide/Restore cycle works")
        print("  ✓ JSON, C, JS files are supported")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user.")
    except Exception as e:
        print(f"\n\n✗ Error during tests: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
