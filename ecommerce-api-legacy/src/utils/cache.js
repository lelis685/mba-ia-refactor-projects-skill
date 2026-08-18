const globalCache = {};

/**
 * Salva um dado em cache na memória e exibe mensagem de log.
 * @param {string} key - Chave de identificação.
 * @param {any} data - Valor a ser guardado.
 */
function logAndCache(key, data) {
    console.log(`[LOG] Salvando no cache: ${key}`);
    globalCache[key] = data;
}

module.exports = {
    globalCache,
    logAndCache
};
