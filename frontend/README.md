# Varun Beverages - Next.js Frontend

Modern, responsive frontend built with Next.js 14, TypeScript, and Tailwind CSS.

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Start production server
npm start
```

## 📁 Project Structure

```
frontend/
├── src/
│   ├── app/                    # Next.js App Router
│   │   ├── layout.tsx         # Root layout
│   │   ├── page.tsx           # Landing page
│   │   ├── login/             # Login page
│   │   ├── register/          # Registration page
│   │   ├── chat/              # Chat interface
│   │   └── analytics/         # Analytics dashboard
│   ├── components/            # Reusable components
│   │   ├── ui/               # UI primitives
│   │   ├── chat/             # Chat components
│   │   └── auth/             # Auth components
│   ├── lib/                   # Utilities
│   │   ├── api.ts            # API client
│   │   ├── store.ts          # State management
│   │   └── utils.ts          # Helper functions
│   └── types/                 # TypeScript types
├── public/                    # Static assets
└── package.json

```

## 🎨 Features

- ✅ Modern UI with Tailwind CSS
- ✅ Smooth animations with Framer Motion
- ✅ Type-safe with TypeScript
- ✅ State management with Zustand
- ✅ API integration with Axios
- ✅ Toast notifications
- ✅ Responsive design
- ✅ Dark mode support (optional)

## 🔗 API Integration

Backend API runs on `http://127.0.0.1:8787`

Endpoints:
- POST `/vendor/register` - Register vendor
- POST `/vendor/verify` - Verify OTP
- POST `/vendor/login` - Login
- POST `/chat` - Send chat message
- GET `/orders/:vendorId` - Get orders
- GET `/analytics/:vendorId` - Get analytics

## 🛠️ Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Animations**: Framer Motion
- **State**: Zustand
- **HTTP Client**: Axios
- **Icons**: Lucide React
- **Notifications**: React Hot Toast

## 📝 Environment Variables

Create `.env.local`:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8787
```

## 🎯 Development

The app runs on `http://localhost:3000` and proxies API requests to the Flask backend on port 8787.

## 📦 Build

```bash
npm run build
```

Generates optimized production build in `.next/` directory.
