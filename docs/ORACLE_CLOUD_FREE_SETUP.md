# Oracle Cloud Free Tier - Complete Setup Guide

## 🎯 Why Oracle Cloud Free Tier?

### What You Get (FREE Forever)

- ✅ **2 AMD Compute VMs** with 1 GB RAM each (or 1 VM with 2 GB)
- ✅ **4 ARM Compute VMs** with 24 GB RAM total (can allocate 4 GB to one VM)
- ✅ **200 GB Block Storage**
- ✅ **10 TB Outbound Data Transfer per month**
- ✅ **No time limit** - free forever, not a trial
- ✅ **No credit card required** after initial verification

### Perfect for KisanAPI

- ✅ 4 GB RAM (more than enough for embeddings)
- ✅ Full control over server
- ✅ Can run PostgreSQL + pgvector
- ✅ Can run embedding model
- ✅ Completely free
- ✅ No cold starts

---

## 📋 Prerequisites

### What You Need

1. Email address
2. Phone number (for verification)
3. Credit/debit card (for verification only, won't be charged)
4. Basic Linux knowledge
5. 1-2 hours of time

### Skills Required

- Basic command line usage
- SSH connection
- Text editor (nano/vim)
- Basic Linux administration

---

## 🚀 Step-by-Step Setup

### Part 1: Create Oracle Cloud Account (15 minutes)

#### Step 1: Sign Up

1. Go to https://www.oracle.com/cloud/free/
2. Click **"Start for free"**
3. Fill in details:
   - **Country:** Your country
   - **Name:** Your name
   - **Email:** Your email
   - **Password:** Strong password

#### Step 2: Verify Email

1. Check your email
2. Click verification link
3. Complete verification

#### Step 3: Account Setup

1. Choose **"Individual"** account type
2. Enter address details
3. Enter phone number
4. Verify phone with OTP

#### Step 4: Payment Verification

1. Enter credit/debit card details
2. Oracle charges $1 for verification (refunded immediately)
3. **Note:** You won't be charged unless you upgrade to paid

#### Step 5: Complete Setup

1. Wait for account provisioning (5-10 minutes)
2. You'll receive email when ready
3. Login to Oracle Cloud Console

---

### Part 2: Create Compute Instance (20 minutes)

#### Step 1: Navigate to Compute

1. Login to https://cloud.oracle.com
2. Click **☰ Menu** → **Compute** → **Instances**
3. Click **"Create Instance"**

#### Step 2: Configure Instance

**Name:**

```
kisanapi-server
```

**Placement:**

- Keep default (Availability Domain)

**Image and Shape:**

1. Click **"Change Image"**
2. Select **"Canonical Ubuntu 22.04"**
3. Click **"Select Image"**

4. Click **"Change Shape"**
5. Select **"Ampere"** (ARM-based)
6. Choose **"VM.Standard.A1.Flex"**
7. Set:
   - **OCPUs:** 2
   - **Memory (GB):** 12 (or 4 minimum)
8. Click **"Select Shape"**

**Networking:**

- Keep default VCN and subnet
- **Assign a public IPv4 address:** ✓ Checked

**Add SSH Keys:**

1. Select **"Generate a key pair for me"**
2. Click **"Save Private Key"** (save as `oracle-key.pem`)
3. Click **"Save Public Key"** (optional)

**Boot Volume:**

- Keep default (50 GB is enough)

#### Step 3: Create Instance

1. Click **"Create"**
2. Wait for provisioning (2-3 minutes)
3. Status will change to **"Running"** (green)

#### Step 4: Note Public IP

1. Click on instance name
2. Copy **"Public IP address"** (e.g., 123.45.67.89)
3. Save this IP - you'll need it

---

### Part 3: Configure Firewall (10 minutes)

#### Step 1: Oracle Cloud Firewall

1. In instance details, click **"Subnet"** link
2. Click on **"Default Security List"**
3. Click **"Add Ingress Rules"**

**Rule 1: HTTP**

```
Source CIDR: 0.0.0.0/0
IP Protocol: TCP
Destination Port Range: 80
Description: HTTP
```

Click **"Add Ingress Rules"**

**Rule 2: HTTPS**

```
Source CIDR: 0.0.0.0/0
IP Protocol: TCP
Destination Port Range: 443
Description: HTTPS
```

Click **"Add Ingress Rules"**

#### Step 2: Ubuntu Firewall (will do later via SSH)

---

### Part 4: Connect to Instance (5 minutes)

#### Windows Users

**Option 1: Using PowerShell**

```powershell
# Set correct permissions on key file
icacls oracle-key.pem /inheritance:r
icacls oracle-key.pem /grant:r "%username%:R"

# Connect
ssh -i oracle-key.pem ubuntu@YOUR_PUBLIC_IP
```

**Option 2: Using PuTTY**

1. Download PuTTY from https://www.putty.org/
2. Convert key using PuTTYgen:
   - Load `oracle-key.pem`
   - Save as `oracle-key.ppk`
3. In PuTTY:
   - Host: `ubuntu@YOUR_PUBLIC_IP`
   - Connection → SSH → Auth → Browse → Select `oracle-key.ppk`
   - Click Open

#### Linux/Mac Users

```bash
# Set correct permissions
chmod 400 oracle-key.pem

# Connect
ssh -i oracle-key.pem ubuntu@YOUR_PUBLIC_IP
```

#### First Connection

- Type `yes` when asked about fingerprint
- You should see Ubuntu welcome message

---

### Part 5: Install Dependencies (20 minutes)

#### Step 1: Update System

```bash
sudo apt update && sudo apt upgrade -y
```

#### Step 2: Install Python 3.11

```bash
# Add repository
sudo apt install -y software-properties-common
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update

# Install Python 3.11
sudo apt install -y python3.11 python3.11-venv python3.11-dev python3-pip

# Verify installation
python3.11 --version
# Should show: Python 3.11.x
```

#### Step 3: Install PostgreSQL

```bash
# Install PostgreSQL 14
sudo apt install -y postgresql postgresql-contrib postgresql-server-dev-14

# Start PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Verify installation
sudo systemctl status postgresql
```

#### Step 4: Install pgvector Extension

```bash
# Install build tools
sudo apt install -y build-essential git

# Clone and build pgvector
cd /tmp
git clone --branch v0.5.1 https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install

# Verify installation
sudo -u postgres psql -c "SELECT * FROM pg_available_extensions WHERE name='vector';"
```

#### Step 5: Install Nginx

```bash
sudo apt install -y nginx

# Start Nginx
sudo systemctl start nginx
sudo systemctl enable nginx
```

#### Step 6: Install Git

```bash
sudo apt install -y git
```

---

### Part 6: Setup PostgreSQL Database (10 minutes)

#### Step 1: Create Database and User

```bash
# Switch to postgres user
sudo -u postgres psql
```

In PostgreSQL prompt:

```sql
-- Create database
CREATE DATABASE kisanapi;

-- Create user with password
CREATE USER kisanapi WITH PASSWORD 'YourSecurePassword123!';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE kisanapi TO kisanapi;

-- Connect to database
\c kisanapi

-- Enable pgvector extension
CREATE EXTENSION vector;

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO kisanapi;

-- Verify extension
SELECT * FROM pg_extension WHERE extname='vector';

-- Exit
\q
```

#### Step 2: Configure PostgreSQL for Remote Access (Optional)

```bash
# Edit postgresql.conf
sudo nano /etc/postgresql/14/main/postgresql.conf
```

Find and change:

```
listen_addresses = 'localhost'
```

#### Step 3: Test Connection

```bash
psql -U kisanapi -d kisanapi -h localhost
# Enter password when prompted
# Type \q to exit
```

---

### Part 7: Deploy Application (20 minutes)

#### Step 1: Clone Repository

```bash
# Go to home directory
cd ~

# Clone your repository
git clone https://github.com/YOUR_USERNAME/KisanAPI.git
cd KisanAPI
```

**If repository is private:**

```bash
# Use personal access token
git clone https://YOUR_TOKEN@github.com/YOUR_USERNAME/KisanAPI.git
```

#### Step 2: Create Virtual Environment

```bash
# Create venv
python3.11 -m venv .venv

# Activate venv
source .venv/bin/activate

# Upgrade pip
pip install --upgrade pip
```

#### Step 3: Install Dependencies

```bash
# Install requirements
pip install -r requirements.txt

# This will take 5-10 minutes
# Downloads ~500 MB of packages including torch and sentence-transformers
```

#### Step 4: Create Environment File

```bash
nano .env
```

Add:

```bash
DATABASE_URL=postgresql://kisanapi:YourSecurePassword123!@localhost:5432/kisanapi
DISABLE_EMBEDDINGS=false
CACHE_DIR=/home/ubuntu/.cache/sentence_transformers
```

Save: `Ctrl+O`, `Enter`, `Ctrl+X`

#### Step 5: Test Application

```bash
# Start server (test mode)
uvicorn main:app --host 0.0.0.0 --port 8000

# You should see:
# INFO:     Started server process
# INFO:     Waiting for application startup.
# INFO:     Application startup complete.
```

**In another terminal (or browser):**

```bash
# Test from your local machine
curl http://YOUR_PUBLIC_IP:8000/health
```

**If it works, stop the server:** `Ctrl+C`

---

### Part 8: Create Systemd Service (10 minutes)

#### Step 1: Create Service File

```bash
sudo nano /etc/systemd/system/kisanapi.service
```

Add:

```ini
[Unit]
Description=KisanAPI FastAPI Application
After=network.target postgresql.service
Requires=postgresql.service

[Service]
Type=simple
User=ubuntu
Group=ubuntu
WorkingDirectory=/home/ubuntu/KisanAPI
Environment="PATH=/home/ubuntu/KisanAPI/.venv/bin"
Environment="PYTHONUNBUFFERED=1"
ExecStart=/home/ubuntu/KisanAPI/.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --workers 2
Restart=always
RestartSec=10

# Logging
StandardOutput=append:/var/log/kisanapi/access.log
StandardError=append:/var/log/kisanapi/error.log

[Install]
WantedBy=multi-user.target
```

Save: `Ctrl+O`, `Enter`, `Ctrl+X`

#### Step 2: Create Log Directory

```bash
sudo mkdir -p /var/log/kisanapi
sudo chown ubuntu:ubuntu /var/log/kisanapi
```

#### Step 3: Enable and Start Service

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service (start on boot)
sudo systemctl enable kisanapi

# Start service
sudo systemctl start kisanapi

# Check status
sudo systemctl status kisanapi
```

Should show: **"Active: active (running)"** in green

#### Step 4: Check Logs

```bash
# View logs
sudo journalctl -u kisanapi -f

# Or
tail -f /var/log/kisanapi/error.log
```

---

### Part 9: Configure Nginx Reverse Proxy (15 minutes)

#### Step 1: Create Nginx Configuration

```bash
sudo nano /etc/nginx/sites-available/kisanapi
```

Add:

```nginx
server {
    listen 80;
    server_name YOUR_PUBLIC_IP;  # Replace with your IP or domain

    # Increase timeouts for embedding generation
    proxy_connect_timeout 300;
    proxy_send_timeout 300;
    proxy_read_timeout 300;
    send_timeout 300;

    # Increase buffer sizes
    client_max_body_size 10M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # WebSocket support (if needed)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # Health check endpoint
    location /health {
        proxy_pass http://127.0.0.1:8000/health;
        access_log off;
    }
}
```

Save: `Ctrl+O`, `Enter`, `Ctrl+X`

#### Step 2: Enable Site

```bash
# Create symbolic link
sudo ln -s /etc/nginx/sites-available/kisanapi /etc/nginx/sites-enabled/

# Remove default site
sudo rm /etc/nginx/sites-enabled/default

# Test configuration
sudo nginx -t

# Should show: "syntax is ok" and "test is successful"

# Restart Nginx
sudo systemctl restart nginx
```

#### Step 3: Configure Ubuntu Firewall

```bash
# Allow HTTP
sudo ufw allow 80/tcp

# Allow HTTPS (for later)
sudo ufw allow 443/tcp

# Allow SSH (important!)
sudo ufw allow 22/tcp

# Enable firewall
sudo ufw enable

# Check status
sudo ufw status
```

---

### Part 10: Initialize Database (5 minutes)

#### Step 1: Create Tables

```bash
curl -X POST http://YOUR_PUBLIC_IP/init-db
```

Expected response:

```json
{ "message": "Database tables created successfully" }
```

#### Step 2: Add Sample Data (if needed)

```bash
# If you have a data file
# Upload it using scp or create a script
```

#### Step 3: Generate Embeddings

```bash
curl -X POST http://YOUR_PUBLIC_IP/generate-embeddings
```

This will take a few minutes depending on data size.

---

### Part 11: Setup SSL with Let's Encrypt (Optional, 10 minutes)

#### Step 1: Get Domain Name (Optional)

- Use a free service like FreeDNS, No-IP, or DuckDNS
- Point domain to your Oracle Cloud IP
- Or use IP directly (no SSL)

#### Step 2: Install Certbot

```bash
sudo apt install -y certbot python3-certbot-nginx
```

#### Step 3: Get SSL Certificate

```bash
# Replace with your domain
sudo certbot --nginx -d your-domain.com

# Follow prompts:
# - Enter email
# - Agree to terms
# - Choose redirect HTTP to HTTPS (option 2)
```

#### Step 4: Auto-Renewal

```bash
# Test renewal
sudo certbot renew --dry-run

# Certbot automatically sets up cron job for renewal
```

---

## ✅ Verification & Testing

### Test 1: Health Check

```bash
curl http://YOUR_PUBLIC_IP/health
```

Expected:

```json
{
	"status": "healthy",
	"model_loaded": true,
	"database_connected": true
}
```

### Test 2: Search Test

```bash
curl "http://YOUR_PUBLIC_IP/search?q=अनार खट्टे है"
```

Expected:

```json
{
	"id": 30,
	"problem": "अनार के फल पकने के बाद मीठे नहीं होते है उसमे खट्टा पन होता है",
	"solution": "जिला उद्यान अधिकारी से सम्पर्क करें।",
	"cropname": "अनार",
	"similarity_score": 0.8209,
	"search_method": "semantic_crop",
	"detected_crop": "अनार"
}
```

### Test 3: Performance Test

```bash
# Test response time
time curl "http://YOUR_PUBLIC_IP/search?q=टमाटर"
```

Should be < 500ms

---

## 🔧 Maintenance & Management

### View Logs

```bash
# Application logs
sudo journalctl -u kisanapi -f

# Nginx access logs
sudo tail -f /var/log/nginx/access.log

# Nginx error logs
sudo tail -f /var/log/nginx/error.log

# Application error logs
tail -f /var/log/kisanapi/error.log
```

### Restart Services

```bash
# Restart application
sudo systemctl restart kisanapi

# Restart Nginx
sudo systemctl restart nginx

# Restart PostgreSQL
sudo systemctl restart postgresql
```

### Update Application

```bash
cd ~/KisanAPI
git pull
source .venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart kisanapi
```

### Check Resource Usage

```bash
# Memory usage
free -h

# Disk usage
df -h

# CPU usage
top

# Process list
ps aux | grep uvicorn
```

### Database Backup

```bash
# Create backup
pg_dump -U kisanapi -d kisanapi > backup_$(date +%Y%m%d).sql

# Restore backup
psql -U kisanapi -d kisanapi < backup_20260520.sql
```

---

## 🚨 Troubleshooting

### Issue: Can't Connect via SSH

**Solution:**

```bash
# Check security list in Oracle Cloud Console
# Ensure port 22 is open
# Check SSH key permissions (chmod 400)
```

### Issue: Application Won't Start

**Solution:**

```bash
# Check logs
sudo journalctl -u kisanapi -n 50

# Common issues:
# - Wrong Python version
# - Missing dependencies
# - Database connection failed
# - Port already in use
```

### Issue: Model Not Loading

**Solution:**

```bash
# Check RAM usage
free -h

# If low memory, reduce workers in systemd service
# Change: --workers 2 to --workers 1

# Or increase swap
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### Issue: Database Connection Failed

**Solution:**

```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Check connection string in .env
# Test connection
psql -U kisanapi -d kisanapi -h localhost
```

### Issue: Nginx 502 Bad Gateway

**Solution:**

```bash
# Check if application is running
sudo systemctl status kisanapi

# Check if port 8000 is listening
sudo netstat -tlnp | grep 8000

# Restart both services
sudo systemctl restart kisanapi
sudo systemctl restart nginx
```

---

## 📊 Performance Optimization

### 1. Enable Swap (if needed)

```bash
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

### 2. Optimize PostgreSQL

```bash
sudo nano /etc/postgresql/14/main/postgresql.conf
```

Add/modify:

```
shared_buffers = 256MB
effective_cache_size = 1GB
maintenance_work_mem = 128MB
work_mem = 16MB
```

Restart:

```bash
sudo systemctl restart postgresql
```

### 3. Add Caching (Future Enhancement)

Install Redis for caching search results

---

## 💰 Cost Monitoring

### Oracle Cloud Free Tier Limits

- ✅ 2 AMD VMs (1 GB each) - FREE forever
- ✅ 4 ARM VMs (24 GB total) - FREE forever
- ✅ 200 GB storage - FREE forever
- ✅ 10 TB outbound transfer/month - FREE forever

### How to Avoid Charges

1. ✅ Stay within free tier limits
2. ✅ Don't upgrade to paid tier
3. ✅ Monitor usage in Oracle Cloud Console
4. ✅ Set up billing alerts

### Check Usage

1. Login to Oracle Cloud Console
2. Go to **Billing & Cost Management**
3. View **Cost Analysis**
4. Should show $0.00 if within free tier

---

## 🎉 Success!

Your KisanAPI is now running on Oracle Cloud Free Tier with:

- ✅ 4 GB RAM (or more)
- ✅ Full semantic search with embeddings
- ✅ PostgreSQL with pgvector
- ✅ Nginx reverse proxy
- ✅ Systemd service (auto-restart)
- ✅ SSL (if configured)
- ✅ Completely FREE forever!

**Your API is live at:**

- HTTP: `http://YOUR_PUBLIC_IP`
- HTTPS: `https://your-domain.com` (if SSL configured)

---

## 📚 Next Steps

1. ✅ Add your data to database
2. ✅ Generate embeddings
3. ✅ Test thoroughly
4. ✅ Setup monitoring
5. ✅ Configure backups
6. ✅ Add custom domain (optional)
7. ✅ Setup SSL certificate (recommended)

---

## 🔗 Useful Commands Cheat Sheet

```bash
# SSH Connect
ssh -i oracle-key.pem ubuntu@YOUR_IP

# Check service status
sudo systemctl status kisanapi

# View logs
sudo journalctl -u kisanapi -f

# Restart service
sudo systemctl restart kisanapi

# Update code
cd ~/KisanAPI && git pull && sudo systemctl restart kisanapi

# Check resources
free -h && df -h

# Database backup
pg_dump -U kisanapi kisanapi > backup.sql

# Test API
curl http://YOUR_IP/health
```

---

**Congratulations! You now have a production-ready API running completely FREE on Oracle Cloud! 🎉**
