const sqlite3 = require('sqlite3').verbose();

const db = new sqlite3.Database(':memory:');

db.serialize(() => {
    // Enable Foreign Keys for Referencial Integrity and Cascade Deletes
    db.run("PRAGMA foreign_keys = ON;");
    
    db.run(`CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        name TEXT, 
        email TEXT UNIQUE, 
        pass TEXT
    )`);
    
    db.run(`CREATE TABLE courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        title TEXT, 
        price REAL, 
        active INTEGER
    )`);
    
    db.run(`CREATE TABLE enrollments (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        user_id INTEGER, 
        course_id INTEGER,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
    )`);
    
    db.run(`CREATE TABLE payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        enrollment_id INTEGER, 
        amount REAL, 
        status TEXT,
        FOREIGN KEY (enrollment_id) REFERENCES enrollments(id) ON DELETE CASCADE
    )`);
    
    db.run(`CREATE TABLE audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        action TEXT, 
        created_at DATETIME
    )`);
    
    // Seed original data
    db.run("INSERT INTO users (name, email, pass) VALUES ('Leonan', 'leonan@fullcycle.com.br', '123')");
    db.run("INSERT INTO courses (title, price, active) VALUES ('Clean Architecture', 997.00, 1), ('Docker', 497.00, 1)");
    db.run("INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)");
    db.run("INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997.00, 'PAID')");
});

module.exports = db;
