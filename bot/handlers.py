"""
Telegram Bot Command Handlers
Handles all user commands and interactions with buttons and direct chat
"""

import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, MessageHandler, filters, CallbackQueryHandler

from config import ALLOWED_USER_ID, TELEGRAM_BOT_TOKEN
from ai.router import ai_router
from ai.usage_monitor import usage_monitor
from modules.app_controller import AppController
from modules.ui_controller import UIController
from modules.screenshot import ScreenshotManager
from modules.file_manager import FileManager
from modules.system_monitor import SystemMonitor
from modules.obs_controller import OBSController

# Initialize components
app_controller = AppController()
ui_controller = UIController()
screenshot_manager = ScreenshotManager()
file_manager = FileManager()
system_monitor = SystemMonitor()
obs_controller = OBSController()

# User confirmation states
pending_confirmations = {}


def get_main_keyboard():
    """Get main menu keyboard with buttons"""
    keyboard = [
        [
            InlineKeyboardButton("📸 Screenshot", callback_data="screenshot"),
            InlineKeyboardButton("💻 System Status", callback_data="system"),
        ],
        [
            InlineKeyboardButton("📱 Apps", callback_data="apps_menu"),
            InlineKeyboardButton("🎬 OBS Control", callback_data="obs_menu"),
        ],
        [
            InlineKeyboardButton("📁 Files", callback_data="files_menu"),
            InlineKeyboardButton("🤖 AI Actions", callback_data="ai_menu"),
        ],
        [
            InlineKeyboardButton("⚙️ Settings", callback_data="settings_menu"),
            InlineKeyboardButton("❓ Help", callback_data="help"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_apps_keyboard():
    """Get apps control keyboard"""
    keyboard = [
        [
            InlineKeyboardButton("📹 Open Zoom", callback_data="app_zoom_open"),
            InlineKeyboardButton("🎥 Open OBS", callback_data="app_obs_open"),
        ],
        [
            InlineKeyboardButton("Join Zoom Meeting", callback_data="app_zoom_join"),
        ],
        [
            InlineKeyboardButton("🔴 Close App", callback_data="app_close"),
            InlineKeyboardButton("👁️ Focus App", callback_data="app_focus"),
        ],
        [
            InlineKeyboardButton("📋 List Apps", callback_data="apps"),
            InlineKeyboardButton("🔙 Back", callback_data="main_menu"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_obs_keyboard():
    """Get OBS control keyboard"""
    keyboard = [
        [
            InlineKeyboardButton("🔴 Start Recording", callback_data="obs_start"),
            InlineKeyboardButton("⏹️ Stop Recording", callback_data="obs_stop"),
        ],
        [
            InlineKeyboardButton("⏸️ Pause", callback_data="obs_pause"),
            InlineKeyboardButton("▶️ Resume", callback_data="obs_resume"),
        ],
        [
            InlineKeyboardButton("📺 Scenes", callback_data="obs_scenes"),
            InlineKeyboardButton("📊 Status", callback_data="obs_status"),
        ],
        [InlineKeyboardButton("🔙 Back", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_files_keyboard():
    """Get files menu keyboard"""
    keyboard = [
        [
            InlineKeyboardButton("📁 List Directory", callback_data="list_menu"),
            InlineKeyboardButton("📄 Read File", callback_data="read_file"),
        ],
        [InlineKeyboardButton("🔙 Back", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_ai_keyboard():
    """Get AI actions keyboard"""
    keyboard = [
        [
            InlineKeyboardButton("🔍 Analyze Screen", callback_data="analyze"),
            InlineKeyboardButton("🖱️ Click Element", callback_data="click_menu"),
        ],
        [
            InlineKeyboardButton("⌨️ Type Text", callback_data="type_menu"),
            InlineKeyboardButton("🤖 Run AI Task", callback_data="ai_task"),
        ],
        [InlineKeyboardButton("🔙 Back", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


def get_settings_keyboard():
    """Get settings keyboard"""
    keyboard = [
        [
            InlineKeyboardButton("🔄 Switch Model", callback_data="switchmodel"),
            InlineKeyboardButton("📊 Usage Stats", callback_data="usage"),
        ],
        [
            InlineKeyboardButton("⚙️ Config", callback_data="config"),
            InlineKeyboardButton("🔄 Restart Bot", callback_data="restart"),
        ],
        [InlineKeyboardButton("🔙 Back", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


async def check_user(update: Update) -> bool:
    """Check if user is authorized"""
    if update.callback_query:
        user_id = update.callback_query.from_user.id
    else:
        user_id = update.effective_user.id

    if user_id != ALLOWED_USER_ID:
        message = (
            "Unauthorized access.\nYour ID: {}\nPlease add your ID to config.py".format(
                user_id
            )
        )
        if update.callback_query:
            await update.callback_query.answer("Unauthorized", show_alert=True)
        else:
            await update.message.reply_text(message)
        return False
    return True


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command with buttons"""
    if not await check_user(update):
        return

    welcome_text = (
        "Computer Control Agent\n\n"
        "Welcome! I'm your AI-powered computer assistant.\n\n"
        "Features:\n"
        "- AI Vision (Kimi K2.5 + Qwen 3.5)\n"
        "- App Control (Zoom, OBS, FTNN)\n"
        "- File Management\n"
        "- Screenshot Analysis\n"
        "- OBS WebSocket Control\n"
        "- System Monitoring\n\n"
        "Click the buttons below or type directly to chat!"
    )

    await update.message.reply_text(welcome_text, reply_markup=get_main_keyboard())


async def handle_button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button clicks from inline keyboard"""
    import logging

    logger = logging.getLogger(__name__)

    if not await check_user(update):
        return

    query = update.callback_query
    await query.answer()

    action = query.data
    logger.info(f"Button clicked: callback_data='{action}'")

    # Main menu
    if action == "main_menu":
        await query.edit_message_text(
            "Computer Control Agent - Main Menu", reply_markup=get_main_keyboard()
        )

    # Help
    elif action == "help":
        help_text = (
            "Available Commands:\n\n"
            "📸 Screenshot - Take a screenshot\n"
            "💻 System Status - Show system info\n"
            "📱 Apps - Control applications\n"
            "🎬 OBS - Control OBS Studio\n"
            "📁 Files - File management\n"
            "🤖 AI - AI-powered actions\n"
            "⚙️ Settings - Configuration\n\n"
            "You can also type directly to chat with the AI!"
        )
        await query.edit_message_text(help_text, reply_markup=get_main_keyboard())

    # Apps menu
    elif action == "apps_menu":
        await query.edit_message_text(
            "App Control - Select an action:", reply_markup=get_apps_keyboard()
        )

    # OBS menu
    elif action == "obs_menu":
        await query.edit_message_text(
            "OBS Studio Control - Select an action:", reply_markup=get_obs_keyboard()
        )

    # Files menu
    elif action == "files_menu":
        await query.edit_message_text(
            "File Management - Select an action:", reply_markup=get_files_keyboard()
        )

    # AI menu
    elif action == "ai_menu":
        await query.edit_message_text(
            "AI Actions - Select an action:", reply_markup=get_ai_keyboard()
        )

    # Settings menu
    elif action == "settings_menu":
        await query.edit_message_text(
            "Settings - Select an option:", reply_markup=get_settings_keyboard()
        )

    # Direct command handlers
    elif action == "screenshot":
        await handle_screenshot_callback(update, context)
    elif action == "system":
        await handle_system_callback(update, context)
    elif action == "apps":
        await handle_apps_callback(update, context)
    elif action == "analyze":
        await handle_analyze_callback(update, context)
    elif action == "usage":
        await handle_usage_callback(update, context)
    elif action == "config":
        await handle_config_callback(update, context)
    elif action.startswith("obs_"):
        await handle_obs_callback(update, context, action)
    elif action.startswith("app_"):
        await handle_app_callback(update, context, action)
    elif action == "switchmodel":
        await handle_switchmodel_callback(update, context)
    elif action == "restart":
        await handle_restart_callback(update, context)


async def handle_screenshot_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
):
    """Handle screenshot button"""
    query = update.callback_query
    await query.edit_message_text("Taking screenshot...")

    try:
        result = screenshot_manager.take_screenshot()
        if result["success"]:
            await context.bot.send_photo(
                chat_id=update.effective_chat.id,
                photo=open(result["path"], "rb"),
                caption="Screenshot captured",
            )
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text="Screenshot complete!",
                reply_markup=get_main_keyboard(),
            )
        else:
            await query.edit_message_text(
                f"Failed: {result['message']}", reply_markup=get_main_keyboard()
            )
    except Exception as e:
        await query.edit_message_text(
            f"Error: {str(e)}", reply_markup=get_main_keyboard()
        )


async def handle_system_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle system button"""
    query = update.callback_query
    message = system_monitor.format_stats_message()
    await query.edit_message_text(message, reply_markup=get_main_keyboard())


async def handle_apps_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle apps button"""
    query = update.callback_query
    result = app_controller.list_running_apps()

    if result["success"]:
        lines = ["Running Applications\n"]
        for i, app in enumerate(result["apps"][:10], 1):
            lines.append(f"{i}. {app['name']} ({app['memory_mb']} MB)")

        await query.edit_message_text(
            "\n".join(lines), reply_markup=get_apps_keyboard()
        )
    else:
        await query.edit_message_text(
            "Failed to list apps", reply_markup=get_apps_keyboard()
        )


async def handle_analyze_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle analyze button"""
    query = update.callback_query
    await query.edit_message_text("Analyzing screen with AI...")

    try:
        screenshot_result = screenshot_manager.take_screenshot()
        if not screenshot_result["success"]:
            await query.edit_message_text(
                f"Screenshot failed: {screenshot_result['message']}",
                reply_markup=get_main_keyboard(),
            )
            return

        result = ai_router.chat(
            prompt="Describe this screenshot in detail. What applications are open? What UI elements do you see?",
            image_path=screenshot_result["path"],
            force_model="qwen",
        )

        if result["success"]:
            await query.edit_message_text(
                f"Screen Analysis (Qwen 3.5):\n\n{result['response'][:1000]}",
                reply_markup=get_main_keyboard(),
            )
        else:
            await query.edit_message_text(
                f"Analysis failed: {result.get('error')}",
                reply_markup=get_main_keyboard(),
            )
    except Exception as e:
        await query.edit_message_text(
            f"Error: {str(e)}", reply_markup=get_main_keyboard()
        )


async def handle_usage_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle usage button"""
    query = update.callback_query
    usage_summary = usage_monitor.get_usage_summary()
    await query.edit_message_text(usage_summary, reply_markup=get_settings_keyboard())


async def handle_config_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle config button"""
    query = update.callback_query
    config = ai_router.get_current_config()

    lines = [
        "Current Configuration:",
        f"Primary Model: {config['primary_model']}",
        f"Fallback Model: {config['fallback_model']}",
        "",
        "Available Models:",
    ]

    for model in config["models"]:
        status = "OK" if model["available"] else "OFF"
        current = " [PRIMARY]" if model["is_primary"] else ""
        lines.append(f"- {model['key']}: {status}{current}")

    await query.edit_message_text(
        "\n".join(lines), reply_markup=get_settings_keyboard()
    )


async def handle_obs_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, action: str
):
    """Handle OBS callbacks"""
    query = update.callback_query

    obs_action = action.replace("obs_", "")

    if obs_action == "start":
        result = obs_controller.start_recording()
    elif obs_action == "stop":
        result = obs_controller.stop_recording()
    elif obs_action == "pause":
        result = obs_controller.pause_recording()
    elif obs_action == "resume":
        result = obs_controller.resume_recording()
    elif obs_action == "scenes":
        result = obs_controller.get_scenes()
        if result["success"]:
            scenes_text = "\n".join([f"• {s}" for s in result["scenes"]])
            await query.edit_message_text(
                f"OBS Scenes:\n{scenes_text}\n\nCurrent: {result['current_scene']}",
                reply_markup=get_obs_keyboard(),
            )
            return
    elif obs_action == "status":
        result = obs_controller.get_recording_status()
    else:
        await query.edit_message_text("Unknown action", reply_markup=get_obs_keyboard())
        return

    await query.edit_message_text(result["message"], reply_markup=get_obs_keyboard())


async def handle_app_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE, action: str
):
    """Handle app callbacks - open, close, focus apps"""
    query = update.callback_query

    # Parse the action
    if action == "app_zoom_open":
        await query.edit_message_text("Opening Zoom...")
        result = app_controller.open_app("zoom")
        await query.edit_message_text(
            result["message"], reply_markup=get_apps_keyboard()
        )

    elif action == "app_obs_open":
        await query.edit_message_text("Opening OBS...")
        result = app_controller.open_app("obs")
        await query.edit_message_text(
            result["message"], reply_markup=get_apps_keyboard()
        )

    elif action == "app_zoom_join":
        # Start Zoom join flow - first open Zoom
        from modules.zoom_controller import zoom_controller

        await query.edit_message_text(
            "🔗 Join Zoom Meeting\n\nStep 1/3: Opening Zoom...",
            reply_markup=get_apps_keyboard(),
        )

        # Open Zoom first
        result = zoom_controller.open_zoom()
        if not result["success"]:
            await query.edit_message_text(
                f"❌ {result['message']}\n\nPlease open Zoom manually and try again.",
                reply_markup=get_apps_keyboard(),
            )
            return

        # Now ask for meeting ID
        await query.edit_message_text(
            "✅ Zoom opened!\n\n"
            "Step 2/3: Please enter the Meeting ID:\n"
            "(Example: 1234567890)",
            reply_markup=get_apps_keyboard(),
        )

        # Store state in user_data
        context.user_data["zoom_join_state"] = "waiting_for_meeting_id"

    elif action == "app_close":
        await query.edit_message_text(
            "Click an app to close it:\n"
            "• /close zoom\n"
            "• /close obs\n"
            "• /close <app_name>",
            reply_markup=get_apps_keyboard(),
        )

    elif action == "app_focus":
        await query.edit_message_text(
            "Click an app to focus it:\n"
            "• /focus zoom\n"
            "• /focus obs\n"
            "• /focus <app_name>",
            reply_markup=get_apps_keyboard(),
        )

    else:
        await query.edit_message_text(
            "Unknown app action. Use /open <app> command.",
            reply_markup=get_apps_keyboard(),
        )


async def handle_switchmodel_callback(
    update: Update, context: ContextTypes.DEFAULT_TYPE
):
    """Handle switch model button"""
    query = update.callback_query

    models = ai_router.get_available_models()
    lines = ["Current Model Configuration\n"]
    lines.append(f"Primary: {ai_router.primary_model}")
    lines.append(f"Fallback: {ai_router.fallback_model}\n")
    lines.append("Available Models:")

    for model in models:
        status = "OK" if model["available"] else "OFF"
        current = " [PRIMARY]" if model["is_primary"] else ""
        lines.append(f"- {model['key']}: {status}{current}")

    lines.append("\nTo switch, use command:")
    lines.append("/switchmodel <model_key>")
    lines.append("\nExample: /switchmodel qwen")

    await query.edit_message_text(
        "\n".join(lines), reply_markup=get_settings_keyboard()
    )


async def handle_restart_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle restart button"""
    query = update.callback_query
    await query.edit_message_text(
        "Bot restart requested. Please wait...\nThe bot will restart automatically.",
        reply_markup=get_main_keyboard(),
    )
    # Note: Actual restart needs to be handled externally


# Legacy command handlers (keep for /command usage)
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    if not await check_user(update):
        return
    await start_command(update, context)


async def screenshot_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /screenshot command"""
    if not await check_user(update):
        return

    await update.message.reply_text("Taking screenshot...")
    try:
        result = screenshot_manager.take_screenshot()
        if result["success"]:
            await update.message.reply_photo(
                photo=open(result["path"], "rb"), caption="Screenshot captured"
            )
        else:
            await update.message.reply_text(f"Failed: {result['message']}")
    except Exception as e:
        await update.message.reply_text(f"Error: {str(e)}")


async def system_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /system command"""
    if not await check_user(update):
        return
    message = system_monitor.format_stats_message()
    await update.message.reply_text(message)


async def apps_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /apps command"""
    if not await check_user(update):
        return
    result = app_controller.list_running_apps()

    if result["success"]:
        lines = ["Running Applications\n"]
        for i, app in enumerate(result["apps"][:10], 1):
            lines.append(f"{i}. {app['name']} ({app['memory_mb']} MB)")
        await update.message.reply_text("\n".join(lines))
    else:
        await update.message.reply_text("Failed to list apps")


async def analyze_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /analyze command"""
    if not await check_user(update):
        return

    await update.message.reply_text("Analyzing screen...")
    try:
        screenshot_result = screenshot_manager.take_screenshot()
        if not screenshot_result["success"]:
            await update.message.reply_text(f"Screenshot failed")
            return

        result = ai_router.chat(
            prompt="Describe this screenshot in detail.",
            image_path=screenshot_result["path"],
            force_model="qwen",
        )

        if result["success"]:
            await update.message.reply_text(f"Analysis:\n\n{result['response']}")
        else:
            await update.message.reply_text(f"Failed: {result.get('error')}")
    except Exception as e:
        await update.message.reply_text(f"Error: {str(e)}")


async def chat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /chat command"""
    if not await check_user(update):
        return

    if not context.args:
        await update.message.reply_text(
            "Usage: Just type your message directly to chat with the AI!"
        )
        return

    await handle_chat_message(update, context)


async def handle_zoom_join_flow(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle Zoom meeting join conversation flow"""
    message_text = update.message.text.strip()
    state = context.user_data.get("zoom_join_state", "")

    if not state:
        return False  # Not in Zoom join flow

    if state == "waiting_for_meeting_id":
        # Validate meeting ID (should be numeric)
        if not message_text.isdigit():
            await update.message.reply_text(
                "❌ Invalid Meeting ID. Please enter only numbers (e.g., 1234567890)",
                reply_markup=get_apps_keyboard(),
            )
            return True

        # Store meeting ID
        context.user_data["zoom_meeting_id"] = message_text
        context.user_data["zoom_join_state"] = "waiting_for_password"

        await update.message.reply_text(
            f"✅ Meeting ID: {message_text}\n\n"
            "Step 2/2: Enter the meeting password (or type 'none' if no password):",
            reply_markup=get_apps_keyboard(),
        )
        return True

    elif state == "waiting_for_password":
        # Get password
        password = "" if message_text.lower() == "none" else message_text
        meeting_id = context.user_data.get("zoom_meeting_id", "")

        await update.message.reply_text(
            f"🔗 Joining meeting {meeting_id}...\n"
            f"Password: {'*****' if password else 'None'}"
        )

        # Clear state
        context.user_data.pop("zoom_join_state", None)
        context.user_data.pop("zoom_meeting_id", None)

        # Join meeting
        from modules.zoom_controller import zoom_controller

        result = zoom_controller.join_meeting(meeting_id, password)

        if result["success"]:
            await update.message.reply_text(result["message"])

            # Wait a bit then open chat
            await update.message.reply_text("Opening chat...")
            import time

            time.sleep(2)

            chat_result = zoom_controller.open_chat()
            await update.message.reply_text(
                chat_result["message"], reply_markup=get_apps_keyboard()
            )
        else:
            await update.message.reply_text(
                f"❌ {result['message']}", reply_markup=get_apps_keyboard()
            )

        return True

    return False


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle direct text messages (treat as chat)"""
    if not await check_user(update):
        return

    # Check if in Zoom join flow first
    if await handle_zoom_join_flow(update, context):
        return

    # Check if it's a command
    if update.message.text and update.message.text.startswith("/"):
        return  # Let command handlers handle it

    await handle_chat_message(update, context)


async def handle_chat_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Process chat message with AI using conversation memory"""
    from modules.conversation_memory import conversation_memory

    message_text = update.message.text or " ".join(context.args)

    if not message_text.strip():
        return

    # Add user message to memory
    conversation_memory.add_message("user", message_text)

    # Show typing indicator
    thinking_msg = await update.message.reply_text("Thinking...")

    try:
        # Get recent context
        recent_context = conversation_memory.get_recent_context(num_messages=5)

        # Build prompt with context
        if recent_context:
            full_prompt = f"Previous conversation:\n{recent_context}\n\nCurrent message: {message_text}\n\nPlease respond naturally, considering the conversation context."
        else:
            full_prompt = message_text

        result = ai_router.chat(prompt=full_prompt, use_vision=False)

        if result["success"]:
            response_text = result["response"]
            if len(response_text) > 4000:
                response_text = response_text[:4000] + "\n\n... (truncated)"

            # Add AI response to memory
            conversation_memory.add_message(
                "assistant", response_text, result.get("model_used")
            )

            model_info = f"\n\n(Used: {result['model_used']}"
            if result.get("fallback_used"):
                model_info += " - fallback)"
            else:
                model_info += ")"

            await thinking_msg.edit_text(response_text + model_info)
        else:
            await thinking_msg.edit_text(f"Failed: {result.get('error')}")
    except Exception as e:
        await thinking_msg.edit_text(f"Error: {str(e)}")


# Stub handlers for commands that need implementation
async def click_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /click command"""
    if not await check_user(update):
        return
    await update.message.reply_text(
        "Click command. Usage: /click <x> <y> or <description>"
    )


async def type_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /type command"""
    if not await check_user(update):
        return
    if not context.args:
        await update.message.reply_text("Usage: /type <text>")
        return
    text = " ".join(context.args)
    result = ui_controller.type_text(text)
    await update.message.reply_text(result["message"])


async def open_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /open command"""
    if not await check_user(update):
        return
    if not context.args:
        await update.message.reply_text(
            "Usage: /open <app> (zoom, obs, ftnn, or custom)"
        )
        return
    app_name = " ".join(context.args)
    result = app_controller.open_app(app_name)
    await update.message.reply_text(result["message"])


async def close_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /close command"""
    if not await check_user(update):
        return
    if not context.args:
        await update.message.reply_text("Usage: /close <app>")
        return
    app_name = " ".join(context.args)
    result = app_controller.close_app(app_name)
    await update.message.reply_text(result["message"])


async def focus_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /focus command"""
    if not await check_user(update):
        return
    if not context.args:
        await update.message.reply_text("Usage: /focus <app>")
        return
    app_name = " ".join(context.args)
    result = app_controller.focus_app(app_name)
    await update.message.reply_text(result["message"])


async def ai_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /ai command"""
    if not await check_user(update):
        return
    if not context.args:
        await update.message.reply_text("Usage: /ai <task> - Execute AI-driven task")
        return
    await update.message.reply_text("AI task execution... (Feature in development)")


async def obs_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /obs command with better error handling"""
    if not await check_user(update):
        return
    if not context.args:
        await update.message.reply_text(
            "OBS Studio Control\n\n"
            "Commands:\n"
            "/obs status - Check connection status\n"
            "/obs start - Start recording\n"
            "/obs stop - Stop recording\n"
            "/obs pause - Pause recording\n"
            "/obs resume - Resume recording\n"
            "/obs scenes - List scenes\n"
            "/obs scene <name> - Switch scene\n\n"
            "Note: WebSocket must be enabled in OBS"
        )
        return

    command = context.args[0].lower()

    if command == "status":
        # Get detailed status
        status = obs_controller.get_connection_status()
        if not status["obs_running"]:
            await update.message.reply_text(
                "OBS is not running.\n\n"
                "To use OBS controls:\n"
                "1. Open OBS Studio\n"
                "2. Go to Tools → WebSocket Server Settings\n"
                "3. Enable WebSocket server\n"
                "4. Set port to 4455\n"
                "5. Click OK and restart OBS if needed"
            )
        elif not status["connected"]:
            # Try to connect
            result = obs_controller.connect()
            if result["success"]:
                await update.message.reply_text(result["message"])
            else:
                await update.message.reply_text(
                    f"{result['message']}\n\nPlease check OBS WebSocket settings."
                )
        else:
            await update.message.reply_text(status["message"])
        return

    if command == "start":
        result = obs_controller.start_recording()
        # If WebSocket fails, try keyboard shortcut
        if (
            not result["success"]
            and "version mismatch" in result.get("message", "").lower()
        ):
            await update.message.reply_text(
                "WebSocket API failed, trying keyboard shortcut..."
            )
            result = obs_controller.start_recording_keyboard()
    elif command == "stop":
        result = obs_controller.stop_recording()
        # If WebSocket fails, try keyboard shortcut
        if (
            not result["success"]
            and "version mismatch" in result.get("message", "").lower()
        ):
            await update.message.reply_text(
                "WebSocket API failed, trying keyboard shortcut..."
            )
            result = obs_controller.stop_recording_keyboard()
    elif command == "pause":
        result = obs_controller.pause_recording()
    elif command == "resume":
        result = obs_controller.resume_recording()
    elif command == "scenes":
        result = obs_controller.get_scenes()
        if result["success"]:
            scenes_text = "\n".join([f"• {s}" for s in result["scenes"]])
            await update.message.reply_text(
                f"Scenes:\n{scenes_text}\n\nCurrent: {result['current_scene']}"
            )
            return
    elif command == "scene" and len(context.args) > 1:
        scene_name = " ".join(context.args[1:])
        result = obs_controller.switch_scene(scene_name)
    else:
        await update.message.reply_text("Unknown OBS command. Use /obs for help.")
        return

    # If failed to connect, show helpful message
    if not result["success"] and "Not connected" in result.get("message", ""):
        await update.message.reply_text(
            f"{result['message']}\n\n"
            "To fix this:\n"
            "1. Open OBS Studio\n"
            "2. Tools → WebSocket Server Settings\n"
            "3. Enable WebSocket server\n"
            "4. Set port to 4455\n"
            "5. Click OK\n\n"
            "Then try again."
        )
    else:
        await update.message.reply_text(result["message"])


async def list_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /list command"""
    if not await check_user(update):
        return
    path = " ".join(context.args) if context.args else "."
    result = file_manager.list_directory(path)

    if result["success"]:
        lines = [f"Directory: {result['path']}\n"]
        for item in result["items"][:20]:
            icon = "📁" if item["type"] == "directory" else "📄"
            lines.append(f"{icon} {item['name']}")
        await update.message.reply_text("\n".join(lines))
    else:
        await update.message.reply_text(f"Error: {result['message']}")


async def read_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /read command"""
    if not await check_user(update):
        return
    if not context.args:
        await update.message.reply_text("Usage: /read <filepath>")
        return
    filepath = " ".join(context.args)
    result = file_manager.read_file(filepath, limit=4000)

    if result["success"]:
        content = result["content"]
        if len(content) > 3900:
            content = content[:3900] + "\n\n... (truncated)"
        await update.message.reply_text(f"File: {result['path']}\n\n```{content}```")
    else:
        await update.message.reply_text(f"Error: {result['message']}")


async def move_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /move command"""
    if not await check_user(update):
        return
    if len(context.args) < 2:
        await update.message.reply_text("Usage: /move <source> <destination>")
        return
    source = context.args[0]
    destination = context.args[1]
    result = file_manager.move_file(source, destination)
    await update.message.reply_text(result["message"])


async def edit_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /edit command"""
    if not await check_user(update):
        return
    if len(context.args) < 2:
        await update.message.reply_text("Usage: /edit <filepath> <content>")
        return
    filepath = context.args[0]
    content = " ".join(context.args[1:])
    result = file_manager.edit_text_file(filepath, content)
    await update.message.reply_text(result["message"])


async def switchmodel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /switchmodel command"""
    if not await check_user(update):
        return

    if not context.args:
        models = ai_router.get_available_models()
        lines = ["Available Models:\n"]
        for model in models:
            status = "OK" if model["available"] else "OFF"
            current = " [PRIMARY]" if model["is_primary"] else ""
            lines.append(f"- {model['key']}: {status}{current}")
        lines.append("\nUsage: /switchmodel <model_key>")
        await update.message.reply_text("\n".join(lines))
        return

    model_key = context.args[0].lower()
    result = ai_router.switch_primary_model(model_key)
    await update.message.reply_text(result["message"])


async def models_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /models command"""
    await switchmodel_command(update, context)


async def config_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /config command"""
    if not await check_user(update):
        return

    config = ai_router.get_current_config()
    lines = [
        "Current Configuration:",
        f"Primary Model: {config['primary_model']}",
        f"Fallback Model: {config['fallback_model']}",
        "",
        "Available Models:",
    ]

    for model in config["models"]:
        status = "OK" if model["available"] else "OFF"
        current = " [PRIMARY]" if model["is_primary"] else ""
        lines.append(f"- {model['key']}: {status}{current}")

    await update.message.reply_text("\n".join(lines))


async def usage_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /usage command"""
    if not await check_user(update):
        return
    usage_summary = usage_monitor.get_usage_summary()
    await update.message.reply_text(usage_summary)


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logging.error(f"Update {update} caused error {context.error}")
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "An error occurred. Please try again."
        )


def setup_handlers(application):
    """Setup all command handlers"""
    from telegram.ext import CommandHandler

    # Command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("ai", ai_command))
    application.add_handler(CommandHandler("analyze", analyze_command))
    application.add_handler(CommandHandler("screenshot", screenshot_command))
    application.add_handler(CommandHandler("click", click_command))
    application.add_handler(CommandHandler("type", type_command))
    application.add_handler(CommandHandler("open", open_command))
    application.add_handler(CommandHandler("close", close_command))
    application.add_handler(CommandHandler("focus", focus_command))
    application.add_handler(CommandHandler("apps", apps_command))
    application.add_handler(CommandHandler("obs", obs_command))
    application.add_handler(CommandHandler("system", system_command))
    application.add_handler(CommandHandler("list", list_command))
    application.add_handler(CommandHandler("read", read_command))
    application.add_handler(CommandHandler("move", move_command))
    application.add_handler(CommandHandler("edit", edit_command))
    application.add_handler(CommandHandler("switchmodel", switchmodel_command))
    application.add_handler(CommandHandler("models", models_command))
    application.add_handler(CommandHandler("config", config_command))
    application.add_handler(CommandHandler("usage", usage_command))
    application.add_handler(CommandHandler("chat", chat_command))

    # Button callback handler
    application.add_handler(CallbackQueryHandler(handle_button_click))

    # Direct message handler (treat as chat)
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message)
    )

    # Error handler
    application.add_error_handler(error_handler)
