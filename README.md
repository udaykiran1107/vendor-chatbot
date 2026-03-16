# Varun Beverages - Vendor Chatbot Platform

An AI-powered vendor management system that enables vendors to place orders, track deliveries, and get support through a unified conversational interface.

## 🚀 Features

- **🔐 Vendor Authentication**: Email-based registration with OTP verification
- **💬 AI Chatbot**: Natural language order processing with GPT-4o-mini
- **📦 Order Management**: Place orders, track history, and manage deliveries
- **💳 Payment Integration**: Stripe payment links for secure checkout
- **📚 Knowledge Base**: RAG-based support for policies and product information
- **📱 Responsive Design**: Beautiful, modern UI that works on all devices

## 🛠️ Technology Stack

### Backend
- Flask (Python web framework)
- SQLite (Database)
- OpenAI GPT-4o-mini (AI/LLM)
- ChromaDB (Vector store for RAG)
- Stripe (Payment processing)

### Frontend
- HTML5/CSS3/JavaScript
- Modern responsive design
- LocalStorage for session management
- Real-time chat interface

## 📋 Prerequisites

- Python 3.8+
- pip (Python package manager)
- OpenAI API key
- Stripe API key (for payments)
- Email server credentials (for OTP)

## 🔧 Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd varun-beverages
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**

Create a `.env` file in the root directory:
```env
OPENAI_API_KEY=your_openai_api_key
STRIPE_SECRET_KEY=your_stripe_secret_key
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_email_password
```

4. **Initialize the database**
```bash
python backend/db_init.py
```

## 🚀 Running the Application

1. **Start the Flask server**
```bash
python backend/app.py
```

2. **Open your browser**
```
http://127.0.0.1:8787
```

The application will be running with the integrated web interface!

## 📱 Using the Application

### For New Vendors

1. Click "Create New Account"
2. Enter your name and email
3. Receive OTP via email
4. Verify OTP to create account
5. Start chatting with the AI assistant

### For Existing Vendors

1. Enter your email and Vendor ID
2. Click "Login"
3. Access your chat history and place orders

### Placing Orders

Simply chat naturally with the AI:
- "I want 20 crates of Pepsi"
- "Show me all products"
- "What's my order history?"
- "I need 10 boxes of Lays and 5 crates of Mountain Dew"

The AI will:
1. Parse your order
2. Show you an invoice with pricing
3. Ask for delivery address
4. Generate a payment link
5. Confirm your order

## 📦 Product Catalog

### Beverages
- Pepsi, 7UP, Mountain Dew
- Mirinda, Sting, Aquafina Water
- Tropicana Juices

### Snacks
- Lays Potato Chips
- Kurkure Snacks
- Doritos
- Quaker Oats

All products available in crates and boxes with tiered pricing.

## 💰 Pricing Logic

- **GST**: 5% on subtotal
- **Shipping**: ₹50 base + ₹10 per crate
- **Payment**: Secure Stripe checkout

## 🗂️ Project Structure

```
/
├── backend/
│   ├── app.py                    # Main Flask API
│   ├── models.py                 # Database operations
│   ├── vendor_chatbot.py         # AI chatbot logic
│   ├── rag_service.py            # Knowledge base
│   ├── stripe_integration.py     # Payment processing
│   ├── templates/
│   │   └── index.html            # Main web interface
│   └── static/
│       ├── css/style.css         # Styling
│       └── js/app.js             # Frontend logic
├── vector_store/                 # ChromaDB storage
├── .env                          # Environment variables
└── requirements.txt              # Python dependencies
```

## 🔑 API Endpoints

- `GET /` - Main web interface
- `POST /vendor/register` - Send OTP for registration
- `POST /vendor/verify` - Verify OTP and create account
- `POST /vendor/login` - Login with credentials
- `POST /chat` - Unified chatbot endpoint
- `GET /orders/<vendor_id>` - Get order history
- `GET /products` - List all products

## 🎨 UI Features

- **Gradient backgrounds** with animated effects
- **Typing indicators** for AI responses
- **Quick action buttons** for common queries
- **Payment link integration** with visual feedback
- **Responsive design** for mobile and desktop
- **Session persistence** with LocalStorage
- **Real-time chat** with message history

## 🐛 Troubleshooting

### Database Issues
```bash
# Reinitialize database
python backend/db_init.py
```

### Port Already in Use
```bash
# Change port in app.py or kill existing process
# Windows: netstat -ano | findstr :8787
# Linux/Mac: lsof -ti:8787 | xargs kill
```

### Email OTP Not Sending
- Check MAIL_* environment variables
- Enable "Less secure app access" for Gmail
- Use app-specific password for Gmail

## 📝 Development Notes

- No ORM used - direct SQLite connections
- Extensive logging for debugging
- Session management via LocalStorage
- Payment success redirects handled via URL params

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is proprietary software for Varun Beverages.

## 📞 Support

For issues or questions, contact the development team.

---

**Built with ❤️ for Varun Beverages**
