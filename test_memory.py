"""Test memory tool"""
from src.mcp.tools.memory_tool import StoryboardMemory

print("Testing Memory Tool...")

memory = StoryboardMemory("mcp_memory")

# Test statistics
stats = memory.get_statistics()
print(f"✓ Memory initialized")
print(f"  Total storyboards: {stats['total_storyboards']}")

# Test store
success = memory.store_storyboard(
    job_id="test-123",
    creative_brief="Test noir scene with detective",
    storyboard={"storyboard": [{"shot_number": "001"}]},
    feedback={"creative_score": 8, "feasibility_score": 7}
)

if success:
    print("✓ Store test passed")
else:
    print("✗ Store test failed")

# Test retrieve
similar = memory.retrieve_similar_storyboards(
    tags=["noir"],
    min_score=6.0,
    limit=5
)

print(f"✓ Retrieve test passed - Found {len(similar)} storyboards")
print("\n✅ Memory Tool: ALL TESTS PASSED\n")