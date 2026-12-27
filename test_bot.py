"""Ishga tushirish: python test_bot.py"""
import asyncio
from types import SimpleNamespace as NS
from unittest.mock import AsyncMock, patch

import bot


async def main():
    kb = bot.build_formats_keyboard({"formats": [{"vcodec": "avc1", "height": 720, "format_id": "136"}]}, "r1")
    data = [b.callback_data for row in kb.inline_keyboard for b in row]
    assert data == ["dl:r1:136", "dl:r1:mp3", "cancel:r1"]

    # Inline: so'rov -> tugma -> fayl egasining chatiga -> file_id inline xabarga
    query = NS(query="https://e.com/v", from_user=NS(id=7), answer=AsyncMock())
    await bot.handle_inline_query(query)
    req_id = query.answer.call_args.args[0][0].id

    tg = AsyncMock()
    tg.send_video.return_value = NS(video=NS(file_id="FID"), caption="c", delete=AsyncMock())
    cb = NS(data=f"dl:{req_id}:136", message=None, inline_message_id="IM", bot=tg, answer=AsyncMock())
    with patch.object(bot, "download_media_sync", return_value="/nonexistent.mp4"):
        await bot.handle_format_selection(cb)
    assert tg.send_video.call_args.kwargs["chat_id"] == 7
    edit = tg.edit_message_media.call_args.kwargs
    assert edit["inline_message_id"] == "IM" and edit["media"].media == "FID"

    cb.data = f"cancel:{req_id}"
    await bot.handle_cancel(cb)
    assert req_id not in bot.URL_CACHE and req_id not in bot.INLINE_OWNERS


asyncio.run(main())
print("OK")
