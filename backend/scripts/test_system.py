"""Test the entire system"""
import sys
sys.path.insert(0, '.')

import asyncio
from app.db.session import SessionLocal, init_db
from app.db.models import ToolProfile
from app.schemas.request import ETLQueryRequest
from app.agents import get_orchestrator
from app.core.logger import logger
from app.services.embedding import get_embedding_service
from app.services.retrieval import get_vector_store

async def test_system():
    """Run system tests"""
    print("\n" + "="*60)
    print("ETL ADVISOR - SYSTEM TEST")
    print("="*60 + "\n")
    
    all_passed = True
    
    # Test 1: Database connection
    print("Test 1: Database Connection...")
    try:
        init_db()
        db = SessionLocal()
        tool_count = db.query(ToolProfile).count()
        db.close()
        print(f"   Database connected ({tool_count} tools)")
    except Exception as e:
        print(f"   Failed: {e}")
        all_passed = False
    
    # Test 2: Gemini API
    print("\nTest 2: Gemini API Integration...")
    try:
        embedding_service = get_embedding_service()
        test_embedding = embedding_service.embed_text("test embedding")
        print(f"   Gemini API working (embedding dimension: {len(test_embedding)})")
    except Exception as e:
        print(f"   Failed: {e}")
        all_passed = False
    
    # Test 3: Vector Store
    print("\nTest 3: Vector Store (FAISS)...")
    try:
        vector_store = get_vector_store()
        stats = vector_store.get_stats()
        print(f"   Vector store ready ({stats['total_documents']} documents)")
    except Exception as e:
        print(f"   Failed: {e}")
        all_passed = False
    
    # Test 4: Requirement Analyzer
    print("\nTest 4: Requirement Analyzer Agent...")
    try:
        from app.agents.requirement_analyzer import RequirementAnalyzerAgent
        analyzer = RequirementAnalyzerAgent()
        request = ETLQueryRequest(
            use_case="batch",
            scale="enterprise",
            budget="high",
            cloud_preference="hybrid",
            realtime_needed=False,
            ease_vs_flexibility="balanced"
        )
        output = analyzer.analyze(request)
        print(f"   Analyzer working (extracted {len(output.keywords)} keywords)")
    except Exception as e:
        print(f"   Failed: {e}")
        all_passed = False
    
    # Test 5: Tool Selection
    print("\nTest 5: Tool Selection Agent...")
    try:
        from app.agents.tool_selector import ToolSelectionAgent
        selector = ToolSelectionAgent()
        selection = selector.select_tools(output)
        print(f"  Selector working ({len(selection.candidate_tools)} tools ranked)")
    except Exception as e:
        print(f"  Failed: {e}")
        all_passed = False
    
    # Test 6: Full Query Pipeline (if knowledge base has data)
    print("\nTest 6: Full Query Pipeline...")
    try:
        orchestrator = get_orchestrator()
        request = ETLQueryRequest(
            use_case="streaming",
            scale="mid-size",
            budget="medium",
            cloud_preference="cloud",
            realtime_needed=True,
            ease_vs_flexibility="balanced"
        )
        response = await orchestrator.query(request)
        
        if response.status == "success":
            print(f"   Pipeline working ({len(response.top_3_tools)} tools recommended)")
            print(f"    - Execution time: {response.execution_time_ms:.0f}ms")
            print(f"    - Confidence: {response.overall_confidence:.2%}")
            for tool in response.top_3_tools:
                print(f"    - {tool.tool_name} (rank #{tool.rank}): {tool.match_score:.2%}")
        else:
            print(f" Pipeline returned error: {response.reasoning}")
            all_passed = False
    
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        all_passed = False
    
    # Summary
    print("\n" + "="*60)
    if all_passed:
        print("ALL TESTS PASSED")
    else:
        print(" SOME TESTS FAILED")
    print("="*60 + "\n")
    
    return all_passed

if __name__ == "__main__":
    success = asyncio.run(test_system())
    sys.exit(0 if success else 1)
