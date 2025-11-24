"""
RAG (Retrieval-Augmented Generation) Engine for Vendor Support
Retrieves best matching answers from knowledge base
"""

from vendor_knowledge_base import VENDOR_KNOWLEDGE_BASE, FLATTENED_KB
from difflib import SequenceMatcher
import re

class VendorSupportRAG:
    """RAG engine for vendor FAQ support"""
    
    def __init__(self):
        self.knowledge_base = FLATTENED_KB
        self.categories = list(VENDOR_KNOWLEDGE_BASE.keys())
    
    def normalize_text(self, text):
        """Normalize text for matching"""
        text = text.lower().strip()
        # Remove special characters but keep words
        text = re.sub(r'[?!,.]', '', text)
        return text
    
    def calculate_similarity(self, query, document):
        """Calculate similarity between query and document"""
        query_norm = self.normalize_text(query)
        doc_norm = self.normalize_text(document)
        
        # Use SequenceMatcher for similarity
        ratio = SequenceMatcher(None, query_norm, doc_norm).ratio()
        return ratio
    
    def keyword_match(self, query, document):
        """Count keyword matches"""
        query_words = set(self.normalize_text(query).split())
        doc_words = set(self.normalize_text(document).split())
        
        # Filter out common words
        common_words = {'the', 'a', 'an', 'and', 'or', 'is', 'can', 'i', 'my', 'what', 'how', 'when', 'where', 'why'}
        query_words = query_words - common_words
        doc_words = doc_words - common_words
        
        if not query_words:
            return 0
        
        matches = len(query_words & doc_words)
        return matches / len(query_words)
    
    def retrieve_answer(self, query, top_k=1):
        """
        Retrieve best matching answer from knowledge base
        Uses similarity matching and keyword matching
        """
        scores = []
        
        for doc in self.knowledge_base:
            # Calculate similarity scores
            question_similarity = self.calculate_similarity(query, doc['question'])
            keyword_similarity = self.keyword_match(query, doc['question'])
            
            # Combine scores (70% question similarity, 30% keyword match)
            combined_score = (question_similarity * 0.7) + (keyword_similarity * 0.3)
            
            scores.append({
                'score': combined_score,
                'question': doc['question'],
                'answer': doc['answer'],
                'category': doc['category']
            })
        
        # Sort by score (highest first)
        scores.sort(key=lambda x: x['score'], reverse=True)
        
        # Return top result if score is good enough
        if scores and scores[0]['score'] > 0.3:  # Threshold
            return scores[0], scores[:top_k]
        
        # No good match found
        return None, scores[:top_k]
    
    def get_category_answers(self, category):
        """Get all answers in a category"""
        if category not in self.categories:
            return None
        
        category_docs = [doc for doc in self.knowledge_base if doc['category'] == category]
        return category_docs
    
    def format_answer(self, result):
        """Format answer for display"""
        if not result:
            return None
        
        return {
            'question': result['question'],
            'answer': result['answer'],
            'category': result['category'],
            'confidence': round(result['score'] * 100, 1)
        }
    
    def search(self, query):
        """Main search method"""
        best_match, all_matches = self.retrieve_answer(query, top_k=3)
        
        if best_match:
            return {
                'found': True,
                'answer': self.format_answer(best_match),
                'alternatives': [self.format_answer(m) for m in all_matches[1:]]
            }
        else:
            return {
                'found': False,
                'message': "Sorry, I couldn't find a relevant answer. Please contact support@varunbeverages.com",
                'alternatives': [self.format_answer(m) for m in all_matches[:3]]
            }


# Initialize RAG engine
rag_engine = VendorSupportRAG()


def handle_vendor_query(message, vendor_id=None):
    """
    Main handler for vendor queries
    Uses RAG to retrieve and format answers
    """
    
    # Special commands
    message_lower = message.lower().strip()
    
    # Browse by category
    if message_lower.startswith('show '):
        category = message_lower.replace('show ', '').strip()
        docs = rag_engine.get_category_answers(category)
        
        if docs:
            response = f"📚 **{category.replace('_', ' ').title()} - Available Questions:**\n\n"
            for i, doc in enumerate(docs, 1):
                response += f"{i}. {doc['question']}\n"
            return response, []
        else:
            return f"❌ Category '{category}' not found. Available categories: {', '.join(rag_engine.categories)}", []
    
    # List all categories
    if message_lower in ['categories', 'help', 'menu']:
        response = "📋 **Available Help Categories:**\n\n"
        categories_friendly = {
            'order_policies': '📦 Order Policies',
            'refund_policies': '💰 Refund Policies',
            'return_policies': '🔄 Return Policies',
            'company_policies': '🏢 Company Policies',
            'guidelines': '📝 Guidelines',
            'vendor_benefits': '🎁 Vendor Benefits',
            'technical_support': '🔧 Technical Support',
            'general_faqs': '❓ General FAQs'
        }
        
        for cat, friendly_name in categories_friendly.items():
            response += f"• {friendly_name}\n"
        
        response += "\n**You can:**\n"
        response += "• Ask any question and I'll find the answer\n"
        response += "• Say 'show [category]' to see all questions in that category\n"
        response += "• Type 'categories' to see this menu again\n"
        
        return response, []
    
    # Use RAG to search for answer
    result = rag_engine.search(message)
    
    if result['found']:
        answer = result['answer']
        response = f"✅ **{answer['question']}**\n\n"
        response += f"{answer['answer']}\n\n"
        response += f"📂 Category: {answer['category'].replace('_', ' ').title()} | "
        response += f"Confidence: {answer['confidence']}%"
        
        if result['alternatives']:
            response += "\n\n**Similar Questions:**\n"
            for i, alt in enumerate(result['alternatives'], 1):
                response += f"{i}. {alt['question']}\n"
        
        return response, []
    else:
        response = f"🤔 {result['message']}\n\n"
        response += "**Did you mean one of these?**\n"
        
        if result['alternatives']:
            for i, alt in enumerate(result['alternatives'], 1):
                response += f"{i}. {alt['question']}\n"
        
        return response, []