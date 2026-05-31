from django.shortcuts import render

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from .models import Document, ChatSession, Message
from .services import process_document, get_answer

def upload_document(request):
    if request.method == 'POST':
        file = request.FILES.get('document')
        if file:
            doc = Document.objects.create(file=file, original_name=file.name)
            # استدعاء الفهرسة (يمكن أن يكون غير متزامن لمشروع حقيقي)
            process_document(doc)
            # إنشاء جلسة محادثة جديدة
            session = ChatSession.objects.create(document=doc)
            return redirect('assistant:chat', session_id=session.id)
    return render(request, 'assistant/upload.html')

def chat_view(request, session_id):
    session = get_object_or_404(ChatSession, id=session_id)
    messages = session.messages.all().order_by('timestamp')
    return render(request, 'assistant/chat.html', {
        'session': session,
        'messages': messages
    })

# نقطة API للتعامل مع الأسئلة عبر AJAX
def ask_question(request):
    if request.method == 'POST':
        session_id = request.POST.get('session_id')
        query = request.POST.get('query')
        session = get_object_or_404(ChatSession, id=session_id)
        answer, sources = get_answer(session, query)
        # إعادة أحدث رسالة مساعد مع مصادرها
        return JsonResponse({
            'answer': answer,
            'sources': sources
        })
