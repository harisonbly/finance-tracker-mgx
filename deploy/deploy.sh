#!/bin/bash

# Finance Tracker Deployment Script for Ubuntu 20.04
# Run this script as root or with sudo privileges

set -e

echo "🚀 Starting Finance Tracker deployment on Ubuntu 20.04..."

# Update system
echo "📦 Updating system packages..."
apt update && apt upgrade -y

# Install required packages
echo "📦 Installing required packages..."
apt install -y python3 python3-pip python3-venv nginx mysql-server git curl

# Install Node.js (for building React frontend)
echo "📦 Installing Node.js..."
curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
apt install -y nodejs

# Install pnpm
echo "📦 Installing pnpm..."
npm install -g pnpm

# Create application directory
echo "📁 Creating application directory..."
mkdir -p /var/www/finance-tracker
cd /var/www/finance-tracker

# Clone or copy your code here (replace with your actual repository)
# git clone https://github.com/yourusername/finance-tracker.git .

# Setup MySQL
echo "🗄️ Setting up MySQL..."
mysql_secure_installation

# Create database and user
echo "🗄️ Creating database..."
mysql -u root -p << EOF
CREATE DATABASE IF NOT EXISTS finance_tracker CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'finance_user'@'localhost' IDENTIFIED BY 'finance_password';
GRANT ALL PRIVILEGES ON finance_tracker.* TO 'finance_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
EOF

# Setup Python backend
echo "🐍 Setting up Python backend..."
cd /var/www/finance-tracker/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create .env file
cp .env.example .env
echo "⚙️ Please edit /var/www/finance-tracker/backend/.env with your configuration"

# Build React frontend
echo "⚛️ Building React frontend..."
cd /var/www/finance-tracker
pnpm install
pnpm run build

# Copy build files to nginx directory
cp -r dist/* /var/www/finance-tracker/

# Setup Nginx
echo "🌐 Setting up Nginx..."
cp deploy/nginx.conf /etc/nginx/sites-available/finance-tracker
ln -sf /etc/nginx/sites-available/finance-tracker /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# Test Nginx configuration
nginx -t

# Setup systemd service
echo "⚙️ Setting up systemd service..."
cp deploy/systemd-service.conf /etc/systemd/system/finance-tracker.service

# Set proper permissions
chown -R www-data:www-data /var/www/finance-tracker
chmod -R 755 /var/www/finance-tracker

# Enable and start services
echo "🚀 Starting services..."
systemctl daemon-reload
systemctl enable finance-tracker
systemctl start finance-tracker
systemctl enable nginx
systemctl restart nginx

# Setup firewall
echo "🔥 Configuring firewall..."
ufw allow 'Nginx Full'
ufw allow ssh
ufw --force enable

# Setup SSL (Let's Encrypt) - Optional
echo "🔒 Setting up SSL certificate..."
apt install -y certbot python3-certbot-nginx
# certbot --nginx -d your-domain.com

echo "✅ Deployment completed!"
echo ""
echo "📋 Next steps:"
echo "1. Edit /var/www/finance-tracker/backend/.env with your database credentials"
echo "2. Update domain name in /etc/nginx/sites-available/finance-tracker"
echo "3. Setup SSL certificate: certbot --nginx -d your-domain.com"
echo "4. Check service status: systemctl status finance-tracker"
echo "5. Check logs: journalctl -u finance-tracker -f"
echo ""
echo "🌐 Your application should be available at: http://your-server-ip"
echo "📊 API documentation: http://your-server-ip/docs"
