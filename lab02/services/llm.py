from huggingface_hub import AsyncInferenceClient

from core.config import settings


class LLMService:

    def __init__(self, model): 
        self._model = model
        if not settings.HUGGINGFACE_TOKEN:
            raise RuntimeError(
                "HF_TOKEN is not set. Export HF_TOKEN or run `hf auth login`."
            )
        self._client = AsyncInferenceClient(
            model=self._model, token=settings.HUGGINGFACE_TOKEN
        )
        self._system_prompt = open(settings.SYSTEM_PROMPT_PATH).read()
        
        self._city = None
        self._direction = None
        self._free_edu = None
    
    @property
    def system_prompt(self): 
        return {
            "role":    "system",
            "content": self._system_prompt
        }

    def add_user_args(self, *, city: str, direction: str, free_edu: bool):
        self._city = (city or "").strip()
        self._direction = (direction or "").strip()
        self._free_edu = bool(free_edu)
        return self

    configure_user_prompt = add_user_args

    def _user_prompt(self) -> dict:
        if self._city is None or self._direction is None or self._free_edu is None:
            raise RuntimeError("User args are not set. Call add_user_args(...) before generating.")

        if self._free_edu:
            edu_payment_statement = " исключительно бюджетную форму обучения"
        else:
            edu_payment_statement = " как бюджетную, так и внебюджетную форму обучения"

        prmt = f"""
                Помоги мне выбрать направления магистратуры 
                в России, в городе {self._city}, 
                по направлению {self._direction}
                Я рассматриваю {edu_payment_statement}

                Выведи список университетов и направлений в них, 
                которые подходят под его запросы.
                """

        return {
            "role": "user",
            "content": prmt
        }

    @property
    def model_prompt(self):
        return [self.system_prompt, self._user_prompt()]

    @staticmethod
    def shorten_answer(text, length_limit):
        if len(text) <= length_limit:
            return text
        short = text[:length_limit]
        right_newline = short.rfind("\n")
        if right_newline > 1000:
            short = short[:right_newline]
        return short

    async def generate_answer(
        self,
        temperature,
        top_p,
        max_tokens,
    ): 
        resp = await self._client.chat_completion(
            messages=self.model_prompt,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens, 
        )

        text = resp.choices[0].message.content.strip()
        return self.shorten_answer(text, settings.TELEGRAM_MESSAGE_LIMIT)
        