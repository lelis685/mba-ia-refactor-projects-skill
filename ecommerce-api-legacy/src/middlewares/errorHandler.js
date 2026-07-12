/**
 * Centralized Express Error Handling Middleware.
 */
function errorHandler(err, req, res, next) {
    console.error(`[ERROR_HANDLER] Unhandled error:`, err.stack || err);
    
    res.status(500).json({
        error: "Internal Server Error",
        message: process.env.NODE_ENV === 'production' ? "Ocorreu um erro interno." : err.message
    });
}

module.exports = errorHandler;
