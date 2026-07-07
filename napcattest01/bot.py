#!/usr/bin/env python3
import nonebot
from nonebot.adapters.onebot.v11 import Adapter as OneBotAdapter

import logging
logging.getLogger("map_receiver").setLevel(logging.INFO)

nonebot.init()
driver = nonebot.get_driver()
driver.register_adapter(OneBotAdapter)

nonebot.load_plugins("plugins")

if __name__ == "__main__":
    nonebot.run()
