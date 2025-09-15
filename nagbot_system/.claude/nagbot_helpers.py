"""
Helper functions for Claude to use with the nagbot system
This file provides easy-to-use functions that handle contact resolution
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'automation'))

from contact_manager import ContactManager

# Global contact manager instance
_contact_manager = None

def get_contact_manager():
    """Get or create contact manager instance"""
    global _contact_manager
    if _contact_manager is None:
        _contact_manager = ContactManager()
    return _contact_manager

def send_nag(recipient_name: str, message: str):
    """
    Send a nagbot message to someone by name
    
    Example:
        send_nag("Diana", "Please review the design docs")
    """
    manager = get_contact_manager()
    contact = manager.find_contact(recipient_name)
    
    if not contact:
        return f"Contact '{recipient_name}' not found. Available contacts: {list(manager.contacts.keys())}"
    
    # Format the message with nagbot prefix
    full_message = f"(nagbot): {message}"
    
    # Here you would call the actual WhatsApp send function
    # For now, return what would be sent
    return {
        "recipient": contact['full_name'],
        "phone": contact['phone'],
        "message": full_message,
        "action": f"send_message('{contact['phone']}', '{full_message}')"
    }

def load_contacts_from_file(file_content: str, file_type: str = "csv"):
    """
    Load contacts from uploaded file content
    
    Args:
        file_content: The content of the uploaded file
        file_type: Either "csv" or "json"
    """
    manager = get_contact_manager()
    
    if file_type == "csv":
        # Parse CSV content
        import csv
        import io
        
        count = 0
        reader = csv.reader(io.StringIO(file_content))
        for row in reader:
            if len(row) >= 2:
                name, phone = row[0].strip(), row[1].strip()
                # Skip header row if present
                if name.lower() != "name" and not phone.lower().startswith("phone"):
                    manager.add_contact(name, phone)
                    count += 1
        
        manager.sync_all_contacts()
        return f"Loaded {count} contacts successfully"
    
    elif file_type == "json":
        import json
        data = json.loads(file_content)
        
        count = 0
        # Handle different JSON formats
        if isinstance(data, dict):
            for name, phone in data.items():
                manager.add_contact(name, str(phone))
                count += 1
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, dict) and 'name' in item and 'phone' in item:
                    manager.add_contact(item['name'], str(item['phone']))
                    count += 1
        
        manager.sync_all_contacts()
        return f"Loaded {count} contacts successfully"
    
    return "Unsupported file type"

def list_contacts():
    """List all available contacts"""
    manager = get_contact_manager()
    contacts = []
    for key, contact in manager.contacts.items():
        contacts.append(f"- {contact['full_name']} ({contact['phone']})")
    return "\n".join(contacts) if contacts else "No contacts loaded"

def find_phone(name: str):
    """Find phone number for a given name"""
    manager = get_contact_manager()
    phone = manager.get_phone_for_name(name)
    return phone if phone else f"No phone number found for '{name}'"

# Quick test function
def test_contact_system():
    """Test the contact system"""
    manager = get_contact_manager()
    
    # Add a test contact
    manager.add_contact("Test User", "15551234567", ["test", "tester"])
    
    # Find the contact
    result = send_nag("test", "This is a test message")
    print(result)
    
    # List all contacts
    print("\nAll contacts:")
    print(list_contacts())