import sqlite3
import os
from dotenv import load_dotenv

load_dotenv()

DB_PATH = 'bookings.db'

try:
    from chroma_client import get_chroma_collection
except Exception:
    get_chroma_collection = None


class RAGService:
    def __init__(self):
        self.init_documents_table()

    # ----------------------------------------------------------
    # DB SETUP
    # ----------------------------------------------------------
    def init_documents_table(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                doc_id TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                category TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        conn.commit()
        conn.close()

    # ----------------------------------------------------------
    # INSERT DOCUMENT
    # ----------------------------------------------------------
    def add_document(self, title, content, category="policy", doc_id=None):
        if not doc_id:
            doc_id = f"doc_{title.lower().replace(' ', '_')}"

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        try:
            cursor.execute('''
                INSERT OR REPLACE INTO documents (doc_id, title, content, category)
                VALUES (?, ?, ?, ?)
            ''', (doc_id, title, content, category))
            conn.commit()
            print(f"✓ Document added: {title}")
            return True
        except Exception as e:
            print(f"✗ Error adding document: {str(e)}")
            return False
        finally:
            conn.close()

    # ----------------------------------------------------------
    # RETRIEVAL (CHROMA + STRONG SQLITE FALLBACK)
    # ----------------------------------------------------------
    def retrieve_documents(self, query, top_k=3):
        query = query.lower().strip()

        # -------- Try Chroma Vector Search First ----------
        collection = None
        try:
            if get_chroma_collection:
                collection = get_chroma_collection()
        except:
            collection = None

        if collection:
            try:
                res = collection.query(
                    query_texts=[query],
                    n_results=top_k,
                    include=['documents', 'ids', 'metadatas']
                )

                docs = []
                documents = res.get('documents', [[]])[0]
                ids = res.get('ids', [[]])[0]
                metas = res.get('metadatas', [[]])[0]

                for i, doc_text in enumerate(documents):
                    meta = metas[i] if metas and i < len(metas) else {}
                    docs.append({
                        'doc_id': ids[i] if i < len(ids) else "",
                        'title': meta.get("title", "Document"),
                        'content': doc_text,
                        'category': meta.get("category", "general"),
                        'similarity': 1.0
                    })

                return docs

            except Exception as e:
                print("⚠ Chroma failed, using SQLite fallback:", e)

        # -------- Fallback: Strong Keyword Ranking --------
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT doc_id, title, content, category FROM documents')
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return []

        scored_docs = []
        for doc_id, title, content, category in rows:
            text = (title + " " + content).lower()

            score = 0

            # Exact keyword match = strong
            if query in text:
                score += 5

            # Token-based scoring
            for token in query.split():
                if len(token) < 3:
                    continue
                if token in text:
                    score += 2

            # Additional semantic relevance (common in vendor questions)
            if any(w in text for w in ["delivery", "policy", "payment", "support", "vendor"]):
                if any(w in query for w in ["delivery", "return", "payment", "refund", "time"]):
                    score += 2

            if score > 0:
                scored_docs.append({
                    'doc_id': doc_id,
                    'title': title,
                    'content': content,
                    'category': category,
                    'similarity': score
                })

        scored_docs.sort(key=lambda x: x["similarity"], reverse=True)
        return scored_docs[:top_k]

    # ----------------------------------------------------------
    # GET ALL DOCS
    # ----------------------------------------------------------
    def get_all_documents(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT id, title, content, category FROM documents ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()

        return [
            {'id': r[0], 'title': r[1], 'content': r[2], 'category': r[3]}
            for r in rows
        ]

    # ----------------------------------------------------------
    # DELETE DOC
    # ----------------------------------------------------------
    def delete_document(self, doc_id):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM documents WHERE doc_id = ?', (doc_id,))
        conn.commit()
        conn.close()
        return True

    # ----------------------------------------------------------
    # FORMAT FOR LLM CONTEXT
    # ----------------------------------------------------------
    def format_documents_for_context(self, documents):
        if not documents:
            return ""

        text = "📘 **Knowledge Base Matches:**\n\n"
        for doc in documents:
            text += f"### {doc['title']}\n"
            text += f"Category: {doc['category']}\n\n"
            text += doc['content'] + "\n\n"

        return text


rag_service = RAGService()
