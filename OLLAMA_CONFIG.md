# Ollama Configuration for Bob/JARVIS

## Current Setup Status ✅

### Active Model: **qwen2.5-coder:7b**
- Host: `http://127.0.0.1:11434/v1`
- Catalog: `ollama`
- Vision support: Enabled
- Max tools: 14
- Context window: Default (can be increased via Ollama settings)

### Pipeline Configuration
```json
{
  "stt": "whisper@openai",      // Use OpenAI Whisper for speech recognition
  "llm": "openai_compat@ollama", // Ollama as main LLM
  "tts": "system_tts@system"    // System TTS (Microsoft Zira)
}
```

### Recommended Models for Ollama

Pull these models into Ollama:
```bash
# Coding and general purpose (current model)
ollama pull qwen2.5-coder:7b

# Alternative coding models
ollama pull codestral-latest:M
ollama pull llama3.2:1b

# For better reasoning if available
ollama pull qwen2.5:7b

# For vision tasks (if needed)
ollama pull qwen2-vl:7b
```

### Setup Steps for Ollama on Windows

#### 1. Install Ollama
Download from: https://ollama.com/download/windows

#### 2. Start Ollama Service
```powershell
ollama serve
```

#### 3. Pull Models
```powershell
ollama pull qwen2.5-coder:7b
```

#### 4. Verify Connection
```python
import requests
try:
    response = requests.get("http://localhost:11434/api/tags")
    print(f"Available models: {response.json()}")
except Exception as e:
    print(f"Ollama not running: {e}")
```

#### 5. Test with Bob
Once Ollama is running with qwen2.5-coder:7b, start Bob:
```bash
python main.py
```

## Troubleshooting

### "Connection refused" errors
- Make sure Ollama is running: `ollama serve`
- Check service status: `Get-Service -Name ollama` (if installed as service)
- Verify network: `ping 127.0.0.1:11434`

### Model not found
Run: `ollama pull qwen2.5-coder:7b`

### Slow responses
Increase Ollama context window in settings:
```json
{
  "num_ctx": 8192,
  "num_gpu": -1
}
```

## Alternative Local Models

If you prefer different models, update `config/api_keys.json`:

```json
{
  "openai_compat@ollama": {
    "base_url": "http://127.0.0.1:11434/v1",
    "model": "llama3.2:1b",  // Change to your preferred model
    ...
  }
}
```

## Verification Commands

Test Ollama connection:
```powershell
curl http://localhost:11434/api/tags
```

Test model response:
```python
import requests
response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "qwen2.5-coder:7b",
        "prompt": "Hello, who are you?"
    }
)
print(response.json())
```

---
Last updated: 2026-11-11
Status: Configured for Ollama with qwen2.5-coder:7b
