const express = require('express');
const { config } = require('./config/config');
const { initDb } = require('./database/db');
const router = require('./routes/routes');
const errorHandler = require('./middlewares/errorHandler');

const app = express();

app.use(express.json());

// Iniciar conexão com banco de dados e sementes automáticas no boot
initDb()
    .then(() => {
        console.log("[DB] Banco de dados em memória inicializado e semeado com sucesso.");
    })
    .catch((err) => {
        console.error("[DB] Falha crítica ao inicializar o banco de dados:", err);
        process.exit(1);
    });

// Registrar rotas no prefixo original /api
app.use('/api', router);

// Middleware centralizado de tratamento de erros
app.use(errorHandler);

app.listen(config.port, () => {
    console.log(`Frankenstein LMS rodando na porta ${config.port}...`);
});

module.exports = app; // Exportar para facilitar testes ou extensões futuras
