const { Router } = require('express');
const UserController = require('../controllers/UserController');

const router = Router();

router.delete('/api/users/:id', UserController.deleteUser);

module.exports = router;
