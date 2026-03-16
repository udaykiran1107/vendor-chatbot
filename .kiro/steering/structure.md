# Project Structure

## Root Directory

```
/
├── backend/              # All backend code
├── vector_store/         # ChromaDB vector database
├── .env                  # Environment variables (not in git)
├── .gitignore           # Git ignore rules
├── requirements.txt     # Python dependencies
└── policies.json        # Policy documents for RAG
```

## Backend Directory (`backend/`)

### Core Application Files

- `app.py` - Main Flask API with all endpoints (register, login, chat, orders) and web interface
- `models.py` - Database CRUD operations (vendors, orders, addresses)
- `db_init.py` - Database schema initialization
- `templates/index.html` - Main HTML interface
- `static/css/style.css` - Styling and animations
- `static/js/app.js` - Frontend JavaScript logic

### Service Modules

- `vendor_chatbot.py` - Unified LLM-driven chatbot logic
- `rag_service.py` - RAG document retrieval (ChromaDB + SQLite fallback)
- `email_service.py` - Email sending (OTP, welcome, confirmations)
- `otp_service.py` - OTP generation and verification
- `payment_service.py` - Payment link generation
- `stripe_integration.py` - Stripe payment processing
- `chroma_client.py` - ChromaDB client initialization

### Utility & Data Files

- `product_utils.py` - Product catalog utilities
- `products.json` / `products.csv` - Product data
- `vendor_knowledgebase.py` - Knowledge base management
- `web_scraper.py` - Web scraping utilities
- `bookings.db` - SQLite database file

### Testing & Inspection

- `test_*.py` - Test scripts
- `inspect_*.py` - Database inspection utilities
- `clean_db.py` - Database cleanup
- `mark_vendor_verified.py` - Manual vendor verification

## Vector Store (`vector_store/`)

- `build_vectorstore.py` - Script to build ChromaDB index
- `chroma_db/` - ChromaDB persistent storage

## Key Conventions

### Database Access

All database operations use direct `sqlite3` connections:
```python
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
# ... operations ...
conn.close()
```

No ORM is used. Always close connections in `finally` blocks.

### API Endpoints

- `/vendor/register` - Send OTP for registration
- `/vendor/verify` - Verify OTP and create account
- `/vendor/login` - Login with email + vendor_id
- `/chat` - Unified chatbot endpoint
- `/orders/<vendor_id>` - Get order history
- `/products` - List all products

### Chatbot Architecture

Single unified chatbot in `vendor_chatbot.py`:
- System prompt defines AI persona and capabilities
- Context building includes vendor info, order history, RAG knowledge
- Post-processing extracts structured actions (orders, addresses)
- Returns: (response_text, extracted_actions)

### Error Handling

Extensive print statements for debugging. All functions return success/failure indicators and handle exceptions gracefully.
