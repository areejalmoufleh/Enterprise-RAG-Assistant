import os
from django.conf import settings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain_classic.chains import RetrievalQA          # تصحيح الاستيراد
from langchain_classic.prompts import PromptTemplate      # تصحيح الاستيراد
from .models import Document, Message                     # استيراد Message المنسي

def process_document(document_instance):
    """يستقبل كائن Document من Django ويقوم بفهرسته في ChromaDB"""
    # 1. تحميل PDF
    loader = PyPDFLoader(document_instance.file.path)
    pages = loader.load()

    # 2. تقطيع النص (Chunking)
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
    )
    chunks = text_splitter.split_documents(pages)

    # 3. إعداد التضمينات (Embeddings) ومخزن Chroma
    embeddings = OpenAIEmbeddings(api_key=settings.OPENAI_API_KEY)
    persist_dir = os.path.join(settings.MEDIA_ROOT, 'chroma_db', str(document_instance.id))
    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_dir
    )
    vectordb.persist()

    # 4. تحديث حالة المستند
    document_instance.processed = True
    document_instance.save()
    return vectordb


def get_answer(session, query):
    """استرجاع السياق وإنشاء الإجابة مع المصادر لجلسة محددة"""
    doc = session.document
    if not doc or not doc.processed:
        return "المستند غير جاهز بعد.", []

    # تحميل قاعدة بيانات Chroma المخزنة
    embeddings = OpenAIEmbeddings(api_key=settings.OPENAI_API_KEY)
    persist_dir = os.path.join(settings.MEDIA_ROOT, 'chroma_db', str(doc.id))
    vectordb = Chroma(persist_directory=persist_dir, embedding_function=embeddings)

    # بناء قالب التوجيه (Prompt) يطلب من النموذج الاستناد فقط على السياق
    template = """أنت مساعد ذكي يجيب فقط بناءً على السياق المقدم.
    إذا كانت الإجابة غير موجودة في السياق، قل "لا توجد معلومات كافية في المستند".
    أجب باللغة العربية الفصحى.

    السياق:
    {context}

    السؤال: {question}
    الإجابة:"""
    prompt = PromptTemplate(template=template, input_variables=["context", "question"])

    # استخدام RetrievalQA التي تعيد المصادر تلقائيًا
    qa_chain = RetrievalQA.from_chain_type(
        llm=ChatOpenAI(model="gpt-4o-mini", api_key=settings.OPENAI_API_KEY),
        chain_type="stuff",
        retriever=vectordb.as_retriever(search_kwargs={"k": 4}),
        return_source_documents=True,
        chain_type_kwargs={"prompt": prompt}
    )

    result = qa_chain({"query": query})
    answer = result['result']
    source_docs = result['source_documents']

    # تنسيق المصادر: نستخرج رقم الصفحة والنص المقتطع
    sources = []
    for doc in source_docs:
        sources.append({
            'page': doc.metadata.get('page', 'غير معروف'),
            'snippet': doc.page_content[:200] + '...'
        })

    # حفظ الرسائل في قاعدة البيانات
    Message.objects.create(session=session, role='user', content=query)
    Message.objects.create(session=session, role='assistant', content=answer, sources=sources)

    return answer, sources