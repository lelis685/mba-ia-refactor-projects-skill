const express = require('express');
const CheckoutController = require('../controllers/CheckoutController');
const ReportController = require('../controllers/ReportController');
const UserController = require('../controllers/UserController');

const router = express.Router();

// Definição das rotas e mapeamento para os controllers MVC correspondentes
router.post('/checkout', CheckoutController.checkout);
router.get('/admin/financial-report', ReportController.getFinancialReport);
router.delete('/users/:id', UserController.deleteUser);

module.exports = router;
