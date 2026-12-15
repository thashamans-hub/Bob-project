# VS Code Ollama 64K Context Configuration

## Step-by-Step Instructions:

### Method 1: Using Settings UI (Recommended)

1. **Open Settings** in VS Code:
   - Press `Ctrl + ,` or go to File → Preferences → Settings

2. **Search for "Ollama"**:
   - In the search box, type "Ollama"

3. **Set Context Window Size**:
   ```json
   {
     "ollama.contextWindow": 65536
   }
   ```

4. **Also ensure other settings are correct**:
   ```json
   {
     "defaultModel": "your-model-name",
     "defaultCopilotLanguage": "python",
     "chat.slashCommand.enabled": true
   }
   ```

### Method 2: Using settings.json Directly

1. Open Command Palette (`Ctrl + Shift + P`)
2. Type and select: "Preferences: Open User Settings (JSON)"
3. Add these lines to the file:
   ```json
   {
     "ollama.contextWindow": 65536,
     "defaultModel": "llama3.1",
     "defaultCopilotLanguage": "python",
     "chat.slashCommand.enabled": true,
     "files.encoding": "utf8"
   }
   ```

### Method 3: Using VS Code Model Picker

1. **Open Settings UI** (`Ctrl + ,`)
2. Scroll to bottom or search for "model"
3. You'll see "Model" settings section
4. Configure the context window there

### Step 4: Verify Ollama is Running

1. Open terminal in VS Code (``Ctrl + ` ``)
2. Run: `ollama list`
3. If your model isn't listed, pull it: `ollama pull llama3.1:8b`

### Step 5: Restart VS Code

After making changes:
- Close all VS Code windows
- Reopen the workspace
- This ensures new settings take effect

## Testing the Configuration

Create a test file and run this in the Ollama chat to verify context size works:

```python
"""This should work fine with any context size."""

def test_context():
    # Simple function test
    return "Context window configured successfully!"
```

Then send it to Ollama via chat or Copilot.

## Troubleshooting

If you still see 15K limit:

1. **Check VS Code logs**: View → Command Palette → Developer: Show Run Errors
2. **Restart VS Code** completely (not just reload window)
3. **Check if you're using the correct Ollama extension**: 
   - Search Extensions for "Ollama" by OllamaCodeLLM
   - Install and enable it
4. **Look at Settings → Extensions → Ollama**:
   - Click on the extension
   - Check settings.json in that extension

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Still shows 15K limit | Fully restart VS Code, not just reload |
| Extension not showing | Update/reinstall Ollama extension |
| Model returns errors | Pull the model with `ollama pull` command |
| Context too small for task | Use llama3.1 or newer models |

## Recommended Models for 64K Context

- `llama3.1:8b` - Good balance of speed and context
- `llama3.2:1b` - Fast, good for simple tasks  
- `command-r-plus` - Long context capable
- `qwen2.5:7b` - Another solid option

Save this file as a reference for future setup needs!
