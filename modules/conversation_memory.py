"""
Conversation Memory Module
Manages conversation history for the bot to remember context
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
from collections import deque

from config import LOGS_DIR


class ConversationMemory:
    """Manages conversation history and context"""

    def __init__(self, max_history: int = 50, user_id: int = None):
        self.max_history = max_history
        self.user_id = user_id
        self.memory_file = (
            LOGS_DIR / f"conversation_{user_id}.json" if user_id else None
        )
        self.conversation_history: deque = deque(maxlen=max_history)
        self.user_preferences: Dict = {}
        self.load_memory()

    def load_memory(self):
        """Load conversation history from file"""
        if self.memory_file and self.memory_file.exists():
            try:
                with open(self.memory_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # Load last N messages
                    messages = data.get("messages", [])
                    self.conversation_history = deque(
                        messages[-self.max_history :], maxlen=self.max_history
                    )
                    self.user_preferences = data.get("preferences", {})
            except Exception as e:
                print(f"Error loading memory: {e}")

    def save_memory(self):
        """Save conversation history to file"""
        if not self.memory_file:
            return

        try:
            self.memory_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "messages": list(self.conversation_history),
                        "preferences": self.user_preferences,
                        "last_updated": datetime.now().isoformat(),
                    },
                    f,
                    indent=2,
                    ensure_ascii=False,
                )
        except Exception as e:
            print(f"Error saving memory: {e}")

    def add_message(self, role: str, content: str, model_used: str = None):
        """
        Add a message to conversation history

        Args:
            role: 'user' or 'assistant'
            content: Message content
            model_used: Which AI model was used (for assistant messages)
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "model": model_used,
        }
        self.conversation_history.append(message)
        self.save_memory()

    def get_recent_context(self, num_messages: int = 10) -> str:
        """
        Get recent conversation context as formatted string

        Args:
            num_messages: Number of recent messages to include

        Returns:
            Formatted conversation context
        """
        recent = list(self.conversation_history)[-num_messages:]
        if not recent:
            return ""

        context_lines = []
        for msg in recent:
            role = "User" if msg["role"] == "user" else "Assistant"
            content = msg["content"][:200]  # Limit length
            if len(msg["content"]) > 200:
                content += "..."
            context_lines.append(f"{role}: {content}")

        return "\n".join(context_lines)

    def get_messages_for_ai(self, num_messages: int = 10) -> List[Dict]:
        """
        Get messages formatted for AI API (OpenAI format)

        Returns:
            List of message dicts with role and content
        """
        recent = list(self.conversation_history)[-num_messages:]
        return [{"role": msg["role"], "content": msg["content"]} for msg in recent]

    def set_preference(self, key: str, value: any):
        """Set a user preference"""
        self.user_preferences[key] = value
        self.save_memory()

    def get_preference(self, key: str, default=None):
        """Get a user preference"""
        return self.user_preferences.get(key, default)

    def get_summary(self) -> str:
        """Get a summary of conversation history"""
        total = len(self.conversation_history)
        if total == 0:
            return "No conversation history yet."

        user_msgs = sum(1 for m in self.conversation_history if m["role"] == "user")
        ai_msgs = total - user_msgs

        # Get last conversation date
        last_msg = self.conversation_history[-1]
        last_date = last_msg.get("timestamp", "Unknown")

        return (
            f"Conversation Stats:\n"
            f"- Total messages: {total}\n"
            f"- Your messages: {user_msgs}\n"
            f"- AI responses: {ai_msgs}\n"
            f"- Last activity: {last_date[:10]}"
        )

    def clear_memory(self):
        """Clear conversation history"""
        self.conversation_history.clear()
        self.save_memory()

    def cleanup_old(self, days: int = 30):
        """Remove messages older than specified days"""
        cutoff = datetime.now() - timedelta(days=days)
        self.conversation_history = deque(
            [
                msg
                for msg in self.conversation_history
                if datetime.fromisoformat(msg["timestamp"]) > cutoff
            ],
            maxlen=self.max_history,
        )
        self.save_memory()


# Global conversation memory instance
conversation_memory = ConversationMemory(user_id=1711199658)  # Your Telegram ID
