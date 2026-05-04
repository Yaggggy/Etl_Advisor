from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, UniqueConstraint, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class ToolProfile(Base):
    """ETL Tool metadata"""
    __tablename__ = "tool_profiles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    display_name = Column(String(150), nullable=False)
    base_url = Column(String(500), nullable=False)
    documentation_url = Column(String(500), nullable=False)
    category = Column(String(50), nullable=False)  # batch, streaming, hybrid
    last_refresh_time = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True, index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    documents = relationship("Document", back_populates="tool")
    features = relationship("ToolFeature", back_populates="tool")

    __table_args__ = (
        Index('idx_tool_name_active', 'name', 'is_active'),
    )


class Document(Base):
    """Raw documentation content"""
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    tool_id = Column(Integer, ForeignKey("tool_profiles.id"), nullable=False, index=True)
    url = Column(String(1000), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    content_hash = Column(String(64), unique=True, nullable=False, index=True)
    
    doc_metadata = Column(Text, nullable=True)  # JSON metadata
    is_valid = Column(Boolean, default=True, index=True)
    validation_status = Column(String(50), nullable=True)
    token_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_crawled = Column(DateTime, nullable=True)

    # Relationships
    tool = relationship("ToolProfile", back_populates="documents")
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint('tool_id', 'url', name='uq_tool_url'),
        Index('idx_document_valid_tool', 'is_valid', 'tool_id'),
    )


class DocumentChunk(Base):
    """Document chunks for embedding"""
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False)
    chunk_text = Column(Text, nullable=False)
    token_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    document = relationship("Document", back_populates="chunks")
    embeddings = relationship("Embedding", back_populates="chunk", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint('document_id', 'chunk_index', name='uq_doc_chunk_index'),
    )


class Embedding(Base):
    """Embedding vectors for FAISS index"""
    __tablename__ = "embeddings"

    id = Column(Integer, primary_key=True, index=True)
    chunk_id = Column(Integer, ForeignKey("document_chunks.id"), nullable=False, index=True)
    embedding_id = Column(Integer, nullable=False, unique=True, index=True)  # FAISS index reference
    model_name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    chunk = relationship("DocumentChunk", back_populates="embeddings")

    __table_args__ = (
        Index('idx_embedding_model_chunk', 'model_name', 'chunk_id'),
    )


class ToolFeature(Base):
    """Extracted tool features for comparison"""
    __tablename__ = "tool_features"

    id = Column(Integer, primary_key=True, index=True)
    tool_id = Column(Integer, ForeignKey("tool_profiles.id"), nullable=False, index=True)
    feature_name = Column(String(200), nullable=False)
    feature_value = Column(Text, nullable=False)
    source_url = Column(String(1000), nullable=False)  # Hyperlink to source
    source_document_id = Column(Integer, ForeignKey("documents.id"), nullable=True)
    confidence_score = Column(Float, default=0.9)  # 0-1
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    tool = relationship("ToolProfile", back_populates="features")

    __table_args__ = (
        UniqueConstraint('tool_id', 'feature_name', name='uq_tool_feature'),
        Index('idx_tool_feature_search', 'tool_id', 'feature_name'),
    )


class QueryLog(Base):
    """Log user queries for analytics"""
    __tablename__ = "query_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_query = Column(Text, nullable=False)
    selected_tools = Column(String(500), nullable=False)  # CSV
    execution_time_ms = Column(Float, nullable=False)
    success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    __table_args__ = (
        Index('idx_query_success_time', 'success', 'created_at'),
    )
