const CourseModel = require('../models/CourseModel');
const UserModel = require('../models/UserModel');
const EnrollmentModel = require('../models/EnrollmentModel');
const PaymentModel = require('../models/PaymentModel');
const AuditLogModel = require('../models/AuditLogModel');
const config = require('../config/config');
const { secureHash } = require('../utils/crypto');
const { logAndCache } = require('../utils/logger');

class CheckoutController {
    static async checkout(req, res, next) {
        try {
            const { usr: name, eml: email, pwd: password, c_id: courseId, card: cardNumber } = req.body;

            // Simple validation
            if (!name || !email || !courseId || !cardNumber) {
                return res.status(400).send("Bad Request");
            }

            // Verify active course
            const course = await CourseModel.getActiveById(courseId);
            if (!course) {
                return res.status(404).send("Curso não encontrado");
            }

            // Verify or create user
            const user = await UserModel.getByEmail(email);

            const processPaymentAndEnroll = async (userId) => {
                console.log(`Processando cartão ${cardNumber} na chave ${config.paymentGatewayKey}`);
                const status = cardNumber.startsWith("4") ? "PAID" : "DENIED";

                if (status === "DENIED") {
                    return res.status(400).send("Pagamento recusado");
                }

                // Sequence creation
                const enrollmentId = await EnrollmentModel.create(userId, courseId);
                await PaymentModel.create(enrollmentId, course.price, status);
                await AuditLogModel.log(`Checkout curso ${courseId} por ${userId}`);
                
                logAndCache(`last_checkout_${userId}`, course.title);
                return res.status(200).json({ msg: "Sucesso", enrollment_id: enrollmentId });
            };

            if (!user) {
                const hashedPassword = secureHash(password || "123456");
                const newUser = await UserModel.create(name, email, hashedPassword);
                await processPaymentAndEnroll(newUser.id);
            } else {
                await processPaymentAndEnroll(user.id);
            }
        } catch (error) {
            next(error);
        }
    }
}

module.exports = CheckoutController;
