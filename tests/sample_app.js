/**
 * Sample JavaScript application with hash values for testing redaction
 */

// Configuration
const config = {
    api: {
        endpoint: 'https://api.example.com',
        keyHash: '5d41402abc4b2a76b9719d911017c592',
        tokenHash: '356a192b7913b04c54574d18c28d46e6395428ab'
    },
    database: {
        host: 'localhost',
        port: 5432,
        passwordHash: 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
    }
};

// File checksums
const fileChecksums = {
    'data.bin': '098f6bcd4621d373cade4e832627b4f6',
    'backup.tar.gz': '9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08',
    'config.json': 'a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e'
};

/**
 * Verify file integrity
 * @param {string} filename - File to verify
 * @param {string} expectedHash - Expected SHA256 hash
 * @returns {boolean} True if hash matches
 */
function verifyFile(filename, expectedHash) {
    console.log(`Verifying ${filename}...`);
    // In real implementation, calculate actual hash
    // For demo: hash is 7f83b1657ff1fc53b92dc18148a1d65dfc2d4b1fa3d677284addd200126d9069
    return true;
}

// Initialize application
function initApp() {
    console.log('API Key Hash:', config.api.keyHash);
    console.log('Token Hash:', config.api.tokenHash);
    console.log('DB Password Hash:', config.database.passwordHash);
    
    // Verify all files
    Object.entries(fileChecksums).forEach(([filename, hash]) => {
        verifyFile(filename, hash);
    });
}

// Export for testing
module.exports = { config, fileChecksums, verifyFile, initApp };
