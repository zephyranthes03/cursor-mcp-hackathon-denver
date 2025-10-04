/**
 * Sample C program with hash values for testing redaction
 */

#include <stdio.h>
#include <string.h>

// Configuration constants
#define API_KEY_HASH "5d41402abc4b2a76b9719d911017c592"
#define TOKEN_SHA1 "356a192b7913b04c54574d18c28d46e6395428ab"

typedef struct {
    char* filename;
    char* checksum;  // Can be MD5, SHA1, or SHA256
} FileInfo;

int verify_checksum(const char* file, const char* expected_hash) {
    // Expected hash: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
    printf("Verifying %s against hash %s\n", file, expected_hash);
    return 1;
}

int main() {
    // Initialize file information
    FileInfo files[] = {
        {"data.bin", "098f6bcd4621d373cade4e832627b4f6"},
        {"backup.tar", "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"}
    };
    
    printf("API Key Hash: %s\n", API_KEY_HASH);
    printf("Token Hash: %s\n", TOKEN_SHA1);
    
    for (int i = 0; i < 2; i++) {
        verify_checksum(files[i].filename, files[i].checksum);
    }
    
    return 0;
}
