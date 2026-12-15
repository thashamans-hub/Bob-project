# Ollama 64K Context Window Setup Guide

## For VS Code Settings:

1. Open VS Code Settings (Ctrl+Shift+,)
2. Search for "Ollama" in the settings search box
3. Find or add these settings:
   ```json
   {
     "ollama.contextWindow": 65536,
     "ollama.model": "your-model-name",
     "defaultModel": "your-model-name",
     "defaultCopilotLanguage": "python"
   }
   ```

## For System Ollama (Windows):

### Option 1: Via Ollama Web Interface
1. Open https://ollama.com in your browser
2. Go to Settings → Models
3. Find your model and click Edit
4. Set context length to 65536 (or higher)
5. Save changes

### Option 2: Via Ollama Command Line
```powershell
# Pull model with quantized version for better performance
ollama pull llama3:8b-instruct-q4_0

# Or use newer models that support larger context natively
ollama pull llama3.1:8b

# Run with higher context if your model supports it
ollama run llama3.1:8b --ctx 65536 "your prompt here"
```

### Option 3: Via Ollama API
Create a file at `C:\Users\Genc\AppData\Local\Ollama\config.json`:
```json
{
  "host": "127.0.0.1:11434",
  "models": [
    {
      "name": "your-model-name",
      "modelfile": "FROM YourModel\nPARAM context_length 65536"
    }
  ]
}
```

## After Configuration:

1. Reload VS Code window (Ctrl+Shift+P → "Developer: Reload Window")
2. Restart the Ollama service if needed
3. Verify by checking the model info command output

## Testing Context Window:
```python
import requests
response = requests.post(
    "http://localhost:11434/api/chat",
    json={
        "model": "your-model",
        "messages": [{"role": "user", "content": "What is the answer to 1+1?"}],
        "options": {"num_ctx": 65536}
    }
)
print(response.json())
```

## Troubleshooting:

- If you see errors about context size, restart Ollama
- Check that your model supports the larger context (newer models like llama3.1 do)
- Quantized models (q4_0, q5_K_M) use less memory while maintaining performance
