"""
Flask 書籍 REST API
提供書籍資源的 CRUD 操作
"""
import os
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
app.config["DEBUG"] = os.environ.get("FLASK_DEBUG", "false").lower() == "true"

# 資料庫路徑（使用相對路徑）
DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "books.db")


def get_db_connection():
    """建立資料庫連線並設定 row_factory"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = lambda cursor, row: dict(
        (col[0], row[idx]) for idx, col in enumerate(cursor.description)
    )
    return conn


@app.route("/", methods=["GET"])
def home():
    """首頁 - API 說明"""
    return """
    <h1>📚 書籍 API</h1>
    <p>使用 Flask 和 SQLite 建立的 REST API</p>
    <h2>可用端點：</h2>
    <ul>
        <li><code>GET /api/v1/resources/books/all</code> - 取得所有書籍</li>
        <li><code>GET /api/v1/resources/books?id=&author=&published=</code> - 篩選書籍</li>
        <li><code>POST /api/v1/resources/books</code> - 新增書籍</li>
        <li><code>PUT /api/v1/resources/books/&lt;id&gt;</code> - 更新書籍</li>
        <li><code>DELETE /api/v1/resources/books/&lt;id&gt;</code> - 刪除書籍</li>
    </ul>
    """


@app.route("/api/v1/resources/books/all", methods=["GET"])
def api_all():
    """取得所有書籍"""
    with get_db_connection() as conn:
        books = conn.execute("SELECT * FROM books").fetchall()
    return jsonify(books)


@app.route("/api/v1/resources/books", methods=["GET"])
def api_filter():
    """根據查詢參數篩選書籍"""
    query_parameters = request.args
    book_id = query_parameters.get("id")
    published = query_parameters.get("published")
    author = query_parameters.get("author")

    # 如果沒有提供任何篩選條件
    if not (book_id or published or author):
        return jsonify({"error": "請提供至少一個篩選條件 (id, published, author)"}), 400

    # 建立動態查詢
    query = "SELECT * FROM books WHERE"
    conditions = []
    params = []

    if book_id:
        conditions.append(" id = ?")
        params.append(int(book_id))
    if published:
        conditions.append(" published = ?")
        params.append(published)
    if author:
        conditions.append(" author = ?")
        params.append(author)

    query += " AND".join(conditions)

    with get_db_connection() as conn:
        results = conn.execute(query, params).fetchall()

    return jsonify(results)


@app.route("/api/v1/resources/books", methods=["POST"])
def api_create():
    """新增書籍"""
    data = request.get_json()

    # 驗證必要欄位
    required_fields = ["published", "author", "title", "first_sentence"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return jsonify({"error": f"缺少必要欄位: {', '.join(missing_fields)}"}), 400

    with get_db_connection() as conn:
        # 取得下一個可用的 ID
        max_id = conn.execute("SELECT MAX(id) FROM books").fetchone()
        new_id = (max_id["MAX(id)"] or 0) + 1

        conn.execute(
            "INSERT INTO books (id, published, author, title, first_sentence) VALUES (?, ?, ?, ?, ?)",
            (new_id, data["published"], data["author"], data["title"], data["first_sentence"]),
        )
        conn.commit()

        # 回傳新建立的書籍
        new_book = conn.execute("SELECT * FROM books WHERE id = ?", (new_id,)).fetchone()

    return jsonify(new_book), 201


@app.route("/api/v1/resources/books/<int:book_id>", methods=["PUT"])
def api_update(book_id):
    """更新書籍"""
    data = request.get_json()

    if not data:
        return jsonify({"error": "請提供要更新的資料"}), 400

    with get_db_connection() as conn:
        # 檢查書籍是否存在
        book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        if not book:
            return jsonify({"error": "找不到指定的書籍"}), 404

        # 建立動態更新查詢
        allowed_fields = ["published", "author", "title", "first_sentence"]
        updates = []
        params = []

        for field in allowed_fields:
            if field in data:
                updates.append(f"{field} = ?")
                params.append(data[field])

        if not updates:
            return jsonify({"error": "沒有有效的更新欄位"}), 400

        params.append(book_id)
        query = f"UPDATE books SET {', '.join(updates)} WHERE id = ?"

        conn.execute(query, params)
        conn.commit()

        # 回傳更新後的書籍
        updated_book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()

    return jsonify(updated_book)


@app.route("/api/v1/resources/books/<int:book_id>", methods=["DELETE"])
def api_delete(book_id):
    """刪除書籍"""
    with get_db_connection() as conn:
        # 檢查書籍是否存在
        book = conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        if not book:
            return jsonify({"error": "找不到指定的書籍"}), 404

        conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
        conn.commit()

    return jsonify({"message": f"書籍 ID {book_id} 已成功刪除"}), 200


@app.errorhandler(404)
def page_not_found(e):
    """404 錯誤處理"""
    return jsonify({"error": "找不到請求的資源"}), 404


@app.errorhandler(500)
def internal_error(e):
    """500 錯誤處理"""
    return jsonify({"error": "伺服器內部錯誤"}), 500


if __name__ == "__main__":
    app.run()