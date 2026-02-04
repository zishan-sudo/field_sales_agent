"""Vector store implementation for conversation memory."""

import os
from typing import List, Dict, Any, Optional
from datetime import datetime

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    print("Warning: ChromaDB not installed. Vector memory will be disabled.")

from ..utils.config import get_settings
from ..utils.logger import get_logger

logger = get_logger(__name__)


class VectorStore:
    """Vector store for conversation memory using ChromaDB."""
    
    def __init__(self):
        self.settings = get_settings()
        self.client = None
        self.collection = None
        self.enabled = CHROMADB_AVAILABLE
        
        if self.enabled:
            self._initialize()
    
    def _initialize(self):
        """Initialize ChromaDB client and collection."""
        try:
            # Create persist directory if it doesn't exist
            persist_dir = os.path.abspath(self.settings.chroma_persist_dir)
            os.makedirs(persist_dir, exist_ok=True)
            
            # Initialize ChromaDB client
            self.client = chromadb.PersistentClient(
                path=persist_dir,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=False
                )
            )
            
            # Get or create collection
            try:
                self.collection = self.client.get_collection("conversations")
                logger.info("Connected to existing conversations collection")
            except Exception:
                self.collection = self.client.create_collection(
                    name="conversations",
                    metadata={"description": "Field sales agent conversation memory"}
                )
                logger.info("Created new conversations collection")
                
        except Exception as e:
            logger.error(f"Failed to initialize vector store: {e}")
            self.enabled = False
    
    async def add_conversation(self, 
                            session_id: str,
                            user_input: str,
                            agent_response: str,
                            metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Add conversation to vector store."""
        if not self.enabled:
            return False
        
        try:
            # Create document text
            document = f"User: {user_input}\nAgent: {agent_response}"
            
            # Create metadata
            doc_metadata = {
                "session_id": session_id,
                "timestamp": datetime.utcnow().isoformat(),
                "user_input": user_input,
                "agent_response": agent_response
            }
            
            if metadata:
                doc_metadata.update(metadata)
            
            # Add to collection
            self.collection.add(
                documents=[document],
                metadatas=[doc_metadata],
                ids=[f"{session_id}_{datetime.utcnow().timestamp()}"]
            )
            
            logger.debug(f"Added conversation to vector store for session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add conversation to vector store: {e}")
            return False
    
    async def search_conversations(self,
                                 query: str,
                                 session_id: Optional[str] = None,
                                 limit: int = 5) -> List[Dict[str, Any]]:
        """Search for relevant conversations."""
        if not self.enabled:
            return []
        
        try:
            # Build where clause if session_id is specified
            where_clause = {"session_id": session_id} if session_id else None
            
            # Search
            results = self.collection.query(
                query_texts=[query],
                n_results=limit,
                where=where_clause
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    formatted_results.append({
                        "document": doc,
                        "metadata": results['metadatas'][0][i] if results['metadatas'] and results['metadatas'][0] else {},
                        "distance": results['distances'][0][i] if results['distances'] and results['distances'][0] else 0
                    })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Failed to search conversations: {e}")
            return []
    
    async def get_session_history(self, session_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get conversation history for a session."""
        if not self.enabled:
            return []
        
        try:
            # Get all documents for session
            results = self.collection.get(
                where={"session_id": session_id},
                limit=limit,
                include=["documents", "metadatas"]
            )
            
            # Format and sort by timestamp
            conversations = []
            if results['documents'] and results['metadatas']:
                for doc, metadata in zip(results['documents'], results['metadatas']):
                    conversations.append({
                        "document": doc,
                        "metadata": metadata,
                        "timestamp": metadata.get('timestamp', '')
                    })
                
                # Sort by timestamp (most recent first)
                conversations.sort(key=lambda x: x['timestamp'], reverse=True)
            
            return conversations
            
        except Exception as e:
            logger.error(f"Failed to get session history: {e}")
            return []
    
    async def delete_session(self, session_id: str) -> bool:
        """Delete all conversations for a session."""
        if not self.enabled:
            return False
        
        try:
            # Get all document IDs for session
            results = self.collection.get(
                where={"session_id": session_id},
                include=["documents"]
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Deleted {len(results['ids'])} conversations for session {session_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to delete session: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics."""
        if not self.enabled:
            return {"enabled": False}
        
        try:
            count = self.collection.count()
            return {
                "enabled": True,
                "total_conversations": count,
                "collection_name": "conversations"
            }
        except Exception as e:
            logger.error(f"Failed to get vector store stats: {e}")
            return {"enabled": True, "error": str(e)}


# Global vector store instance
vector_store = VectorStore()
