const CourseModel = require('../models/CourseModel');

class AdminController {
    static async getFinancialReport(req, res, next) {
        try {
            const rows = await CourseModel.getFinancialReport();
            
            const reportMap = {};

            for (const row of rows) {
                if (!reportMap[row.course_id]) {
                    reportMap[row.course_id] = {
                        course: row.course_title,
                        revenue: 0,
                        students: []
                    };
                }
                
                if (row.enrollment_id !== null) {
                    const studentName = row.student_name !== null ? row.student_name : 'Unknown';
                    const paidAmount = row.payment_amount !== null ? row.payment_amount : 0;
                    
                    if (row.payment_status === 'PAID') {
                        reportMap[row.course_id].revenue += paidAmount;
                    }
                    
                    reportMap[row.course_id].students.push({
                        student: studentName,
                        paid: paidAmount
                    });
                }
            }

            const report = Object.values(reportMap);
            return res.json(report);
        } catch (error) {
            next(error);
        }
    }
}

module.exports = AdminController;
