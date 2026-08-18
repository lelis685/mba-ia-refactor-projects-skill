const { db } = require('../database/db');

class CourseModel {
    /**
     * Busca curso por ID e se está ativo.
     */
    static findByIdAndActive(id) {
        return new Promise((resolve, reject) => {
            db.get("SELECT * FROM courses WHERE id = ? AND active = 1", [id], (err, row) => {
                if (err) return reject(err);
                resolve(row);
            });
        });
    }

    /**
     * Obtém todos os cursos.
     */
    static getAll() {
        return new Promise((resolve, reject) => {
            db.all("SELECT * FROM courses", [], (err, rows) => {
                if (err) return reject(err);
                resolve(rows);
            });
        });
    }

    /**
     * Executa uma query única otimizada com LEFT JOIN para o relatório financeiro,
     * eliminando o problema de queries N+1.
     */
    static getFinancialReportData() {
        return new Promise((resolve, reject) => {
            const query = `
                SELECT 
                    c.id AS course_id,
                    c.title AS course_title,
                    u.name AS student_name,
                    p.amount AS payment_amount,
                    p.status AS payment_status
                FROM courses c
                LEFT JOIN enrollments e ON e.course_id = c.id
                LEFT JOIN users u ON u.id = e.user_id
                LEFT JOIN payments p ON p.enrollment_id = e.id
                ORDER BY c.id
            `;
            db.all(query, [], (err, rows) => {
                if (err) return reject(err);
                resolve(rows);
            });
        });
    }
}

module.exports = CourseModel;
