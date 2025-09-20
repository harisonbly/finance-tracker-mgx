Finance Tracker Deployment Guide
Prerequisites

    Ubuntu 20.04 VPS
    Root or sudo access
    Domain name (optional, for SSL)

Quick Deployment

    Upload your code to the VPS:

scp -r . root@your-vps-ip:/var/www/finance-tracker/

    Run the deployment script:

cd /var/www/finance-tracker
chmod +x deploy/deploy.sh
sudo ./deploy/deploy.sh

    Configure environment variables:

sudo nano /var/www/finance-tracker/backend/.env

    Update Nginx configuration:

sudo nano /etc/nginx/sites-available/finance-tracker
# Replace 'your-domain.com' with your actual domain

    Restart services:

sudo systemctl restart finance-tracker
sudo systemctl restart nginx

Manual Deployment Steps
1. System Setup

# Update system
sudo apt update && sudo apt upgrade -y

# Install required packages
sudo apt install -y python3 python3-pip python3-venv nginx mysql-server git curl

# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Install pnpm
sudo npm install -g pnpm

2. MySQL Setup

# Secure MySQL installation
sudo mysql_secure_installation

# Create database
sudo mysql -u root -p

CREATE DATABASE finance_tracker CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'finance_user'@'localhost' IDENTIFIED BY 'your_strong_password';
GRANT ALL PRIVILEGES ON finance_tracker.* TO 'finance_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;

3. Backend Setup

# Create application directory
sudo mkdir -p /var/www/finance-tracker
cd /var/www/finance-tracker

# Setup Python virtual environment
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure environment
cp .env.example .env
nano .env  # Edit with your database credentials

4. Frontend Build

# Build React application
cd /var/www/finance-tracker
pnpm install
pnpm run build

5. Nginx Configuration

# Copy Nginx configuration
sudo cp deploy/nginx.conf /etc/nginx/sites-available/finance-tracker
sudo ln -s /etc/nginx/sites-available/finance-tracker /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default

# Test configuration
sudo nginx -t

6. Systemd Service

# Setup systemd service
sudo cp deploy/systemd-service.conf /etc/systemd/system/finance-tracker.service
sudo systemctl daemon-reload
sudo systemctl enable finance-tracker
sudo systemctl start finance-tracker

7. SSL Certificate (Optional)

# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d your-domain.com

8. Firewall Setup

sudo ufw allow 'Nginx Full'
sudo ufw allow ssh
sudo ufw enable

Service Management

# Check service status
sudo systemctl status finance-tracker

# View logs
sudo journalctl -u finance-tracker -f

# Restart services
sudo systemctl restart finance-tracker
sudo systemctl restart nginx

# Stop services
sudo systemctl stop finance-tracker

Troubleshooting
Common Issues

    Database connection error:
        Check MySQL service: sudo systemctl status mysql
        Verify credentials in .env file
        Test connection: mysql -u finance_user -p finance_tracker

    API not accessible:
        Check FastAPI service: sudo systemctl status finance-tracker
        View logs: sudo journalctl -u finance-tracker -f
        Test API directly: curl http://localhost:8000/

    Frontend not loading:
        Check Nginx status: sudo systemctl status nginx
        Verify build files: ls -la /var/www/finance-tracker/dist/
        Check Nginx logs: sudo tail -f /var/log/nginx/error.log

Log Locations

    FastAPI logs: sudo journalctl -u finance-tracker -f
    Nginx access logs: /var/log/nginx/access.log
    Nginx error logs: /var/log/nginx/error.log
    MySQL logs: /var/log/mysql/error.log

Security Considerations

    Change default passwords in .env file
    Setup SSL certificate for HTTPS
    Configure firewall properly
    Regular security updates: sudo apt update && sudo apt upgrade
    Database backups: Setup automated MySQL backups
    Monitor logs regularly for suspicious activity

Performance Optimization

    Enable Gzip compression (already configured in Nginx)
    Setup database indexes (already included in schema)
    Configure caching for static assets
    Monitor resource usage: htop, iotop
    Setup log rotation to prevent disk space issues

Backup Strategy

# Database backup
mysqldump -u finance_user -p finance_tracker > backup_$(date +%Y%m%d).sql

# Application backup
tar -czf finance_tracker_backup_$(date +%Y%m%d).tar.gz /var/www/finance-tracker

Updates and Maintenance

# Update application code
cd /var/www/finance-tracker
git pull origin main

# Rebuild frontend
pnpm run build

# Restart services
sudo systemctl restart finance-tracker
sudo systemctl restart nginx

