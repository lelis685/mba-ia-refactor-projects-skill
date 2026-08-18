const { db } = require('../database/db');

class AuditLogModel {
    /**
     * Registra uma ação de auditoria.
     */
    static create(action) {
        return new Promise((resolve, reject) => {
            db.run(
                "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))",
                [action],
                function(err) {
                    if (err) return reject(err);
                    resolve({ id: this.lastID, action });
                }
            );
        });
    }
}

module.exports = AuditLogModel;
