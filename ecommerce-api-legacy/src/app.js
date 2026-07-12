const express = require('express');
const config = require('./config/config');
const apiRoutes = require('./routes');
const errorHandler = require('./middlewares/errorHandler');

const app = express();
app.use(express.json());

// Mount API routes under /api prefix
app.use('/api', apiRoutes);

// Centralized error handler middleware
app.use(errorHandler);

app.listen(config.port, () => {
    console.log(`Frankenstein LMS rodando na porta ${config.port}...`);
});

module.exports = app;
