from typing import Callable, Awaitable, Any
from aiogram import BaseMiddleware
from database import SessionLocal


class DBSessionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Any, dict[str, Any]], Awaitable[Any]],
        event: Any,
        data: dict[str, Any],
    ) -> Any:
        async with SessionLocal() as session:
            try:
                data["session"] = session
                return await handler(event, data)
            except Exception:
                await session.rollback()
                raise
