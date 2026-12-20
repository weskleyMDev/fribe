from types import TracebackType

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker


class UnitOfWork:
    def __init__(
        self, session_factory: async_sessionmaker[AsyncSession]
    ) -> None:
        self.session_factory = session_factory
        self._session: AsyncSession | None = None

    @property
    def session(self) -> AsyncSession:
        if self._session is None:
            raise RuntimeError("UnitOfWork has not been initialized")
        return self._session

    async def __aenter__(self) -> "UnitOfWork":
        self._session = self.session_factory()
        try:
            await self._session.begin()
        except BaseException:
            await self._session.close()
            self._session = None
            raise
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ):
        session = self.session
        try:
            if exc_type is not None:
                await session.rollback()
            else:
                try:
                    await session.commit()
                except BaseException:
                    await session.rollback()
                    raise
        finally:
            await session.close()
            self._session = None
