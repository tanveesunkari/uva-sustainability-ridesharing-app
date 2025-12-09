# Source / AI Citation [AI-CITE GROUP-VIEWS]
# Description: Logic for creating and viewing group conversations, including
#   adding multiple participants, validating membership, and sending messages
#   within a group chat thread
# Prompt: "How do I update my Django messaging views so they support creating
#   group chats and posting messages inside group conversations?"
# AI Use: Guidance generated with ChatGPT on 2025-12-07
# Notes: Integrated AI-suggested structure into the existing direct-messaging views.
#Prompt: I want most recent message sent from the user to display and none of their other messages 2025-12-09
#Notes: Used code provided by ChatGPT to make our inbox more user friendly

"""
Source: Adapted from Django notifications-hq repo documentation
Notes: Repo contained information on how to use notify.send() as well as the methods for marking notifications as read/delete
Repo link: https://github.com/django-notifications/django-notifications
"""

from django.contrib.contenttypes.models import ContentType
from django.http import HttpResponseBadRequest
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db.models import Q

from notifications.models import Notification
from notifications.signals import notify

from .models import Message, Conversation
from django.db.models import OuterRef, Subquery


User = get_user_model()

@login_required
def inbox(request):

    latest_incoming = Message.objects.filter(
        sender = OuterRef("sender"),
        recipient = request.user,
        conversation__isnull = True,
    ).order_by("-timestamp")



    messages = (
        Message.objects
        .filter(pk = Subquery(latest_incoming.values("pk")[:1]))
        .select_related('sender', 'recipient')
        .order_by('-timestamp')
    )

    # [AI-CITE GROUP-VIEWS] List group conversations user belongs to
    group_conversations = (
        Conversation.objects
        .filter(is_group=True, participants=request.user)
        .prefetch_related('participants', 'messages')
        .distinct()
    )

    return render(request, 'messaging/inbox.html', {
        'messages': messages,
        'group_conversations': group_conversations,
    })

@login_required
def send_message(request, recipient_id):
    recipient = get_object_or_404(User, id=recipient_id)

    #Check if there’s already a conversation between these two users
    existing_messages = Message.objects.filter(
        Q(sender=request.user, recipient=recipient) |
        Q(sender=recipient, recipient=request.user)
    )

    if existing_messages.exists():
        return redirect('conversation_view', username=recipient.username)

    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Message.objects.create(sender=request.user, recipient=recipient, content=content)
            notify.send(request.user, recipient=recipient, verb=f"{request.user.username} sent you a message!")
            return redirect('conversation_view', username=recipient.username)

    return render(request, 'messaging/send_message.html', {'recipient': recipient})

@login_required
def user_list(request):
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'messaging/user_list.html', {'users': users})


@login_required
def conversation_view(request, username):
    other_user = get_object_or_404(User, username=username)

    # Mark messages received as read
    Message.objects.filter(sender=other_user, recipient=request.user, is_read=False).update(is_read=True)

    # Get all messages between two users
    messages = Message.objects.filter(
        Q(sender=request.user, recipient=other_user) |
        Q(sender=other_user, recipient=request.user)
    ).order_by('timestamp')

    # Clear notifications from that user
    ct = ContentType.objects.get_for_model(other_user.__class__)
    request.user.notifications.unread().filter(actor_content_type=ct, actor_object_id=other_user.pk).delete()

    # Handle sending a new message in the same thread
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(
                sender=request.user,
                recipient=other_user,
                content=content
            )
            notify.send(request.user, recipient=other_user, verb=f"{request.user.username} sent you a message!")

        return redirect('conversation_view', username=other_user.username)

    return render(request, 'messaging/conversation.html', {
        'other_user': other_user,
        'messages': messages,
    })

@login_required
def clear_notification(request, pk):
    if request.method == "POST":
        notification = Notification.objects.get(pk=pk, recipient=request.user)
        notification.mark_as_read()
        notification.save()

        redirect_link = request.POST.get("redirect")
        return redirect(redirect_link)
    else:
        return HttpResponseBadRequest("error clearing the notification")

@login_required
def clear_all_notifications(request):
    if request.method == "POST":
        notifications = Notification.objects.filter(recipient=request.user)
        for notification in notifications:
            notification.delete()

        redirect_link = request.POST.get("redirect")
        return redirect(redirect_link)
    else:
        return HttpResponseBadRequest("error clearing the notification")

# [AI-CITE GROUP-VIEWS] Group creation logic suggested by AI
@login_required
def create_group_conversation(request):
    users = User.objects.exclude(id=request.user.id)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        member_ids = request.POST.getlist('members')

        if member_ids:
            convo = Conversation.objects.create(
                name=name or None,
                is_group=True,
            )

            convo.participants.add(request.user)
            convo.participants.add(*User.objects.filter(id__in=member_ids))

            return redirect('group_conversation_view', conversation_id=convo.id)

    return render(request, 'messaging/create_group.html', {
        'users': users,
    })

# [AI-CITE GROUP-VIEWS] Group message-thread logic suggested by AI
@login_required
def group_conversation_view(request, conversation_id):
    """
    View a specific group conversation and send messages in it.
    """
    convo = get_object_or_404(
        Conversation,
        id=conversation_id,
        is_group=True,
        participants=request.user,
    )
    messages = convo.messages.select_related('sender').order_by('timestamp')
    participants = convo.participants.all()

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(
                sender=request.user,
                conversation=convo,
                content=content,
            )
            for participant in participants:
                if participant.id != request.user.id:
                    notify.send(request.user, recipient=participant, verb=f"{request.user.username} sent you a message in group {convo.name}!")
            return redirect('group_conversation_view', conversation_id=convo.id)

    return render(request, 'messaging/group_conversation.html', {
        'conversation': convo,
        'messages': messages,
    })