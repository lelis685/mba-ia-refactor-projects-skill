/**
 * Middleware centralizado de tratamento de exceções para o Express.
 */
function errorHandler(err, req, res, next) {
    console.error(`[Error Handler] Erro capturado na requisição ${req.method} ${req.url}:`);
    console.error(err.stack || err);
    
    if (res.headersSent) {
        return next(err);
    }
    
    res.status(500).json({ error: "Erro interno no servidor" });
}

module.exports = errorHandler;
