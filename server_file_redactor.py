"""FastMCP server for file-based secret redaction.

This server provides tools to automatically redact and restore hash values
in project files, making it safe to share code without exposing sensitive data.
"""

from pathlib import Path
from typing import List, Dict, Any
import logging

from fastmcp import FastMCP
from redactor import redactor, get_redaction_stats

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

APP_NAME = "file-secret-redactor"
APP_DESCRIPTION = "Automatically redact and restore secrets in project files"

app = FastMCP(name=APP_NAME, instructions=APP_DESCRIPTION)

BASE_DIR = Path(__file__).parent


def find_files(directory: str, patterns: List[str]) -> List[Path]:
    """Find files matching patterns in directory.
    
    Args:
        directory: Directory to search
        patterns: List of glob patterns (e.g., ["*.py", "*.js"])
        
    Returns:
        List of matching file paths
    """
    dir_path = Path(directory).resolve()
    if not dir_path.exists():
        return []
    
    matched_files = []
    for pattern in patterns:
        matched_files.extend(dir_path.rglob(pattern))
    
    # Filter out hidden files and common ignore directories
    ignore_dirs = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', '.pytest_cache'}
    
    filtered_files = []
    for file_path in matched_files:
        # Skip if any parent directory is in ignore list
        if any(part in ignore_dirs for part in file_path.parts):
            continue
        if file_path.is_file():
            filtered_files.append(file_path)
    
    return filtered_files


@app.tool()
def hide_secrets_in_project(
    directory: str = ".",
    file_patterns: List[str] = None,
    dry_run: bool = True
) -> Dict[str, Any]:
    """Hide hash values in project files by replacing them with CR_TOKEN placeholders.
    
    Scans project files and replaces MD5/SHA1/SHA256 hashes with safe CR_TOKEN_N tokens.
    Original values are stored in .temp_secrets.json for later restoration.
    
    Args:
        directory: Directory to scan (default: current directory)
        file_patterns: List of file patterns to include (default: ["*.py", "*.js", "*.md", "*.txt"])
        dry_run: If True, preview changes without modifying files (default: True)
        
    Returns:
        Summary of files scanned and secrets found/hidden
        
    Example:
        User: "Hide all secrets in this project"
        Result: Hashes replaced with CR_TOKEN_0, CR_TOKEN_1, etc.
    """
    if file_patterns is None:
        file_patterns = ["*.py", "*.js", "*.ts", "*.md", "*.txt", "*.json", "*.yaml", "*.yml", "*.c", "*.cpp", "*.h"]
    
    dir_path = Path(directory).resolve()
    if not dir_path.exists():
        return {
            "error": f"Directory not found: {directory}",
            "success": False
        }
    
    files = find_files(directory, file_patterns)
    
    results = {
        "directory": str(dir_path),
        "files_scanned": 0,
        "files_modified": 0,
        "total_secrets_hidden": 0,
        "dry_run": dry_run,
        "files": []
    }
    
    for file_path in files:
        try:
            # Read file content
            content = file_path.read_text(encoding='utf-8')
            
            # Redact secrets
            redacted_content, count = redactor.redact(content)
            
            results["files_scanned"] += 1
            
            if count > 0:
                file_result = {
                    "path": str(file_path.relative_to(dir_path)),
                    "secrets_found": count,
                    "modified": False
                }
                
                if not dry_run:
                    # Write redacted content back
                    file_path.write_text(redacted_content, encoding='utf-8')
                    file_result["modified"] = True
                    results["files_modified"] += 1
                
                results["files"].append(file_result)
                results["total_secrets_hidden"] += count
                
        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
            results["files"].append({
                "path": str(file_path.relative_to(dir_path)),
                "error": str(e)
            })
    
    # Add storage stats
    stats = get_redaction_stats()
    results["storage"] = {
        "total_mappings": stats["total_mappings"],
        "storage_file": stats["storage_path"]
    }
    
    results["success"] = True
    
    if dry_run:
        results["note"] = "DRY RUN: No files were modified. Set dry_run=False to apply changes."
    
    return results


@app.tool()
def restore_secrets_in_project(
    directory: str = ".",
    file_patterns: List[str] = None
) -> Dict[str, Any]:
    """Restore original hash values in project files from CR_TOKEN placeholders.
    
    Scans project files and replaces CR_TOKEN_N placeholders with original hash values
    using mappings stored in .temp_secrets.json.
    
    Args:
        directory: Directory to scan (default: current directory)
        file_patterns: List of file patterns to include (default: ["*.py", "*.js", "*.md", "*.txt"])
        
    Returns:
        Summary of files scanned and secrets restored
        
    Example:
        User: "Restore all secrets in this project"
        Result: CR_TOKEN_0, CR_TOKEN_1, etc. replaced with original hashes
    """
    if file_patterns is None:
        file_patterns = ["*.py", "*.js", "*.ts", "*.md", "*.txt", "*.json", "*.yaml", "*.yml", "*.c", "*.cpp", "*.h"]
    
    dir_path = Path(directory).resolve()
    if not dir_path.exists():
        return {
            "error": f"Directory not found: {directory}",
            "success": False
        }
    
    files = find_files(directory, file_patterns)
    
    results = {
        "directory": str(dir_path),
        "files_scanned": 0,
        "files_modified": 0,
        "total_secrets_restored": 0,
        "files": []
    }
    
    for file_path in files:
        try:
            # Read file content
            content = file_path.read_text(encoding='utf-8')
            
            # Restore secrets
            restored_content, count = redactor.restore(content)
            
            results["files_scanned"] += 1
            
            if count > 0:
                # Write restored content back
                file_path.write_text(restored_content, encoding='utf-8')
                
                results["files"].append({
                    "path": str(file_path.relative_to(dir_path)),
                    "secrets_restored": count,
                    "modified": True
                })
                
                results["files_modified"] += 1
                results["total_secrets_restored"] += count
                
        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
            results["files"].append({
                "path": str(file_path.relative_to(dir_path)),
                "error": str(e)
            })
    
    results["success"] = True
    
    return results


@app.tool()
def preview_secrets_in_file(file_path: str) -> Dict[str, Any]:
    """Preview hash values that would be redacted in a specific file.
    
    Shows what secrets are detected without modifying the file.
    
    Args:
        file_path: Path to the file to preview
        
    Returns:
        List of secrets found with their locations
        
    Example:
        User: "Show me what secrets are in config.py"
        Result: List of hashes found with line numbers
    """
    path = Path(file_path).resolve()
    
    if not path.exists():
        return {
            "error": f"File not found: {file_path}",
            "success": False
        }
    
    if not path.is_file():
        return {
            "error": f"Not a file: {file_path}",
            "success": False
        }
    
    try:
        content = path.read_text(encoding='utf-8')
        lines = content.split('\n')
        
        secrets_found = []
        
        # Check each line for secrets
        for line_num, line in enumerate(lines, start=1):
            redacted_line, count = redactor.redact(line)
            if count > 0:
                secrets_found.append({
                    "line": line_num,
                    "original": line.strip(),
                    "redacted": redacted_line.strip(),
                    "secrets_count": count
                })
        
        return {
            "file": str(path),
            "total_lines": len(lines),
            "lines_with_secrets": len(secrets_found),
            "total_secrets": sum(s["secrets_count"] for s in secrets_found),
            "secrets": secrets_found,
            "success": True
        }
        
    except Exception as e:
        return {
            "error": str(e),
            "success": False
        }


@app.tool()
def preview_secrets_in_project(
    directory: str = ".",
    file_patterns: List[str] = None,
    max_files: int = 50
) -> Dict[str, Any]:
    """Preview all hash values in project without modifying files.
    
    Scans project and shows summary of secrets that would be redacted.
    
    Args:
        directory: Directory to scan (default: current directory)
        file_patterns: List of file patterns to include
        max_files: Maximum number of files to show in detail (default: 50)
        
    Returns:
        Summary of secrets found across all files
        
    Example:
        User: "What secrets are in this project?"
        Result: Summary by file
    """
    if file_patterns is None:
        file_patterns = ["*.py", "*.js", "*.ts", "*.md", "*.txt", "*.json", "*.yaml", "*.yml", "*.c", "*.cpp", "*.h"]
    
    dir_path = Path(directory).resolve()
    if not dir_path.exists():
        return {
            "error": f"Directory not found: {directory}",
            "success": False
        }
    
    files = find_files(directory, file_patterns)
    
    results = {
        "directory": str(dir_path),
        "files_scanned": 0,
        "files_with_secrets": 0,
        "total_secrets": 0,
        "files": []
    }
    
    for file_path in files[:max_files]:  # Limit for performance
        try:
            content = file_path.read_text(encoding='utf-8')
            _, count = redactor.redact(content)
            
            results["files_scanned"] += 1
            
            if count > 0:
                results["files_with_secrets"] += 1
                results["total_secrets"] += count
                results["files"].append({
                    "path": str(file_path.relative_to(dir_path)),
                    "secrets_count": count
                })
                
        except Exception as e:
            logger.error(f"Error scanning {file_path}: {e}")
    
    if len(files) > max_files:
        results["note"] = f"Showing first {max_files} files. Total files found: {len(files)}"
    
    results["success"] = True
    
    return results


@app.tool()
def get_redaction_status() -> Dict[str, Any]:
    """Get current redaction system status and statistics.
    
    Returns:
        Current status including total mappings stored
        
    Example:
        User: "What's the redaction status?"
        Result: Statistics about stored mappings
    """
    stats = get_redaction_stats()
    
    return {
        "total_mappings": stats["total_mappings"],
        "storage_file": stats["storage_path"],
        "storage_exists": stats["storage_exists"],
        "description": "Each mapping represents a unique hash value that has been redacted",
        "success": True
    }


@app.tool()
def clear_redaction_mappings(confirm: bool = False) -> Dict[str, Any]:
    """Clear all stored redaction mappings.
    
    WARNING: This will delete all CR_TOKEN mappings. 
    You won't be able to restore secrets after this!
    
    Args:
        confirm: Must be True to actually clear mappings (safety check)
        
    Returns:
        Result of clearing operation
        
    Example:
        User: "Clear all redaction mappings"
        Note: Requires confirm=True to actually execute
    """
    if not confirm:
        return {
            "error": "Safety check: Set confirm=True to clear mappings",
            "warning": "This action cannot be undone!",
            "success": False
        }
    
    try:
        redactor.clear()
        return {
            "message": "All redaction mappings cleared",
            "success": True,
            "warning": "You can no longer restore previously redacted secrets"
        }
    except Exception as e:
        return {
            "error": str(e),
            "success": False
        }


if __name__ == "__main__":
    print("""
╔═══════════════════════════════════════════════════════════════╗
║  File Secret Redactor - MCP Server                            ║
║  Automatically hide and restore secrets in project files      ║
╚═══════════════════════════════════════════════════════════════╝

Available Tools:

1. hide_secrets_in_project(directory, file_patterns, dry_run)
   → Hide hash values in project files
   → Example: "Hide all secrets in this project"

2. restore_secrets_in_project(directory, file_patterns)
   → Restore original hash values
   → Example: "Restore all secrets"

3. preview_secrets_in_file(file_path)
   → Preview secrets in a specific file
   → Example: "What secrets are in config.py?"

4. preview_secrets_in_project(directory, file_patterns)
   → Preview all secrets in project
   → Example: "Show me all secrets in this project"

5. get_redaction_status()
   → Get current redaction statistics
   → Example: "What's the redaction status?"

6. clear_redaction_mappings(confirm)
   → Clear all mappings (WARNING: cannot undo!)
   → Example: "Clear redaction mappings" (requires confirm=True)

Usage in Cursor:
  - "Hide secrets in my Python files"
  - "Preview secrets in ./src directory"
  - "Restore all secrets"
  - "What's the redaction status?"

Starting MCP server...
    """)
    
    app.run()
