const crypto = require('crypto');

/**
 * Gera um hash de senha robusto e salgado usando algoritmo padrão PBKDF2 nativo do Node.js.
 * @param {string} password - Senha em texto plano.
 * @returns {string} Hash hexadecimal de 128 caracteres.
 */
function hashPassword(password) {
    const salt = 'super_secret_lms_salt_98765';
    const iterations = 100000;
    const keylen = 64;
    const digest = 'sha512';
    
    const key = crypto.pbkdf2Sync(password, salt, iterations, keylen, digest);
    return key.toString('hex');
}

module.exports = { hashPassword };
