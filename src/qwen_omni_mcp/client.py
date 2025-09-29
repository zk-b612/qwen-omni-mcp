"""Qwen-Omni API client for making requests to the DashScope API."""

import base64
import os
from typing import AsyncGenerator, Dict, List, Optional, Union
import asyncio
import sys
from pathlib import Path
from openai import OpenAI

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root / "src"))

try:
    from .types import (
        AudioConfig, ChatRequest, Message, ModalityType, QwenModel, 
        StreamChunk, VoiceType, MessageContent
    )
    from .utils import is_url, is_base64, encode_file_to_base64
except ImportError:
    from qwen_omni_mcp.types import (
        AudioConfig, ChatRequest, Message, ModalityType, QwenModel, 
        StreamChunk, VoiceType, MessageContent
    )
    from qwen_omni_mcp.utils import is_url, is_base64, encode_file_to_base64


class QwenOmniClient:
    """Client for interacting with Qwen-Omni API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Qwen-Omni client.
        
        Args:
            api_key: DashScope API key. If None, will read from DASHSCOPE_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("DASHSCOPE_API_KEY")
        if not self.api_key:
            raise ValueError("DASHSCOPE_API_KEY is required")
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        )
    
    def _prepare_message_content(self, content: Union[List[MessageContent], str]) -> Union[List[Dict], str]:
        """Prepare message content for API request."""
        if isinstance(content, str):
            return content
        
        prepared_content = []
        for item in content:
            if isinstance(item, str):
                prepared_content.append({"type": "text", "text": item})
            elif isinstance(item, dict):
                if item.get("type") == "image_url":
                    image_data = item.get("image_url", {})
                    url = image_data.get("url", "")
                    
                    # Handle base64 encoded local files
                    if not is_url(url) and not url.startswith("data:"):
                        # Assume it's a file path
                        if os.path.exists(url):
                            base64_data = encode_file_to_base64(url)
                            mime_type = "image/jpeg"  # Default, should be detected properly
                            url = f"data:{mime_type};base64,{base64_data}"
                    
                    prepared_content.append({
                        "type": "image_url",
                        "image_url": {"url": url}
                    })
                elif item.get("type") == "input_audio":
                    audio_data = item.get("input_audio", {})
                    data = audio_data.get("data", "")
                    format_type = audio_data.get("format", "wav")
                    
                    # Handle local file paths
                    if not is_url(data) and not is_base64(data):
                        if os.path.exists(data):
                            base64_data = encode_file_to_base64(data)
                            data = f"data:audio/{format_type};base64,{base64_data}"
                    
                    prepared_content.append({
                        "type": "input_audio",
                        "input_audio": {
                            "data": data,
                            "format": format_type
                        }
                    })
                elif item.get("type") == "video_url":
                    video_data = item.get("video_url", {})
                    url = video_data.get("url", "")
                    
                    # Handle local file paths
                    if not is_url(url) and not url.startswith("data:"):
                        if os.path.exists(url):
                            base64_data = encode_file_to_base64(url)
                            url = f"data:video/mp4;base64,{base64_data}"
                    
                    prepared_content.append({
                        "type": "video_url",
                        "video_url": {"url": url}
                    })
                elif item.get("type") == "video":
                    # Handle video as list of images
                    video_urls = item.get("video", [])
                    prepared_urls = []
                    
                    for url in video_urls:
                        if not is_url(url) and not url.startswith("data:"):
                            if os.path.exists(url):
                                base64_data = encode_file_to_base64(url)
                                url = f"data:image/jpeg;base64,{base64_data}"
                        prepared_urls.append(url)
                    
                    prepared_content.append({
                        "type": "video",
                        "video": prepared_urls
                    })
                else:
                    prepared_content.append(item)
        
        return prepared_content
    
    async def chat_stream(
        self,
        messages: List[Message],
        model: QwenModel = QwenModel.QWEN3_OMNI_FLASH,
        modalities: List[ModalityType] = None,
        voice: Optional[VoiceType] = None,
        enable_thinking: bool = False,
        **kwargs
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        Stream chat completion with Qwen-Omni model.
        
        Args:
            messages: List of chat messages
            model: Qwen model to use
            modalities: Output modalities (text, audio)
            voice: Voice type for audio output
            enable_thinking: Whether to enable thinking mode
            **kwargs: Additional parameters
            
        Yields:
            StreamChunk: Streaming response chunks
        """
        modalities = modalities or [ModalityType.TEXT]
        
        # Prepare messages
        api_messages = []
        for msg in messages:
            api_messages.append({
                "role": msg.role,
                "content": self._prepare_message_content(msg.content)
            })
        
        # Prepare request parameters
        request_params = {
            "model": model.value,
            "messages": api_messages,
            "modalities": [m.value for m in modalities],
            "stream": True,
            "stream_options": {"include_usage": True}
        }
        
        # Add audio configuration if audio output is requested
        if ModalityType.AUDIO in modalities and voice:
            # Thinking mode doesn't support audio output
            if not enable_thinking:
                request_params["audio"] = {"voice": voice.value, "format": "wav"}
        
        # Add thinking mode for supported models
        if model in [QwenModel.QWEN3_OMNI_FLASH, QwenModel.QWEN3_OMNI_FLASH_2025_09_15]:
            request_params["extra_body"] = {"enable_thinking": enable_thinking}
        
        # Add any additional parameters
        request_params.update(kwargs)
        
        try:
            # Make streaming request
            completion = self.client.chat.completions.create(**request_params)
            
            audio_base64_string = ""
            
            for chunk in completion:
                # Handle text content
                text_content = None
                if chunk.choices and chunk.choices[0].delta.content:
                    text_content = chunk.choices[0].delta.content
                
                # Handle audio content
                audio_data = None
                if (chunk.choices and 
                    hasattr(chunk.choices[0].delta, "audio") and 
                    chunk.choices[0].delta.audio):
                    
                    audio_chunk = chunk.choices[0].delta.audio.get("data", "")
                    if audio_chunk:
                        audio_base64_string += audio_chunk
                        audio_data = audio_chunk
                
                # Handle usage information
                usage = None
                if hasattr(chunk, 'usage') and chunk.usage:
                    usage = {
                        "prompt_tokens": chunk.usage.prompt_tokens,
                        "completion_tokens": chunk.usage.completion_tokens,
                        "total_tokens": chunk.usage.total_tokens
                    }
                
                # Determine if this is the final chunk
                finished = (chunk.choices and 
                           chunk.choices[0].finish_reason == "stop") or bool(usage)
                
                # If finished and we have accumulated audio data, include it
                if finished and audio_base64_string:
                    yield StreamChunk(
                        content=text_content,
                        audio_data=audio_base64_string,
                        finished=finished,
                        usage=usage
                    )
                else:
                    yield StreamChunk(
                        content=text_content,
                        audio_data=audio_data,
                        finished=finished,
                        usage=usage
                    )
                
                if finished:
                    break
        
        except Exception as e:
            raise Exception(f"Error in chat stream: {str(e)}")
    
    async def chat(
        self,
        messages: List[Message],
        model: QwenModel = QwenModel.QWEN3_OMNI_FLASH,
        modalities: List[ModalityType] = None,
        voice: Optional[VoiceType] = None,
        enable_thinking: bool = False,
        **kwargs
    ) -> Dict:
        """
        Complete chat request (non-streaming).
        
        Note: This is a convenience method that collects all streaming chunks.
        Qwen-Omni API only supports streaming mode.
        """
        text_content = ""
        audio_data = ""
        usage = None
        
        async for chunk in self.chat_stream(
            messages=messages,
            model=model,
            modalities=modalities,
            voice=voice,
            enable_thinking=enable_thinking,
            **kwargs
        ):
            if chunk.content:
                text_content += chunk.content
            if chunk.audio_data:
                audio_data += chunk.audio_data
            if chunk.usage:
                usage = chunk.usage
        
        return {
            "content": text_content,
            "audio_data": audio_data,
            "usage": usage
        }