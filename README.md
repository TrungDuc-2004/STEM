# STEM FastAPI MinIO MongoDB

Project mẫu dùng FastAPI + MongoDB + MinIO để lưu học liệu STEM.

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

## Chạy local

### 1. Tạo .env

Copy `.env.example` thành `.env` và chỉnh:

```env
MONGO_URI=mongodb://localhost:27017
MONGO_DB=stem_learning
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_SECURE=false
MINIO_BUCKET=stem
MINIO_ROOT_PREFIX=STEM
VITE_API_BASE_URL=http://localhost:8000/api
```

### 2. Chạy backend

```bash
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Swagger:

```txt
http://localhost:8000/docs
```

### 3. Chạy frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend:

```txt
http://localhost:5173
```

## Quy trình test nhanh

1. Tạo Class.
2. Tạo User.
3. Tạo Subject, có thể kèm file.
4. Tạo Topic, có thể kèm file.
5. Tạo Concept, có thể kèm file.
6. Tạo Document bằng form cuối cùng, chọn file gốc rồi submit.

Khi tạo Document, backend tự upload file vào MinIO, tự sinh `storage.objectKey`, và lưu metadata vào MongoDB `documents`.
