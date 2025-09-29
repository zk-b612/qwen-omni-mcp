#!/usr/bin/env python3
"""Quick start script for Qwen-Omni MCP Server."""

import os
import sys
import subprocess
from pathlib import Path


def check_python_version():
    """Check if Python version is supported."""
    if sys.version_info < (3, 10):
        print("❌ Python 3.10 或更高版本是必需的")
        print(f"当前版本: Python {sys.version}")
        return False
    print(f"✅ Python 版本: {sys.version}")
    return True


def check_api_key():
    """Check if API key is configured."""
    # 首先尝试加载 .env 文件
    env_file = Path(".env")
    if env_file.exists():
        try:
            from dotenv import load_dotenv
            load_dotenv(env_file)
        except ImportError:
            # 如果没有 python-dotenv，手动读取
            with open(env_file) as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key.strip()] = value.strip()
    
    api_key = os.getenv("DASHSCOPE_API_KEY")
    
    if not api_key or api_key == "your_dashscope_api_key_here":
        print("❌ 未找到有效的 DASHSCOPE_API_KEY")
        print("请执行以下步骤:")
        print("1. 编辑 .env 文件，将 'your_dashscope_api_key_here' 替换为你的真实 API Key")
        print("2. 或者设置环境变量: export DASHSCOPE_API_KEY=your_key_here")
        print("3. API Key 可以从阿里云百炼平台获取: https://bailian.console.aliyun.com/")
        return False
    
    # 隐藏部分API Key用于显示
    masked_key = api_key[:8] + "*" * (len(api_key) - 12) + api_key[-4:] if len(api_key) > 12 else "*" * len(api_key)
    print(f"✅ API Key 已配置: {masked_key}")
    return True


def install_dependencies():
    """Install dependencies using available package manager."""
    print("📦 检查并安装依赖...")
    
    # Check if uv is available
    try:
        subprocess.run(["uv", "--version"], check=True, capture_output=True)
        print("使用 uv 安装依赖...")
        subprocess.run(["uv", "sync"], check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("uv 未找到，使用 pip 安装依赖...")
    
    # Fallback to pip
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-i", "https://pypi.mirrors.ustc.edu.cn/simple/ ",
            "mcp>=1.2.0", "fastmcp>=2.0.0", "openai>=1.52.0", "soundfile>=0.12.1", 
            "numpy>=1.24.0", "python-dotenv>=1.0.0"
        ], check=True, timeout=300)
        print("✅ 依赖安装完成")
        return True
    except subprocess.TimeoutExpired:
        print("❌ 安装超时，请检查网络连接")
        print("你可以手动安装依赖：")
        print("pip install -i https://pypi.mirrors.ustc.edu.cn/simple/  mcp fastmcp openai soundfile numpy python-dotenv")
        return False
    except subprocess.CalledProcessError as e:
        print(f"❌ 依赖安装失败: {e}")
        print("尝试手动安装: pip install -i https://pypi.mirrors.ustc.edu.cn/simple/  mcp fastmcp openai soundfile numpy python-dotenv")
        return False


def setup_env_file():
    """Setup environment file if it doesn't exist."""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        print("📝 创建 .env 配置文件...")
        env_file.write_text(env_example.read_text())
        print("✅ 已创建 .env 文件")
        print("⚠️ 请编辑 .env 文件，填入你的 DASHSCOPE_API_KEY")
        return False
    
    return True


def run_server():
    """Run the MCP server."""
    print("🚀 启动 Qwen-Omni MCP 服务器 (FastMCP 版本)...")
    
    # Add src to Python path
    src_path = Path(__file__).parent / "src"
    if src_path.exists():
        sys.path.insert(0, str(src_path))
    
    try:
        # Import and run FastMCP server
        from qwen_omni_mcp.server import mcp
        print("✅ 服务器已加载，正在启动...")
        print("📝 提示: 使用 Ctrl+C 停止服务器")
        print("🔗 服务器将通过 stdio 协议运行")
        print("="*50)
        mcp.run()
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
        print("请确保所有依赖都已正确安装")
        return False
    except Exception as e:
        print(f"❌ 服务器启动失败: {e}")
        return False


def main():
    """Main entry point."""
    print("🎯 Qwen-Omni MCP Server 快速启动")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Setup environment file
    if not setup_env_file():
        print("\n请完成 .env 文件配置后重新运行此脚本")
        sys.exit(1)
    
    # Check API key
    if not check_api_key():
        print("⚠️ 没有 API 密钥将无法调用通义千问，但可以测试服务器启动")
        print("按 Enter 继续启动服务器进行测试，或按 Ctrl+C 退出去配置 API 密钥...")
        try:
            input()
        except KeyboardInterrupt:
            print("\n👋 再见！记得配置 API 密钥后再来哦~")
            sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Run server
    print("\n" + "=" * 50)
    run_server()


if __name__ == "__main__":
    main()