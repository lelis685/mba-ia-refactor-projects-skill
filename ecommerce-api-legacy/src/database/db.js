const sqlite3 = require('sqlite3').verbose();

const db = new sqlite3.Database(':memory:');

// Ativar as restrições de Foreign Key para garantir a integridade referencial
db.run("PRAGMA foreign_keys = ON;");

function initDb() {
    return new Promise((resolve, reject) => {
        db.serialize(() => {
            try {
                db.run("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT)");
                db.run("CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)");
                db.run("CREATE TABLE enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER, FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE, FOREIGN KEY(course_id) REFERENCES courses(id) ON DELETE CASCADE)");
                db.run("CREATE TABLE payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT, FOREIGN KEY(enrollment_id) REFERENCES enrollments(id) ON DELETE CASCADE)");
                db.run("CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)");
                
                db.run("INSERT INTO users (name, email, pass) VALUES ('Leonan', 'leonan@fullcycle.com.br', '123')");
                db.run("INSERT INTO courses (title, price, active) VALUES ('Clean Architecture', 997.00, 1), ('Docker', 497.00, 1)");
                db.run("INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)");
                db.run("INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997.00, 'PAID')", (err) => {
                    if (err) reject(err);
                    else resolve();
                });
            } catch (err) {
                reject(err);
            }
        });
    });
}

function beginTransaction() {
    return new Promise((resolve, reject) => {
        db.run("BEGIN TRANSACTION", (err) => {
            if (err) reject(err);
            else resolve();
        });
    });
}

function commitTransaction() {
    return new Promise((resolve, reject) => {
        db.run("COMMIT", (err) => {
            if (err) reject(err);
            else resolve();
        });
    });
}

function rollbackTransaction() {
    return new Promise((resolve, reject) => {
        db.run("ROLLBACK", (err) => {
            if (err) reject(err);
            else resolve();
        });
    });
}

module.exports = {
    db,
    initDb,
    beginTransaction,
    commitTransaction,
    rollbackTransaction
};
