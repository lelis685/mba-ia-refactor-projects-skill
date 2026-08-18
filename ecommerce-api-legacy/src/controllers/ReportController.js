const CourseModel = require('../models/CourseModel');

class ReportController {
    /**
     * Gera relatório financeiro agrupando cursos, receitas e estudantes matriculados
     * utilizando uma única query otimizada (LEFT JOIN).
     */
    static async getFinancialReport(req, res, next) {
        try {
            const reportRows = await CourseModel.getFinancialReportData();
            
            // Agrupar dados dinamicamente mantendo compatibilidade com o formato original do JSON
            const reportMap = {};
            
            reportRows.forEach(row => {
                const courseTitle = row.course_title;
                if (!reportMap[courseTitle]) {
                    reportMap[courseTitle] = {
                        course: courseTitle,
                        revenue: 0,
                        students: []
                    };
                }
                
                // Se existe relacionamento com aluno (matrícula ativa)
                if (row.student_name !== null) {
                    const studentName = row.student_name || 'Unknown';
                    const paidAmount = row.payment_amount !== null ? row.payment_amount : 0;
                    const paymentStatus = row.payment_status;
                    
                    if (paymentStatus === 'PAID') {
                        reportMap[courseTitle].revenue += paidAmount;
                    }
                    
                    reportMap[courseTitle].students.push({
                        student: studentName,
                        paid: paidAmount
                    });
                }
            });
            
            // Retorna relatório como lista mapeada
            const report = Object.values(reportMap);
            res.json(report);
        } catch (err) {
            next(err);
        }
    }
}

module.exports = ReportController;
