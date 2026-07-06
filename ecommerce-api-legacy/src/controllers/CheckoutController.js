const CourseModel = require('../models/CourseModel');
const UserModel = require('../models/UserModel');
const EnrollmentModel = require('../models/EnrollmentModel');
const PaymentModel = require('../models/PaymentModel');
const AuditLogModel = require('../models/AuditLogModel');
const { badCrypto } = require('../utils/crypto');
const { logAndCache } = require('../utils/cache');
const config = require('../config');

class CheckoutController {
    static async checkout(req, res, next) {
        try {
            const { usr, eml, pwd, c_id, card } = req.body;

            if (!usr || !eml || !c_id || !card) {
                return res.status(400).send("Bad Request");
            }

            const course = await CourseModel.getById(c_id);
            if (!course) {
                return res.status(404).send("Curso não encontrado");
            }

            let user = await UserModel.getByEmail(eml);
            let userId;

            if (!user) {
                const hashedPassword = badCrypto(pwd || "123456");
                userId = await UserModel.create(usr, eml, hashedPassword);
            } else {
                userId = user.id;
            }

            console.log(`Processando cartão ${card} na chave ${config.paymentGatewayKey}`);
            const status = card.startsWith("4") ? "PAID" : "DENIED";

            if (status === "DENIED") {
                return res.status(400).send("Pagamento recusado");
            }

            const enrollmentId = await EnrollmentModel.create(userId, c_id);
            await PaymentModel.create(enrollmentId, course.price, status);
            await AuditLogModel.log(`Checkout curso ${c_id} por ${userId}`);

            logAndCache(`last_checkout_${userId}`, course.title);

            return res.status(200).json({ msg: "Sucesso", enrollment_id: enrollmentId });
        } catch (error) {
            next(error);
        }
    }
}

module.exports = CheckoutController;
