const db = require('../config/db');

class CourseModel {
    static getActiveById(id) {
        return new Promise((resolve, reject) => {
            db.get("SELECT * FROM courses WHERE id = ? AND active = 1", [id], (err, row) => {
                if (err) return reject(err);
                resolve(row);
            });
        });
    }

    static getAll() {
        return new Promise((resolve, reject) => {
            db.all("SELECT * FROM courses", [], (err, rows) => {
                if (err) return reject(err);
                resolve(rows);
            });
        });
    }

    static getFinancialReport() {
        return new Promise((resolve, reject) => {
            const query = `
                SELECT 
                    c.id AS course_id,
                    c.title AS course_title,
                    e.id AS enrollment_id,
                    u.name AS student_name,
                    p.amount AS payment_amount,
                    p.status AS payment_status
                FROM courses c
                LEFT JOIN enrollments e ON e.course_id = c.id
                LEFT JOIN users u ON u.id = e.user_id
                LEFT JOIN payments p ON p.enrollment_id = e.id
                ORDER BY c.id, e.id
            `;
            db.all(query, [], (err, rows) => {
                if (err) return reject(err);
                
                const coursesMap = {};
                for (const row of rows) {
                    if (!coursesMap[row.course_id]) {
                        coursesMap[row.course_id] = {
                            course: row.course_title,
                            revenue: 0,
                            students: []
                        };
                    }
                    
                    if (row.enrollment_id !== null) {
                        const paidAmount = row.payment_amount !== null ? row.payment_amount : 0;
                        if (row.payment_status === 'PAID') {
                            coursesMap[row.course_id].revenue += paidAmount;
                        }
                        
                        coursesMap[row.course_id].students.push({
                            student: row.student_name || 'Unknown',
                            paid: paidAmount
                        });
                    }
                }
                
                resolve(Object.values(coursesMap));
            });
        });
    }
}

module.exports = CourseModel;
