"""Type definitions for Qwen-Omni MCP Server."""

from typing import Any, Dict, List, Literal, Optional, Union
from enum import Enum


class VoiceType(str, Enum):
    """Supported voice types for audio output."""
    CHERRY = "Cherry"          # 芊悦 - 阳光积极、亲切自然小姐姐
    ETHAN = "Ethan"           # 晨煦 - 标准普通话，阳光温暖
    NOFISH = "Nofish"         # 不吃鱼 - 不会翘舌音的设计师
    JENNIFER = "Jennifer"     # 詹妮弗 - 品牌级电影质感美语女声
    RYAN = "Ryan"             # 甜茶 - 节奏拉满，戏感炸裂
    KATERINA = "Katerina"     # 卡捷琳娜 - 御姐音色
    ELIAS = "Elias"           # 墨讲师 - 学科严谨性讲师
    JADA = "Jada"             # 上海-阿珍 - 风风火火的沪上阿姐
    DYLAN = "Dylan"           # 北京-晓东 - 北京胡同里长大的少年
    SUNNY = "Sunny"           # 四川-晴儿 - 甜到你心里的川妹子
    LI = "Li"                 # 南京-老李 - 耐心的瑜伽老师
    MARCUS = "Marcus"         # 陕西-秦川 - 面宽话短，心实声沉
    ROY = "Roy"               # 闽南-阿杰 - 诙谐直爽的台湾哥仔
    PETER = "Peter"           # 天津-李彼得 - 天津相声，专业捧人
    ROCKY = "Rocky"           # 粤语-阿强 - 幽默风趣的阿强
    KIKI = "Kiki"             # 粤语-阿清 - 甜美的港妹闺蜜
    ERIC = "Eric"             # 四川-程川 - 跳脱市井的四川成都男子


class QwenModel(str, Enum):
    """Supported Qwen-Omni models."""
    QWEN3_OMNI_FLASH = "qwen3-omni-flash"
    QWEN3_OMNI_FLASH_2025_09_15 = "qwen3-omni-flash-2025-09-15"
    QWEN_OMNI_TURBO = "qwen-omni-turbo"


class ModalityType(str, Enum):
    """Supported modality types."""
    TEXT = "text"
    AUDIO = "audio"


class ContentType(str, Enum):
    """Content types for messages."""
    TEXT = "text"
    IMAGE_URL = "image_url"
    INPUT_AUDIO = "input_audio"
    VIDEO_URL = "video_url"
    VIDEO = "video"


# Message content types
TextContent = Dict[str, Union[str, Literal["text"]]]
ImageContent = Dict[str, Union[str, Dict[str, str], Literal["image_url"]]]
AudioContent = Dict[str, Union[str, Dict[str, str], Literal["input_audio"]]]
VideoContent = Dict[str, Union[str, Dict[str, str], List[str], Literal["video_url", "video"]]]

MessageContent = Union[TextContent, ImageContent, AudioContent, VideoContent, str]


class Message:
    """Represents a chat message."""
    
    def __init__(self, role: str, content: Union[List[MessageContent], str]):
        self.role = role
        self.content = content


class ChatRequest:
    """Chat request parameters."""
    
    def __init__(
        self,
        messages: List[Message],
        model: QwenModel = QwenModel.QWEN3_OMNI_FLASH,
        modalities: List[ModalityType] = None,
        voice: Optional[VoiceType] = None,
        enable_thinking: bool = False,
        **kwargs
    ):
        self.messages = messages
        self.model = model
        self.modalities = modalities or [ModalityType.TEXT]
        self.voice = voice
        self.enable_thinking = enable_thinking
        self.extra_params = kwargs


class AudioConfig:
    """Audio output configuration."""
    
    def __init__(self, voice: VoiceType = VoiceType.CHERRY, format: str = "wav"):
        self.voice = voice
        self.format = format


class StreamChunk:
    """Represents a streaming response chunk."""
    
    def __init__(self, content: Optional[str] = None, audio_data: Optional[str] = None, 
                 finished: bool = False, usage: Optional[Dict[str, Any]] = None):
        self.content = content
        self.audio_data = audio_data
        self.finished = finished
        self.usage = usage


# Language support mapping
VOICE_LANGUAGE_SUPPORT = {
    VoiceType.CHERRY: ["中文", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.ETHAN: ["中文", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.NOFISH: ["中文", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.JENNIFER: ["中文", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.RYAN: ["中文", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.KATERINA: ["中文", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.ELIAS: ["中文", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.JADA: ["中文（上海话）", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.DYLAN: ["中文（北京话）", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.SUNNY: ["中文（四川话）", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.LI: ["中文（南京话）", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.MARCUS: ["中文（陕西话）", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.ROY: ["中文（闽南语）", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.PETER: ["中文（天津话）", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.ROCKY: ["中文（粤语）", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.KIKI: ["中文（粤语）", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
    VoiceType.ERIC: ["中文（四川话）", "英语", "法语", "德语", "俄语", "意大利语", "西班牙语", "葡萄牙语", "日语", "韩语"],
}