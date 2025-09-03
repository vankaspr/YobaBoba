from core.services import add_only_back_button

BACK_BUTTON = add_only_back_button(text="← Назад", callback_data="admin:admin")
BACK_TO_HABITS_MENU = add_only_back_button(callback_data="menu:habits")
