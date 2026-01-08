# WhatsApp Cloud API Setup Guide

This guide will help you configure and test your WhatsApp Business Bot Platform.

## 🔧 Environment Configuration

### 1. Required Environment Variables

Your `.env` file must contain these variables:

```env
# WhatsApp Cloud API Configuration (Required)
VERIFY_TOKEN=Tammahalabdi123
WHATSAPP_TOKEN=NEW_GENERATED_ACCESS_TOKEN
PHONE_NUMBER_ID=990063140846511
GRAPH_API_VERSION=v22.0

# Application Configuration
DEBUG=true
LOG_LEVEL=INFO
```

### 2. Environment Variable Descriptions

- **VERIFY_TOKEN**: A secure string you create for webhook verification
- **WHATSAPP_TOKEN**: Your WhatsApp Cloud API access token from Meta
- **PHONE_NUMBER_ID**: Your WhatsApp Business phone number ID
- **GRAPH_API_VERSION**: Facebook Graph API version (v22.0 recommended)

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Application
```bash
# Option 1: Direct start
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Option 2: Use start script
start.bat  # Windows
./start.sh # Linux/Mac
```

### 3. Verify Configuration
```bash
python test_webhook.py
```

## 🔐 Webhook Configuration

### 1. Local Development with ngrok

```bash
# Install ngrok (if not already installed)
# Download from: https://ngrok.com/download

# Start your FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# In another terminal, expose your local server
ngrok http 8000
```

### 2. Configure WhatsApp Webhook

1. Go to [Meta for Developers](https://developers.facebook.com/)
2. Select your WhatsApp Business app
3. Go to WhatsApp > Configuration
4. Set webhook URL: `https://your-ngrok-url.ngrok.io/webhook/`
5. Set verify token: `Tammahalabdi123` (or your VERIFY_TOKEN)
6. Subscribe to `messages` field

## 🧪 Testing

### 1. Automated Tests
```bash
# Run the test suite
python test_webhook.py
```

### 2. Manual Testing

#### Test Webhook Verification:
```bash
curl -X GET "http://localhost:8000/webhook/?hub.mode=subscribe&hub.verify_token=Tammahalabdi123&hub.challenge=test_challenge"
```

Expected response: `test_challenge`

#### Test Health Endpoints:
```bash
# Root endpoint
curl http://localhost:8000/

# Health check
curl http://localhost:8000/health
```

### 3. WhatsApp Message Testing

Send these messages to your WhatsApp Business number:
- `مرحبا` (Arabic greeting)
- `hello` (English greeting)
- `menu` or `قائمة` (Show menu)

## 🔍 Troubleshooting

### Common Issues

#### 1. Application Won't Start
```
❌ CONFIGURATION ERROR: Missing required environment variables!
```

**Solution**: Check your `.env` file contains all required variables.

#### 2. Webhook Verification Fails
```
❌ Webhook verification failed!
```

**Solutions**:
- Verify VERIFY_TOKEN matches in both `.env` and Meta console
- Ensure webhook URL is accessible (use ngrok for local testing)
- Check webhook URL format: `https://your-domain.com/webhook/`

#### 3. Messages Not Received
```
📭 No messages in webhook data
```

**Solutions**:
- Verify webhook is subscribed to `messages` field
- Check WhatsApp Business number is verified
- Ensure PHONE_NUMBER_ID is correct

#### 4. API Calls Fail
```
❌ Failed to send message: 401 - Unauthorized
```

**Solutions**:
- Verify WHATSAPP_TOKEN is valid and not expired
- Check token permissions include `whatsapp_business_messaging`
- Ensure PHONE_NUMBER_ID matches the token

### Debug Mode

Enable debug mode in `.env`:
```env
DEBUG=true
LOG_LEVEL=DEBUG
```

This provides:
- Detailed API request/response logging
- FastAPI docs at `/docs`
- Verbose error messages

## 📊 Monitoring

### Log Files
- Console output (structured logging)
- `app.log` file (persistent logs)

### Health Checks
- `GET /health` - Application health status
- `GET /` - Basic service status

### Key Metrics to Monitor
- Webhook verification success rate
- Message processing latency
- API call success rate
- Session creation/cleanup

## 🔒 Security Best Practices

### 1. Environment Variables
- Never commit `.env` files to version control
- Use different tokens for development/production
- Rotate tokens regularly

### 2. Webhook Security
- Use HTTPS only (required by WhatsApp)
- Implement webhook signature verification (optional)
- Add IP whitelisting if needed

### 3. Rate Limiting
- Production mode automatically enables rate limiting
- Monitor for unusual traffic patterns
- Implement circuit breakers for external APIs

## 🚀 Production Deployment

### 1. Environment Setup
```env
DEBUG=false
LOG_LEVEL=INFO
WHATSAPP_TOKEN=your_production_token
VERIFY_TOKEN=your_secure_verify_token
PHONE_NUMBER_ID=your_production_phone_id
GRAPH_API_VERSION=v22.0
```

### 2. Deployment Checklist
- [ ] All environment variables configured
- [ ] HTTPS certificate installed
- [ ] Webhook URL updated in Meta console
- [ ] Health checks configured
- [ ] Monitoring and alerting setup
- [ ] Log rotation configured
- [ ] Backup and recovery plan

### 3. Scaling Considerations
- Use load balancer for multiple instances
- Implement external session storage (Redis)
- Monitor API rate limits
- Set up database for persistent storage

## 📞 Support

### Getting Help
1. Check application logs for error details
2. Run `python test_webhook.py` to verify configuration
3. Test webhook connectivity with curl commands
4. Review WhatsApp Cloud API documentation

### Common Commands
```bash
# Check environment variables
python -c "from app.core.config import settings; print(f'Phone ID: {settings.PHONE_NUMBER_ID}')"

# Test webhook locally
curl -X POST http://localhost:8000/webhook/ -H "Content-Type: application/json" -d @sample_payloads/text_message.json

# View logs
tail -f app.log
```

---

Your WhatsApp Business Bot Platform is now configured and ready to use! 🎉