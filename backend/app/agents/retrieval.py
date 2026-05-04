from typing import Dict, Any, List
from app.schemas.agent_schema import DocumentRetrievalOutput
from app.services.retrieval import get_vector_store
from app.core.logger import logger

class DocumentRetrievalAgent:
    """Retrieve relevant documentation chunks from knowledge base"""
    
    def __init__(self):
        self.vector_store = get_vector_store()
        self.top_k = 15  # Retrieve top K chunks per query
    
    def retrieve_documents(self,
                          keywords: List[str],
                          candidate_tools: List[Dict],
                          top_k: int = 15) -> DocumentRetrievalOutput:
        """Retrieve relevant documents for candidate tools"""
        logger.info("Documentation Retrieval Agent: Starting retrieval")
        
        all_chunks = []
        query = " ".join(keywords)  # Combine keywords into query
        
        # Retrieve for each candidate tool
        tool_names = [t["tool_name"] for t in candidate_tools]
        
        for tool_name in tool_names:
            try:
                chunks = self.vector_store.search_by_tool(query, tool_name, top_k=5)
                all_chunks.extend(chunks)
                logger.info(f"Retrieved {len(chunks)} chunks for {tool_name}")
            except Exception as e:
                logger.warning(f"Failed to retrieve documents for {tool_name}: {e}")
        
        # Sort by similarity and get top K
        all_chunks.sort(key=lambda x: x.get('similarity', 0), reverse=True)
        all_chunks = all_chunks[:top_k]
        
        # Calculate average confidence
        if all_chunks:
            avg_confidence = sum(c.get('similarity', 0) for c in all_chunks) / len(all_chunks)
        else:
            avg_confidence = 0.5
        
        logger.info(f"Retrieved total {len(all_chunks)} chunks with confidence {avg_confidence:.2f}")
        
        return DocumentRetrievalOutput(
            relevant_chunks=all_chunks,
            retrieval_confidence=avg_confidence,
            total_chunks_retrieved=len(all_chunks)
        )
