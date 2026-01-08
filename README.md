# WhatsApp Business Bot Platform

A production-ready WhatsApp Business Bot Platform built with Python FastAPI and WhatsApp Cloud API, designed for technology services companies. Features structured interactive menus, predefined FAQs, automated responses, and scalable architecture ready for AI integration.

## 🚀 Features

- **WhatsApp Cloud API Integration**: Full webhook implementation with message handling
- **Interactive Menus**: List-based menus with predefined responses
- **Session Management**: Track user conversations and state
- **FAQ System**: JSON-based content management
- **Production Ready**: Logging, error handling, and scalable architecture
- **AI Ready**: Designed for future LLM integration

## 📋 Requirements

- Python 3.10+
- WhatsApp Business Account
- Meta Developer Account
- ngrok (for local development)

## 🛠️ Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd whatsapp-business-bot
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Environment Configuration**
```bash
cp .env.example .env
```

Edit `.env` with your WhatsApp Cloud API credentials:
```env
WHATSAPP_TOKEN=your_access_token
VERIFY_TOKEN=your_verify_token  
PHONE_NUMBER_ID=your_phone_number_id
DEBUG=true
LOG_LEVEL=INFO
```

## 🔧 WhatsApp Cloud API Setup

### 1. Create Meta Developer Account
- Go to [Meta for Developers](https://developers.facebook.com/)
- Create a new app and select "Business" type
- Add WhatsApp product to your app

### 2. Get API Credentials
- **Access Token**: From WhatsApp > API Setup
- **Phone Number ID**: From WhatsApp > API Setup  
- **Verify Token**: Create your own secure string

### 3. Configure Webhook
- **Webhook URL**: `https://your-domain.com/webhook/`
- **Verify Token**: Same as in your .env file
- **Webhook Fields**: Select `messages`

## 🚀 Running the Application

### Local Development

1. **Start the FastAPI server**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

2. **Expose local server with ngrok**
```bash
ngrok http 8000
```

3. **Update webhook URL** in Meta Developer Console with your ngrok URL:
```
https://your-ngrok-url.ngrok.io/webhook/
```

### Production Deployment

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 📱 Bot Usage

### User Flow
1. User sends any message to your WhatsApp Business number
2. Bot responds with welcome message and interactive menu
3. User selects from menu options
4. Bot provides predefined responses
5. User can return to main menu or talk to human agent

### Menu Options
- 🏢 Company Services
- 💰 Request Quote  
- 🤖 AI & Digital Transformation
- 📊 CRM / ERP Systems
- 🔧 Technical Support
- 📅 Book Consultation
- 📋 Project Follow-up
- 💼 Careers & Jobs

## 🔧 Configuration

### FAQ Management
Edit `app/data/faq.json` to customize:
- Menu items and descriptions
- Response content
- Multi-language support (future)

### Session Configuration
Modify `app/utils/session.py` for:
- Session timeout duration
- Storage backend (Redis/Database)
- Conversation history limits

## 🧪 Testing

### Webhook Verification
```bash
curl -X GET "http://localhost:8000/webhook/?hub.mode=subscribe&hub.verify_token=your_verify_token&hub.challenge=test_challenge"
```

### Send Test Message
```bash
curl -X POST "http://localhost:8000/webhook/" \
  -H "Content-Type: application/json" \
  -d '{
    "entry": [{
      "changes": [{
        "field": "messages",
        "value": {
          "messages": [{
            "from": "1234567890",
            "type": "text",
            "text": {"body": "hello"}
          }]
        }
      }]
    }]
  }'
```

## 📊 API Endpoints

- `GET /` - Health check
- `GET /health` - Health status
- `GET /webhook/` - Webhook verification
- `POST /webhook/` - Receive WhatsApp messages
- `GET /docs` - API documentation (development only)

## 🏗️ Architecture

```
app/
├── main.py              # FastAPI application entry point
├── api/
│   └── webhook.py       # WhatsApp webhook endpoints
├── services/
│   ├── whatsapp.py      # WhatsApp API service
│   └── menu.py          # Menu and FAQ logic
├── core/
│   ├── config.py        # Configuration management
│   └── logger.py        # Logging setup
├── utils/
│   └── session.py       # Session management
└── data/
    └── faq.json         # FAQ content and menu items
```

## 🔒 Security

- Environment variables for sensitive data
- Input validation and sanitization
- Webhook signature verification (optional)
- Rate limiting ready
- Error handling without data exposure

## 🚀 Future Enhancements

- **AI Integration**: LLM fallback for free-text queries
- **Admin Dashboard**: Web interface for FAQ management
- **Analytics**: Message tracking and insights
- **Multi-language**: Internationalization support
- **CRM Integration**: Customer data synchronization
- **Database Storage**: Persistent session and conversation storage

## 📝 Logging

Logs are written to:
- Console output (structured JSON in production)
- `app.log` file
- Configurable log levels via `LOG_LEVEL` environment variable

## 🐛 Troubleshooting

### Common Issues

1. **Webhook verification fails**
   - Check `VERIFY_TOKEN` matches in both .env and Meta Console
   - Ensure webhook URL is accessible

2. **Messages not sending**
   - Verify `WHATSAPP_TOKEN` and `PHONE_NUMBER_ID`
   - Check API rate limits
   - Review logs for error details

3. **Menu not displaying**
   - Validate `app/data/faq.json` format
   - Check WhatsApp API version compatibility

### Debug Mode
Set `DEBUG=true` in .env to enable:
- Detailed error messages
- API documentation at `/docs`
- Verbose logging

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For support and questions:
- Create an issue in the repository
- Email: support@techservices.com
- Documentation: [WhatsApp Cloud API Docs](https://developers.facebook.com/docs/whatsapp/cloud-api/)

---

Built with ❤️ for technology services companies looking to automate customer engagement through WhatsApp.