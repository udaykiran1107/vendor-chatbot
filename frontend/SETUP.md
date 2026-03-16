# 🚀 Next.js Frontend Setup Guide

## Prerequisites
- Node.js 18+ installed
- npm or yarn package manager

## Installation Steps

### 1. Navigate to frontend directory
```bash
cd frontend
```

### 2. Install dependencies
```bash
npm install
```

This will install:
- Next.js 14
- React 18
- TypeScript
- Tailwind CSS
- Framer Motion (animations)
- Zustand (state management)
- Axios (HTTP client)
- React Hot Toast (notifications)
- Lucide React (icons)

### 3. Start development server
```bash
npm run dev
```

The app will run on **http://localhost:3000**

### 4. Make sure Flask backend is running
```bash
# In the root directory
python backend/app.py
```

Backend should be running on **http://127.0.0.1:8787**

## 📁 Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── page.tsx           # Landing page
│   │   ├── login/page.tsx     # Login page
│   │   ├── chat/page.tsx      # Chat interface ⭐
│   │   ├── layout.tsx         # Root layout
│   │   └── globals.css        # Global styles
│   └── lib/
│       ├── api.ts             # API client
│       ├── store.ts           # State management
│       └── utils.ts           # Utilities
├── package.json
├── tailwind.config.ts
├── tsconfig.json
└── next.config.js
```

## 🎨 Features Implemented

### ✅ Chat Interface
- Modern, responsive design
- Real-time messaging
- File uploads (images, Excel)
- Voice input button (ready for implementation)
- Typing indicators
- Smooth animations
- Message history
- Auto-scroll

### ✅ Authentication
- Login page
- Vendor ID + Email authentication
- Session persistence (localStorage)
- Protected routes

### ✅ UI/UX
- Gradient backgrounds
- Glass morphism effects
- Smooth transitions
- Mobile responsive
- Toast notifications
- Loading states

## 🔧 Configuration

### API Endpoint
Edit `.env.local` to change API URL:
```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8787
```

### Styling
Tailwind config in `tailwind.config.ts`
- Custom colors (Pepsi blue, etc.)
- Custom animations
- Responsive breakpoints

## 📱 Usage

1. **Start both servers:**
   - Backend: `python backend/app.py` (port 8787)
   - Frontend: `npm run dev` (port 3000)

2. **Access the app:**
   - Open http://localhost:3000
   - Click "Login"
   - Enter email and vendor ID
   - Start chatting!

## 🐛 Troubleshooting

### CORS Issues
If you get CORS errors, make sure Flask backend has CORS enabled:
```python
from flask_cors import CORS
CORS(app)
```

### API Connection Failed
- Check backend is running on port 8787
- Verify `.env.local` has correct API URL
- Check browser console for errors

### Dependencies Not Installing
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

## 🚀 Production Build

```bash
npm run build
npm start
```

## 📝 Next Steps

To add more features:
1. **Register Page** - Create `src/app/register/page.tsx`
2. **Analytics Dashboard** - Create `src/app/analytics/page.tsx`
3. **Order History** - Create `src/app/orders/page.tsx`
4. **Voice Recording** - Implement Web Audio API
5. **Dark Mode** - Add theme toggle

## 💡 Tips

- Use `npm run dev` for hot reload during development
- Check browser console for errors
- Use React DevTools for debugging
- Test on mobile devices for responsiveness

## 🎯 Current Status

✅ **Completed:**
- Project setup
- Chat interface
- Login page
- API integration
- State management
- File uploads
- Responsive design

⏳ **To Do:**
- Register page
- Analytics dashboard
- Order history page
- Voice recording
- Payment integration UI
- Dark mode

---

**Need help?** Check the main README.md or contact support.
