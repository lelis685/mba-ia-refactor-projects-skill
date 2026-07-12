const CourseModel = require('../models/CourseModel');

class ReportController {
    static async getFinancialReport(req, res, next) {
        try {
            const report = await CourseModel.getFinancialReport();
            res.json(report);
        } catch (error) {
            next(error);
        }
    }
}

module.exports = ReportController;
