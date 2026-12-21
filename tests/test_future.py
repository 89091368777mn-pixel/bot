import os
import tempfile
import unittest
from pathlib import Path
os.environ.setdefault("BOT_TOKEN", "123456:testing")
import bot

class FutureTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = bot.DB_PATH
        bot.DB_PATH = Path(self.tmp.name) / "test.db"
        await bot.init_db()

    async def asyncTearDown(self):
        bot.DB_PATH = self.old
        self.tmp.cleanup()

    async def test_referral_first_touch(self):
        await bot.future_register(1)
        await bot.future_register(2, "ref_1")
        await bot.future_register(2, "ref_1")
        await bot.future_register(1, "ref_1")
        self.assertEqual(await bot.future_stats(1), (0, 1))

    async def test_unknown_referrer(self):
        await bot.future_register(2, "ref_999")
        await bot.future_register(999)
        self.assertEqual(await bot.future_stats(999), (0, 0))

    async def test_schema_idempotent(self):
        await bot.future_register(1)
        await bot.init_db()
        self.assertEqual(await bot.future_stats(1), (0, 0))
