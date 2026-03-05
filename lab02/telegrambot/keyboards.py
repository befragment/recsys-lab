from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def kb_model_type():
    return ReplyKeyboardMarkup(
        keyboard=[[   
            KeyboardButton(text="GPT"), 
            KeyboardButton(text="LLaMA")
        ]], 
        resize_keyboard=True
    )

def kb_city():
    return ReplyKeyboardMarkup(
        keyboard=[[
            KeyboardButton(text="Москва"), 
            KeyboardButton(text="Екатеринбург"),
            KeyboardButton(text="Санкт-Петербург"),
            KeyboardButton(text="Казань"),
        ]], 
        resize_keyboard=True
    )

def kb_freeedu():
    return ReplyKeyboardMarkup(
        keyboard=[[ # Is free education facilities requires
            KeyboardButton(text="Да"), 
            KeyboardButton(text="Нет"),
        ]]
    )

