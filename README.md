# 📄 مساعد المستندات الذكي – Enterprise RAG Assistant

نظام ذكاء اصطناعي يسمح للمستخدمين برفع مستندات PDF وطرح أسئلة حول محتواها،
مع عرض الإجابات **مدعومة بمصادر الصفحة والجملة الأصلية**.

<p align="center">
  <img src="screenshots/demo.gif" alt="Demo" width="80%">
</p>

---

## 🚀 الميزات

- ✅ رفع ملفات PDF ومعالجتها.
- ✅ تقطيع النصوص إلى أجزاء (Chunking) باستخدام `RecursiveCharacterTextSplitter`.
- ✅ تضمين النصوص باستخدام `OpenAI Embeddings`.
- ✅ تخزين في قاعدة بيانات متجهات `ChromaDB`.
- ✅ محادثة متعددة الأدوار مدعومة بالذاكرة.
- ✅ عرض الإجابة مع **رقم الصفحة وجزء من النص المصدر**.
- ✅ دعم اللغة العربية في الأسئلة والأجوبة.

---

## 🛠️ التقنيات المستخدمة

| التقنية | الاستخدام |
|---------|-----------|
| Django | إطار العمل الخلفي وإدارة الجلسات |
| LangChain & LangChain-Classic | بناء أنظمة RAG والسلاسل |
| OpenAI Embeddings & GPT-4o-mini | تضمين النصوص وتوليد الإجابات |
| ChromaDB | قاعدة بيانات المتجهات |
| PyPDFLoader | قراءة واستخراج نصوص PDF |
| HuggingFace Embeddings | تضمينات محلية (بديل احتياطي) |

---

## 📦 التثبيت والتشغيل

### المتطلبات
- Python 3.10+
- حساب OpenAI مع مفتاح API صالح

### 1. استنساخ المستودع
```bash
git clone https://github.com/areejalmoufleh/Enterprise-RAG-Assistant.git
cd rag-django-assistant