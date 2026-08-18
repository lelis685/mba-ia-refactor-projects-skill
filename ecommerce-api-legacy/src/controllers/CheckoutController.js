const UserModel = require('../models/UserModel');
const CourseModel = require('../models/CourseModel');
const EnrollmentModel = require('../models/EnrollmentModel');
const PaymentModel = require('../models/PaymentModel');
const AuditLogModel = require('../models/AuditLogModel');
const PaymentService = require('../services/PaymentService');
const { hashPassword } = require('../utils/security');
const { logAndCache } = require('../utils/cache');
const { beginTransaction, commitTransaction, rollbackTransaction } = require('../database/db');

class CheckoutController {
    /**
     * Orquestra o fluxo de checkout e compra de cursos.
     */
    static async checkout(req, res, next) {
        const { usr: username, eml: email, pwd: password, c_id: courseId, card: cardNumber } = req.body;

        // Validação simples de input
        if (!username || !email || !courseId || !cardNumber) {
            return res.status(400).send("Bad Request");
        }

        try {
            // Verificar se o curso existe e está ativo
            const course = await CourseModel.findByIdAndActive(courseId);
            if (!course) {
                return res.status(404).send("Curso não encontrado");
            }

            // Verificar ou criar usuário
            let user = await UserModel.findByEmail(email);
            let userId;

            if (!user) {
                const hashedPassword = hashPassword(password || "123456");
                const newUser = await UserModel.create({
                    name: username,
                    email,
                    password: hashedPassword
                });
                userId = newUser.id;
            } else {
                userId = user.id;
            }

            // Processar pagamento
            const status = PaymentService.processPayment(cardNumber, course.price);
            if (status === "DENIED") {
                return res.status(400).send("Pagamento recusado");
            }

            // Iniciar transação atômica no banco de dados para matrícula, pagamento e logs
            await beginTransaction();
            try {
                const enrollment = await EnrollmentModel.create({ userId, courseId });
                
                await PaymentModel.create({
                    enrollmentId: enrollment.id,
                    amount: course.price,
                    status
                });
                
                await AuditLogModel.create(`Checkout curso ${courseId} por ${userId}`);
                
                await commitTransaction();

                // Atualizar cache na memória
                logAndCache(`last_checkout_${userId}`, course.title);
                
                res.status(200).json({ msg: "Sucesso", enrollment_id: enrollment.id });
            } catch (txErr) {
                await rollbackTransaction();
                throw txErr; // Propaga para o bloco catch externo
            }
        } catch (err) {
            next(err); // Centraliza tratamento de erro
        }
    }
}

module.exports = CheckoutController;
