# Domain Configuration for www.charmingcreationsgifts.com/online

## Changes Made

### 1. Frontend Configuration
**File: `/app/frontend/src/App.js`**
- Added `basename="/online"` to BrowserRouter
- This tells React Router that the app is served from `/online` subdirectory

**File: `/app/frontend/.env`**
- Added `PUBLIC_URL=/online`
- This configures asset paths for production build

**File: `/app/frontend/package.json`**
- Added `"homepage": "/online"`
- Ensures build assets use correct base path

### 2. How It Works

When deployed to production at `www.charmingcreationsgifts.com/online`:

**Frontend Access:**
```
https://www.charmingcreationsgifts.com/online
```

**Backend API Access:**
```
https://www.charmingcreationsgifts.com/api/*
```

All API calls will automatically go to `/api/*` which should be configured at your web server level.

## Deployment Configuration Needed

### Web Server Configuration (Nginx/Apache)

You'll need to configure your main domain's web server to:

1. **Serve the React app at `/online`**
2. **Proxy API calls from `/api` to your backend**

### Example Nginx Configuration:

```nginx
server {
    server_name www.charmingcreationsgifts.com charmingcreationsgifts.com;
    
    # Shopify store - root path
    location / {
        proxy_pass https://charmingcreationsgifts.myshopify.com;
        proxy_set_header Host charmingcreationsgifts.myshopify.com;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    # Landing page app - /online subdirectory
    location /online {
        alias /var/www/charming-creations-landing/build;
        try_files $uri $uri/ /online/index.html;
    }
    
    # Backend API - /api endpoints
    location /api {
        proxy_pass http://localhost:8001/api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Health check endpoint
    location /health {
        proxy_pass http://localhost:8001/health;
    }
}
```

### Example Apache Configuration:

```apache
<VirtualHost *:443>
    ServerName www.charmingcreationsgifts.com
    ServerAlias charmingcreationsgifts.com
    
    # Shopify store - root
    ProxyPass / https://charmingcreationsgifts.myshopify.com/
    ProxyPassReverse / https://charmingcreationsgifts.myshopify.com/
    
    # Landing page app - /online subdirectory
    Alias /online /var/www/charming-creations-landing/build
    <Directory /var/www/charming-creations-landing/build>
        Options -Indexes +FollowSymLinks
        AllowOverride All
        Require all granted
        RewriteEngine On
        RewriteBase /online
        RewriteRule ^index\.html$ - [L]
        RewriteCond %{REQUEST_FILENAME} !-f
        RewriteCond %{REQUEST_FILENAME} !-d
        RewriteRule . /online/index.html [L]
    </Directory>
    
    # Backend API - /api endpoints
    ProxyPass /api http://localhost:8001/api
    ProxyPassReverse /api http://localhost:8001/api
    
    # Health check
    ProxyPass /health http://localhost:8001/health
    ProxyPassReverse /health http://localhost:8001/health
</VirtualHost>
```

## URL Structure After Deployment

### Public URLs:
- **Main Store:** `https://www.charmingcreationsgifts.com/` (Shopify)
- **Landing Page:** `https://www.charmingcreationsgifts.com/online` (This app)
- **API Endpoint:** `https://www.charmingcreationsgifts.com/api/*` (Backend)

### Internal Structure:
- Shopify handles: `/` (root and all store pages)
- This app handles: `/online` (landing page)
- Backend handles: `/api/*` and `/health`

## Environment Variables for Production

Update `/app/backend/.env` for production:
```env
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/charming_creations
DB_NAME=charming_creations
```

Update `/app/frontend/.env` for production:
```env
REACT_APP_BACKEND_URL=https://www.charmingcreationsgifts.com
PUBLIC_URL=/online
```

## Testing After Deployment

1. **Landing Page:**
   ```bash
   curl https://www.charmingcreationsgifts.com/online
   ```
   Should return HTML with base href="/online"

2. **Backend Health:**
   ```bash
   curl https://www.charmingcreationsgifts.com/health
   ```
   Should return: `{"status":"healthy"...}`

3. **API Endpoint:**
   ```bash
   curl https://www.charmingcreationsgifts.com/api/
   ```
   Should return: `{"message":"Hello World"}`

## Important Notes

1. **Asset Loading:**
   - All CSS, JS, and image assets will load from `/online/static/*`
   - The `PUBLIC_URL=/online` ensures correct paths

2. **API Calls:**
   - Frontend makes calls to `REACT_APP_BACKEND_URL + /api/*`
   - In production: `https://www.charmingcreationsgifts.com/api/*`

3. **Browser History:**
   - React Router will handle `/online/*` paths correctly
   - Direct navigation to `/online` will work
   - Deep links like `/online/any-page` will work if server is configured

4. **Build Command:**
   ```bash
   cd /app/frontend
   yarn build
   ```
   This will create optimized production build in `/app/frontend/build`

## Deployment Checklist

- [x] React Router basename set to `/online`
- [x] PUBLIC_URL set to `/online` in .env
- [x] package.json homepage set to `/online`
- [ ] Web server configured to serve app at `/online`
- [ ] Web server configured to proxy `/api` to backend
- [ ] Backend environment variables updated for production
- [ ] Frontend environment variables updated for production
- [ ] Production build created (`yarn build`)
- [ ] Build files deployed to server
- [ ] Backend deployed and running
- [ ] Health checks passing
- [ ] Test landing page access
- [ ] Test API endpoints
- [ ] Test newsletter signup
- [ ] Test contact form
- [ ] Test WhatsApp button
- [ ] Test exit popup
- [ ] Test all Shopify links

## Alternative Setup (If Needed)

If you want the landing page to be the main site and Shopify at `/shop`:

**Change to:**
- Landing page: `https://www.charmingcreationsgifts.com/`
- Shopify: Subdomain `https://shop.charmingcreationsgifts.com`

Let me know if you prefer this structure instead!
