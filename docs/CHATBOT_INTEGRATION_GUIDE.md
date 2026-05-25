# Chatbot Integration Guide for KisanAPI

## 🤖 Overview

This guide shows how to integrate your KisanAPI with popular chatbot platforms to create an agricultural assistant chatbot.

---

## 📋 Available Integration Options

| Platform              | Difficulty    | Cost      | Best For                  |
| --------------------- | ------------- | --------- | ------------------------- |
| **Telegram Bot**      | ⭐ Easy       | Free      | Quick start, mobile users |
| **WhatsApp Business** | ⭐⭐ Medium   | Free      | Indian farmers, popular   |
| **Discord Bot**       | ⭐ Easy       | Free      | Communities, groups       |
| **Web Chatbot**       | ⭐⭐ Medium   | Free      | Your website              |
| **Dialogflow**        | ⭐⭐⭐ Hard   | Free tier | Advanced NLU              |
| **Rasa**              | ⭐⭐⭐⭐ Hard | Free      | Full control, on-premise  |

---

## 🚀 Quick Start: Telegram Bot (Recommended)

### Why Telegram?

- ✅ Easy to setup (30 minutes)
- ✅ Free forever
- ✅ Popular in India
- ✅ Supports Hindi text
- ✅ No phone number required
- ✅ Rich media support

### Step 1: Create Telegram Bot

1. Open Telegram app
2. Search for **@BotFather**
3. Send `/newbot`
4. Choose bot name: `Kisan AI Assistant`
5. Choose username: `kisan_ai_bot` (must end with 'bot')
6. Copy the **API Token** (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Step 2: Create Bot Application

Create `telegram_bot.py`:

```python
import os
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
TELEGRAM_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
API_URL = os.getenv('API_URL', 'http://localhost:8000')

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message when /start is issued"""
    welcome_message = """
🌾 नमस्ते! मैं किसान AI सहायक हूं।

मैं आपकी फसल की समस्याओं का समाधान बता सकता हूं।

कृपया अपनी समस्या हिंदी या अंग्रेजी में लिखें।
उदाहरण:
- अनार खट्टे हैं
- टमाटर में कीड़े लग गए हैं
- गेहूं पीली हो रही है

/help - मदद के लिए
    """
    await update.message.reply_text(welcome_message)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send help message"""
    help_text = """
📚 कैसे उपयोग करें:

1️⃣ अपनी फसल का नाम लिखें
2️⃣ समस्या का विवरण दें
3️⃣ मैं समाधान बताऊंगा

उदाहरण:
• अनार के फल गिर रहे हैं
• टमाटर में सफेद कीड़े
• गेहूं की पत्तियां पीली

समर्थित फसलें:
आम, गेहूं, टमाटर, बैंगन, आलू, अनार, धान, और अधिक...
    """
    await update.message.reply_text(help_text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle user messages and query the API"""
    user_message = update.message.text
    user_name = update.effective_user.first_name

    # Send typing indicator
    await update.message.chat.send_action(action="typing")

    try:
        # Call KisanAPI
        response = requests.get(
            f"{API_URL}/search",
            params={"q": user_message},
            timeout=10
        )

        if response.status_code == 200:
            data = response.json()

            if isinstance(data, list) and len(data) > 0:
                # Get first result
                result = data[0]

                reply = f"""
✅ समाधान मिला!

🌾 फसल: {result.get('cropname', 'N/A')}

❓ समस्या:
{result.get('problem', 'N/A')}

💡 समाधान:
{result.get('solution', 'N/A')}

📊 मिलान स्कोर: {result.get('similarity_score', 0):.2f}
                """
            else:
                reply = """
😔 क्षमा करें, इस समस्या का समाधान नहीं मिला।

कृपया:
1. फसल का नाम स्पष्ट रूप से लिखें
2. समस्या का विस्तार से वर्णन करें

या /help देखें
                """
        elif response.status_code == 400:
            reply = """
⚠️ कृपया अपने प्रश्न में फसल का नाम शामिल करें।

उदाहरण:
• अनार खट्टे हैं
• टमाटर में कीड़े
            """
        else:
            reply = "❌ सर्वर में त्रुटि। कृपया बाद में प्रयास करें।"

    except requests.exceptions.Timeout:
        reply = "⏱️ समय समाप्त। कृपया पुनः प्रयास करें।"
    except requests.exceptions.ConnectionError:
        reply = "🔌 API से कनेक्ट नहीं हो पा रहा। कृपया जांचें कि API चल रहा है।"
    except Exception as e:
        reply = f"❌ त्रुटि: {str(e)}"
        print(f"Error: {e}")

    await update.message.reply_text(reply)

def main():
    """Start the bot"""
    # Create application
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Start bot
    print("🤖 Bot is running...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
```

### Step 3: Install Dependencies

```bash
pip install python-telegram-bot requests python-dotenv
```

### Step 4: Configure Environment

Add to `.env`:

```bash
TELEGRAM_BOT_TOKEN=your_bot_token_here
API_URL=http://localhost:8000
```

### Step 5: Run Bot

```bash
python telegram_bot.py
```

### Step 6: Test Bot

1. Open Telegram
2. Search for your bot username
3. Send `/start`
4. Try: "अनार खट्टे हैं"

---

## 📱 WhatsApp Business Integration

### Option 1: Using Twilio (Recommended)

**Requirements:**

- Twilio account (free trial)
- WhatsApp Business API access
- Public URL (use ngrok for localhost)

### Step 1: Setup Twilio

1. Sign up at https://www.twilio.com
2. Get WhatsApp sandbox number
3. Note Account SID and Auth Token

### Step 2: Expose Localhost (for testing)

```bash
# Install ngrok
# Download from https://ngrok.com

# Expose port 8000
ngrok http 8000

# Copy the HTTPS URL (e.g., https://abc123.ngrok.io)
```

### Step 3: Create WhatsApp Bot

Create `whatsapp_bot.py`:

```python
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import requests

app = Flask(__name__)

API_URL = 'http://localhost:8000'

@app.route('/whatsapp', methods=['POST'])
def whatsapp_webhook():
    """Handle incoming WhatsApp messages"""
    incoming_msg = request.values.get('Body', '').strip()
    sender = request.values.get('From', '')

    # Create response
    resp = MessagingResponse()
    msg = resp.message()

    if incoming_msg.lower() in ['hi', 'hello', 'start', 'नमस्ते']:
        msg.body("""
🌾 नमस्ते! मैं किसान AI सहायक हूं।

अपनी फसल की समस्या बताएं।
उदाहरण: अनार खट्टे हैं
        """)
    else:
        try:
            # Query API
            response = requests.get(
                f"{API_URL}/search",
                params={"q": incoming_msg},
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    result = data[0]
                    reply = f"""
✅ समाधान:

🌾 फसल: {result['cropname']}

❓ समस्या: {result['problem']}

💡 समाधान: {result['solution']}
                    """
                else:
                    reply = "😔 समाधान नहीं मिला। कृपया फसल का नाम शामिल करें।"
            else:
                reply = "⚠️ कृपया फसल का नाम शामिल करें।"

        except Exception as e:
            reply = f"❌ त्रुटि: {str(e)}"

        msg.body(reply)

    return str(resp)

if __name__ == '__main__':
    app.run(port=5000, debug=True)
```

### Step 4: Install Dependencies

```bash
pip install flask twilio requests
```

### Step 5: Run WhatsApp Bot

```bash
python whatsapp_bot.py
```

### Step 6: Configure Twilio Webhook

1. Go to Twilio Console
2. WhatsApp → Sandbox
3. Set webhook URL: `https://your-ngrok-url.ngrok.io/whatsapp`
4. Save

### Step 7: Test

1. Send WhatsApp message to Twilio sandbox number
2. Join sandbox with code
3. Send: "अनार खट्टे हैं"

---

## 🌐 Web Chatbot Widget

Create a simple web chatbot that can be embedded in any website.

### Create `chatbot_widget.html`:

```html
<!DOCTYPE html>
<html lang="hi">
	<head>
		<meta charset="UTF-8" />
		<meta name="viewport" content="width=device-width, initial-scale=1.0" />
		<title>Kisan AI Chatbot</title>
		<style>
			* {
				margin: 0;
				padding: 0;
				box-sizing: border-box;
			}

			body {
				font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
				background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
				height: 100vh;
				display: flex;
				justify-content: center;
				align-items: center;
			}

			.chat-container {
				width: 400px;
				height: 600px;
				background: white;
				border-radius: 20px;
				box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
				display: flex;
				flex-direction: column;
				overflow: hidden;
			}

			.chat-header {
				background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
				color: white;
				padding: 20px;
				text-align: center;
			}

			.chat-header h2 {
				margin: 0;
				font-size: 20px;
			}

			.chat-header p {
				margin: 5px 0 0 0;
				font-size: 12px;
				opacity: 0.9;
			}

			.chat-messages {
				flex: 1;
				padding: 20px;
				overflow-y: auto;
				background: #f5f5f5;
			}

			.message {
				margin-bottom: 15px;
				display: flex;
				animation: fadeIn 0.3s;
			}

			@keyframes fadeIn {
				from {
					opacity: 0;
					transform: translateY(10px);
				}
				to {
					opacity: 1;
					transform: translateY(0);
				}
			}

			.message.bot {
				justify-content: flex-start;
			}

			.message.user {
				justify-content: flex-end;
			}

			.message-content {
				max-width: 70%;
				padding: 12px 16px;
				border-radius: 18px;
				word-wrap: break-word;
			}

			.message.bot .message-content {
				background: white;
				color: #333;
				border-bottom-left-radius: 4px;
			}

			.message.user .message-content {
				background: #667eea;
				color: white;
				border-bottom-right-radius: 4px;
			}

			.chat-input-container {
				padding: 20px;
				background: white;
				border-top: 1px solid #eee;
				display: flex;
				gap: 10px;
			}

			.chat-input {
				flex: 1;
				padding: 12px 16px;
				border: 2px solid #eee;
				border-radius: 25px;
				font-size: 14px;
				outline: none;
				transition: border-color 0.3s;
			}

			.chat-input:focus {
				border-color: #667eea;
			}

			.send-button {
				padding: 12px 24px;
				background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
				color: white;
				border: none;
				border-radius: 25px;
				cursor: pointer;
				font-weight: bold;
				transition: transform 0.2s;
			}

			.send-button:hover {
				transform: scale(1.05);
			}

			.send-button:active {
				transform: scale(0.95);
			}

			.typing-indicator {
				display: none;
				padding: 12px 16px;
				background: white;
				border-radius: 18px;
				width: fit-content;
			}

			.typing-indicator span {
				height: 8px;
				width: 8px;
				background: #667eea;
				border-radius: 50%;
				display: inline-block;
				margin: 0 2px;
				animation: typing 1.4s infinite;
			}

			.typing-indicator span:nth-child(2) {
				animation-delay: 0.2s;
			}

			.typing-indicator span:nth-child(3) {
				animation-delay: 0.4s;
			}

			@keyframes typing {
				0%,
				60%,
				100% {
					transform: translateY(0);
				}
				30% {
					transform: translateY(-10px);
				}
			}
		</style>
	</head>
	<body>
		<div class="chat-container">
			<div class="chat-header">
				<h2>🌾 किसान AI सहायक</h2>
				<p>फसल की समस्याओं का समाधान</p>
			</div>

			<div class="chat-messages" id="chatMessages">
				<div class="message bot">
					<div class="message-content">
						नमस्ते! 🙏<br /><br />
						मैं आपकी फसल की समस्याओं में मदद कर सकता हूं।<br /><br />
						कृपया अपनी समस्या बताएं।<br />
						उदाहरण: "अनार खट्टे हैं"
					</div>
				</div>
				<div class="typing-indicator" id="typingIndicator">
					<span></span>
					<span></span>
					<span></span>
				</div>
			</div>

			<div class="chat-input-container">
				<input
					type="text"
					class="chat-input"
					id="chatInput"
					placeholder="अपनी समस्या लिखें..."
					autocomplete="off"
				/>
				<button class="send-button" id="sendButton">भेजें</button>
			</div>
		</div>

		<script>
			const API_URL = "http://localhost:8000";
			const chatMessages = document.getElementById("chatMessages");
			const chatInput = document.getElementById("chatInput");
			const sendButton = document.getElementById("sendButton");
			const typingIndicator = document.getElementById("typingIndicator");

			function addMessage(text, isUser = false) {
				const messageDiv = document.createElement("div");
				messageDiv.className = `message ${isUser ? "user" : "bot"}`;

				const contentDiv = document.createElement("div");
				contentDiv.className = "message-content";
				contentDiv.innerHTML = text.replace(/\n/g, "<br>");

				messageDiv.appendChild(contentDiv);
				chatMessages.insertBefore(messageDiv, typingIndicator);
				chatMessages.scrollTop = chatMessages.scrollHeight;
			}

			function showTyping() {
				typingIndicator.style.display = "block";
				chatMessages.scrollTop = chatMessages.scrollHeight;
			}

			function hideTyping() {
				typingIndicator.style.display = "none";
			}

			async function sendMessage() {
				const message = chatInput.value.trim();
				if (!message) return;

				// Add user message
				addMessage(message, true);
				chatInput.value = "";

				// Show typing indicator
				showTyping();

				try {
					const response = await fetch(
						`${API_URL}/search?q=${encodeURIComponent(message)}`,
					);
					const data = await response.json();

					hideTyping();

					if (response.ok && Array.isArray(data) && data.length > 0) {
						const result = data[0];
						const reply = `
✅ <strong>समाधान मिला!</strong><br><br>
🌾 <strong>फसल:</strong> ${result.cropname}<br><br>
❓ <strong>समस्या:</strong><br>${result.problem}<br><br>
💡 <strong>समाधान:</strong><br>${result.solution}
                    `;
						addMessage(reply);
					} else {
						addMessage(
							"😔 क्षमा करें, इस समस्या का समाधान नहीं मिला।<br><br>कृपया फसल का नाम स्पष्ट रूप से लिखें।",
						);
					}
				} catch (error) {
					hideTyping();
					addMessage(
						"❌ त्रुटि: API से कनेक्ट नहीं हो पा रहा।<br><br>कृपया जांचें कि API चल रहा है।",
					);
					console.error("Error:", error);
				}
			}

			sendButton.addEventListener("click", sendMessage);
			chatInput.addEventListener("keypress", (e) => {
				if (e.key === "Enter") {
					sendMessage();
				}
			});

			// Focus input on load
			chatInput.focus();
		</script>
	</body>
</html>
```

### Test Web Chatbot

1. Save as `chatbot_widget.html`
2. Open in browser
3. Make sure your API is running on `localhost:8000`
4. Try: "अनार खट्टे हैं"

---

## 🎨 Customization Options

### Change Bot Personality

Edit responses to match your brand:

- Formal vs Casual tone
- Add emojis
- Include farmer tips
- Add regional language support

### Add Features

1. **Multi-turn conversations**
2. **Image support** (send crop photos)
3. **Voice messages** (speech-to-text)
4. **Location-based advice**
5. **Weather integration**
6. **Crop price information**

---

## 📊 Analytics & Monitoring

Track bot usage:

- Number of queries
- Popular crops
- Common problems
- Response times
- User satisfaction

---

## 🔒 Security Considerations

1. **Rate limiting** - Prevent abuse
2. **API authentication** - Secure your API
3. **Input validation** - Sanitize user input
4. **Error handling** - Don't expose sensitive info
5. **HTTPS** - Use secure connections

---

## 📚 Next Steps

1. Choose a platform (Telegram recommended for start)
2. Follow the setup guide
3. Test with sample queries
4. Deploy to production
5. Monitor and improve

---

**Ready to create your chatbot? Start with Telegram - it's the easiest!** 🚀
