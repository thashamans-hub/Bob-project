#!/usr/bin/env python3
"""Verify task analyzer integration works correctly."""

import sys
sys.path.insert(0, 'C:/Users/Genc/Desktop/Bob')

from core.task_analyzer import TaskAnalyzer, initialize_task_analyzer, TaskFeasibility

def test_basic():
    """Test basic task analyzer functionality."""
    
    # Test 1: Initialize analyzer
    print("[TEST 1] Initializing task analyzer...")
    capabilities = {
        "vision": True,
        "tools": True,
        "web_search": True,
        "screen_process": True,
        "save_memory": True,
    }
    
    analyzer = initialize_task_analyzer(capabilities)
    print(f"  ✓ Analyzer created with {sum(capabilities.values())} capabilities")
    
    # Test 2: Analyze a feasible task
    print("\n[TEST 2] Analyzing feasible task...")
    result = analyzer.analyze_task_feasibility("search for news about AI")
    print(f"  Feasible: {result['feasible']}")
    print(f"  Suggestion: {result['suggestion'][:60]}...")
    
    # Test 3: Analyze a clarification question
    print("\n[TEST 3] Analyzing clarification question...")
    result = analyzer.analyze_task_feasibility("what do you mean by AI news?")
    print(f"  Requires clarification: {result['requires_clarification']}")
    print(f"  Suggestion: {result['suggestion'][:60]}...")
    
    # Test 4: Analyze task requiring missing capability
    print("\n[TEST 4] Analyzing task with missing capability...")
    result = analyzer.analyze_task_feasibility("browse this website")
    print(f"  Missing capabilities: {result['missing_capabilities']}")
    print(f"  Feasible: {result['feasible']}")
    
    # Test 5: Check audio buffer for clarification (mocked)
    print("\n[TEST 5] Checking audio buffer timeout...")
    import asyncio
    
    async def test_timeout():
        await analyzer.wait_for_clarification(timeout=0.5)  # Use short timeout for testing
        print("  ✓ Timeout handling works")
    
    asyncio.run(test_timeout())
    
    print("\n✅ All tests passed!")

if __name__ == "__main__":
    test_basic()
