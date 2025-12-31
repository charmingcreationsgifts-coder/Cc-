# 🌐 Domain Setup Guide for www.charmingcreationsgifts.com/online

## ✅ What's Already Configured (Our Side)

### Frontend Configuration ✅
- **React Router basename**: Set to `/online` for production builds
- **Development mode**: Works at root for preview (no `/online` needed)
- **Production mode**: Will automatically use `/online` as base path

### Backend Configuration ✅
- **Health check**: `/health` endpoint ready
- **API endpoints**: Available at `/api/*`
- **CORS**: Configured for cross-origin requests

---

## 📋 What YOU Need to Do on Your End

### Option A: Using Emergent Deployment (Recommended)

If you're deploying through Emergent's platform:

1. **Deploy the application** through Emergent
2. **Get your deployment URL** (e.g., `gift-showcase-1.preview.emergentagent.com`)
3. **Configure DNS** - Point `www.charmingcreationsgifts.com` to Emergent's servers
4. **Set up URL path routing** in Emergent settings:
   - Map `/online` → Your deployed React app
   - Map `/api` → Your deployed backend

### Option B: Using Your Own Hosting

If you're hosting on your own server (cPanel, Nginx, Apache):

#### Step 1: Domain & Hosting Setup

**What you currently have:**
- Primary domain: `www.charmingcreationsgifts.com`
- Shopify store at root: `www.charmingcreationsgifts.com/`

**What you need to add:**
- Landing page at: `www.charmingcreationsgifts.com/online`
- Backend API at: `www.charmingcreationsgifts.com/api`

#### Step 2: Build the Application

**On your local machine or build server:**

```bash
# 1. Build the frontend
cd /app/frontend
PUBLIC_URL=/online yarn build

# This creates: /app/frontend/build/
# Contains: index.html, static/js/*, static/css/*

# 2. Copy build files to your server
# Upload the entire /build/ folder to your web hosting
```

**Where to upload:**
```
/var/www/charmingcreationsgifts.com/online/
├── index.html
├── static/
│   ├── js/
│   ├── css/
│   └── media/
└── manifest.json
```

#### Step 3: Configure Your Web Server

**Choose ONE based on what you're using:**

---

### 🔧 Option B1: cPanel Configuration

**If using cPanel hosting:**

1. **Upload Build Files:**
   - Go to File Manager in cPanel
   - Navigate to `public_html/` (or your domain's root)
   - Create folder: `online`
   - Upload all files from `/app/frontend/build/` into `public_html/online/`

2. **Create .htaccess file** in `public_html/online/.htaccess`:

```apache
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteBase /online/
  RewriteRule ^index\.html$ - [L]
  RewriteCond %{REQUEST_FILENAME} !-f
  RewriteCond %{REQUEST_FILENAME} !-d
  RewriteRule . /online/index.html [L]
</IfModule>

# Enable CORS for API calls
<IfModule mod_headers.c>
  Header set Access-Control-Allow-Origin "*"
  Header set Access-Control-Allow-Methods "GET, POST, OPTIONS"
  Header set Access-Control-Allow-Headers "Content-Type"
</IfModule>
```

3. **Deploy Backend:**
   - You'll need Node.js/Python hosting (ask your host if available)
   - Or use a separate service like Heroku, Railway, or Emergent
   - Set backend URL in frontend build

4. **Configure API Proxy** (if backend is separate):
   - Add to `public_html/.htaccess`:

```apache
# Proxy API requests to backend
RewriteRule ^api/(.*)$ https://your-backend-url.com/api/$1 [P,L]
```

---

### 🔧 Option B2: Nginx Configuration

**If using Nginx (VPS/Cloud server):**

Edit `/etc/nginx/sites-available/charmingcreationsgifts.com`:

```nginx
server {
    server_name www.charmingcreationsgifts.com charmingcreationsgifts.com;
    
    # SSL Configuration (use Certbot for free SSL)
    listen 443 ssl http2;
    ssl_certificate /etc/letsencrypt/live/charmingcreationsgifts.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/charmingcreationsgifts.com/privkey.pem;
    
    # Shopify store - root path
    location / {
        proxy_pass https://charmingcreationsgifts.myshopify.com;
        proxy_set_header Host charmingcreationsgifts.myshopify.com;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Landing page app - /online subdirectory
    location /online {
        alias /var/www/charming-creations-landing/build;
        try_files $uri $uri/ /online/index.html;
        
        # Cache static assets
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
    
    # Backend API - /api endpoints
    location /api {
        proxy_pass http://localhost:8001/api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # CORS headers
        add_header 'Access-Control-Allow-Origin' '*' always;
        add_header 'Access-Control-Allow-Methods' 'GET, POST, OPTIONS' always;
        add_header 'Access-Control-Allow-Headers' 'Content-Type' always;
    }
    
    # Health check endpoint
    location /health {
        proxy_pass http://localhost:8001/health;
    }
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name www.charmingcreationsgifts.com charmingcreationsgifts.com;
    return 301 https://$server_name$request_uri;
}
```

**After editing:**
```bash
# Test configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx
```

---

### 🔧 Option B3: Apache Configuration

**If using Apache:**

Edit `/etc/apache2/sites-available/charmingcreationsgifts.com.conf`:

```apache
<VirtualHost *:443>
    ServerName www.charmingcreationsgifts.com
    ServerAlias charmingcreationsgifts.com
    
    # SSL Configuration
    SSLEngine on
    SSLCertificateFile /etc/letsencrypt/live/charmingcreationsgifts.com/fullchain.pem
    SSLCertificateKeyFile /etc/letsencrypt/live/charmingcreationsgifts.com/privkey.pem
    
    # Shopify store - root
    ProxyPass / https://charmingcreationsgifts.myshopify.com/
    ProxyPassReverse / https://charmingcreationsgifts.myshopify.com/
    ProxyPreserveHost On
    
    # Landing page app - /online subdirectory
    Alias /online /var/www/charming-creations-landing/build
    <Directory /var/www/charming-creations-landing/build>
        Options -Indexes +FollowSymLinks
        AllowOverride All
        Require all granted
        
        # React Router support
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

# Redirect HTTP to HTTPS
<VirtualHost *:80>
    ServerName www.charmingcreationsgifts.com
    ServerAlias charmingcreationsgifts.com
    Redirect permanent / https://www.charmingcreationsgifts.com/
</VirtualHost>
```

**Enable required modules:**
```bash
sudo a2enmod rewrite proxy proxy_http ssl
sudo systemctl restart apache2
```

---

## 🔑 Environment Variables for Production

### Backend Environment Variables

Create `/app/backend/.env.production`:

```env
# MongoDB Atlas Connection
MONGODB_URI=mongodb+srv://USERNAME:PASSWORD@cluster.mongodb.net/charming_creations?retryWrites=true&w=majority
DB_NAME=charming_creations

# Optional: For production monitoring
LOG_LEVEL=INFO
```

**Replace:**
- `USERNAME` - Your MongoDB Atlas username
- `PASSWORD` - Your MongoDB Atlas password
- `cluster.mongodb.net` - Your actual cluster URL

### Frontend Environment Variables

For production build, update `/app/frontend/.env.production`:

```env
REACT_APP_BACKEND_URL=https://www.charmingcreationsgifts.com
PUBLIC_URL=/online
```

---

## 🚀 Deployment Steps Summary

### Quick Checklist:

- [ ] **1. Choose hosting option** (Emergent OR Own hosting)
- [ ] **2. Build the application:**
  ```bash
  cd /app/frontend
  PUBLIC_URL=/online REACT_APP_BACKEND_URL=https://www.charmingcreationsgifts.com yarn build
  ```
- [ ] **3. Upload build files** to `/online` directory on your server
- [ ] **4. Configure web server** (Nginx/Apache/.htaccess)
- [ ] **5. Deploy backend** (port 8001 or use Emergent)
- [ ] **6. Set environment variables** (MongoDB Atlas connection)
- [ ] **7. Test the deployment:**
  ```bash
  curl https://www.charmingcreationsgifts.com/health
  curl https://www.charmingcreationsgifts.com/online
  ```

---

## 🧪 Testing After Deployment

### Test URLs:

1. **Landing Page:**
   ```
   https://www.charmingcreationsgifts.com/online
   ```
   Expected: Your landing page loads

2. **Backend Health:**
   ```
   https://www.charmingcreationsgifts.com/health
   ```
   Expected: `{"status":"healthy"...}`

3. **API Endpoint:**
   ```
   https://www.charmingcreationsgifts.com/api/
   ```
   Expected: `{"message":"Hello World"}`

4. **Newsletter Test:**
   ```bash
   curl -X POST https://www.charmingcreationsgifts.com/api/newsletter/subscribe \
     -H "Content-Type: application/json" \
     -d '{"email":"test@example.com"}'
   ```
   Expected: `{"success":true...}`

---

## ❓ Common Questions

### Q: Do I need to change anything on Shopify?
**A:** No! Shopify stays at the root (`www.charmingcreationsgifts.com/`). Your landing page adds to it at `/online`.

### Q: What if I don't have a VPS/cloud server?
**A:** Use **Emergent Deployment** (Option A) or shared hosting with cPanel (Option B1).

### Q: Can I use a different path instead of `/online`?
**A:** Yes! Just change:
- `basename` in App.js to your preferred path
- `PUBLIC_URL` when building
- Web server configuration to match

### Q: Where should I host the backend?
**A:** Options:
1. **Emergent** (easiest - integrated with frontend)
2. **Same server** as frontend (Nginx/Apache proxy)
3. **Separate service** (Heroku, Railway, Render)

### Q: How do I get SSL certificate?
**A:** Use **Let's Encrypt** (free):
```bash
sudo certbot --nginx -d www.charmingcreationsgifts.com
```

---

## 📞 Need Help?

**What hosting do you currently have?**
- cPanel shared hosting?
- VPS (DigitalOcean, Linode, etc.)?
- Using Emergent deployment?

**Tell me your setup and I can provide specific instructions!**

---

## 📁 Files Ready for Deployment

**From this project:**
```
✅ /app/frontend/build/ - Production React build (after running yarn build)
✅ /app/backend/ - Backend code ready to deploy
✅ /app/backend/health_check.sh - Verification script
✅ All MongoDB models and APIs working
```

**Everything is configured and ready. You just need to:**
1. Choose where to host
2. Follow the appropriate steps above
3. Test the deployment

Let me know your hosting setup and I'll provide specific next steps!
