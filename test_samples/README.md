# Test Samples

This directory contains sample files for testing the file redaction system.

## Files

### sample_config.txt
Contains 4 different hash values:
- MD5: `5d41402abc4b2a76b9719d911017c592`
- SHA1: `356a192b7913b04c54574d18c28d46e6395428ab`  
- SHA256: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- MD5: `098f6bcd4621d373cade4e832627b4f6`

## Testing Steps

1. **Preview secrets:**
   ```
   Cursor: "Preview secrets in test_samples directory"
   ```

2. **Hide secrets (dry run):**
   ```
   Cursor: "Hide secrets in test_samples with dry_run=True"
   ```

3. **Actually hide:**
   ```
   Cursor: "Hide secrets in test_samples with dry_run=False"
   ```
   → Check sample_config.txt - hashes are now CR_TOKEN_N

4. **Restore:**
   ```
   Cursor: "Restore secrets in test_samples"
   ```
   → Check sample_config.txt - back to original hashes

## Clean Up

To reset test files to original state:
```bash
git checkout test_samples/
```
