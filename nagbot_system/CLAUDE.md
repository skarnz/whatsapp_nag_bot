# WhatsApp Nagbot System - Project Context

## Overview
Building an automated reminder system that sends WhatsApp messages to team members based on tasks from Trello/manual configuration and calendar events. Messages are prefixed with "(nagbot):" to identify automated reminders.

## Current Status

### ✅ Completed
1. **WhatsApp MCP Setup**
   - WhatsApp bridge running and authenticated
   - MCP server configured in Claude Desktop
   - Can send/receive messages via API

2. **Trello MCP Server**
   - Cloned and ready for configuration
   - Provides full Trello board/card management

3. **Directory Structure**
   ```
   nagbot_system/
   ├── config/           # Configuration files
   ├── rules/            # Nagbot rules and templates
   ├── automation/       # Automation scripts
   └── Trello-MCP-Server/  # Trello integration
   ```

### 🐛 Known Issues

#### WhatsApp Contact Names Not Loading
- **Issue**: Contacts appear as phone numbers only, not names
- **Cause**: WhatsApp Web API doesn't always sync contact names from phone
- **Location**: `whatsapp-bridge/main.go:991` - `GetContact` returns empty names
- **Workaround Options**:
  1. Maintain a local contact mapping in `config/team.json`
  2. Use phone numbers directly with nicknames in our config
  3. Wait for WhatsApp to sync (can take time after initial auth)

## Architecture Decision

**Chosen Approach**: Claude Desktop with Manual Triggers
- User asks Claude to check tasks and send reminders
- Claude reads task sources (Trello/local files)
- Generates contextual messages with AI
- Sends via WhatsApp MCP with "(nagbot):" prefix

## Implementation Plan

### Phase 1: Configuration Setup
1. Create `config/team.json` with team member details
2. Create `config/tasks.json` for manual task tracking
3. Create `rules/nagbot_rules.md` with reminder logic

### Phase 2: Trello Integration
1. Configure Trello MCP Server
2. Set up API credentials
3. Test pulling tasks from boards

### Phase 3: Automation
1. Create trigger scripts
2. Set up scheduling (cron/calendar)
3. Test end-to-end workflow

## Technical Notes

### WhatsApp MCP Tools Available
- `search_contacts(query)` - Search by name/number
- `send_message(recipient, message)` - Send text messages
- `list_messages()` - Read message history
- `list_chats()` - Get available chats

### Sending Messages
```python
# Format: Phone number with country code, no symbols
recipient = "14155551234"  # US number
recipient = "447700900123"  # UK number

# For groups, use JID
recipient = "123456789@g.us"
```

### Contact Name Resolution
The WhatsApp bridge stores contacts in SQLite:
- Database: `whatsapp-bridge/store/messages.db`
- Table: `chats` (contains both individual and group chats)
- Fields: `jid`, `name`, `last_message_time`

## Contact Management System

### Loading Contacts
When you provide a contact file (CSV or JSON), I'll use the contact manager to:
1. Import all contacts into the local database
2. Sync names to the WhatsApp database
3. Enable name-based messaging

### Using Contacts
Once contacts are loaded, you can naturally say:
- "Send Diana a reminder about the design review"
- "Message John about the overdue task"
- "Send a nag to the team lead"

The system will:
1. Look up the contact by name (or alias)
2. Get their phone number
3. Send the message with "(nagbot):" prefix

### Contact File Formats

**CSV Format:**
```csv
Name,Phone
Diana Isac,14155551234
John Smith,447700900123
```

**JSON Format:**
```json
{
  "Diana Isac": "14155551234",
  "John Smith": "447700900123"
}
```

### Manual Contact Management
```bash
# Add a contact
python automation/contact_manager.py add "Diana Isac" "14155551234"

# Sync all contacts to WhatsApp DB
python automation/contact_manager.py sync

# Import from CSV
python automation/contact_manager.py import contacts.csv
```

## Next Steps
1. Upload your contact file (CSV or JSON with names and phone numbers)
2. Get team workflow documents
3. Define reminder rules and timing
4. Test sending messages using names