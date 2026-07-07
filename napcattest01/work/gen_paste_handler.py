"""Write paste_handler.py with proper encoding"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

content = """\"\"\"
粘贴功能插件
多轮对话：@bot + \"粘贴\"/\"paste\" → 地图码 → 结构码 → 坐标 → 合并
\"\"\"
import re
import base64 as b64mod
import asyncio
import logging
from io import BytesIO
from datetime import datetime, timedelta

from nonebot import on_message
from nonebot.plugin import PluginMetadata
from nonebot.rule import to_me
from nonebot.params import ArgPlainText
from nonebot.typing import T_State
from nonebot.matcher import Matcher
from nonebot.adapters.onebot.v11 import MessageEvent, MessageSegment

from mapeditor.b64coder import decode_map, decode_struct, encode_map
from mapeditor.extractor import _select
from mapeditor.draw import show_battlefield
from mapeditor.newmap import Map

__plugin_meta__ = PluginMetadata(
    name="paste_handler",
    description="Paste struct into map via multi-step dialog",
    usage="@bot + '粘贴' or 'paste' to start",
)

logger = logging.getLogger("paste_handler")

_B64_RE = re.compile(r"^[A-Za-z0-9+/]*={0,2}$")
_STAGE_TIMEOUT = timedelta(seconds=40)


def _is_base64(s: str) -> bool:
    if len(s) < 20:
        return False
    return bool(_B64_RE.match(s)) and len(s) % 4 == 0


def _preview(map_obj) -> str:
    from PIL import Image
    img = show_battlefield(map_obj)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return b64mod.b64encode(buf.getvalue()).decode()


def _is_paste(event: MessageEvent) -> bool:
    text = event.get_plaintext().strip()
    return any(kw in text for kw in ("粘贴", "paste"))


paste = on_message(
    rule=to_me() & _is_paste,
    priority=5,
    block=True,
)


@paste.handle()
async def trigger(event: MessageEvent, state: T_State):
    state["stage_entry"] = datetime.now()


@paste.got("map_code", prompt="正在拼接地图：请输入地图码")
async def handle_map(
    map_code: str = ArgPlainText("map_code"),
    state: T_State = None,
    matcher: Matcher = None,
):
    if datetime.now() - state.get("stage_entry", datetime.now()) > _STAGE_TIMEOUT:
        await matcher.finish("已超时，请重新发送粘贴开始")

    if not _is_base64(map_code):
        await matcher.reject("地图码错误")
    try:
        map_obj = decode_map(map_code)
    except Exception:
        await matcher.reject("地图码错误")
    if map_obj.row * map_obj.column != len(map_obj.battlefield):
        await matcher.reject("地图码错误")

    state["map"] = map_obj
    state["stage_entry"] = datetime.now()

    try:
        img_b64 = await asyncio.wait_for(
            asyncio.to_thread(_preview, map_obj), timeout=5.0
        )
        await matcher.send(MessageSegment.image(f"base64://{img_b64}"))
    except (asyncio.TimeoutError, Exception) as e:
        logger.warning("preview failed: %s", e)


@paste.got("struct_code", prompt="请输入结构码")
async def handle_struct(
    struct_code: str = ArgPlainText("struct_code"),
    state: T_State = None,
    matcher: Matcher = None,
):
    if datetime.now() - state.get("stage_entry", datetime.now()) > _STAGE_TIMEOUT:
        await matcher.finish("已超时，请重新发送粘贴开始")

    if not _is_base64(struct_code):
        await matcher.reject("结构码错误")
    try:
        struct_obj = decode_struct(struct_code)
    except Exception:
        await matcher.reject("结构码错误")

    state["struct"] = struct_obj
    state["stage_entry"] = datetime.now()


@paste.got("coord", prompt="请输入粘贴位置坐标")
async def handle_coord(
    coord: str = ArgPlainText("coord"),
    state: T_State = None,
    matcher: Matcher = None,
):
    if datetime.now() - state.get("stage_entry", datetime.now()) > _STAGE_TIMEOUT:
        await matcher.finish("已超时，请重新发送粘贴开始")

    try:
        coord_int = int(coord.strip())
    except ValueError:
        await matcher.finish()

    map_obj: Map = state["map"]
    struct_obj = state["struct"]

    try:
        _paste(map_obj, struct_obj, coord_int)
    except Exception as e:
        logger.error("paste failed: %s", e)
        await matcher.finish(f"粘贴失败：{e}")

    new_code = encode_map(map_obj)
    await matcher.finish(new_code)


def _paste(m: Map, struct, coord: int) -> Map:
    seat_map: dict[int, int] = {}
    if struct.contain_player and struct.playerinfo:
        for player in struct.playerinfo:
            old_seat = player["seat"]
            new_seat = m.player_num
            seat_map[old_seat] = new_seat
            new_player = dict(player)
            new_player["seat"] = new_seat
            m.player_add(seat=new_seat, player_info=new_player)

    targets = _select(coord, m.row, m.column, struct.row, struct.column)

    coords: list[int] = []
    terrains: list[int] = []
    soldiers: list[list[int]] = []

    for i, map_idx in enumerate(targets):
        if map_idx < 0:
            continue

        if struct.terrain is not None and struct.terrain[i] == 255:
            continue
        if struct.soldier_owner is not None and struct.soldier_owner[i] == 254:
            continue
        if struct.soldier_strength is not None and struct.soldier_strength[i] == 255:
            continue

        coords.append(map_idx)

        if struct.mode in ("terrain", "all") and struct.terrain is not None:
            terrains.append(struct.terrain[i])
        else:
            terrains.append(m.battlefield[map_idx][0])

        if struct.mode in ("soldier", "all") and struct.soldier_strength is not None and struct.soldier_owner is not None:
            owner = struct.soldier_owner[i]
            strength = struct.soldier_strength[i]
            new_owner = seat_map.get(owner, owner)
            soldiers.append([new_owner, strength])
        else:
            soldiers.append([m.battlefield[map_idx][1], m.battlefield[map_idx][2]])

    if terrains:
        m.battlefield_terrain_update(coords, terrains)
    if soldiers:
        m.battlefield_soldier_update(coords, soldiers)

    return m
"""

target = "D:\\DATA\\things\\NumeralLordEverything\\nl4ssh\\napcattest01\\plugins\\paste_handler.py"
with open(target, "w", encoding="utf-8") as f:
    f.write(content)
print(f"Wrote {len(content)} bytes to {target}")
