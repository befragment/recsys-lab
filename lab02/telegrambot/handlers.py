from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from telegrambot.states import MasterDegreeChoiceStateMachine as SM
from telegrambot.keyboards import kb_model_type, kb_city, kb_freeedu
from core.config import settings
from services.llm import LLMService


router = Router()


@router.message(CommandStart())
async def on_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "Выберите модель для генерации:",
        reply_markup=kb_model_type(),
    )
    await state.set_state(SM.model)


@router.message(Command("cancel"))
async def on_cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Отменено. Наберите /start, чтобы начать заново.")


@router.message(SM.model)
async def on_choose_model(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    normalized = text.upper()
    # Нормализуем возможные варианты написания LLaMA
    if normalized in {"LLAMA", "LLAMA", "LLaMA", "LLAMA"}:
        normalized = "LLAMA"
    if normalized not in {"GPT", "LLAMA"}:
        await message.answer("Пожалуйста, выберите модель на клавиатуре: GPT или LLaMA.", reply_markup=kb_model_type())
        return

    model_id = settings.model_mapping.get(normalized)
    if not model_id:
        await message.answer("Не удалось сопоставить модель. Попробуйте ещё раз.", reply_markup=kb_model_type())
        return

    await state.update_data(model_key=normalized, model=model_id)
    await message.answer("Выберите город:", reply_markup=kb_city())
    await state.set_state(SM.city)


@router.message(SM.city)
async def on_choose_city(message: Message, state: FSMContext) -> None:
    city = (message.text or "").strip()
    if not city:
        await message.answer("Пожалуйста, выберите город на клавиатуре.", reply_markup=kb_city())
        return
    await state.update_data(city=city)
    await message.answer("Укажите направление обучения (введите текстом):")
    await state.set_state(SM.study_direction)


@router.message(SM.study_direction)
async def on_study_direction(message: Message, state: FSMContext) -> None:
    direction = (message.text or "").strip()
    if not direction:
        await message.answer("Пожалуйста, введите направление обучения текстом.")
        return
    await state.update_data(study_direction=direction)
    await message.answer("Рассматриваете бюджетную форму обучения?", reply_markup=kb_freeedu())
    await state.set_state(SM.free_education)


@router.message(SM.free_education)
async def on_free_education(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip().lower()
    if text not in {"да", "нет"}:
        await message.answer("Пожалуйста, выберите Да или Нет.", reply_markup=kb_freeedu())
        return

    free_edu = (text == "да")
    await state.update_data(free_education=free_edu)

    data = await state.get_data()
    model = data.get("model")
    city = data.get("city")
    direction = data.get("study_direction")

    await message.answer("Готовлю ответ, это может занять немного времени…")

    try:
        llm = LLMService(model)
        llm.configure_user_prompt(
            city=city,
            direction=direction, 
            free_edu=free_edu
        )
        answer = await llm.generate_answer(
            **settings.model_default_params(model)
        )
        await message.answer(answer)
    except Exception as e:
        await message.answer(f"Произошла ошибка при генерации ответа: {e}")
    finally:
        await state.clear()