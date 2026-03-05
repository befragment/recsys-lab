import os
from dotenv import load_dotenv

load_dotenv()


class _Singleton(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


class Settings(metaclass=_Singleton):

    def __init__(self) -> None:
        self.TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
        self.TELEGRAM_MESSAGE_LIMIT = 1 << 12
        self.SYSTEM_PROMPT_PATH = "assets/systemprompt.txt"
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
        self.HUGGINGFACE_TOKEN = os.getenv("HF_TOKEN")
        self.HUGGINGFACE_LLAMAMODEL = os.getenv("HF_LLAMAMODEL", "IlyaGusev/saiga_llama3_8b")
        self.HUGGINGFACE_GPTMODEL = os.getenv("HF_GPTMODEL", "Qwen/Qwen2-7B-Instruct")

    @property
    def model_mapping(self):
        return {
            "GPT":   self.HUGGINGFACE_GPTMODEL,
            "LLAMA": self.HUGGINGFACE_LLAMAMODEL,
        }

    def model_default_params(self, model: str) -> dict:
        match model:
            case self.HUGGINGFACE_GPTMODEL:
                return {"temperature": 0.2, "top_p": 0.9, "max_tokens": 1024}
            case self.HUGGINGFACE_LLAMAMODEL:
                return {"temperature": 0.2, "top_p": 0.9, "max_tokens": 1024}
            case _:
                raise RuntimeError("trying to use wrong model")


settings = Settings()