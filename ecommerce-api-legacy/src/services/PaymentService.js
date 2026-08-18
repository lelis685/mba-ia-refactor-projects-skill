const { config } = require('../config/config');

class PaymentService {
    /**
     * Simula o processamento do pagamento em um gateway de terceiros.
     * @param {string} creditCard - Número do cartão de crédito.
     * @param {number} amount - Valor cobrado.
     * @returns {string} Status do pagamento ('PAID' ou 'DENIED').
     */
    static processPayment(creditCard, amount) {
        console.log(`[PaymentService] Processando cartão ${creditCard} na chave ${config.paymentGatewayKey}`);
        const status = creditCard.startsWith("4") ? "PAID" : "DENIED";
        return status;
    }
}

module.exports = PaymentService;
