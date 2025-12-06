from django.contrib.contenttypes.models import ContentType
from django.http import HttpResponseBadRequest
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from notifications.models import Notification
from notifications.signals import notify
from .models import Message
from django.db.models import Q, OuterRef, Subquery

User = get_user_model()

@login_required
def inbox(request):
    """Show all messages received by the logged-in user."""
    latest_messages = Message.objects.filter(sender=OuterRef('sender'), recipient=request.user).order_by('-timestamp')
    messages = Message.objects.filter(pk=Subquery(latest_messages.values('pk')[:1]))

    #Sending only most recent message per conversation
    return render(request, 'messaging/inbox.html', {'messages': messages})

@login_required
def send_message(request, recipient_id):
    """Send a message to another user or redirect to existing conversation.
    Change: Only route to conversation view.
    """
    recipient = get_object_or_404(User, id=recipient_id)
    return redirect("conversation_view", username=recipient.username)

    '''
    #Check if there’s already a conversation between these two users
    existing_messages = Message.objects.filter(
        Q(sender=request.user, recipient=recipient) |
        Q(sender=recipient, recipient=request.user)
    )

    if existing_messages.exists():
        # Redirect to existing conversation view 
        return redirect('conversation_view', username=recipient.username)

    #no conversation exists 
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Message.objects.create(sender=request.user, recipient=recipient, content=content)
            notify.send(request.user, recipient=recipient, verb=f"{request.user.username} sent you a message!")
            return redirect('conversation_view', username=recipient.username)

    return render(request, 'messaging/send_message.html', {'recipient': recipient})
    '''

@login_required
def user_list(request):
    """Display a list of all users (except the logged-in one)."""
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