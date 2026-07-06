const { Router } = require('express');
const CheckoutController = require('../controllers/CheckoutController');

const router = Router();

router.post('/api/checkout', CheckoutController.checkout);

module.exports = router;
