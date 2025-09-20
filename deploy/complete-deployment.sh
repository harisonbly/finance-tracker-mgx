#!/bin/bash

echo "🚀 Complete Finance Tracker Deployment Script"
echo "=============================================="

# Stop existing service
sudo systemctl stop finance-tracker 2>/dev/null || true

# Create directory structure
echo "📁 Creating directory structure..."
sudo mkdir -p /var/www/finance-tracker/backend
sudo mkdir -p /var/www/finance-tracker/frontend

# Copy backend files
echo "📦 Copying backend files..."
sudo cp -r backend/* /var/www/finance-tracker/backend/

# Copy frontend build files (assuming dist folder exists)
echo "🎨 Copying frontend files..."
if [ -d "dist" ]; then
    sudo cp -r dist/* /var/www/finance-tracker/frontend/
else
    echo "❌ dist folder not found. Please run 'npm run build' first."
    exit 1
fi

# Create Python virtual environment
echo "🐍 Setting up Python environment..."
cd /var/www/finance-tracker/backend
sudo python3 -m venv venv
sudo /var/www/finance-tracker/backend/venv/bin/pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f "/var/www/finance-tracker/backend/.env" ]; then
    echo "⚙️ Creating .env file..."
    sudo cp .env.example .env
    echo "📝 Please edit /var/www/finance-tracker/backend/.env with your database credentials"
fi

# Set permissions
echo "🔐 Setting permissions..."
sudo chown -R www-data:www-data /var/www/finance-tracker
sudo chmod -R 755 /var/www/finance-tracker

# Update systemd service
echo "⚙️ Configuring systemd service..."
sudo tee /etc/systemd/system/finance-tracker.service > /dev/null <<EOF
[Unit]
Description=Finance Tracker FastAPI Backend
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/var/www/finance-tracker/backend
Environment="PATH=/var/www/finance-tracker/backend/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
ExecStart=/var/www/finance-tracker/backend/venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

# Copy nginx configuration
echo "🌐 Configuring nginx..."
sudo cp deploy/nginx.conf /etc/nginx/sites-available/finance-tracker

# Enable nginx site
sudo ln -sf /etc/nginx/sites-available/finance-tracker /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test nginx configuration
echo "🧪 Testing nginx configuration..."
if sudo nginx -t; then
    echo "✅ Nginx configuration is valid"
else
    echo "❌ Nginx configuration failed. Please check the config."
    exit 1
fi

# Reload services
echo "🔄 Starting services..."
sudo systemctl daemon-reload
sudo systemctl enable finance-tracker
sudo systemctl start finance-tracker
sudo systemctl reload nginx

echo "✅ Deployment completed!"
echo ""
echo "📊 Service Status:"
sudo systemctl status finance-tracker --no-pager -l
echo ""
echo "📋 Check logs with: sudo journalctl -u finance-tracker -f"
echo "🌍 Access your app at: http://your-server-ip"
