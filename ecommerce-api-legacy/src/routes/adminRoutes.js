const { Router } = require('express');
const AdminController = require('../controllers/AdminController');

const router = Router();

router.get('/api/admin/financial-report', AdminController.getFinancialReport);

module.exports = router;
