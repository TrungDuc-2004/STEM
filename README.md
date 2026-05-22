# STEM FastAPI MinIO MongoDB PostgreSQL Neo4j

Project mẫu dùng FastAPI + MongoDB + MinIO để lưu học liệu STEM, sau đó tự sync metadata sang PostgreSQL và Neo4j.

## Thiết kế MinIO hiện tại

Bucket nên để lowercase:

```env
MINIO_BUCKET=stem
MINIO_ROOT_PREFIX=STEM
```

Object key:

```txt
STEM/{classSlug}/{entityType}/{entitySlug}/{fileName}
```

Ví dụ:

```txt
STEM/lop-11/documents/binh-loc-nuoc/hoa-11-binh-loc-nuoc.docx
STEM/lop-11/concepts/loc-nuoc-hap-phu/ly-thuyet-loc-nuoc.pdf
STEM/lop-11/topics/nuoc-dung-dich/tong-quan-chu-de.docx
STEM/lop-11/subjects/hoa-hoc/chuong-trinh-hoa-hoc.docx
```

## MongoDB collections

Backend chỉ tự tạo các collection chính:

```txt
classes
subjects
topics
concepts
documents
users
```

Không tạo collection `roles` và `typedocs`. `role` trong `users` và `typedocs` trong `documents` chỉ là field.

## PostgreSQL và Neo4j sync

Backend có thể tự tạo:

```txt
PostgreSQL database: stem_learning_pg
PostgreSQL tables: class, subject, topic, concept, document, app_user, class_subject, doc_concept, doc_type, typedoc, roles, log
Neo4j constraints + root node: (:Thing {thing_name: "STEM"})
```

Lưu ý: `roles` và `typedoc` trong PostgreSQL là bảng quan hệ để phục vụ schema SQL, không phải MongoDB collection. Dữ liệu trong đó được tự suy ra từ field `users.role` và `documents.typedocs`.

Neo4j dùng light-node theo file `Neo4j.cypher`:

```txt
(:Thing)-[:HAS_CLASS]->(:Class)
(:Class)-[:HAS_SUBJECT]->(:Subject)
(:Subject)-[:HAS_TOPIC]->(:Topic)
(:Topic)-[:HAS_CONCEPT]->(:Concept)
(:Document)-[:BELONGS_TO_TOPIC]->(:Topic)
(:Document)-[:COVERS_CONCEPT]->(:Concept)
(:Concept)-[:HAS_DOCUMENT]->(:Document)
```

## API không dùng /v1

```txt
GET  /api/health
POST /api/classes
POST /api/users
POST /api/subjects
POST /api/topics
POST /api/concepts
POST /api/documents
```

Các endpoint tạo dữ liệu đã đổi sang Form input, không bắt nhập JSON. Subject/Topic/Concept có thể upload file ngay trong form. Document cũng dùng Form input ngay tại `POST /api/documents`, có ô chọn file trong Swagger; không cần nhập JSON và không cần tự nhập objectKey.

## API sync

```txt
GET  /api/sync/health
GET  /api/sync/check-mongo
POST /api/sync/init-targets
POST /api/sync/all
POST /api/sync/{entity}/{map_id}
```

Ví dụ:

```txt
POST /api/sync/init-targets
POST /api/sync/all
POST /api/sync/documents/HH11_T1_C1_D1
```

Nếu `AUTO_SYNC_ENABLED=true`, sau khi tạo/upload entity ở MongoDB, backend sẽ tự sync entity đó sang PostgreSQL + Neo4j. Nếu PostgreSQL/Neo4j đang tắt, việc upload MongoDB/MinIO vẫn không bị hỏng; bạn có thể bật service rồi gọi `POST /api/sync/all` để backfill.

## Chạy bằng Docker Compose

```bash
copy .env.example .env
docker compose up --build
```

Mở:

```txt
Frontend:       http://localhost:5173
Backend docs:   http://localhost:8000/docs
MinIO Console:  http://localhost:9001
Neo4j Browser:  http://localhost:7474
PostgreSQL:     localhost:5432
MongoDB:        localhost:27017
```

Tài khoản mặc định:

```txt
MinIO:  minioadmin / minioadmin
Neo4j:  neo4j / password123
Postgres: postgres / postgres
```

## Chạy local bằng venv

Bạn cần chạy local các service sau: MongoDB, MinIO, PostgreSQL, Neo4j.

Trong `.env`, đổi host về localhost:

```env
MONGO_URI=mongodb://localhost:27017
MONGO_DB=stem_learning

MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_SECURE=false
MINIO_BUCKET=stem
MINIO_ROOT_PREFIX=STEM

POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=stem_learning_pg
POSTGRES_ADMIN_DB=postgres

NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password123
NEO4J_DATABASE=neo4j

AUTO_SYNC_ENABLED=true
VITE_API_BASE_URL=http://localhost:8000/api
```

Chạy backend:

```bash
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Chạy frontend:

```bash
cd frontend
npm install
npm run dev
```

## Quy trình test nhanh

1. Mở frontend hoặc Swagger.
2. Tạo Class.
3. Tạo User.
4. Tạo Subject, có thể kèm file.
5. Tạo Topic, có thể kèm file.
6. Tạo Concept, có thể kèm file.
7. Tạo Document bằng form, chọn file gốc rồi submit.
8. Gọi `GET /api/sync/check-mongo` để kiểm tra Mongo đủ quan hệ chưa.
9. Gọi `POST /api/sync/all` nếu muốn backfill toàn bộ dữ liệu sang PostgreSQL + Neo4j.

Khi tạo Document, backend tự upload file vào MinIO, tự sinh `storage.objectKey`, lưu metadata vào MongoDB `documents`, rồi tự sync sang PostgreSQL + Neo4j nếu `AUTO_SYNC_ENABLED=true`.
