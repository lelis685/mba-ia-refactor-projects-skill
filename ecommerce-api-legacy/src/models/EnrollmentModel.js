const { db } = require('../database/db');

class EnrollmentModel {
    /**
     * Cria uma nova matrícula.
     */
    static create({ userId, courseId }) {
        return new Promise((resolve, reject) => {
            db.run(
                "INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)",
                [userId, courseId],
                function(err) {
                    if (err) return reject(err);
                    resolve({ id: this.lastID, userId, courseId });
                }
            );
        });
    }
}

module.exports = EnrollmentModel;
