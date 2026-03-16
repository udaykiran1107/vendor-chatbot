# Technology Stack

## Backend

- **Framework**: Flask (Python web framework)
- **Database**: SQLite with direct SQL queries (no ORM)
- **AI/LLM**: OpenAI GPT-4o-mini for conversational AI
- **Vector Store**: ChromaDB for RAG-based document retrieval
- **Payment**: Stripe integration for payment processing
- **Email**: Flask-Mail for OTP and order confirmations

## Frontend

- **Framework**: HTML/CSS/JavaScript (Modern web UI)
- **Styling**: Custom CSS with gradient themes and animations
- **State Management**: LocalStorage for session persistence
- **UI Features**: Responsive design, typing indicators, quick actions, payment integration

## Key Libraries

```
flask - Web API framework
openai - LLM integration
python-dotenv - Environment configuration
beautifulsoup4 - Web scraping utilities
pydantic - Data validation
email-validator - Email validation
stripe - Payment processing
```

## Database Schema

**Tables**: vendors, bookings, order_items, addresses, otp_codes, verification_attempts, documents

All tables use SQLite with manual connection management (no ORM).

## Common Commands

### Development

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database
python backend/db_init.py

# Run Flask backend with integrated frontend (port 8787)
python backend/app.py

# Access the application
# Open browser to http://127.0.0.1:8787
```

### Environment Setup

Create `.env` file with:
- `OPENAI_API_KEY` - OpenAI API key for LLM
- `STRIPE_SECRET_KEY` - Stripe secret key
- `MAIL_*` - Email configuration for OTP sending

## Architecture Patterns

- **Unified Chatbot**: Single LLM-driven persona handles all interactions
- **RAG Service**: Hybrid ChromaDB + SQLite fallback for knowledge retrieval
- **Session Management**: In-memory vendor session tracking
- **Action Extraction**: Post-processing LLM responses for structured actions
