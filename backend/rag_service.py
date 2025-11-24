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
    
    def init_documents_table(self):
        """Initialize documents table"""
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
    
    def add_document(self, title, content, category="policy", doc_id=None):
        """Add a document"""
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
    
    def retrieve_documents(self, query, top_k=3):
        """Retrieve documents using Chroma semantic search when available,
        otherwise fall back to simple keyword matching in the SQLite table.
        """
        # Try Chroma vector search first (if configured)
        try:
            if get_chroma_collection:
                collection = get_chroma_collection()
            else:
                collection = None
        except Exception:
            collection = None

        if collection:
            try:
                # Query the vector store using the raw text query
                res = collection.query(
                    query_texts=[query],
                    n_results=top_k,
                    include=['documents', 'ids', 'distances', 'metadatas']
                )

                docs = []
                # res is a dict with keys like 'ids','documents','distances'
                documents = res.get('documents', [[]])[0]
                ids = res.get('ids', [[]])[0]
                distances = res.get('distances', [[]])[0]

                for idx, doc_text in enumerate(documents):
                    doc_id = ids[idx] if idx < len(ids) else None
                    dist = distances[idx] if idx < len(distances) else None

                    # product_text format used by build_vectorstore: Name: X\nCategory: Y\nURL: Z
                    title = doc_text.split('\n')[0].replace('Name: ', '') if doc_text else ''
                    category = ''
                    if '\n' in doc_text:
                        for line in doc_text.split('\n'):
                            if line.lower().startswith('category:'):
                                category = line.split(':', 1)[1].strip()

                    docs.append({
                        'doc_id': doc_id,
                        'title': title,
                        'content': doc_text,
                        'category': category,
                        'similarity': float(dist) if dist is not None else None
                    })

                return docs
            except Exception:
                # If Chroma query fails, fall back to sqlite keyword search
                pass

        # Fallback: simple keyword matching over sqlite documents
        query_lower = query.lower()

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute('SELECT id, title, content, category FROM documents')
        results = cursor.fetchall()
        conn.close()

        if not results:
            return []

        # Simple keyword matching
        matched = []
        for doc_id, title, content, category in results:
            title_lower = title.lower()
            content_lower = content.lower()

            # Calculate relevance score
            score = 0
            if query_lower in title_lower:
                score += 2
            if query_lower in content_lower:
                score += 1

            # Check for keyword matches
            keywords = query_lower.split()
            for keyword in keywords:
                if len(keyword) > 3:  # Skip short words
                    if keyword in title_lower:
                        score += 1
                    if keyword in content_lower:
                        score += 0.5

            if score > 0:
                matched.append({
                    'doc_id': doc_id,
                    'title': title,
                    'content': content,
                    'category': category,
                    'similarity': score
                })

        # Sort by relevance and return top_k
        matched.sort(key=lambda x: x['similarity'], reverse=True)
        return matched[:top_k]
    
    def get_all_documents(self):
        """Get all documents"""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, title, content, category FROM documents ORDER BY created_at DESC')
        results = cursor.fetchall()
        conn.close()
        
        return [
            {'id': r[0], 'title': r[1], 'content': r[2], 'category': r[3]}
            for r in results
        ]
    
    def delete_document(self, doc_id):
        """Delete a document"""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM documents WHERE doc_id = ?', (doc_id,))
        conn.commit()
        conn.close()
        
        return True
    
    def format_documents_for_context(self, documents):
        """Format retrieved documents for LLM context"""
        if not documents:
            return ""
        
        context = "📚 **Retrieved Information:**\n\n"
        for doc in documents:
            context += f"**{doc['title']}** (Category: {doc['category']})\n"
            context += f"{doc['content'][:500]}...\n\n"
        
        return context


# Initialize RAG service
rag_service = RAGService()