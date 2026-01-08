"""
Menu Service
Handles menu logic and FAQ responses
"""
import json
from typing import Dict, Any, Optional
from app.core.logger import logger

class MenuService:
    def __init__(self):
        self.faq_data = self._load_faq_data()
    
    def _load_faq_data(self) -> Dict[str, Any]:
        """
        Load FAQ data from JSON file
        """
        try:
            with open("app/data/faq.json", "r", encoding="utf-8") as file:
                return json.load(file)
        except FileNotFoundError:
            logger.error("FAQ data file not found")
            return {"menu_items": [], "responses": {}}
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing FAQ JSON: {str(e)}")
            return {"menu_items": [], "responses": {}}
    
    def get_main_menu(self) -> Dict[str, Any]:
        """
        Get the main interactive menu structure
        """
        menu_items = self.faq_data.get("menu_items", [])
        
        # Convert menu items to WhatsApp list format
        sections = [{
            "title": "خدماتنا",
            "rows": [
                {
                    "id": item["id"],
                    "title": item["title"],
                    "description": item["description"]
                }
                for item in menu_items
            ]
        }]
        
        return {
            "type": "list",
            "header": {
                "type": "text",
                "text": "Gate Star"
            },
            "body": {
                "text": "اختر الخدمة التي تريد معرفة المزيد عنها:"
            },
            "footer": {
                "text": "مدعوم بواسطة Gate Star"
            },
            "action": {
                "button": "عرض الخيارات",
                "sections": sections
            }
        }
    
    def get_menu_response(self, selection_id: str) -> Optional[Dict[str, Any]]:
        """
        Get the response for a menu selection
        """
        responses = self.faq_data.get("responses", {})
        return responses.get(selection_id)
    
    def reload_faq_data(self):
        """
        Reload FAQ data (useful for dynamic updates)
        """
        self.faq_data = self._load_faq_data()
        logger.info("FAQ data reloaded")