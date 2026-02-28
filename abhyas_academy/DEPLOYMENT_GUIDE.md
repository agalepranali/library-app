"""
Deployment Guide for Abhyas Academy
Complete guide for deploying to production
"""

# ============================================================================
# DEPLOYMENT PREPARATION CHECKLIST
# ============================================================================

## Pre-Deployment Steps

### 1. Environment Setup
- [ ] Set SECRET_KEY to a unique, random string
- [ ] Change DEBUG = False in production settings
- [ ] Update ALLOWED_HOSTS with your domain
- [ ] Configure database (PostgreSQL recommended for production)
- [ ] Set up email service (Gmail, SendGrid, etc.)
- [ ] Configure Razorpay production keys
- [ ] Set up HTTPS certificates (SSL/TLS)

### 2. Security Checklist
- [ ] Enable HTTPS redirect
- [ ] Configure CORS properly
- [ ] Set secure database password
- [ ] Implement rate limiting
- [ ] Enable CSRF protection
- [ ] Set up firewall rules
- [ ] Configure security headers
- [ ] Enable HTTP Strict Transport Security (HSTS)

### 3. Performance Optimization
- [ ] Enable caching (Redis/Memcached)
- [ ] Optimize database queries
- [ ] Configure CDN for static files
- [ ] Enable gzip compression
- [ ] Minify CSS and JavaScript
- [ ] Optimize images
- [ ] Set up database indexing

### 4. Monitoring & Logging
- [ ] Configure application logging
- [ ] Set up error tracking (Sentry)
- [ ] Configure performance monitoring
- [ ] Set up database backups
- [ ] Monitor server resources
- [ ] Configure alerts for critical issues

# ============================================================================
# DEPLOYMENT SCRIPTS
# ============================================================================

## Gunicorn Configuration (gunicorn_config.py)

import multiprocessing
import os

bind = "0.0.0.0:8000"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2
max_requests = 1000
max_requests_jitter = 100
accesslog = "/var/log/abhyas/access.log"
errorlog = "/var/log/abhyas/error.log"
loglevel = "info"
proc_name = "abhyas_academy"

## Nginx Configuration (nginx.conf)

upstream abhyas_academy {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    ssl_certificate /etc/ssl/certs/yourdomain.crt;
    ssl_certificate_key /etc/ssl/private/yourdomain.key;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    client_max_body_size 20M;
    
    location / {
        proxy_pass http://abhyas_academy;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /static/ {
        alias /var/www/abhyas_academy/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
    
    location /media/ {
        alias /var/www/abhyas_academy/media/;
        expires 7d;
    }
}

## Systemd Service File (abhyas_academy.service)

[Unit]
Description=Abhyas Academy Gunicorn Application
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/var/www/abhyas_academy
ExecStart=/var/www/abhyas_academy/venv/bin/gunicorn \\
    --config /var/www/abhyas_academy/gunicorn_config.py \\
    abhyas_academy.wsgi:application
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target

# ============================================================================
# DEPLOYMENT PROCESS
# ============================================================================

## Step 1: Server Preparation
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3.9 python3-pip python3-venv nginx postgresql postgresql-contrib

# Create application user
sudo useradd -m -s /bin/bash abhyas

# Create directories
sudo mkdir -p /var/www/abhyas_academy
sudo chown -R abhyas:abhyas /var/www/abhyas_academy
```

## Step 2: Application Setup
```bash
# Clone repository or upload code
cd /var/www/abhyas_academy

# Create virtual environment
python3.9 -m venv venv
source venv/bin/activate

# Install requirements
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with production settings

# Collect static files
python manage.py collectstatic --noinput

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

## Step 3: Web Server Configuration
```bash
# Copy Nginx configuration
sudo cp nginx.conf /etc/nginx/sites-available/abhyas_academy
sudo ln -s /etc/nginx/sites-available/abhyas_academy /etc/nginx/sites-enabled/

# Test Nginx configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

## Step 4: Application Service Setup
```bash
# Copy systemd service file
sudo cp abhyas_academy.service /etc/systemd/system/

# Enable and start service
sudo systemctl enable abhyas_academy
sudo systemctl start abhyas_academy

# Check status
sudo systemctl status abhyas_academy
```

## Step 5: Database Setup (PostgreSQL)
```bash
# Connect to PostgreSQL
sudo -u postgres psql

# Create database and user
CREATE DATABASE abhyas_db;
CREATE USER abhyas_user WITH PASSWORD 'strong_password_here';
ALTER ROLE abhyas_user SET client_encoding TO 'utf8';
ALTER ROLE abhyas_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE abhyas_user SET default_transaction_deferrable TO on;
ALTER ROLE abhyas_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE abhyas_db TO abhyas_user;
\\q
```

## Step 6: SSL Certificate (Let's Encrypt)
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtain certificate
sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal (runs twice daily)
sudo certbot renew --dry-run
```

## Step 7: Backups Configuration
```bash
# Create backup script
sudo nano /usr/local/bin/backup_abhyas.sh

#!/bin/bash
BACKUP_DIR="/var/backups/abhyas"
mkdir -p $BACKUP_DIR
pg_dump abhyas_db > $BACKUP_DIR/db_$(date +%Y%m%d_%H%M%S).sql
tar -czf $BACKUP_DIR/media_$(date +%Y%m%d_%H%M%S).tar.gz /var/www/abhyas_academy/media

# Make executable
sudo chmod +x /usr/local/bin/backup_abhyas.sh

# Add cron job (daily at 2 AM)
sudo crontab -e
# Add: 0 2 * * * /usr/local/bin/backup_abhyas.sh
```

# ============================================================================
# MONITORING & MAINTENANCE
# ============================================================================

### Useful Commands

```bash
# Check application logs
tail -f /var/log/abhyas/error.log

# Monitor system resources
htop

# Check database size
sudo -u postgres psql -c "SELECT pg_size_pretty(pg_database_size('abhyas_db'));"

# Restart application
sudo systemctl restart abhyas_academy

# View Django shell
python manage.py shell

# Create database backup
pg_dump abhyas_db > backup.sql

# Restore database backup
psql abhyas_db < backup.sql
```

# ============================================================================
# TROUBLESHOOTING
# ============================================================================

### Common Issues & Solutions

1. **502 Bad Gateway Error**
   - Check Gunicorn: `sudo systemctl status abhyas_academy`
   - Check logs: `tail -f /var/log/abhyas/error.log`
   - Restart service: `sudo systemctl restart abhyas_academy`

2. **Database Connection Error**
   - Verify .env database credentials
   - Check PostgreSQL service: `sudo systemctl status postgresql`
   - Test connection: `psql -U abhyas_user -d abhyas_db -h localhost`

3. **Static Files Not Loading**
   - Run: `python manage.py collectstatic --clear --noinput`
   - Check Nginx configuration
   - Verify file permissions

4. **Email Not Sending**
   - Check email configuration in .env
   - Verify SMTP credentials
   - Allow less secure apps (if using Gmail)

5. **High Memory Usage**
   - Optimize database queries
   - Reduce Gunicorn workers
   - Enable caching
   - Review slow queries

# ============================================================================
# PERFORMANCE OPTIMIZATION
# ============================================================================

### Database Optimization
```sql
-- Create indexes on frequently queried fields
CREATE INDEX idx_admission_status ON admission(status);
CREATE INDEX idx_student_phone ON auth_user(phone_number);
CREATE INDEX idx_course_level ON academics_course(level);
```

### Caching Configuration
```python
# settings.py
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

# ============================================================================
# END OF DEPLOYMENT GUIDE
# ============================================================================
