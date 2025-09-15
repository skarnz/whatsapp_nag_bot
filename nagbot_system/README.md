# WhatsApp Nagbot System

A smart reminder system that integrates WhatsApp, Trello, and calendar events to send automated task reminders to team members.

## Directory Structure

```
nagbot_system/
├── config/           # Configuration files
│   ├── tasks.json    # Manual task definitions
│   └── team.json     # Team member details and preferences
├── rules/            # Nagbot rules and templates
│   └── nagbot_rules.md
├── automation/       # Automation scripts
│   └── trigger_nagbot.py
├── Trello-MCP-Server/  # Trello integration
└── README.md
```

## Components

1. **WhatsApp MCP** - Already set up in parent directory
2. **Trello MCP Server** - For task management integration
3. **Configuration Files** - Team, tasks, and preferences
4. **Rule Engine** - When and how to send reminders
5. **Automation** - Scripts to trigger the nagbot

## Setup Status

- [x] WhatsApp MCP configured and authenticated
- [x] Trello MCP Server cloned
- [ ] Configuration files created
- [ ] Rules defined
- [ ] Automation scripts created

## Usage

The nagbot will:
1. Check tasks from Trello and/or local task file
2. Apply reminder rules based on deadlines and team preferences
3. Send WhatsApp messages prefixed with "(nagbot):" to relevant team members