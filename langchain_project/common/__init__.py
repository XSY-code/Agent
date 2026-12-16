"""项目公共工具：模型、路径、本地向量。"""
from common.model import get_chat_model, has_llm_config, load_project_env
from common.paths import PROJECT_ROOT, DATA_DIR

__all__ = [
    "get_chat_model",
    "has_llm_config",
    "load_project_env",
    "PROJECT_ROOT",
    "DATA_DIR",
]
