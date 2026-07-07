from nonebot import on_message
from nonebot.plugin import PluginMetadata
from nonebot.rule import to_me
from nonebot.params import ArgPlainText
from nonebot.typing import T_State
from nonebot.matcher import Matcher
from nonebot.adapters import Message
from nonebot.params import CommandArg

from nonebot.adapters.onebot.v11 import MessageEvent, MessageSegment

from mapeditor.b64coder import decode_map, decode_struct, encode_map
from mapeditor.extractor import _select
from mapeditor.draw import show_battlefield
from mapeditor.newmap import Map

__plugin_meta__ = PluginMetadata(
    name="struct_paster",
    description="Paste struct into map via multi-step dialog",
    usage="@bot + '粘贴' or 'paste' to start",
)

def _is_paste(event: MessageEvent)->bool:
    text = event.get_plaintext().strip()
    return any(kw in text for kw in ("粘贴", "paste"))


paste = on_message(
    rule=to_me() & _is_paste,
    priority=5,
    block=True,
)

@paste.handle()
async def paster(args: Message = CommandArg()):

    pass




