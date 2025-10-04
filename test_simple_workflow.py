"""Simple workflow test with local LLM"""
import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.film_previs_crew.main import WorkflowManager

async def test_workflow():
    """Test complete workflow"""
    print("="*80)
    print("TESTING COMPLETE WORKFLOW WITH LOCAL LLM + MCP")
    print("="*80)
    
    # Simple prompt for testing
    SIMPLE_PROMPT = """
    Two people talking in a cafe. Natural lighting. Intimate dialogue scene.
    """
    
    print(f"\nPrompt: {SIMPLE_PROMPT.strip()}\n")
    
    try:
        # Initialize manager
        print("1. Initializing WorkflowManager...")
        manager = WorkflowManager()
        print("   ✓ Manager created")
        
        # Setup MCP
        print("\n2. Setting up MCP...")
        await manager.setup_mcp()
        print("   ✓ MCP setup complete")
        
        # Enrich context
        print("\n3. Enriching context with MCP...")
        await manager.enrich_context_with_mcp(SIMPLE_PROMPT)
        print("   ✓ Context enriched")
        
        # Generate brief
        print("\n4. Generating creative brief...")
        manager.execute_initial_brief(SIMPLE_PROMPT)
        print("   ✓ Brief generated")
        
        # Run feedback loop (max 2 iterations for testing)
        print("\n5. Running feedback loop...")
        success = manager.run_feedback_loop()
        
        if success:
            print("   ✓ APPROVED!")
        else:
            print("   ⚠ Max iterations reached (this is OK for testing)")
        
        # Store in MCP
        print("\n6. Storing in MCP memory...")
        await manager.store_result_in_mcp("test-workflow-001")
        print("   ✓ Stored in memory")
        
        # Save outputs
        print("\n7. Saving outputs...")
        output_dir = manager.save_outputs()
        print(f"   ✓ Saved to: {output_dir}")
        
        # Cleanup
        print("\n8. Cleaning up MCP...")
        await manager.teardown_mcp()
        print("   ✓ Cleanup complete")
        
        print("\n" + "="*80)
        print("✅ WORKFLOW TEST COMPLETED SUCCESSFULLY")
        print("="*80)
        
        return 0
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(test_workflow())
    sys.exit(exit_code)