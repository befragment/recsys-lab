from aiogram.fsm.state import State, StatesGroup

class MasterDegreeChoiceStateMachine(StatesGroup):
    model = State()           # model choice
    city = State()
    study_direction = State() # user text input
    free_education = State()  # kb, t or f
    generate = State()        # model ans