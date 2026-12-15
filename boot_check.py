"""Boot verification script for JARVIS / Bob startup checks."""
import sys
import py_compile
sys.path.insert(0, r'C:\Users\Genc\Desktop\Bob')

print("=" * 70)
print("JARVIS / Bob BOOT VERIFICATION CHECK")
print("=" * 70)
print()

all_ok = True

# Test 1: core/action_loader.py
try:
    py_compile.compile(r'C:\Users\Genc\Desktop\Bob\core\action_loader.py', doraise=True)
    print("[PASS] core/action_loader.py compiles OK")
except py_compile.PyCompileError as e:
    print(f"[FAIL] core/action_loader.py syntax error: {e}")
    all_ok = False

# Test 2: actions/background_monitor.py
try:
    py_compile.compile(r'C:\Users\Genc\Desktop\Bob\actions\background_monitor.py', doraise=True)
    print("[PASS] actions/background_monitor.py compiles OK")
except py_compile.PyCompileError as e:
    print(f"[FAIL] actions/background_monitor.py syntax error: {e}")
    all_ok = False

# Test 3: actions/auto_task_scheduler.py
try:
    py_compile.compile(r'C:\Users\Genc\Desktop\Bob\actions\auto_task_scheduler.py', doraise=True)
    print("[PASS] actions/auto_task_scheduler.py compiles OK")
except py_compile.PyCompileError as e:
    print(f"[FAIL] actions/auto_task_scheduler.py syntax error: {e}")
    all_ok = False

# Test 4: core/tts.py
try:
    py_compile.compile(r'C:\Users\Genc\Desktop\Bob\core\tts.py', doraise=True)
    print("[PASS] core/tts.py compiles OK")
except py_compile.PyCompileError as e:
    print(f"[FAIL] core/tts.py syntax error: {e}")
    all_ok = False

# Test 5: actions/camera_map_controller.py
try:
    py_compile.compile(r'C:\Users\Genc\Desktop\Bob\actions\camera_map_controller.py', doraise=True)
    print("[PASS] actions/camera_map_controller.py compiles OK")
except py_compile.PyCompileError as e:
    print(f"[FAIL] actions/camera_map_controller.py syntax error: {e}")
    all_ok = False

# Test 6: core/llm_client.py
try:
    py_compile.compile(r'C:\Users\Genc\Desktop\Bob\core\llm_client.py', doraise=True)
    print("[PASS] core/llm_client.py compiles OK")
except py_compile.PyCompileError as e:
    print(f"[FAIL] core/llm_client.py syntax error: {e}")
    all_ok = False

# Test 7: actions/self_improve.py
try:
    py_compile.compile(r'C:\Users\Genc\Desktop\Bob\actions\self_improve.py', doraise=True)
    print("[PASS] actions/self_improve.py compiles OK")
except py_compile.PyCompileError as e:
    print(f"[FAIL] actions/self_improve.py syntax error: {e}")
    all_ok = False

# Test 8: core/llm_client has required methods
try:
    from core import llm_client
    lc = llm_client.LLMClient()
    assert callable(lc.chat), "LLMClient.chat not found"
    assert callable(lc.stream_chat), "LLMClient.stream_chat not found"
    print("[PASS] core/llm_client.py has required methods")
except Exception as e:
    print(f"[FAIL] core/llm_client.py missing required methods: {e}")
    all_ok = False

print()
print("=" * 70)
if all_ok:
    print("BOOT VERIFICATION COMPLETE — ALL CHECKS PASSED")
else:
    print("BOOT VERIFICATION FAILED — SEE ERRORS ABOVE")
print("=" * 70)
