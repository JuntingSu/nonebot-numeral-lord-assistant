import os
import re
import base64
import asyncio
import logging
from io import BytesIO

from nonebot import on_message
from nonebot.plugin import PluginMetadata
from nonebot.adapters.onebot.v11 import Bot, MessageEvent, MessageSegment

from mapeditor.b64coder import decode_map, decode_struct
from mapeditor.draw import show_battlefield

__plugin_meta__ = PluginMetadata(
    name="map_receiver",
    description="Receive base64 encoded map and struct data",
    usage="Send base64 encoded map or struct data, auto-detect and process",
)


logger = logging.getLogger("map_receiver")

PLUGIN_DIR = os.path.dirname(os.path.abspath(__file__))
STRUCT_DIR = os.path.join(PLUGIN_DIR, "struct")
MAP_DIR = os.path.join(PLUGIN_DIR, "map")

os.makedirs(STRUCT_DIR, exist_ok=True)
os.makedirs(MAP_DIR, exist_ok=True)

_BASE64_RE = re.compile(r"^[A-Za-z0-9+/]*={0,2}$")

_processing_lock = asyncio.Lock()


def _is_base64(s: str) -> bool:
    if len(s) < 20:
        return False
    return bool(_BASE64_RE.match(s)) and len(s) % 4 == 0


def _next_id(directory: str) -> int:
    if not os.path.isdir(directory):
        return 1
    ids = []
    for name in os.listdir(directory):
        if name.endswith(".txt"):
            try:
                ids.append(int(name[:-4]))
            except ValueError:
                pass
    return max(ids) + 1 if ids else 1


def _build_preview(map_obj) -> str:
    from PIL import Image
    img = show_battlefield(map_obj)

    buf = BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


matcher = on_message(priority=50, block=False)


@matcher.handle()
async def handle(bot: Bot, event: MessageEvent):
    text = event.get_plaintext().strip()
    if not text or not _is_base64(text):
        return

    if _processing_lock.locked():
        logger.info("skip: another task is processing")
        return

    async with _processing_lock:
        # --- step 1: 尝试解码为 Map ---
        try:
            map_obj = await asyncio.wait_for(
                asyncio.to_thread(decode_map, text),
                timeout=2.0,
            )
        except asyncio.TimeoutError:
            logger.warning("overtime")
            return
        except Exception as e:
            logger.info("decode_map failed: %s", e)
            map_obj = None
        else:
            if map_obj.row * map_obj.column != len(map_obj.battlefield):
                logger.info("map validation failed")
                map_obj = None

        if map_obj is not None:
            mid = _next_id(MAP_DIR)
            with open(os.path.join(MAP_DIR, f"{mid}.txt"), "w", encoding="utf-8") as f:
                f.write(text)

            # 预览图生成没有超时限制，让它正常跑完
            img_b64 = await asyncio.to_thread(_build_preview, map_obj)

            info = (
                f"\u5730\u56fe\u5df2\u4fdd\u5b58 (ID: {mid})\n"
                f"\u6807\u9898: {map_obj.title}\n"
                f"\u4f5c\u8005: {map_obj.author}\n"
                f"\u5c3a\u5bf8: {map_obj.row} \u884c x {map_obj.column} \u5217\n"
                f"\u63cf\u8ff0: {map_obj.description}"
            )
            await matcher.finish(
                MessageSegment.image(f"base64://{img_b64}")
                + MessageSegment.text(f"\n{info}")
            )
            return

        # --- step 2: 尝试解码为 Struct ---
        try:
            await asyncio.wait_for(
                asyncio.to_thread(decode_struct, text),
                timeout=2.0,
            )
        except asyncio.TimeoutError:
            logger.warning("overtime")
            return
        except Exception as e:
            logger.info("decode_struct also failed: %s", e)
            await matcher.finish(
                "\u65e0\u6cd5\u8bc6\u522b\u7684base64\u6570\u636e"
            )
            return

        sid = _next_id(STRUCT_DIR)
        with open(os.path.join(STRUCT_DIR, f"{sid}.txt"), "w", encoding="utf-8") as f:
            f.write(text)

        await matcher.finish(
            MessageSegment.text(f"\u7ed3\u6784\u5df2\u4fdd\u5b58 (ID: {sid})")
        )
