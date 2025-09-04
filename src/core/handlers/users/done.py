from aiogram import Router, F

from core.filters import BannedUserFilter

done_router = Router()
done_router.message.filter(BannedUserFilter())
done_router.callback_query.filter(BannedUserFilter())


# -----------------------CONTINUE WITH CURRENT PROGRESS---------------------------------------
@done_router.callback_query(F.data.startswith("done:continue:"))
async def handle_continue():
    pass


# -----------------------RESTART W/O PROGRESS---------------------------------------
@done_router.callback_query(F.data.startswith("done:reactivate_habit:"))
async def handle_continue():
    pass


# -----------------------DONE AND DELETE---------------------------------------
@done_router.callback_query(F.data.startswith("done:delete:"))
async def handle_continue():
    pass
