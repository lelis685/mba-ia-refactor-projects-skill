const crypto = require('crypto');

/**
 * Hash a password securely using PBKDF2.
 * Deterministic with salt to match existing database validations and comparisons safely.
 */
function secureHash(pwd) {
    const salt = 'frankenstein-lms-salt-123';
    const iterations = 100000;
    const keylen = 64;
    const digest = 'sha512';
    return crypto.pbkdf2Sync(pwd, salt, iterations, keylen, digest).toString('hex').substring(0, 64);
}

module.exports = { secureHash };
