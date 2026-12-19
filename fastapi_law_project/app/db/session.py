from collections.abc import AsyncIterable

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings
# database_url: str = "sqlite+aiosqlite:///./chat.db"
engine = create_async_engine(settings.database_url)

## show attributes cua engine 
# python -c "
# from app.db.session import engine
# for k, v in vars(engine).items():
#     print(f'{k:25} = {v!r}')
# "

SessionLocal = async_sessionmaker(engine, expire_on_commit=False) #khong xoa du lieu sau khi commit
# #Kiem tra gia tri gan cung bo nho toi engine
# print(SessionLocal.kw["bind"])

class Base(DeclarativeBase):
    pass

async def get_db() -> AsyncIterable[AsyncSession]:
    async with SessionLocal() as session:
        yield session                                                                                                                                   