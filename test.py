import pytest

from main import TimerApp


@pytest.mark.asyncio
async def test_app_starts():
    app = TimerApp(duration=60)

    async with app.run_test():
        pass
