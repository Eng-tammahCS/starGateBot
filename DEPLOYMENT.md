# Deployment Guide

This guide covers different deployment options for the WhatsApp Business Bot Platform.

## 🚀 Quick Start (Local Development)

### Prerequisites
- Python 3.10+
- WhatsApp Business Account
- Meta Developer Account
- ngrok (for webhook testing)

### Setup Steps

1. **Clone and Setup**
```bash
git clone <repository-url>
cd whatsapp-business-bot
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure Environment**
```bash
cp .env.example .env
# Edit .env with your WhatsApp API credentials
```

3. **Run Locally**
```bash
# Option 1: Use start script
chmod +x scripts/start.sh
./scripts/start.sh

# Option 2: Direct uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. **Expose with ngrok**
```bash
ngrok http 8000
# Use the HTTPS URL for webhook configuration
```

## 🐳 Docker Deployment

### Local Docker
```bash
# Build and run
docker build -t whatsapp-bot .
docker run -p 8000:8000 --env-file .env whatsapp-bot
```

### Docker Compose
```bash
# Configure .env file first
docker-compose up -d
```

## ☁️ Cloud Deployment

### 1. Heroku

**Procfile** (create this file):
```
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

**Deploy Steps:**
```bash
# Install Heroku CLI and login
heroku create your-whatsapp-bot
heroku config:set WHATSAPP_TOKEN=your_token
heroku config:set VERIFY_TOKEN=your_verify_token
heroku config:set PHONE_NUMBER_ID=your_phone_id
git push heroku main
```

### 2. Railway

**railway.json** (create this file):
```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "uvicorn app.main:app --host 0.0.0.0 --port $PORT",
    "healthcheckPath": "/health",
    "healthcheckTimeout": 100
  }
}
```

**Deploy Steps:**
1. Connect GitHub repository to Railway
2. Set environment variables in Railway dashboard
3. Deploy automatically on push

### 3. DigitalOcean App Platform

**app.yaml** (create this file):
```yaml
name: whatsapp-business-bot
services:
- name: api
  source_dir: /
  github:
    repo: your-username/whatsapp-business-bot
    branch: main
  run_command: uvicorn app.main:app --host 0.0.0.0 --port 8080
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs
  health_check:
    http_path: /health
  envs:
  - key: WHATSAPP_TOKEN
    scope: RUN_TIME
    type: SECRET
  - key: VERIFY_TOKEN
    scope: RUN_TIME
    type: SECRET
  - key: PHONE_NUMBER_ID
    scope: RUN_TIME
    type: SECRET
```

### 4. AWS (EC2 + Application Load Balancer)

**User Data Script:**
```bash
#!/bin/bash
yum update -y
yum install -y python3 python3-pip git
git clone <your-repo-url> /opt/whatsapp-bot
cd /opt/whatsapp-bot
pip3 install -r requirements.txt

# Create systemd service
cat > /etc/systemd/system/whatsapp-bot.service << EOF
[Unit]
Description=WhatsApp Business Bot
After=network.target

[Service]
Type=simple
User=ec2-user
WorkingDirectory=/opt/whatsapp-bot
Environment=PATH=/usr/local/bin
EnvironmentFile=/opt/whatsapp-bot/.env
ExecStart=/usr/local/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
EOF

systemctl enable whatsapp-bot
systemctl start whatsapp-bot
```

## 🔧 Production Configuration

### Environment Variables
```bash
# Required
WHATSAPP_TOKEN=your_access_token
VERIFY_TOKEN=your_verify_token
PHONE_NUMBER_ID=your_phone_number_id

# Production settings
DEBUG=false
LOG_LEVEL=INFO

# Optional
WEBHOOK_SECRET=your_webhook_secret
```

### Nginx Configuration (if using reverse proxy)
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### SSL Certificate (Let's Encrypt)
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

## 📊 Monitoring & Logging

### Health Checks
- **Endpoint**: `GET /health`
- **Expected Response**: `{"status": "healthy", "version": "1.0.0"}`

### Log Management
```bash
# View logs (Docker)
docker logs whatsapp-bot

# View logs (systemd)
journalctl -u whatsapp-bot -f

# Log rotation (add to /etc/logrotate.d/whatsapp-bot)
/opt/whatsapp-bot/app.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    copytruncate
}
```

### Monitoring Setup
```python
# Add to requirements.txt for monitoring
prometheus-client==0.19.0

# Add metrics endpoint to main.py
from prometheus_client import Counter, Histogram, generate_latest
from fastapi.responses import Response

message_counter = Counter('whatsapp_messages_total', 'Total messages processed')
response_time = Histogram('whatsapp_response_time_seconds', 'Response time')

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

## 🔒 Security Best Practices

### 1. Environment Security
- Never commit `.env` files
- Use secrets management in production
- Rotate tokens regularly

### 2. Network Security
- Use HTTPS only
- Implement rate limiting
- Add IP whitelisting if needed

### 3. Application Security
```python
# Add webhook signature verification
import hmac
import hashlib

def verify_webhook_signature(payload: bytes, signature: str, secret: str) -> bool:
    expected_signature = hmac.new(
        secret.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected_signature}", signature)
```

## 📈 Scaling Considerations

### Horizontal Scaling
- Use load balancer (ALB, nginx)
- Stateless application design
- External session storage (Redis)

### Database Integration
```python
# Add to requirements.txt
sqlalchemy==2.0.23
alembic==1.13.1
psycopg2-binary==2.9.9  # PostgreSQL

# Session storage in database instead of memory
class DatabaseSessionManager:
    def __init__(self, db_url: str):
        self.engine = create_engine(db_url)
        # Implementation details...
```

### Caching
```python
# Add Redis for caching
redis==5.0.1

# Cache FAQ responses
import redis
cache = redis.Redis(host='localhost', port=6379, db=0)
```

## 🚨 Troubleshooting

### Common Issues

1. **Webhook Verification Fails**
   - Check VERIFY_TOKEN matches
   - Ensure HTTPS endpoint
   - Verify URL accessibility

2. **Messages Not Sending**
   - Validate WHATSAPP_TOKEN
   - Check API rate limits
   - Review error logs

3. **High Memory Usage**
   - Implement session cleanup
   - Use external storage
   - Monitor conversation history size

### Debug Commands
```bash
# Test webhook locally
curl -X GET "http://localhost:8000/webhook/?hub.mode=subscribe&hub.verify_token=your_token&hub.challenge=test"

# Send test message
curl -X POST "http://localhost:8000/webhook/" \
  -H "Content-Type: application/json" \
  -d @sample_payloads/text_message.json

# Check application health
curl http://localhost:8000/health
```

## 📞 Support

For deployment issues:
1. Check application logs
2. Verify environment variables
3. Test webhook connectivity
4. Review WhatsApp API documentation
5. Create GitHub issue with logs

---

Choose the deployment method that best fits your infrastructure and requirements. For production use, always implement proper monitoring, logging, and security measures.