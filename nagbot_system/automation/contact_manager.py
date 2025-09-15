#!/usr/bin/env python3
"""
WhatsApp Contact Manager
Maintains a persistent mapping of names to phone numbers and syncs with WhatsApp database
"""

import json
import sqlite3
import os
from typing import Dict, Optional, Tuple
from datetime import datetime

class ContactManager:
    def __init__(self, config_path: str = "../config/contacts.json"):
        self.config_path = config_path
        self.contacts_db_path = "../config/contacts_cache.db"
        self.whatsapp_db_path = "../whatsapp-bridge/store/messages.db"
        self.contacts = {}
        self._init_cache_db()
        self.load_contacts()
    
    def _init_cache_db(self):
        """Initialize local contacts cache database"""
        conn = sqlite3.connect(self.contacts_db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                phone_number TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                aliases TEXT,
                whatsapp_jid TEXT,
                last_updated TIMESTAMP,
                notes TEXT
            )
        """)
        conn.commit()
        conn.close()
    
    def load_contacts(self):
        """Load contacts from JSON config file"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                data = json.load(f)
                self.contacts = data.get('contacts', {})
        return self.contacts
    
    def save_contacts(self):
        """Save contacts back to JSON config"""
        with open(self.config_path, 'w') as f:
            json.dump({'contacts': self.contacts}, f, indent=2)
    
    def add_contact(self, name: str, phone: str, aliases: list = None):
        """Add or update a contact"""
        contact_key = name.lower().replace(' ', '_')
        self.contacts[contact_key] = {
            'full_name': name,
            'phone': phone,
            'aliases': aliases or [name.lower(), name.split()[0].lower()],
            'whatsapp_jid': f"{phone}@s.whatsapp.net"
        }
        self.save_contacts()
        self._update_cache_db(contact_key)
        self._sync_to_whatsapp_db(phone, name)
        return contact_key
    
    def _update_cache_db(self, contact_key: str):
        """Update the local cache database"""
        contact = self.contacts[contact_key]
        conn = sqlite3.connect(self.contacts_db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO contacts 
            (phone_number, full_name, aliases, whatsapp_jid, last_updated)
            VALUES (?, ?, ?, ?, ?)
        """, (
            contact['phone'],
            contact['full_name'],
            json.dumps(contact.get('aliases', [])),
            contact['whatsapp_jid'],
            datetime.now().isoformat()
        ))
        conn.commit()
        conn.close()
    
    def _sync_to_whatsapp_db(self, phone: str, name: str):
        """Sync contact name to WhatsApp database"""
        try:
            jid = f"{phone}@s.whatsapp.net"
            conn = sqlite3.connect(self.whatsapp_db_path)
            cursor = conn.cursor()
            
            # Check if chat exists
            cursor.execute("SELECT name FROM chats WHERE jid = ?", (jid,))
            result = cursor.fetchone()
            
            if result:
                # Update existing chat
                cursor.execute("UPDATE chats SET name = ? WHERE jid = ?", (name, jid))
                print(f"Updated WhatsApp contact: {name} ({phone})")
            else:
                # Insert new chat entry
                cursor.execute("""
                    INSERT INTO chats (jid, name, last_message_time)
                    VALUES (?, ?, ?)
                """, (jid, name, datetime.now().isoformat()))
                print(f"Added WhatsApp contact: {name} ({phone})")
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error syncing to WhatsApp DB: {e}")
    
    def find_contact(self, query: str) -> Optional[Dict]:
        """Find contact by name, alias, or phone number"""
        query_lower = query.lower()
        
        # Check direct matches
        for key, contact in self.contacts.items():
            if (query_lower == key or 
                query_lower == contact['full_name'].lower() or
                query in contact['phone'] or
                query_lower in [a.lower() for a in contact.get('aliases', [])]):
                return contact
        
        # Check partial matches
        for key, contact in self.contacts.items():
            if (query_lower in contact['full_name'].lower() or
                any(query_lower in alias.lower() for alias in contact.get('aliases', []))):
                return contact
        
        return None
    
    def get_phone_for_name(self, name: str) -> Optional[str]:
        """Get phone number for a given name"""
        contact = self.find_contact(name)
        return contact['phone'] if contact else None
    
    def sync_all_contacts(self):
        """Sync all contacts to WhatsApp database"""
        for contact_key, contact in self.contacts.items():
            self._sync_to_whatsapp_db(contact['phone'], contact['full_name'])
        print(f"Synced {len(self.contacts)} contacts to WhatsApp database")
    
    def import_from_csv(self, csv_path: str):
        """Import contacts from CSV file (name,phone format)"""
        import csv
        count = 0
        with open(csv_path, 'r') as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) >= 2:
                    name, phone = row[0].strip(), row[1].strip()
                    self.add_contact(name, phone)
                    count += 1
        print(f"Imported {count} contacts from CSV")
        return count

# CLI usage
if __name__ == "__main__":
    import sys
    
    manager = ContactManager()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "add" and len(sys.argv) >= 4:
            name = sys.argv[2]
            phone = sys.argv[3]
            manager.add_contact(name, phone)
            print(f"Added contact: {name} - {phone}")
            
        elif command == "sync":
            manager.sync_all_contacts()
            
        elif command == "import" and len(sys.argv) >= 3:
            csv_file = sys.argv[2]
            manager.import_from_csv(csv_file)
            
        elif command == "find" and len(sys.argv) >= 3:
            query = sys.argv[2]
            contact = manager.find_contact(query)
            if contact:
                print(f"Found: {contact['full_name']} - {contact['phone']}")
            else:
                print(f"No contact found for: {query}")
    else:
        print("Usage:")
        print("  python contact_manager.py add 'Name' 'PhoneNumber'")
        print("  python contact_manager.py sync")
        print("  python contact_manager.py import contacts.csv")
        print("  python contact_manager.py find 'Name or Phone'")