# Source / AI Citation [AI-CITE GROUP]
# Description: Group messaging structure to support multi-user chats.
# AI Use: Generated with ChatGPT on 2025-12-07
#   Prompt: "Show me how to update a basic Django messaging model so it supports
#   group chats in addition to direct messages."
# Notes: Minor adjustments made to match project field names.

from django.db import models
from django.conf import settings




class Conversation(models.Model):
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="conversations",
    )
     # [AI-CITE GROUP] Group messaging structure (name + is_group pattern)
    name = models.CharField(max_length=255, null=True, blank=True)
    is_group = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        names = ", ".join([u.username for u in self.participants.all()])
        label = self.name or names
        return f"Conversation: {label}"


class Message(models.Model):
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
        null=True,
        blank=True, 
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_messages"
    )
    # [AI-CITE GROUP] Design choice: recipient nullable for group messages
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="received_messages",
        null=True,
        blank=True, 
    )
    content = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        if self.recipient:
            return f"From {self.sender} to {self.recipient}: {self.content[:30]}"
        return f"From {self.sender} in {self.conversation}: {self.content[:30]}"
