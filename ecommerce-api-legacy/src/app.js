const express = require('express');
const config = require('./config');
const { initDb } = require('./database');
const routes = require('./routes');

const app = express();
app.use(express.json());

// Initialize Database
initDb();

// Register MVC Routes
app.use(routes);

// Centralized Error Handler
app.use((err, req, res, next) => {
    console.error('[Centralized Error Handler]', err);
    res.status(500).json({ error: "Erro interno do servidor" });
});

app.listen(config.port, () => {
    console.log(`Frankenstein LMS rodando na porta ${config.port}...`);
});

module.exports = app; // Export for testing/verification purposes
