"""Qwen-Omni MCP Server implementation using FastMCP."""

import asyncio
import json
import os
import tempfile
from typing import Any, Dict, List, Optional, Sequence
import logging
import sys
from pathlib import Path

# 加载环境变量
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # 如果没有 python-dotenv，就使用系统环境变量

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root / "src"))

from fastmcp import FastMCP

# 尝试导入项目模块
try:
    # 首先尝试绝对导入
    from qwen_omni_mcp.client import QwenOmniClient
    from qwen_omni_mcp.types import Message, ModalityType, QwenModel, VoiceType, VOICE_LANGUAGE_SUPPORT
    from qwen_omni_mcp.utils import save_audio_from_base64, is_url
except ImportError:
    try:
        # 如果绝对导入失败，尝试相对导入
        from .client import QwenOmniClient
        from .types import Message, ModalityType, QwenModel, VoiceType, VOICE_LANGUAGE_SUPPORT
        from .utils import save_audio_from_base64, is_url
    except ImportError as e:
        # 如果都失败了，输出错误信息
        print(f"导入错误: {e}")
        print("请确保从项目根目录运行，或者使用 'python -m qwen_omni_mcp.server_fastmcp' 命令")
        sys.exit(1)


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建 FastMCP 服务器
mcp = FastMCP("qwen-omni-mcp")

# 全局客户端实例
client = None


def get_client():
    """获取或创建客户端实例。"""
    global client
    if client is None:
        client = QwenOmniClient()
    return client


def _multimodal_chat_internal(
    messages: List[Dict[str, Any]],
    modalities: List[str] = None,
    voice: str = "Cherry",
    enable_thinking: bool = False,
    model: str = "qwen3-omni-flash"
) -> str:
    """内部多模态对话实现函数。"""
    try:
        client = get_client()
        
        if modalities is None:
            modalities = ["text"]
        
        # 转换为枚举类型
        modality_enums = [ModalityType(m) for m in modalities]
        voice_enum = VoiceType(voice)
        model_enum = QwenModel(model)
        
        # 转换消息格式
        message_objects = []
        for msg_data in messages:
            message_objects.append(Message(
                role=msg_data["role"],
                content=msg_data["content"]
            ))
        
        # 收集响应
        text_response = ""
        audio_file_path = None
        
        # 在同步函数中处理异步调用
        async def _handle_stream():
            nonlocal text_response, audio_file_path
            async for chunk in client.chat_stream(
                messages=message_objects,
                model=model_enum,
                modalities=modality_enums,
                voice=voice_enum,
                enable_thinking=enable_thinking
            ):
                if chunk.content:
                    text_response += chunk.content
                
                if chunk.finished and chunk.audio_data:
                    # 保存音频到临时文件
                    audio_file_path = save_audio_from_base64(chunk.audio_data)
        
        # 使用事件循环运行异步代码
        try:
            # 检查是否已有运行中的事件循环
            loop = asyncio.get_running_loop()
            # 如果有运行中的循环，使用 asyncio.create_task 或 ensure_future
            import concurrent.futures
            import threading
            
            # 在新线程中运行异步代码
            def run_in_thread():
                new_loop = asyncio.new_event_loop()
                asyncio.set_event_loop(new_loop)
                try:
                    new_loop.run_until_complete(_handle_stream())
                finally:
                    new_loop.close()
            
            thread = threading.Thread(target=run_in_thread)
            thread.start()
            thread.join()
            
        except RuntimeError:
            # 没有运行中的事件循环，可以直接运行
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(_handle_stream())
            finally:
                loop.close()
        
        result = text_response
        if audio_file_path:
            result += f"\n\n🔊 音频文件已保存至: {audio_file_path}"
        
        return result
        
    except Exception as e:
        logger.error(f"多模态对话错误: {e}")
        return f"错误: {str(e)}"


@mcp.tool
def multimodal_chat(
    messages: List[Dict[str, Any]],
    modalities: List[str] = None,
    voice: str = "Cherry",
    enable_thinking: bool = False,
    model: str = "qwen3-omni-flash"
) -> str:
    """多模态对话，支持文本、图像、音频、视频输入，可输出文本和语音。
    
    Args:
        messages: 对话消息列表，每个消息包含 role 和 content
        modalities: 输出模态列表，可选值：["text", "audio"]
        voice: 语音音色，默认 "Cherry"
        enable_thinking: 是否启用思考模式（思考模式下不支持音频输出）
        model: 使用的模型，默认 "qwen3-omni-flash"
    
    Returns:
        对话回复内容
    """
    return _multimodal_chat_internal(messages, modalities, voice, enable_thinking, model)


@mcp.tool
def analyze_image(
    image_url: str,
    prompt: str = "请描述这张图片的内容",
    voice: str = None
) -> str:
    """分析图像内容。
    
    Args:
        image_url: 图像URL或本地文件路径
        prompt: 分析提示
        voice: 是否输出语音以及音色选择（可选）
    
    Returns:
        图像分析结果
    """
    try:
        # 构建包含图像的消息
        content = [
            {"type": "image_url", "image_url": {"url": image_url}},
            {"type": "text", "text": prompt}
        ]
        
        modalities = ["text"]
        if voice:
            modalities.append("audio")
        
        return _multimodal_chat_internal(
            messages=[{"role": "user", "content": content}],
            modalities=modalities,
            voice=voice or "Cherry"
        )
        
    except Exception as e:
        logger.error(f"图像分析错误: {e}")
        return f"错误: {str(e)}"


@mcp.tool
def analyze_audio(
    audio_url: str,
    prompt: str = "请分析这段音频的内容",
    voice: str = None
) -> str:
    """分析音频内容。
    
    Args:
        audio_url: 音频URL或本地文件路径
        prompt: 分析提示
        voice: 是否输出语音以及音色选择（可选）
    
    Returns:
        音频分析结果
    """
    try:
        # 确定音频格式
        format_type = "wav"
        if audio_url.lower().endswith((".mp3", ".m4a")):
            format_type = "mp3"
        
        # 构建包含音频的消息
        content = [
            {"type": "input_audio", "input_audio": {"data": audio_url, "format": format_type}},
            {"type": "text", "text": prompt}
        ]
        
        modalities = ["text"]
        if voice:
            modalities.append("audio")
        
        return _multimodal_chat_internal(
            messages=[{"role": "user", "content": content}],
            modalities=modalities,
            voice=voice or "Cherry"
        )
        
    except Exception as e:
        logger.error(f"音频分析错误: {e}")
        return f"错误: {str(e)}"


@mcp.tool
def analyze_video(
    video_url: str,
    prompt: str = "请描述这个视频的内容",
    voice: str = None
) -> str:
    """分析视频内容（支持音视频）。
    
    Args:
        video_url: 视频URL或本地文件路径
        prompt: 分析提示
        voice: 是否输出语音以及音色选择（可选）
    
    Returns:
        视频分析结果
    """
    try:
        # 构建包含视频的消息
        content = [
            {"type": "video_url", "video_url": {"url": video_url}},
            {"type": "text", "text": prompt}
        ]
        
        modalities = ["text"]
        if voice:
            modalities.append("audio")
        
        return _multimodal_chat_internal(
            messages=[{"role": "user", "content": content}],
            modalities=modalities,
            voice=voice or "Cherry"
        )
        
    except Exception as e:
        logger.error(f"视频分析错误: {e}")
        return f"错误: {str(e)}"


@mcp.tool
def text_to_speech(
    text: str,
    voice: str = "Cherry"
) -> str:
    """文本转语音。
    
    Args:
        text: 要转换为语音的文本
        voice: 音色选择，默认 "Cherry"
    
    Returns:
        转换结果
    """
    try:
        return _multimodal_chat_internal(
            messages=[{"role": "user", "content": text}],
            modalities=["text", "audio"],
            voice=voice
        )
        
    except Exception as e:
        logger.error(f"文本转语音错误: {e}")
        return f"错误: {str(e)}"


@mcp.resource("qwen-omni://voices")
def get_voices() -> str:
    """获取支持的音色列表。"""
    voices_info = {}
    for voice in VoiceType:
        voices_info[voice.value] = {
            "supported_languages": VOICE_LANGUAGE_SUPPORT.get(voice, []),
            "description": _get_voice_description(voice)
        }
    return json.dumps(voices_info, ensure_ascii=False, indent=2)


@mcp.resource("qwen-omni://models")
def get_models() -> str:
    """获取支持的模型列表。"""
    models_info = {
        "qwen3-omni-flash": {
            "description": "最新模型，支持思考模式和非思考模式",
            "context_length": 65536,
            "supports_thinking": True
        },
        "qwen3-omni-flash-2025-09-15": {
            "description": "快照版本",
            "context_length": 65536,
            "supports_thinking": True
        },
        "qwen-omni-turbo": {
            "description": "基于Qwen2.5的模型",
            "context_length": 32768,
            "supports_thinking": False
        }
    }
    return json.dumps(models_info, ensure_ascii=False, indent=2)


@mcp.resource("qwen-omni://limits")
def get_limits() -> str:
    """获取使用限制说明。"""
    limits_info = {
        "image": {
            "max_size": "10 MB",
            "min_dimensions": "10x10 pixels",
            "max_aspect_ratio": "200:1"
        },
        "audio": {
            "qwen3-omni-flash": {
                "max_size": "100 MB",
                "max_duration": "20 minutes"
            },
            "qwen-omni-turbo": {
                "max_size": "10 MB", 
                "max_duration": "3 minutes"
            }
        },
        "video": {
            "qwen3-omni-flash": {
                "max_size": "256 MB",
                "max_duration": "150 seconds"
            },
            "qwen-omni-turbo": {
                "max_size": "150 MB",
                "max_duration": "40 seconds"
            }
        }
    }
    return json.dumps(limits_info, ensure_ascii=False, indent=2)


def _get_voice_description(voice: VoiceType) -> str:
    """获取音色描述。"""
    descriptions = {
        VoiceType.CHERRY: "阳光积极、亲切自然小姐姐",
        VoiceType.ETHAN: "标准普通话，带部分北方口音。阳光、温暖、活力、朝气",
        VoiceType.NOFISH: "不会翘舌音的设计师",
        VoiceType.JENNIFER: "品牌级、电影质感般美语女声",
        VoiceType.RYAN: "节奏拉满，戏感炸裂，真实与张力共舞",
        VoiceType.KATERINA: "御姐音色，韵律回味十足",
        VoiceType.ELIAS: "既保持学科严谨性，又通过叙事技巧将复杂知识转化为可消化的认知模块",
        VoiceType.JADA: "风风火火的沪上阿姐",
        VoiceType.DYLAN: "北京胡同里长大的少年",
        VoiceType.SUNNY: "甜到你心里的川妹子",
        VoiceType.LI: "耐心的瑜伽老师",
        VoiceType.MARCUS: "面宽话短，心实声沉——老陕的味道",
        VoiceType.ROY: "诙谐直爽、市井活泼的台湾哥仔形象",
        VoiceType.PETER: "天津相声，专业捧人",
        VoiceType.ROCKY: "幽默风趣的阿强，在线陪聊",
        VoiceType.KIKI: "甜美的港妹闺蜜",
        VoiceType.ERIC: "一个跳脱市井的四川成都男子"
    }
    return descriptions.get(voice, "")


if __name__ == "__main__":
    # 运行服务器
    mcp.run()