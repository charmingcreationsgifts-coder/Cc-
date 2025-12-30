# Charming Creations Landing Page - Backend Integration Contracts

## Overview
Building backend APIs for newsletter subscription and contact form, integrating with existing frontend mock implementation.

## Current Mock Data (in /app/frontend/src/data/mock.js)
- Categories data
- Product types data
- Featured products data
- Testimonials data

**Note:** Mock data will remain as-is since products are managed via Shopify.

## Backend APIs to Implement

### 1. Newsletter Subscription API

**Endpoint:** `POST /api/newsletter/subscribe`

**Request Body:**
```json
{
  "email": "user@example.com"
}
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Thank you for subscribing!"
}
```

**Response (Already Subscribed):**
```json
{
  "success": false,
  "message": "This email is already subscribed."
}
```

**MongoDB Collection:** `newsletter_subscribers`
```json
{
  "_id": "ObjectId",
  "email": "user@example.com",
  "subscribed_at": "2025-01-15T10:30:00Z",
  "status": "active"
}
```

**Validation:**
- Email format validation
- Check for duplicates
- Store timestamp

---

### 2. Contact Form API

**Endpoint:** `POST /api/contact`

**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "subject": "Product Inquiry",
  "message": "I'm interested in your resin art pieces..."
}
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Thank you for contacting us! We'll get back to you soon."
}
```

**MongoDB Collection:** `contact_inquiries`
```json
{
  "_id": "ObjectId",
  "name": "John Doe",
  "email": "john@example.com",
  "subject": "Product Inquiry",
  "message": "I'm interested in...",
  "created_at": "2025-01-15T10:30:00Z",
  "status": "new"
}
```

---

## Frontend Changes Required

### 1. Newsletter Component (in /app/frontend/src/pages/Home.jsx)
**Current:** Mock implementation with setTimeout
**Update:** 
- Replace mock with actual API call to `/api/newsletter/subscribe`
- Show success/error messages from API
- Handle loading state

### 2. Contact Form Component
**Current:** Not implemented
**Add:**
- New contact section with form fields (name, email, subject, message)
- Form submission to `/api/contact`
- Success/error handling
- Form validation

### 3. Shopify Links
**Update all CTAs and "Shop Now" buttons to:**
- Main shop: `https://charmingcreationsgifts.myshopify.com/collections/all`
- Jewelry: `https://charmingcreationsgifts.myshopify.com/collections/jewellery`
- Homewares: `https://charmingcreationsgifts.myshopify.com/collections/homewares-1`
- Stationery: `https://charmingcreationsgifts.myshopify.com/collections/beaded-pens`
- Keycharms: `https://charmingcreationsgifts.myshopify.com/collections/key-charms`
- Earrings: `https://charmingcreationsgifts.myshopify.com/collections/earrings`
- Pendants: `https://charmingcreationsgifts.myshopify.com/collections/pendants`
- Bracelets: `https://charmingcreationsgifts.myshopify.com/collections/bracelets`
- Lapel Pins: `https://charmingcreationsgifts.myshopify.com/collections/brooch-1`
- Hair Clips: `https://charmingcreationsgifts.myshopify.com/collections/hair-clips`

---

## Implementation Steps

1. **Backend Models** - Create Pydantic models for newsletter and contact
2. **Backend Routes** - Implement API endpoints with validation
3. **Frontend Integration** - Connect newsletter form to backend API
4. **Contact Form** - Add contact section and connect to backend
5. **Shopify Links** - Update all CTAs with correct Shopify URLs
6. **Testing** - Test newsletter subscription and contact form submissions

---

## Files to Modify

**Backend:**
- `/app/backend/server.py` - Add new routes

**Frontend:**
- `/app/frontend/src/pages/Home.jsx` - Update newsletter handler, add contact form, update links
- `/app/frontend/src/data/mock.js` - Update with Shopify URLs

**No Database Migration Needed** - Using existing MongoDB connection
