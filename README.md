# Computer Control Agent

AI-powered computer control system via Telegram bot with hybrid AI (GLM-5 + Qwen 3.5)

## Features

- **AI Vision**: Analyze screen and find UI elements using local Qwen 3.5
- **App Control**: Open, close, focus applications (Zoom, OBS, FTNN)
- **File Management**: Read, move, edit files with OS protection
- **Screenshot**: Take screenshots and analyze with AI
- **OBS Control**: Via WebSocket (start/stop recording, switch scenes)
- **System Monitoring**: CPU, memory, disk usage
- **Model Switching**: Switch between AI models on-the-fly
- **Usage Monitoring**: Track cloud API usage and costs

## AI Architecture

- **Primary**: GLM-5 (cloud via NVIDIA API)
- **Fallback**: Qwen 3.5 (local via Ollama)
- **Screenshots**: Always use Qwen 3.5 (local)

## Quick Start

### 1. Configure Settings

Edit `config.py`:

```python
# Your Telegram Bot Token (from @BotFather)
TELEGRAM_BOT_TOKEN = "your_token_here"

# Your Telegram User ID (from @userinfobot)
ALLOWED_USER_ID = 123456789

# Your NVIDIA API Key (optional, for GLM-5)
NVIDIA_API_KEY = "your_key_here"
```

### 2. Setup Ollama

Install Ollama and pull Qwen 3.5:

```bash
ollama pull qwen3.5:4b
ollama serve
```

### 3. Run the Bot

**Option A - Manual Start:**

```bash
python main.py
```

**Option B - Using the batch file:**

```bash
start_bot.bat
```

**Option C - Auto-start on Windows boot:**

A shortcut has been created in your Windows Startup folder. The bot will start automatically when you log in.

To disable auto-start:
- Open Task Manager → Startup tab
- Disable "ComputerControlAgent"

Or delete the file:
```
C:\Users\ming6\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\ComputerControlAgent.bat
```

## Telegram Commands

### AI & Vision
- `/ai <task>` - Execute AI task
- `/analyze` - Analyze current screen
- `/screenshot` - Take screenshot
- `/click <x> <y>` or `<description>` - Click on screen
- `/type <text>` - Type text

### App Control
- `/open <app>` - Open application
- `/close <app>` - Close application
- `/focus <app>` - Focus application
- `/apps` - List running apps

### File Management
- `/list <path>` - List directory
- `/read <file>` - Read file
- `/move <src> <dst>` - Move file
- `/edit <file> <content>` - Edit file

### OBS Control
- `/obs start` - Start recording
- `/obs stop` - Stop recording
- `/obs scene <name>` - Switch scene
- `/obs scenes` - List scenes
- `/obs status` - Recording status

### System & Settings
- `/system` - System stats
- `/usage` - Model usage statistics
- `/switchmodel <model>` - Switch AI model
- `/models` - List available models
- `/config` - Show configuration

## Button Menu

When you send `/start`, you'll see buttons for:
- 📸 Screenshot
- 💻 System Status
- 📱 Apps
- 🎬 OBS Control
- 📁 Files
- 🤖 AI Actions
- ⚙️ Settings

## Direct Chat

You can also **type directly** to chat with the AI without using `/chat` command!

## Security

- Only your Telegram ID can access the bot
- System folders are protected (C:\Windows, Program Files, etc.)
- Cloud API usage is monitored

## Troubleshooting

### Bot not responding?
1. Check if Python processes are running: `tasklist | findstr python`
2. Check logs: `logs/agent.log`
3. Restart the bot

### Qwen model timeout?
- First request after restart takes 60-90 seconds (model loading)
- After loaded, responses are fast (1-2 seconds)
- Keep Ollama running with: `ollama run qwen3.5:4b`

### Commands not showing?
1. Send `/start` to the bot
2. Type `/` to see the command menu

## Project Structure

```
Coputer control/
├── config.py              # Configuration
├── main.py                # Entry point
├── requirements.txt       # Dependencies
├── start_bot.bat          # Startup script
├── bot/
│   ├── telegram_bot.py   # Bot main class
│   └── handlers.py        # Command handlers
├── ai/
│   ├── ollama_client.py   # Local Qwen 3.5
│   ├── kimi_client.py     # Cloud models
│   ├── router.py          # AI routing
│   └── usage_monitor.py   # Usage tracking
├── modules/
│   ├── app_controller.py  # App control
│   ├── ui_controller.py   # Mouse/keyboard
│   ├── screenshot.py      # Screenshots
│   ├── file_manager.py    # File operations
│   ├── system_monitor.py  # System stats
│   └── obs_controller.py  # OBS WebSocket
└── logs/                  # Log files
```

## License

Private use only.
