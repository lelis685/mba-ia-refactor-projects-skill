const { db } = require('../database/db');

class PaymentModel {
    /**
     * Cria um novo registro de pagamento.
     */
    static create({ enrollmentId, amount, status }) {
        return new Promise((resolve, reject) => {
            db.run(
                "INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)",
                [enrollmentId, amount, status],
                function(err) {
                    if (err) return reject(err);
                    resolve({ id: this.lastID, enrollmentId, amount, status });
                }
            );
        });
    }
}

module.exports = PaymentModel;
