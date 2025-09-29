# 🎭 Qwen-Omni MCP Server

> Transform your AI assistant into a multimodal superhero! See images, hear sounds, and speak out loud!

[![Python Version](https://img.shields.io/badge/python-3.10+-blue.svg)](https://python.org)
[![FastMCP](https://img.shields.io/badge/FastMCP-2.0-green.svg)](https://github.com/jlowin/fastmcp)
[![License](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/zk-b612/qwen-omni-mcp?style=social)](https://github.com/zk-b612/qwen-omni-mcp)

**🌐 Language**: [中文](README.md) | **English**

**🚀 One-liner intro**: Integrate Alibaba Cloud's Qwen-Omni multimodal superpowers into your AI toolchain, giving Claude, Cursor, and other AI assistants the magical ability to see, hear, and speak!

## 🎪 What can this thing do?

Imagine your AI assistant suddenly:
- 👀 **Can see images**: "This picture shows a cute cat napping in the sunlight"
- 👂 **Can hear audio**: "That recording was Ming singing 'Two Tigers', slightly off-key"  
- 🎵 **Can speak aloud**: Chat with you using 17 different voices, from sweet girls to magnetic guys
- 🎬 **Can watch videos**: "This short video is a tutorial on making fried rice, looks delicious"

This is the magic of Qwen-Omni MCP Server! Based on Model Context Protocol (MCP), it gives any MCP-compatible AI tool multimodal superpowers.

## ⭐ Please Give Us a Star!

If this project helps you, please hit that ⭐! Every star fuels our motivation to keep updating.

**Coming up**:
- 🔥 More Qwen models integration (Qwen-VL, Qwen-Audio, etc.)
- 🛠️ More practical tools (document understanding, code analysis, etc.)
- 🎨 Cooler features (real-time voice chat, image generation, etc.)

## 🚀 30-Second Quick Start

```bash
# 1. Clone the project
git clone https://github.com/zk-b612/qwen-omni-mcp.git
cd qwen-omni-mcp

# 2. One-click launch (handles all configuration automatically)
python quickstart.py

# 3. Follow prompts to configure your Alibaba Cloud API Key
# 4. Enjoy multimodal AI fun!
```

That simple! No need to manage virtual environments - the script handles everything.

## 🎯 Core Features Overview

| Feature | Description | Example |
|---------|-------------|---------|
| 🖼️ **Image Understanding** | Upload images, AI describes them | "What's the dog doing in this picture?" |
| 🎵 **Audio Analysis** | Upload audio, AI transcribes and understands | "What's the content of this audio?" |
| 🎬 **Video Understanding** | Upload videos, AI understands the story | "What story does this video tell?" |
| 🗣️ **Speech Synthesis** | Text to speech, 17 voices to choose from | Let AI read text in different voices |
| 💭 **Thinking Mode** | Enable thinking mode to see AI's reasoning process | Like GPT-o1 showing reasoning steps |

## 🎭 Voice Gallery

We support 17 voices, there's one for you:

| Voice | Characteristics | Best For |
|-------|----------------|----------|
| 🌸 **Cherry** | Sunny, positive girl | Daily chat, customer service |
| 🌅 **Ethan** | Warm big brother | Broadcasting, explaining |
| 🎨 **Nofish** | Designer who can't roll tongue | Light and humorous |
| 🎬 **Jennifer** | Cinematic American English | Formal occasions |
| 🎪 **Ryan** | Full of drama | Interesting conversations |
| 👑 **Katerina** | Elegant lady voice | Elegant scenarios |
| 📚 **Elias** | Scholarly demeanor | Knowledge explanation |
| 🏃 **Jada** | Shanghai big sister | Lively dialogue |
| 🏮 **Dylan** | Beijing hutong boy | Beijing-flavored chat |
| 🌶️ **Sunny** | Sweet Sichuan girl | Sweet and cute |

## 🛠️ Configuration Guide

### 1. Get API Key

1. Visit [Alibaba Cloud Bailian Platform](https://bailian.console.aliyun.com/)
2. Create an application and get API Key
3. Copy `.env.example` to `.env`
4. Fill in your API Key:
   ```
   DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxx
   ```

### 2. Connect to AI Tools

#### Claude Desktop Configuration

Edit config file `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "qwen-omni": {
      "command": "python",
      "args": ["/your/project/path/qwen-omni-mcp/src/qwen_omni_mcp/server.py"],
      "env": {
        "DASHSCOPE_API_KEY": "your-api-key"
      }
    }
  }
}
```

#### iFlow Configuration

If you're using iFlow, add it with one command:

```bash
# One-click add to iFlow (remember to replace with your actual path and API key)
iflow mcp add-json 'qwen-omni' '{
  "command": "python",
  "args": [
    "/Users/yzk/qwen-omni-mcp/src/qwen_omni_mcp/server.py"
  ],
  "env": {
    "DASHSCOPE_API_KEY": "sk-your-real-key"
  }
}'
```

> 💡 **Pro tip**: Remember to replace with your actual project path!

#### Qwen Code CLI Configuration

If you're using Qwen Code, configuration is equally simple!

**Global Configuration** (Recommended):
Edit `~/.qwen/settings.json`:

```json
{
  "mcpServers": {
    "qwen-omni": {
      "command": "python",
      "args": ["/Users/yzk/qwen-omni-mcp/src/qwen_omni_mcp/server.py"],
      "env": {
        "DASHSCOPE_API_KEY": "sk-your-real-key"
      },
      "cwd": "/Users/yzk/qwen-omni-mcp",
      "timeout": 30000,
      "trust": true
    }
  }
}
```

**Project-level Configuration**:
Create `.qwen/settings.json` in your project root:

```json
{
  "mcpServers": {
    "qwen-omni": {
      "command": "python",
      "args": ["../qwen-omni-mcp/src/qwen_omni_mcp/server.py"],
      "env": {
        "DASHSCOPE_API_KEY": "$DASHSCOPE_API_KEY"
      },
      "trust": true
    }
  }
}
```

> 🎯 **Configuration Tips**:
> - `trust: true` makes Qwen Code trust this MCP service
> - `timeout: 30000` gives multimodal processing enough time
> - Using `$DASHSCOPE_API_KEY` references environment variables, more secure

#### Cursor IDE Configuration

Add MCP server configuration in settings, see project Wiki for detailed steps.

## 🎮 Usage Examples

### Image Analysis
```
User: analyze_image https://example.com/cute_cat.jpg What is this cat doing?
AI: This image shows an orange kitten lazily napping on a sunny windowsill, looking very comfortable and adorable...
```

### Speech Synthesis
```
User: text_to_speech "Hello everyone, I'm an AI-generated voice!" "Cherry"
AI: 🔊 Audio file generated, playing with Cherry voice
```

### Multimodal Conversation
```
User: Upload a food image
AI: This looks like exquisite Italian pasta with fresh tomatoes, basil leaves, and Parmesan cheese... Want me to introduce the cooking method in a sweet voice?
```

## 🤝 Join Us

### Project Status
- ✅ Complete basic multimodal features
- ✅ 17 voice support
- ✅ FastMCP 2.0 framework
- ✅ One-click launch script
- ✅ Detailed documentation

### Coming Soon
- 🔜 Qwen-VL professional vision model
- 🔜 Qwen-Audio professional audio model  
- 🔜 Real-time voice conversation
- 🔜 More practical tools
- 🔜 Docker images

### How to Contribute
1. 🌟 **Give a Star** - Your support is our greatest motivation
2. 🐛 **Report Bugs** - Tell us about issues in Issues
3. 💡 **Suggest Features** - What features do you want? Just ask!
4. 🔧 **Submit PRs** - Directly contribute code

## 🎆 Project Structure

```
qwen-omni-mcp/
├── src/
│   └── qwen_omni_mcp/
│       ├── __init__.py
│       ├── server.py          # MCP server main file
│       ├── client.py          # Qwen-Omni API client
│       ├── types.py           # Type definitions
│       └── utils.py           # Utility functions
├── .env.example
├── .gitignore
├── README.md                  # Chinese documentation
├── README_EN.md               # English documentation
├── quickstart.py              # One-click launch script
└── pyproject.toml
```

## 📊 API Features

### Available Tools

1. **multimodal_chat**: Core multimodal conversation with support for text, images, audio, and video
2. **analyze_image**: Dedicated image analysis with customizable prompts
3. **analyze_audio**: Audio content analysis and transcription
4. **analyze_video**: Video content understanding (with audio track support)
5. **text_to_speech**: High-quality speech synthesis with multiple voices

### Available Resources

- `qwen-omni://voices`: Get list of supported voices and their capabilities
- `qwen-omni://models`: Get information about available models
- `qwen-omni://limits`: Get usage limits and constraints

## 📊 Technical Architecture

```mermaid
graph TD
    A[AI Tool Client] --> B[MCP Protocol]
    B --> C[FastMCP Server]
    C --> D[Qwen-Omni MCP Server]
    D --> E[Alibaba Cloud Qwen API]
    E --> F[Multimodal AI Model]
```

## 🙏 Acknowledgments

- [Alibaba Cloud Qwen](https://tongyi.aliyun.com/) - Providing powerful multimodal AI capabilities
- [FastMCP](https://github.com/jlowin/fastmcp) - Excellent MCP framework
- [Model Context Protocol](https://modelcontextprotocol.io/) - Standardized AI tool protocol

## 📄 License

MIT License - Free to use, commercial-friendly

---

<div align="center">

**If this project helps you, don't forget to give it a ⭐!**

**Your Star fuels our continued updates 🚀**

[Person Homepage](https://github.com/zk-b612) | [Qwen API DOCS](https://bailian.console.aliyun.com/?switchAgent=10101648&productCode=p_efm&switchUserType=3&tab=doc#/doc)

</div>