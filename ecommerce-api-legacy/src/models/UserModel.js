const { db } = require('../database/db');

class UserModel {
    /**
     * Busca usuário pelo e-mail (usando prepared statements seguros).
     */
    static findByEmail(email) {
        return new Promise((resolve, reject) => {
            db.get("SELECT * FROM users WHERE email = ?", [email], (err, row) => {
                if (err) return reject(err);
                resolve(row);
            });
        });
    }

    /**
     * Busca usuário pelo ID.
     */
    static findById(id) {
        return new Promise((resolve, reject) => {
            db.get("SELECT * FROM users WHERE id = ?", [id], (err, row) => {
                if (err) return reject(err);
                resolve(row);
            });
        });
    }

    /**
     * Cria um novo usuário.
     */
    static create({ name, email, password }) {
        return new Promise((resolve, reject) => {
            db.run(
                "INSERT INTO users (name, email, pass) VALUES (?, ?, ?)",
                [name, email, password],
                function(err) {
                    if (err) return reject(err);
                    resolve({ id: this.lastID, name, email });
                }
            );
        });
    }

    /**
     * Remove um usuário (e por conta de ON DELETE CASCADE, suas matrículas e pagamentos associados).
     */
    static delete(id) {
        return new Promise((resolve, reject) => {
            db.run("DELETE FROM users WHERE id = ?", [id], function(err) {
                if (err) return reject(err);
                resolve(this.changes);
            });
        });
    }
}

module.exports = UserModel;
