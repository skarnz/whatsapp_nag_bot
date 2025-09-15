package main

import (
    "context"
    "database/sql"
    "fmt"
    _ "github.com/mattn/go-sqlite3"
)

// This script updates the chats table with proper contact names
// Run this after you've verified contacts are showing with names in WhatsApp Web

func main() {
    db, err := sql.Open("sqlite3", "../whatsapp-bridge/store/messages.db")
    if err != nil {
        panic(err)
    }
    defer db.Close()

    // Add your contacts here
    contacts := map[string]string{
        "14155551234@s.whatsapp.net": "Diana Isac",
        "447700900123@s.whatsapp.net": "John Smith",
        // Add more as needed
    }

    for jid, name := range contacts {
        _, err := db.Exec("UPDATE chats SET name = ? WHERE jid = ?", name, jid)
        if err != nil {
            fmt.Printf("Error updating %s: %v\n", jid, err)
        } else {
            fmt.Printf("Updated %s -> %s\n", jid, name)
        }
    }
}