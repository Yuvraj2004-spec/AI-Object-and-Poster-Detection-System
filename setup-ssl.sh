#!/bin/bash
# SSL Setup Script with Let's Encrypt
# Usage: sudo ./setup-ssl.sh your-domain.com

set -e

if [ -z "$1" ]; then
    echo "Usage: sudo ./setup-ssl.sh your-domain.com"
    exit 1
fi

DOMAIN=$1

echo "🔒 Setting up SSL for $DOMAIN..."

# Install certbot if not present
if ! command -v certbot &> /dev/null; then
    echo "Installing Certbot..."
    sudo apt update
    sudo apt install -y certbot python3-certbot-nginx
fi

# Install nginx if not present
if ! command -v nginx &> /dev/null; then
    echo "Installing Nginx..."
    sudo apt install -y nginx
fi

# Copy nginx configuration
echo "Configuring Nginx..."
sudo cp nginx.conf /etc/nginx/sites-available/detection

# Update domain in config
sudo sed -i "s/server_name localhost/server_name $DOMAIN/" /etc/nginx/sites-available/detection

# Enable site
sudo ln -sf /etc/nginx/sites-available/detection /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test nginx config
sudo nginx -t

# Restart nginx
sudo systemctl restart nginx

# Obtain SSL certificate
echo "Obtaining SSL certificate from Let's Encrypt..."
sudo certbot --nginx -d $DOMAIN --non-interactive --agree-tos --email admin@$DOMAIN

echo "✅ SSL setup complete!"
echo "Your site is now available at https://$DOMAIN"
