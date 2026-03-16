# Product Overview

## Varun Beverages Vendor Chatbot Platform

An AI-powered vendor management system for Varun Beverages that enables vendors to place orders, track deliveries, and get support through a unified conversational interface.

### Core Features

- **Vendor Authentication**: Email-based registration with OTP verification, unique vendor ID assignment
- **Intelligent Order Management**: Natural language order processing with automatic price calculation, GST, and shipping
- **Payment Integration**: Stripe payment link generation for order checkout
- **Order Tracking**: Complete order history and status tracking (PENDING, CONFIRMED, SHIPPED, DELIVERED)
- **Support System**: RAG-based knowledge base for answering policy, delivery, and product questions
- **Unified Chat Interface**: Single AI persona handles all vendor interactions (orders, queries, history)

### Product Catalog

**Beverages**: Pepsi, 7UP, Mountain Dew, Mirinda, Sting, Miranda, Aquafina Water, Tropicana Juices

**Snacks**: Lays Potato Chips, Kurkure Snacks, Doritos, Quaker Oats

Products available in crates and boxes with tiered pricing.

### Business Logic

- GST: 5% on subtotal
- Shipping: ₹50 base + ₹10 per crate
- Order flow: Parse order → Show invoice → Collect address → Confirm → Generate payment link
