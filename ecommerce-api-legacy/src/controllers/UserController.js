const UserModel = require('../models/UserModel');

class UserController {
    /**
     * Remove um usuário e cascateia a deleção para matrículas e pagamentos associados.
     */
    static async deleteUser(req, res, next) {
        const id = req.params.id;
        try {
            const changes = await UserModel.delete(id);
            if (changes === 0) {
                return res.status(404).send("Usuário não encontrado");
            }
            res.send("Usuário e suas matrículas/pagamentos associados foram deletados com sucesso.");
        } catch (err) {
            next(err);
        }
    }
}

module.exports = UserController;
