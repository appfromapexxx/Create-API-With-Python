# 📚 書籍 REST API

使用 Flask 和 SQLite 建立的書籍 REST API，提供完整的 CRUD 操作。

![API 截圖](api.png)

## 功能特色

- ✅ 取得所有書籍
- ✅ 依條件篩選書籍（ID、作者、出版年份）
- ✅ 新增書籍
- ✅ 更新書籍
- ✅ 刪除書籍

## 安裝與執行

### 使用 uv（推薦）

```bash
# 安裝依賴並執行
uv run api.py
```

### 傳統方式

```bash
pip install flask
python api.py
```

伺服器將在 `http://127.0.0.1:5000` 啟動。

## API 端點

| 方法 | 路徑 | 說明 |
|------|------|------|
| GET | `/api/v1/resources/books/all` | 取得所有書籍 |
| GET | `/api/v1/resources/books?id=&author=&published=` | 篩選書籍 |
| POST | `/api/v1/resources/books` | 新增書籍 |
| PUT | `/api/v1/resources/books/<id>` | 更新書籍 |
| DELETE | `/api/v1/resources/books/<id>` | 刪除書籍 |

## 使用範例

### 取得所有書籍

```bash
curl http://127.0.0.1:5000/api/v1/resources/books/all
```

### 依作者篩選

```bash
curl "http://127.0.0.1:5000/api/v1/resources/books?author=Connie%20Willis"
```

### 新增書籍

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"published":2024,"author":"測試作者","title":"測試書籍","first_sentence":"這是第一句話"}' \
  http://127.0.0.1:5000/api/v1/resources/books
```

### 更新書籍

```bash
curl -X PUT \
  -H "Content-Type: application/json" \
  -d '{"title":"新標題"}' \
  http://127.0.0.1:5000/api/v1/resources/books/1
```

### 刪除書籍

```bash
curl -X DELETE http://127.0.0.1:5000/api/v1/resources/books/1
```

## 資料庫結構

| 欄位 | 類型 | 說明 |
|------|------|------|
| id | PRIMARY KEY | 書籍 ID |
| published | INT | 出版年份 |
| author | VARCHAR | 作者 |
| title | VARCHAR | 書名 |
| first_sentence | VARCHAR | 第一句話 |

## 環境變數

| 變數 | 說明 | 預設值 |
|------|------|--------|
| `FLASK_DEBUG` | 開啟除錯模式 | `false` |
