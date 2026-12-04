# Noteshub
# NotesHub — Serverless Student Notes & PDF Sharing Portal

NotesHub is a full-stack, serverless web application built on **AWS SAM (Serverless Application Model)** in the **Asia Pacific (Mumbai) `ap-south-1`** region. Students can upload lecture PDFs directly to private cloud storage, filter notes by subject, and download files through short-lived, cryptographically signed URLs.

---

## Architecture & Request Flow

1. **Static Web Hosting (`Amazon S3`):** Serves the responsive single-page frontend (`frontend/index.html`) from `WebBucket`.
2. **API Layer (`Amazon API Gateway HTTP API`):** Exposes CORS-enabled REST endpoints (`GET /notes`, `POST /notes`, `POST /presign`) backed by `AWS Lambda` (Python 3.12).
3. **Direct-to-S3 Transfers (`Presigned URLs`):** `PresignFunction` issues 5-minute `s3v4` regional presigned URLs (`https://s3.ap-south-1.amazonaws.com`) so browsers upload and download PDFs directly against a private `FilesBucket` (`BlockAllPublicAccess` enabled) without passing binary files through Lambda.
4. **Metadata Store (`Amazon DynamoDB`):** Stores note records (`noteId`, `title`, `subject`, `fileKey`, `createdAt`) in an on-demand `Notes` table.
5. **Alerts & Monitoring (`Amazon SNS` + `Amazon CloudWatch`):** Publishes an email alert whenever a new note is uploaded and triggers a CloudWatch Alarm if `AddNoteFunction` logs any runtime errors.

---

## Repository Structure

```text
noteshub-sam/
├── README.md
├── template.yaml          # AWS SAM Infrastructure-as-Code template
├── frontend/
│   └── index.html         # Responsive UI (drag-and-drop upload, live search, subject filters)
└── src/
    ├── add_note.py        # POST /notes — saves metadata to DynamoDB & publishes SNS notification
    ├── list_notes.py      # GET /notes — scans DynamoDB and returns notes sorted newest-first
    └── presign.py         # POST /presign — generates 300s S3v4 presigned PUT/GET URLs