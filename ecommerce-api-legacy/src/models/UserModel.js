const db = require('../config/db');

class UserModel {
    static getByEmail(email) {
        return new Promise((resolve, reject) => {
            db.get("SELECT * FROM users WHERE email = ?", [email], (err, row) => {
                if (err) return reject(err);
                resolve(row);
            });
        });
    }

    static create(name, email, pass) {
        return new Promise((resolve, reject) => {
            db.run("INSERT INTO users (name, email, pass) VALUES (?, ?, ?)", [name, email, pass], function(err) {
                if (err) return reject(err);
                resolve({ id: this.lastID, name, email });
            });
        });
    }

    static getById(id) {
        return new Promise((resolve, reject) => {
            db.get("SELECT name, email FROM users WHERE id = ?", [id], (err, row) => {
                if (err) return reject(err);
                resolve(row);
            });
        });
    }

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
