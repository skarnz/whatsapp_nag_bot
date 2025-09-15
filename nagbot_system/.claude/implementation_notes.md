# WhatsApp Nagbot Implementation Notes

## Quick Reference

### Testing WhatsApp Messages
```bash
# In Claude Desktop, use these commands to test:

# Search for a contact (will show phone numbers)
search_contacts("Diana")

# Send a message using phone number
send_message("14155551234", "(nagbot): Test message")

# Send to a group (use group JID)
send_message("123456789@g.us", "(nagbot): Team reminder")
```

### Running the System
1. Start WhatsApp Bridge:
   ```bash
   cd /Users/skarnz/whatsapp_nag_bot/whatsapp-mcp/whatsapp-bridge
   go run main.go
   ```

2. Keep Claude Desktop open with WhatsApp MCP connected

3. Use natural language commands:
   - "Check today's tasks and send reminders"
   - "Send Diana a reminder about the design review"
   - "List overdue tasks and nag the team"

## Contact Mapping Solution

Since WhatsApp doesn't always provide contact names, create a local mapping:

```json
// config/team.json
{
  "team_members": {
    "diana": {
      "name": "Diana Isac",
      "phone": "14155551234",
      "whatsapp_jid": "14155551234@s.whatsapp.net",
      "role": "Designer",
      "reminder_preferences": {
        "frequency": "daily",
        "time": "09:00"
      }
    }
  }
}
```

## Message Templates

### Task Reminder
```
(nagbot): Hey {name}! 🔔 Your task "{task_name}" is due {deadline}. Please update the status or let the team know if you need help!
```

### Overdue Alert
```
(nagbot): ⚠️ {name}, your task "{task_name}" is now {days} days overdue. This is blocking {dependent_tasks}. Please prioritize this today!
```

### Daily Standup Prompt
```
(nagbot): Good morning team! 🌅 Time for daily standup. Please share:
1. What you completed yesterday
2. What you're working on today
3. Any blockers
```

## Trello Integration Setup

1. Get Trello API credentials:
   - API Key: https://trello.com/app-key
   - Token: Use OAuth flow from API key page

2. Configure Trello MCP:
   ```json
   {
     "mcpServers": {
       "trello": {
         "command": "node",
         "args": ["path/to/trello-mcp-server"],
         "env": {
           "TRELLO_API_KEY": "your-key",
           "TRELLO_TOKEN": "your-token"
         }
       }
     }
   }
   ```

## Automation Options

### Option 1: Apple Shortcuts
Create a shortcut that:
1. Opens Claude Desktop
2. Pastes the nagbot command
3. Runs on schedule

### Option 2: Python Scheduler
```python
# automation/daily_nag.py
import schedule
import subprocess
import time

def trigger_nagbot():
    # Use AppleScript to control Claude Desktop
    script = '''
    tell application "Claude"
        activate
        # Send command to check tasks
    end tell
    '''
    subprocess.run(['osascript', '-e', script])

schedule.every().day.at("09:00").do(trigger_nagbot)
```

### Option 3: Manual Triggers
Set calendar reminders to manually run the nagbot

## Debugging Tips

1. **Check WhatsApp Bridge Logs**: Terminal running `go run main.go`
2. **Verify Contact Storage**: 
   ```sql
   sqlite3 whatsapp-bridge/store/messages.db
   SELECT jid, name FROM chats WHERE jid NOT LIKE '%@g.us';
   ```
3. **Test Direct API**: 
   ```bash
   curl -X POST http://localhost:8080/api/send \
     -H "Content-Type: application/json" \
     -d '{"recipient":"14155551234","message":"Test"}'
   ```