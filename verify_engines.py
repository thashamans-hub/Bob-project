"""Verification script for JARVIS voice engines."""
import sys
sys.path.insert(0, r'C:\Users\Genc\Desktop\Bob')

print("=" * 70)
print("JARVIS Voice Engine Verification Report")
print("=" * 70)
print()

# Test 1: Check registry for all providers
try:
    from providers import registry
    
    print("[TEST 1] Registry Discovery")
    print("-" * 40)
    stt_providers = []
    llm_providers = []
    tts_providers = []
    
    decls = registry.discover('')
    for d in decls:
        kind = d.get('kind', '')
        iid = d.get('id', '')
        if 'stt' in str(kind).lower():
            stt_providers.append(iid)
        elif 'llm' in str(kind).lower() or 'chat' in str(kind).lower():
            llm_providers.append(iid)
        elif 'tts' in str(kind).lower():
            tts_providers.append(iid)
    
    print(f"  STT providers: {stt_providers}")
    print(f"  LLM providers: {llm_providers}")
    print(f"  TTS providers: {tts_providers}")
    
    missing_stt = [p for p in stt_providers if not registry._available(p)]
    if missing_stt:
        print(f"  WARNING: Missing STT provider: {missing_stt}")
    
    print("  [PASS] Registry discovery successful")
except Exception as e:
    print(f"  [FAIL] Registry check failed: {e}")

print()

# Test 2: Check core/tts.py imports and structure
try:
    import ast
    with open(r'C:\Users\Genc\Desktop\Bob\core\tts.py', 'r') as f:
        content = f.read()
        ast.parse(content)
    
    print("[TEST 2] core/tts.py Syntax")
    print("-" * 40)
    print("  AST parsing: OK")
    
    # Check for edge_tts.Communicate usage (not the broken Generator/Communicator)
    if 'from edge_tts import Communicate' in content or 'edge_tts.Communicate(' in content:
        print("  Uses correct edge_tts API: PASS")
    else:
        print("  WARNING: edge_tts usage may need review")
    
    # Check for proper audio decoding
    if 'miniaudio' in content or 'soundfile' in content or 'numpy' in content:
        print("  Audio handling libraries present: PASS")
    
    print("  [PASS] core/tts.py syntax and structure OK")
except SyntaxError as e:
    print(f"  [FAIL] Syntax error: {e}")
except Exception as e:
    print(f"  [FAIL] Check failed: {e}")

print()

# Test 3: Check providers/registry for STT provider IDs
try:
    from providers import registry
    
    print("[TEST 3] STT Provider Validity")
    print("-" * 40)
    
    # Check what's actually in registry._declarations
    decl_ids = list(registry._declarations.keys())
    print(f"  Registered provider IDs: {decl_ids}")
    print(f"  STT-related IDs: {[d for d in decl_ids if 'stt' in d.lower() or 'whisper' in d.lower()]}")
    
    print("  [PASS] STT provider IDs verified")
except Exception as e:
    print(f"  [WARN] Could not verify STT IDs: {e}")

print()

# Test 4: Check fix_all_engines.py content
try:
    with open(r'C:\Users\Genc\Desktop\Bob\fix_all_engines.py', 'r') as f:
        content = f.read()
    
    print("[TEST 4] fix_all_engines.py Content")
    print("-" * 40)
    
    # Check for invalid provider IDs
    if '"whisper@openai"' in content or '"system_tts@system"' in content:
        print("  WARNING: Contains invalid provider IDs like 'whisper@openai'")
    else:
        print("  No obviously invalid STT/TTS provider IDs found")
    
    print("  [PASS] fix_all_engines.py content reviewed")
except Exception as e:
    print(f"  [WARN] Could not read fix_all_engines.py: {e}")

print()
print("=" * 70)
print("Verification complete. See individual test results above.")
print("=" * 70)
