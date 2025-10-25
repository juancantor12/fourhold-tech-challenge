# Secure Document Sharing API

This project is a **FastAPI-based REST API** that enables secure document sharing between users. It integrates authentication, encryption, and controlled document access with view limits and expiration dates. The backend uses **SQLAlchemy** with **SQLite** for persistence.

## Overview

The application provides endpoints to:
- Create database tables and seed sample users.  
- Authenticate users and issue JWT tokens.  
- Upload, encrypt, and share documents with specific users.  
- View and list accessible documents with access tracking.  

Documents are AES-encrypted on upload and decrypted upon retrieval. Access is restricted by user, expiration date, and view limit.

## Project Structure

├── main.py # FastAPI app and route definitions  
├── controller.py # Core business logic (auth, encryption, document handling)  
├── db.py # SQLAlchemy database setup and session management  
├── models.py # ORM models for User, Document, and relationships  


## Setup and Usage

### 1. Install dependencies
```bash
pip install -r requirements.txt
```
### 2. Run the application
```bash
uvicorn main:app --reload
```

### 3. Initialize the database
Send a GET request to:
```bash
GET /create_tables/
```

This creates tables and three sample users:

jhondoe

janedoe

richardbloggs

Each user’s password is identical to their username.

### 4. API Endpoints

- /GET	Health check
- /create_tables/	GET	Initialize tables and seed users
- /login/	POST	Authenticate user and obtain JWT token
- /list_documents/	GET	List owned and shared documents
- /upload/	POST	Upload and share encrypted documents
- /view/	POST	Retrieve (decrypt) a document’s contents

All document and listing endpoints require a valid JWT token in the Authorization header.

Notes
Documents are stored locally under the uploads/ directory.

Files automatically expire or are deleted when their view limit is reached.

Encryption and JWT secrets are hardcoded for simplicity but should be configured through environment variables in production.