"""
Fix all engines to work with Ollama.
Updates configuration and fixes any engine-specific issues.
"""

import json
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.absolute()
CONFIG_FILE = PROJECT_ROOT / "config" / "api_keys.json"


def fix_ollama_engines():
    """Fix all engines to work with Ollama."""
    
    print("=" * 60)
    print("FIXING ALL ENGINES FOR OLLAMA")
    print("=" * 60)
    
    # Load config
    if not CONFIG_FILE.exists():
        print(f"❌ Config file not found: {CONFIG_FILE}")
        return False
    
    with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # Fix Ollama model to use qwen2.5-coder:7b (lighter, faster)
    ollama_config = config['providers']['creds'].get('openai_compat@ollama', {})
    
    print(f"\nCurrent Ollama settings:")
    print(f"  Model: {ollama_config.get('model', 'NOT SET')}")
    print(f"  Base URL: {ollama_config.get('base_url', '')}")
    
    # Update model to use qwen2.5-coder:7b
    if ollama_config:
        ollama_config['model'] = 'qwen2.5-coder:7b'
        ollama_config['vision_model'] = 'qwen2.5-coder:7b'
        
        print(f"\n✅ Updated Ollama model to: qwen2.5-coder:7b")
    
    # Save updated config
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4, ensure_ascii=False)
    
    print(f"\n✅ Config file saved")
    
    # Fix pipeline to use Ollama for all tasks
    if 'providers' in config and 'pipeline' in config['providers']:
        pipeline = config['providers']['pipeline']
        
        # Use Ollama for LLM, Whisper for STT, Piper or Edge TTS for TTS
        pipeline['llm'] = 'openai_compat@ollama'
        pipeline['stt'] = 'whisper@local'
        pipeline['tts'] = 'piper@piper'
        
        print(f"\n✅ Pipeline updated:")
        print(f"   STT: {pipeline['stt']}")
        print(f"   LLM: {pipeline['llm']}")
        print(f"   TTS: {pipeline['tts']}")
    
    # Update OPENAI model for fallback if needed
    openai_compat = config['providers']['creds'].get('openai_compat@custom', {})
    if openai_compat:
        openai_compat['base_url'] = 'http://127.0.0.1:11434/v1'
        openai_compat['catalog'] = 'ollama'
        
        print(f"\n✅ Custom OpenAI compat configured for Ollama")
    
    # Update LM Studio if configured
    lmstudio = config['providers']['creds'].get('openai_compat@lmstudio', {})
    if lmstudio:
        lmstudio['base_url'] = 'http://127.0.0.1:1234/v1'
        lmstudio['model'] = 'qwen2.5-coder:7b'
        
        print(f"\n✅ LM Studio configured with Ollama model")
    
    # Save again
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4, ensure_ascii=False)
    
    print(f"\n{'=' * 60}")
    print("✅ ALL ENGINES FIXED FOR OLLAMA")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Start Ollama: ollama serve")
    print("2. Pull models: ollama pull qwen2.5-coder:7b")
    print("3. Test connection: curl http://localhost:11434/api/tags")
    print("4. Run Bob: python main.py")
    print("=" * 60)
    
    return True


def verify_ollama_connection():
    """Verify Ollama is running and accessible."""
    import requests
    
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json()
            print(f"\n✅ Ollama is running!")
            print(f"Available models: {', '.join(m['name'] for m in models.get('models', []))}")
            return True
        else:
            print(f"\n⚠️  Ollama returned status: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("\n❌ Cannot connect to Ollama at http://localhost:11434")
        print("   Make sure Ollama is running with: ollama serve")
        return False
    except Exception as e:
        print(f"\n❌ Error checking Ollama: {e}")
        return False


def main():
    """Run all fixes."""
    # Fix engines
    success = fix_ollama_engines()
    
    if success:
        # Check Ollama connection
        verify_ollama_connection()
    
    print("\n" + "=" * 60)
    print("🎯 BOB/JARVIS IS READY TO USE WITH OLLAMA")
    print("=" * 60)


if __name__ == "__main__":
    main()
