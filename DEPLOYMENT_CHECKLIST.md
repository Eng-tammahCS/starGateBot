# 🚀 Production Deployment Checklist

## 📋 **Pre-Deployment Checklist**

### **1. Environment Configuration**
- [ ] Copy `.env.example` to `.env`
- [ ] Set `VERIFY_TOKEN` (your secure webhook verification token)
- [ ] Set `WHATSAPP_TOKEN` (from Meta Developer Console)
- [ ] Set `PHONE_NUMBER_ID` (from Meta Developer Console)
- [ ] Set `GRAPH_API_VERSION=v22.0`
- [ ] Set `DEBUG=false` for production
- [ ] Set `LOG_LEVEL=INFO` for production
- [ ] Set `WEBHOOK_SECRET` (Meta App Secret for signature verification)

### **2. Meta Developer Console Setup**
- [ ] WhatsApp Business app created
- [ ] Phone number verified and added
- [ ] Access token generated with required permissions
- [ ] App Secret copied for webhook signature verification

### **3. Security Configuration**
- [ ] WEBHOOK_SECRET configured with Meta App Secret
- [ ] No sensitive data in logs (verified with test)
- [ ] HTTPS certificate configured (required by Meta)
- [ ] Rate limiting enabled for production

## 🧪 **Testing Steps**

### **Local Testing**
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Test configuration
python -c "from app.core.config import settings; print('✅ Config loaded successfully')"

# 3. Run security tests
python test_webhook_secure.py

# 4. Start development server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### **Webhook Testing with ngrok**
```bash
# 1. Start ngrok
ngrok http 8000

# 2. Copy HTTPS URL (e.g., https://abc123.ngrok-free.app)

# 3. Configure in Meta Developer Console:
#    Webhook URL: https://your-ngrok-url.ngrok-free.app/webhook/
#    Verify Token: [your VERIFY_TOKEN]
#    Subscribe to: messages

# 4. Test webhook verification
curl "https://your-ngrok-url.ngrok-free.app/webhook/?hub.mode=subscribe&hub.verify_token=YOUR_TOKEN&hub.challenge=test123"
```

### **End-to-End Testing**
- [ ] Send "مرحبا" to WhatsApp Business number
- [ ] Verify welcome message received
- [ ] Test interactive menu selection
- [ ] Test "back to menu" functionality
- [ ] Test "talk to human" functionality
- [ ] Verify Arabic text handling

## 🌐 **Production Deployment Options**

### **Option 1: Railway**
```bash
# 1. Connect GitHub repo to Railway
# 2. Set environment variables in Railway dashboard
# 3. Deploy automatically
```

### **Option 2: Heroku**
```bash
# 1. Create Heroku app
heroku create your-whatsapp-bot

# 2. Set environment variables
heroku config:set VERIFY_TOKEN=your_token
heroku config:set WHATSAPP_TOKEN=your_token
heroku config:set PHONE_NUMBER_ID=your_id
heroku config:set GRAPH_API_VERSION=v22.0
heroku config:set DEBUG=false
heroku config:set WEBHOOK_SECRET=your_app_secret

# 3. Deploy
git push heroku main
```

### **Option 3: DigitalOcean/AWS/VPS**
```bash
# 1. Setup server with Python 3.10+
# 2. Clone repository
# 3. Install dependencies
# 4. Configure environment variables
# 5. Setup systemd service
# 6. Configure nginx reverse proxy
# 7. Setup SSL certificate
```

## 🔧 **Meta Developer Console Configuration**

### **Webhook Configuration**
1. Go to Meta for Developers Console
2. Select your WhatsApp Business app
3. Navigate to WhatsApp > Configuration
4. Set Webhook URL: `https://your-domain.com/webhook/`
5. Set Verify Token: `[your VERIFY_TOKEN from .env]`
6. Subscribe to webhook fields: `messages`
7. Save configuration

### **App Secret Configuration**
1. Go to App Settings > Basic
2. Copy "App Secret" value
3. Set as `WEBHOOK_SECRET` in your .env file
4. Redeploy application

## 📊 **Monitoring & Maintenance**

### **Health Monitoring**
- [ ] Setup monitoring for `/health` endpoint
- [ ] Configure alerts for webhook verification failures
- [ ] Monitor API rate limits and usage
- [ ] Setup log aggregation and analysis

### **Security Monitoring**
- [ ] Monitor for webhook signature verification failures
- [ ] Track unusual message patterns
- [ ] Review access token usage regularly
- [ ] Setup alerts for error rate spikes

### **Regular Maintenance**
- [ ] Rotate access tokens quarterly
- [ ] Update dependencies monthly
- [ ] Review and update FAQ content
- [ ] Monitor and optimize response times

## 🚨 **Troubleshooting Guide**

### **Webhook Verification Fails**
```bash
# Check logs for verification attempts
tail -f app.log | grep "verification"

# Test locally
curl "http://localhost:8000/webhook/?hub.mode=subscribe&hub.verify_token=YOUR_TOKEN&hub.challenge=test"

# Common issues:
# - VERIFY_TOKEN mismatch
# - URL not accessible
# - Missing /webhook/ path
```

### **Messages Not Received**
```bash
# Check webhook subscription
# Verify phone number is correct
# Check API token permissions
# Review webhook payload in logs
```

### **Signature Verification Fails**
```bash
# Verify WEBHOOK_SECRET is Meta App Secret
# Check X-Hub-Signature-256 header
# Test signature generation locally
```

## ✅ **Production Readiness Verification**

### **Security Checklist**
- [ ] No sensitive data in logs
- [ ] Webhook signature verification enabled
- [ ] HTTPS configured
- [ ] Rate limiting enabled
- [ ] Error handling doesn't expose internals

### **Performance Checklist**
- [ ] Fast webhook responses (< 5 seconds)
- [ ] Message deduplication working
- [ ] Proper error handling
- [ ] Logging configured appropriately

### **Functionality Checklist**
- [ ] Welcome message works
- [ ] Interactive menus work
- [ ] Arabic text handled correctly
- [ ] Session management working
- [ ] All menu options respond correctly

## 🎯 **Go-Live Steps**

1. **Final Testing**
   - [ ] Run `python test_webhook_secure.py`
   - [ ] Test with real WhatsApp messages
   - [ ] Verify all functionality works

2. **Production Deployment**
   - [ ] Deploy to production environment
   - [ ] Configure production webhook URL in Meta Console
   - [ ] Verify webhook verification succeeds
   - [ ] Test end-to-end functionality

3. **Post-Deployment**
   - [ ] Monitor logs for errors
   - [ ] Test with multiple users
   - [ ] Verify performance metrics
   - [ ] Setup ongoing monitoring

## 📞 **Support & Documentation**

- **Security Audit Report**: `SECURITY_AUDIT_REPORT.md`
- **API Documentation**: Available at `/docs` (debug mode only)
- **Health Check**: `GET /health`
- **Test Suite**: `python test_webhook_secure.py`

---

**🎉 Your WhatsApp Business Bot is ready for production!**

For any issues, check the logs and refer to the troubleshooting guide above.