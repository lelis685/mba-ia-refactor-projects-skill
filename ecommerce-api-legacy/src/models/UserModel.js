const { dbQuery } = require('../database');

class UserModel {
    static async getById(id) {
        return await dbQuery.get("SELECT * FROM users WHERE id = ?", [id]);
    }

    static async getByEmail(email) {
        return await dbQuery.get("SELECT * FROM users WHERE email = ?", [email]);
    }

    static async create(name, email, password) {
        const result = await dbQuery.run(
            "INSERT INTO users (name, email, pass) VALUES (?, ?, ?)",
            [name, email, password]
        );
        return result.lastID;
    }

    static async delete(id) {
        return await dbQuery.run("DELETE FROM users WHERE id = ?", [id]);
    }
}

module.exports = UserModel;
