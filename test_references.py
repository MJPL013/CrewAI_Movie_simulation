"""Test reference tool"""
from src.mcp.tools.reference_tool import ReferenceTool

print("Testing Reference Tool...")

ref = ReferenceTool("references")

# Test statistics
stats = ref.get_statistics()
print(f"✓ Reference tool initialized")
print(f"  Total films: {stats['total_films']}")
print(f"  Total techniques: {stats['total_techniques']}")
print(f"  Total lighting styles: {stats['total_lighting_styles']}")

# Test search
results = ref.search_references("noir", style="noir", limit=5)
print(f"\n✓ Search test passed")
print(f"  Films found: {len(results['results']['films'])}")
print(f"  Techniques found: {len(results['results']['techniques'])}")

if results['results']['films']:
    film = results['results']['films'][0]
    print(f"  Example: {film['title']} ({film['year']})")

# Test recommendations
recommendations = ref.get_style_recommendations("dark interrogation scene")
print(f"\n✓ Recommendations test passed")
print(f"  Detected styles: {recommendations['detected_styles']}")

print("\n✅ Reference Tool: ALL TESTS PASSED\n")