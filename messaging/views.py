from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .models import Message

User = get_user_model()

@login_required
def inbox(request):
    """Show all messages received by the logged-in user."""
    messages = Message.objects.filter(recipient=request.user).order_by('-timestamp')
    return render(request, 'messaging/inbox.html', {'messages': messages})


@login_required
def send_message(request, recipient_id):
    """Send a message to another user."""
    recipient = get_object_or_404(User, id=recipient_id)

    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Message.objects.create(sender=request.user, recipient=recipient, content=content)
        return redirect('inbox')

    return render(request, 'messaging/send_message.html', {'recipient': recipient})


@login_required
def user_list(request):
    """Display a list of all users (except the logged-in one)."""
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'messaging/user_list.html', {'users': users})