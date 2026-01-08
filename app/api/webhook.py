"""
WhatsApp Cloud API Webhook endpoints
"""
from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import PlainTextResponse
from app.core.config import settings
from app.core.logger import logger
from app.services.whatsapp import WhatsAppService
from app.services.menu import MenuService
from app.utils.session import SessionManager
from app.utils.webhook_security import verify_webhook_signature, message_deduplicator
import json

router = APIRouter()
whatsapp_service = WhatsAppService()
menu_service = MenuService()
session_manager = SessionManager()

@router.get("/", include_in_schema=True)
@router.get("", include_in_schema=False)
async def verify_webhook(
    hub_mode: str = Query(alias="hub.mode"),
    hub_verify_token: str = Query(alias="hub.verify_token"),
    hub_challenge: str = Query(alias="hub.challenge")
):
    """
    Webhook verification endpoint for WhatsApp Cloud API
    
    Meta calls this endpoint to verify the webhook URL.
    Must return the challenge value if verification is successful.
    """
    logger.info("Webhook verification attempt")
    logger.info(f"Mode: {hub_mode}")
    logger.info(f"Challenge received: {bool(hub_challenge)}")
    
    # Verify webhook according to Meta specification
    if hub_mode == "subscribe" and hub_verify_token == settings.VERIFY_TOKEN:
        logger.info("Webhook verification successful")
        return PlainTextResponse(hub_challenge, status_code=200)
    else:
        logger.error("Webhook verification failed")
        logger.error(f"Expected mode: 'subscribe', got: '{hub_mode}'")
        logger.error(f"Token match: {hub_verify_token == settings.VERIFY_TOKEN}")
        raise HTTPException(
            status_code=403, 
            detail="Forbidden: Webhook verification failed"
        )

@router.post("/", include_in_schema=True)
@router.post("", include_in_schema=False)
async def receive_webhook(request: Request):
    """
    Webhook endpoint for receiving WhatsApp messages
    
    Receives and processes all incoming WhatsApp messages with:
    - Signature verification (if enabled)
    - Message deduplication
    - Proper error handling
    """
    try:
        # Get raw body for signature verification
        body = await request.body()
        
        # Verify webhook signature if configured
        await verify_webhook_signature(request, body)
        
        # Parse JSON payload
        try:
            payload = json.loads(body.decode('utf-8'))
        except json.JSONDecodeError:
            logger.error("Invalid JSON in webhook payload")
            raise HTTPException(status_code=400, detail="Invalid JSON payload")
        
        # Log payload for debugging (in debug mode only)
        if settings.DEBUG:
            logger.debug("Received webhook payload")
            logger.debug(json.dumps(payload, indent=2, ensure_ascii=False))
        
        # Process webhook data
        if "entry" in payload:
            for entry in payload["entry"]:
                if "changes" in entry:
                    for change in entry["changes"]:
                        if change.get("field") == "messages":
                            await process_message_change(change["value"])
        
        # Return success quickly (Meta expects fast response)
        return {"status": "success"}
    
    except HTTPException:
        # Re-raise HTTP exceptions (signature verification, etc.)
        raise
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        # Return 200 to prevent Meta from retrying
        return {"status": "error", "message": "Internal processing error"}

async def process_message_change(message_data: dict):
    """
    Process incoming WhatsApp message changes
    """
    try:
        if "messages" not in message_data:
            logger.debug("No messages in webhook data")
            return
        
        # Extract contacts data for user names
        contacts_data = message_data.get("contacts", [])
        
        for message in message_data["messages"]:
            await process_single_message(message, contacts_data)
    
    except Exception as e:
        logger.error(f"Error processing message change: {str(e)}")

async def process_single_message(message: dict, contacts_data: dict = None):
    """
    Process a single WhatsApp message with deduplication
    """
    try:
        sender_wa_id = message["from"]
        message_type = message["type"]
        message_id = message.get("id", "unknown")
        
        # Enhanced logging for debugging
        logger.info(f"=== PROCESSING MESSAGE ===")
        logger.info(f"Sender WA ID: {sender_wa_id}")
        logger.info(f"Message Type: {message_type}")
        logger.info(f"Message ID: {message_id}")
        
        # Check for duplicate messages
        if message_deduplicator.is_duplicate(message_id):
            logger.info(f"Duplicate message ignored: {message_id}")
            return
        
        # Extract user name from contacts if available
        user_name = None
        if contacts_data and len(contacts_data) > 0:
            contact = contacts_data[0]
            if "profile" in contact and "name" in contact["profile"]:
                user_name = contact["profile"]["name"]
                logger.info(f"User name from profile: {user_name}")
        
        # Extract message content for logging
        if message_type == "text":
            user_text = message.get("text", {}).get("body", "")
            logger.info(f"Text Content: '{user_text[:100]}...'")
        
        # Handle different message types
        if message_type == "text":
            logger.info("Calling handle_text_message...")
            await handle_text_message(sender_wa_id, message, user_name)
            logger.info("handle_text_message completed")
        elif message_type == "interactive":
            logger.info("Calling handle_interactive_message...")
            await handle_interactive_message(sender_wa_id, message)
            logger.info("handle_interactive_message completed")
        else:
            logger.info(f"Unsupported message type: {message_type}")
        
        logger.info(f"=== MESSAGE PROCESSING COMPLETE ===")
    
    except Exception as e:
        logger.error(f"Error processing single message: {str(e)}")
        logger.error(f"Message data: {json.dumps(message, indent=2)}")

async def handle_text_message(phone_number: str, message: dict, user_name: str = None):
    """
    Handle incoming text messages with single message flow
    """
    try:
        text_content = message["text"]["body"].strip().lower()
        logger.info(f"Text message from {phone_number}: '{text_content[:50]}...'")
        
        # Check if this is a new user
        is_new_user = not session_manager.has_session(phone_number)
        
        # Handle back navigation
        if text_content in ["back", "رجوع", "عودة"]:
            logger.info("User requested back navigation")
            previous_state = session_manager.go_back(phone_number)
            await send_menu_for_state(phone_number, previous_state)
            return
        
        # Handle menu request
        if text_content in ["menu", "قائمة", "القائمة"]:
            logger.info("User requested main menu")
            session_manager.set_menu_state(phone_number, "MAIN")
            await send_menu_for_state(phone_number, "MAIN")
            return
        
        # Handle new user or greeting
        if is_new_user or text_content in ["hi", "hello", "start", "مرحبا", "مرحباً", "السلام عليكم", "بداية", "ابدأ"]:
            logger.info("New user or greeting - sending welcome menu")
            
            # Create session with user name
            if is_new_user:
                session_manager.create_session(phone_number, user_name)
            
            await send_welcome_menu(phone_number, user_name or session_manager.get_user_name(phone_number))
            return
        
        # For existing users with unrecognized input, show current menu
        current_state = session_manager.get_menu_state(phone_number)
        logger.info(f"Unrecognized input - showing current menu state: {current_state}")
        await send_menu_for_state(phone_number, current_state)
    
    except Exception as e:
        logger.error(f"Error handling text message: {str(e)}")
        # Fallback: send main menu
        try:
            await send_menu_for_state(phone_number, "MAIN")
        except Exception as fallback_error:
            logger.error(f"Failed to send fallback menu: {str(fallback_error)}")

async def handle_interactive_message(phone_number: str, message: dict):
    """
    Handle interactive message responses (list/button selections)
    """
    try:
        interactive_data = message["interactive"]
        interaction_type = interactive_data["type"]
        
        logger.info(f"Interactive message type: {interaction_type}")
        
        # Extract the selected ID based on interaction type
        selected_id = None
        if interaction_type == "list_reply":
            selected_id = interactive_data["list_reply"]["id"]
            logger.info(f"List selection ID: {selected_id}")
        elif interaction_type == "button_reply":
            selected_id = interactive_data["button_reply"]["id"]
            logger.info(f"Button selection ID: {selected_id}")
        else:
            logger.warning(f"Unknown interactive type: {interaction_type}")
            return
        
        # Handle navigation
        if selected_id == "BACK":
            logger.info("User selected back button")
            previous_state = session_manager.go_back(phone_number)
            await send_menu_for_state(phone_number, previous_state)
            return
        
        # Route based on selected ID and current state
        await handle_menu_selection(phone_number, selected_id)
    
    except Exception as e:
        logger.error(f"Error handling interactive message: {str(e)}")

# MENU SYSTEM FUNCTIONS

async def send_welcome_menu(phone_number: str, user_name: str):
    """
    Send welcome message with main menu (SINGLE message)
    """
    try:
        logger.info(f"Sending welcome menu to {phone_number} (name: {user_name})")
        
        # Create single message with greeting + menu
        menu_data = {
            "type": "list",
            "body": {
                "text": f"Hi {user_name} 👋\nPlease choose an option from the menu below:"
            },
            "action": {
                "button": "Menu",
                "sections": [
                    {
                        "title": "Main Menu",
                        "rows": [
                            {
                                "id": "MAIN_ABOUT",
                                "title": "About Gate Star",
                                "description": "Learn about our company"
                            },
                            {
                                "id": "MAIN_SERVICES",
                                "title": "Services",
                                "description": "Our technology services"
                            },
                            {
                                "id": "MAIN_PRICING",
                                "title": "Pricing",
                                "description": "Get pricing information"
                            },
                            {
                                "id": "MAIN_SUPPORT",
                                "title": "Support",
                                "description": "Technical support options"
                            },
                            {
                                "id": "MAIN_CONTACT",
                                "title": "Contact",
                                "description": "Get in touch with us"
                            }
                        ]
                    }
                ]
            }
        }
        
        await whatsapp_service.send_list_message(phone_number, menu_data)
        session_manager.set_menu_state(phone_number, "MAIN")
    
    except Exception as e:
        logger.error(f"Error sending welcome menu: {str(e)}")

async def send_menu_for_state(phone_number: str, state: str):
    """
    Send appropriate menu based on current state
    """
    try:
        logger.info(f"Sending menu for state: {state}")
        
        if state == "MAIN":
            user_name = session_manager.get_user_name(phone_number)
            await send_welcome_menu(phone_number, user_name)
        elif state == "SERVICES_MENU":
            await send_services_menu(phone_number)
        elif state == "SUPPORT_MENU":
            await send_support_menu(phone_number)
        else:
            # Default to main menu
            user_name = session_manager.get_user_name(phone_number)
            await send_welcome_menu(phone_number, user_name)
    
    except Exception as e:
        logger.error(f"Error sending menu for state {state}: {str(e)}")

async def send_services_menu(phone_number: str):
    """
    Send services submenu
    """
    try:
        menu_data = {
            "type": "list",
            "body": {
                "text": "اختر نوع الخدمة:\nChoose service type:"
            },
            "action": {
                "button": "Services",
                "sections": [
                    {
                        "title": "خدماتنا - Our Services",
                        "rows": [
                            {
                                "id": "SERVICES_WEB",
                                "title": "تطوير المواقع",
                                "description": "Web development services"
                            },
                            {
                                "id": "SERVICES_MOBILE",
                                "title": "تطبيقات الجوال",
                                "description": "Mobile app development"
                            },
                            {
                                "id": "SERVICES_AI",
                                "title": "الذكاء الاصطناعي",
                                "description": "AI and machine learning"
                            },
                            {
                                "id": "SERVICES_CRM",
                                "title": "أنظمة CRM/ERP",
                                "description": "Business management systems"
                            },
                            {
                                "id": "BACK",
                                "title": "🔙 العودة",
                                "description": "Back to main menu"
                            }
                        ]
                    }
                ]
            }
        }
        
        await whatsapp_service.send_list_message(phone_number, menu_data)
        session_manager.set_menu_state(phone_number, "SERVICES_MENU")
    
    except Exception as e:
        logger.error(f"Error sending services menu: {str(e)}")

async def send_support_menu(phone_number: str):
    """
    Send support submenu
    """
    try:
        menu_data = {
            "type": "list",
            "body": {
                "text": "كيف يمكننا مساعدتك؟\nHow can we help you?"
            },
            "action": {
                "button": "Support",
                "sections": [
                    {
                        "title": "الدعم - Support",
                        "rows": [
                            {
                                "id": "SUPPORT_TECHNICAL",
                                "title": "دعم فني",
                                "description": "Technical support"
                            },
                            {
                                "id": "SUPPORT_BILLING",
                                "title": "الفواتير",
                                "description": "Billing inquiries"
                            },
                            {
                                "id": "SUPPORT_CONSULTATION",
                                "title": "استشارة مجانية",
                                "description": "Free consultation"
                            },
                            {
                                "id": "BACK",
                                "title": "🔙 العودة",
                                "description": "Back to main menu"
                            }
                        ]
                    }
                ]
            }
        }
        
        await whatsapp_service.send_list_message(phone_number, menu_data)
        session_manager.set_menu_state(phone_number, "SUPPORT_MENU")
    
    except Exception as e:
        logger.error(f"Error sending support menu: {str(e)}")

async def handle_menu_selection(phone_number: str, selection_id: str):
    """
    Handle menu selection and route to appropriate action
    """
    try:
        logger.info(f"Handling menu selection: {selection_id}")
        
        # Main menu selections
        if selection_id == "MAIN_ABOUT":
            await send_about_response(phone_number)
        elif selection_id == "MAIN_SERVICES":
            await send_services_menu(phone_number)
        elif selection_id == "MAIN_PRICING":
            await send_pricing_response(phone_number)
        elif selection_id == "MAIN_SUPPORT":
            await send_support_menu(phone_number)
        elif selection_id == "MAIN_CONTACT":
            await send_contact_response(phone_number)
        
        # Services submenu selections
        elif selection_id == "SERVICES_WEB":
            await send_web_development_response(phone_number)
        elif selection_id == "SERVICES_MOBILE":
            await send_mobile_development_response(phone_number)
        elif selection_id == "SERVICES_AI":
            await send_ai_services_response(phone_number)
        elif selection_id == "SERVICES_CRM":
            await send_crm_services_response(phone_number)
        
        # Support submenu selections
        elif selection_id == "SUPPORT_TECHNICAL":
            await send_technical_support_response(phone_number)
        elif selection_id == "SUPPORT_BILLING":
            await send_billing_support_response(phone_number)
        elif selection_id == "SUPPORT_CONSULTATION":
            await send_consultation_response(phone_number)
        
        else:
            logger.warning(f"Unknown selection ID: {selection_id}")
            current_state = session_manager.get_menu_state(phone_number)
            await send_menu_for_state(phone_number, current_state)
    
    except Exception as e:
        logger.error(f"Error handling menu selection: {str(e)}")

# RESPONSE FUNCTIONS

async def send_about_response(phone_number: str):
    """
    Send About Gate Star response with back button
    """
    try:
        response_text = """🏢 **About Gate Star**

Gate Star is a leading technology services company specializing in:

✅ Custom Software Development
✅ Digital Transformation Solutions  
✅ AI & Machine Learning
✅ Cloud Services & DevOps
✅ Mobile & Web Applications

We help businesses leverage technology to achieve their goals and stay competitive in the digital age."""
        
        await send_response_with_back_button(phone_number, response_text)
    
    except Exception as e:
        logger.error(f"Error sending about response: {str(e)}")

async def send_pricing_response(phone_number: str):
    """
    Send pricing information with back button
    """
    try:
        response_text = """💰 **Pricing Information**

Our pricing is customized based on:

📋 **Project Scope:**
- Features and complexity
- Timeline requirements
- Technology stack

👥 **Team Size:**
- Number of developers needed
- Specialized skills required

⏱️ **Duration:**
- Project timeline
- Ongoing maintenance needs

📞 **Get Your Quote:**
Contact us for a free consultation and personalized pricing estimate."""
        
        await send_response_with_back_button(phone_number, response_text)
    
    except Exception as e:
        logger.error(f"Error sending pricing response: {str(e)}")

async def send_contact_response(phone_number: str):
    """
    Send contact information with back button
    """
    try:
        response_text = """📞 **Contact Gate Star**

**Get in Touch:**
📧 Email: info@gatestar.com
📱 Phone: +966-XX-XXX-XXXX
🌐 Website: www.gatestar.com

**Business Hours:**
Sunday - Thursday: 9:00 AM - 6:00 PM (Riyadh Time)

**Office Location:**
Riyadh, Saudi Arabia

We typically respond within 24 hours during business days."""
        
        await send_response_with_back_button(phone_number, response_text)
    
    except Exception as e:
        logger.error(f"Error sending contact response: {str(e)}")

async def send_web_development_response(phone_number: str):
    """
    Send web development services response
    """
    try:
        response_text = """🌐 **Web Development Services**

**What We Build:**
- Corporate websites
- E-commerce platforms
- Web applications
- Content management systems
- Progressive web apps (PWA)

**Technologies:**
- React, Vue.js, Angular
- Node.js, Python, PHP
- Database design & optimization
- Cloud deployment & hosting

**Process:**
1. Requirements analysis
2. UI/UX design
3. Development & testing
4. Deployment & maintenance

Ready to build your web presence?"""
        
        await send_response_with_back_button(phone_number, response_text)
    
    except Exception as e:
        logger.error(f"Error sending web development response: {str(e)}")

async def send_mobile_development_response(phone_number: str):
    """
    Send mobile development services response
    """
    try:
        response_text = """📱 **Mobile App Development**

**Platforms:**
- iOS (Swift, Objective-C)
- Android (Kotlin, Java)
- Cross-platform (Flutter, React Native)

**App Types:**
- Business applications
- E-commerce apps
- Social networking
- Educational platforms
- Healthcare solutions

**Features:**
- Native performance
- Offline functionality
- Push notifications
- Payment integration
- Analytics & reporting

Transform your business with mobile technology!"""
        
        await send_response_with_back_button(phone_number, response_text)
    
    except Exception as e:
        logger.error(f"Error sending mobile development response: {str(e)}")

async def send_ai_services_response(phone_number: str):
    """
    Send AI services response
    """
    try:
        response_text = """🤖 **AI & Machine Learning Services**

**Solutions:**
- Predictive analytics
- Natural language processing
- Computer vision
- Recommendation systems
- Process automation

**Technologies:**
- Python, TensorFlow, PyTorch
- Cloud AI services (AWS, Azure, GCP)
- Data pipeline development
- Model deployment & monitoring

**Applications:**
- Customer behavior analysis
- Fraud detection
- Inventory optimization
- Chatbots & virtual assistants

Unlock the power of AI for your business!"""
        
        await send_response_with_back_button(phone_number, response_text)
    
    except Exception as e:
        logger.error(f"Error sending AI services response: {str(e)}")

async def send_crm_services_response(phone_number: str):
    """
    Send CRM/ERP services response
    """
    try:
        response_text = """📊 **CRM/ERP Systems**

**CRM Features:**
- Customer management
- Sales pipeline tracking
- Marketing automation
- Performance analytics

**ERP Modules:**
- Financial management
- Inventory control
- Human resources
- Supply chain management

**Benefits:**
- Streamlined operations
- Better decision making
- Improved customer relationships
- Increased productivity

Let us digitize your business processes!"""
        
        await send_response_with_back_button(phone_number, response_text)
    
    except Exception as e:
        logger.error(f"Error sending CRM services response: {str(e)}")

async def send_technical_support_response(phone_number: str):
    """
    Send technical support response
    """
    try:
        response_text = """🔧 **Technical Support**

**Support Levels:**
- Level 1: Basic user support
- Level 2: Advanced troubleshooting
- Level 3: System development & updates

**Response Times:**
- Critical issues: 1 hour
- High priority: 4 hours
- Normal priority: 24 hours

**Support Channels:**
- Email: support@gatestar.com
- Phone: +966-XX-XXX-XXXX
- Live chat on website
- Remote assistance available

We're here to keep your systems running smoothly!"""
        
        await send_response_with_back_button(phone_number, response_text)
    
    except Exception as e:
        logger.error(f"Error sending technical support response: {str(e)}")

async def send_billing_support_response(phone_number: str):
    """
    Send billing support response
    """
    try:
        response_text = """💳 **Billing Support**

**We Can Help With:**
- Invoice inquiries
- Payment processing
- Billing disputes
- Contract modifications
- Payment plan options

**Payment Methods:**
- Bank transfer
- Credit/debit cards
- Online payment portals
- Installment plans available

**Contact Billing:**
📧 billing@gatestar.com
📞 +966-XX-XXX-XXXX (ext. 2)

Our billing team is ready to assist you!"""
        
        await send_response_with_back_button(phone_number, response_text)
    
    except Exception as e:
        logger.error(f"Error sending billing support response: {str(e)}")

async def send_consultation_response(phone_number: str):
    """
    Send consultation booking response
    """
    try:
        response_text = """📅 **Free Consultation**

**What You Get:**
- 30-minute strategy session
- Technology assessment
- Project roadmap discussion
- Cost estimation
- No obligation consultation

**How to Book:**
1. Email: consultation@gatestar.com
2. Call: +966-XX-XXX-XXXX
3. Online: www.gatestar.com/book
4. Reply here with your preferred time

**Available Times:**
Sunday - Thursday: 9 AM - 5 PM (Riyadh Time)

Ready to discuss your project? Let's schedule a call!"""
        
        await send_response_with_back_button(phone_number, response_text)
    
    except Exception as e:
        logger.error(f"Error sending consultation response: {str(e)}")

async def send_response_with_back_button(phone_number: str, response_text: str):
    """
    Send response text with back button (SINGLE message)
    """
    try:
        # Create interactive message with text + back button
        buttons_data = {
            "type": "button",
            "body": {
                "text": response_text
            },
            "action": {
                "buttons": [
                    {
                        "type": "reply",
                        "reply": {
                            "id": "BACK",
                            "title": "🔙 Back"
                        }
                    }
                ]
            }
        }
        
        await whatsapp_service.send_interactive_message(phone_number, buttons_data)
    
    except Exception as e:
        logger.error(f"Error sending response with back button: {str(e)}")