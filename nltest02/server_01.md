 # 数字领主服务器设计文档
 
 ## 1. 项目概述
 
 数字领主（Numeral Lord）是一个回合制多人策略游戏的服务器端。本文档描述服务器的整体架构设计、模块划分、数据流和关键实现细节。
 
 ### 1.1 核心职责
 
 - 用户注册与登录认证
 - 游戏大厅与房间管理
 - 地图库的存储、检索与分发
 - 游戏核心逻辑（事件驱动的回合制对战引擎）
 - 实时通信（WebSocket 全双工通信）
 - 房间计时与超时处理
 - 对局快照与数据统计
 
 ### 1.2 非职责
 
 - 前端页面渲染（由独立前端项目完成）
 - 地图预览图生成（由前端自行渲染）
 - AI 决策逻辑（仅占位，不实现）
 - 旗帜皮肤等静态资源管理（由用户自行提供）
 
 ## 2. 技术栈
 
 | 组件 | 技术选型 | 说明 |
 |---|---|---|
 | 运行时 | Python 3.11+ | |
 | Web 框架 | FastAPI | 异步 HTTP + WebSocket |
 | ASGI 服务器 | Uvicorn | |
 | 数据库 | PostgreSQL | |
 | ORM | SQLAlchemy 2.0 (async) | |
 | 密码哈希 | bcrypt | |
 | JWT | PyJWT 或 python-jose | |
 | WebSocket 管理 | FastAPI WebSocket + 自定义管理器 | |
 | 异步任务/计时 | asyncio | 用于房间倒计时、超时投降 |
 
 ## 3. 项目结构
 
 ```
 numeral-lord-server/
 ├── main.py                  # 应用入口，启动 FastAPI app
 ├── app/
 │   ├── __init__.py
 │   ├── config.py            # 配置类（数据库URL、JWT密钥等）
 │   ├── database.py          # 数据库连接与会话管理
 │   ├── models/
 │   │   ├── __init__.py
 │   │   ├── user.py          # User 模型
 │   │   ├── map_catalog.py   # MapCatalog 模型
 │   │   └── game_snapshot.py # GameSnapshot 模型
 │   ├── schemas/
 │   │   ├── __init__.py
 │   │   ├── user.py          # 用户相关 Pydantic schema
 │   │   ├── map.py           # 地图相关 schema
 │   │   ├── room.py          # 房间相关 schema
 │   │   └── game.py          # 游戏相关 schema
 │   ├── ws/
 │   │   ├── __init__.py
 │   │   ├── handler.py       # WebSocket 连接分发入口
 │   │   ├── auth.py          # 认证相关消息处理
 │   │   ├── lobby.py         # 大厅/房间管理消息处理
 │   │   ├── game.py          # 游戏内操作消息处理
 │   │   └── room_manager.py  # RoomManager（内存中的房间管理）
 │   ├── game/
 │   │   ├── __init__.py
 │   │   ├── engine.py        # 游戏引擎（事件队列调度）
 │   │   ├── events.py        # 所有事件类的定义
 │   │   ├── battlefield.py   # 战场（棋盘、地块、兵）
 │   │   ├── board.py         # 棋盘坐标、距离计算
 │   │   └── timer.py         # 局时/步时/加时倒计时
 │   ├── services/
 │   │   ├── __init__.py
 │   │   ├── auth_service.py  # 注册、登录、JWT
 │   │   ├── map_service.py   # 地图库管理（CRUD、搜索）
 │   │   └── snapshot_service.py # 快照读写
 │   └── map_lib/
 │       ├── maps/            # 地图 JSON 文件存放目录（自动创建）
 │       └── seed_data/       # 初始示例地图
 ├── requirements.txt
 └── server_01.md             # 本文档
 ```
 
 ## 4. 数据库设计
 
 ### 4.1 用户信息表 (`users`)
 
 | 字段 | 类型 | 约束 | 说明 |
 |---|---|---|---|
 | id | SERIAL | PK | 自增主键 |
 | username | VARCHAR(64) | UNIQUE, NOT NULL | 用户名 |
 | password_hash | VARCHAR(256) | NOT NULL | bcrypt 哈希后的密码 |
 | matches | INTEGER | DEFAULT 0 | 总对局场次 |
 | wins | INTEGER | DEFAULT 0 | 总胜场 |
 | default_flag | INTEGER | DEFAULT 1001 | 默认旗帜 ID |
 | created_at | TIMESTAMP | DEFAULT NOW() | 注册时间 |
 
 ### 4.2 地图目录表 (`map_catalog`)
 
 | 字段 | 类型 | 约束 | 说明 |
 |---|---|---|---|
 | id | SERIAL | PK | 自增主键，与文件名一致 |
 | title | VARCHAR(128) | NOT NULL | 地图标题 |
 | author | VARCHAR(64) | NOT NULL | 作者 |
 | description | TEXT | | 地图简介 |
 | player_num | INTEGER | NOT NULL | 势力数 |
 | rows | INTEGER | NOT NULL | 行数 |
 | cols | INTEGER | NOT NULL | 列数 |
 | tags | VARCHAR(256) | | 标签（逗号分隔） |
 | file_path | VARCHAR(256) | NOT NULL | 对应 JSON 文件的路径 |
 | created_at | TIMESTAMP | DEFAULT NOW() | |
 
 ### 4.3 对局快照表 (`game_snapshots`)
 
 | 字段 | 类型 | 约束 | 说明 |
 |---|---|---|---|
 | id | SERIAL | PK | |
 | room_id | VARCHAR(64) | NOT NULL | 房间 ID |
 | round | INTEGER | NOT NULL | 当前全局轮次 |
 | current_seat | INTEGER | NOT NULL | 当前行动势力座次 |
 | game_state | JSONB | NOT NULL | 序列化的完整游戏状态 |
 | created_at | TIMESTAMP | DEFAULT NOW() | |
 
 ## 5. WebSocket 通信协议
 
 由于游戏全部走 WebSocket 通道，客户端和服务器之间通过**消息类型**（`action`）来区分不同的请求和推送。所有消息均为 JSON 格式。
 
 ### 5.1 通用消息格式
 
 **客户端 -> 服务器（请求）**：
 ```json
 {
   "action": "string",
   "data": { ... },
   "token": "jwt_token_here"
 }
 ```
 
 **服务器 -> 客户端（响应/推送）**：
 ```json
 {
   "action": "string",
   "success": true,
   "data": { ... }
 }
 ```
 
 ### 5.2 消息类型总表
 
 以下列出了所有 action 类型及其用途：
 
 #### 5.2.1 认证相关
 
 | 方向 | action | 说明 |
 |---|---|---|
 | C->S | `auth.register` | 注册新用户 |
 | S->C | `auth.register` | 注册结果 |
 | C->S | `auth.login` | 登录 |
 | S->C | `auth.login` | 登录结果，返回 token |
 
 #### 5.2.2 大厅与房间
 
 | 方向 | action | 说明 |
 |---|---|---|
 | C->S | `lobby.get_room_list` | 获取房间列表 |
 | S->C | `lobby.room_list` | 推送房间列表 |
 | C->S | `lobby.create_room` | 创建房间 |
 | S->C | `lobby.room_created` | 创建成功 |
 | C->S | `lobby.join_room` | 加入房间 |
 | S->C | `lobby.joined_room` | 加入成功，推送房间数据 |
 | C->S | `lobby.leave_room` | 退出房间 |
 | C->S | `lobby.dismiss_room` | 解散房间（仅房主） |
 | C->S | `lobby.kick_player` | 踢出玩家（仅房主） |
 | C->S | `lobby.get_map_list` | 获取地图列表 |
 | S->C | `lobby.map_list` | 推送地图列表 |
 | C->S | `lobby.get_map_detail` | 获取地图详情 |
 | S->C | `lobby.map_detail` | 推送地图详情 |
 | C->S | `lobby.select_map` | 选择/更换地图（仅房主） |
 | S->S | `room.player_joined` | 广播：有新玩家加入 |
 | S->S | `room.player_left` | 广播：有玩家离开 |
 | S->S | `room.player_kicked` | 广播：有玩家被踢出 |
 | S->S | `room.player_ready` | 广播：玩家准备状态变更 |
 | S->S | `room.force_selected` | 广播：势力选择变更 |
 | S->S | `room.settings_changed` | 广播：房间设置变更 |
 | S->S | `room.dismissed` | 广播：房间已解散 |
 | S->S | `room.host_changed` | 广播：房主变更 |
 
 #### 5.2.3 房间内操作
 
 | 方向 | action | 说明 |
 |---|---|---|
 | C->S | `room.ready` | 准备/取消准备 |
 | C->S | `room.select_force` | 选择势力 |
 | C->S | `room.start_game` | 开始游戏（仅房主） |
 | C->S | `room.change_settings` | 修改房间设置（仅房主） |
 | C->S | `room.chat` | 聊天消息 |
 | S->C | `room.chat` | 推送聊天消息 |
 
 #### 5.2.4 游戏内操作
 
 | 方向 | action | 说明 |
 |---|---|---|
 | C->S | `game.move` | 移动/进攻操作 |
 | C->S | `game.add_point` | 加点操作 |
 | C->S | `game.switch_phase` | 切换阶段 |
 | C->S | `game.surrender` | 投降 |
 | S->C | `game.state_update` | 推送更新后的游戏状态 |
 | S->C | `game.turn_change` | 推送回合变更 |
 | S->C | `game.phase_change` | 推送阶段变更 |
 | S->C | `game.over` | 推送游戏结束 |
 | S->C | `game.timer_tick` | 推送倒计时更新 |
 | S->C | `game.snapshot` | 推送对局快照信息 |
 
 #### 5.2.5 错误与通用
 
 | 方向 | action | 说明 |
 |---|---|---|
 | S->C | `error` | 通用错误推送 |
 | S->C | `pong` | WebSocket 心跳回复 |
 | C->S | `ping` | WebSocket 心跳 |
 
 ### 5.3 详细消息格式
 
 #### 5.3.1 `auth.register`
 
 **请求**：
 ```json
 {
   "action": "auth.register",
   "data": { "username": "user123", "password": "password123" }
 }
 ```
 
 **响应**：
 ```json
 {
   "action": "auth.register",
   "success": true,
   "data": { "message": "注册成功" }
 }
 ```
 
 失败时：
 ```json
 {
   "action": "auth.register",
   "success": false,
   "data": { "message": "用户名已存在" }
 }
 ```
 
 #### 5.3.2 `auth.login`
 
 **请求**：
 ```json
 {
   "action": "auth.login",
   "data": { "username": "user123", "password": "password123" }
 }
 ```
 
 **响应**（成功）：
 ```json
 {
   "action": "auth.login",
   "success": true,
   "data": {
     "token": "jwt_token_here",
     "user": { "id": 1, "username": "user123", "matches": 10, "wins": 5, "default_flag": 1001 }
   }
 }
 ```
 
 #### 5.3.3 `lobby.get_room_list`
 
 **请求**：
 ```json
 { "action": "lobby.get_room_list", "token": "..." }
 ```
 
 **响应**（服务器推送 `lobby.room_list`）：
 ```json
 {
   "action": "lobby.room_list",
   "data": {
     "rooms": [
       {
         "id": "room_xxx",
         "name": "新手房",
         "currentPlayers": 2,
         "maxPlayers": 4,
         "status": "waiting",
         "hasPassword": true,
         "allowSpectate": true,
         "mapTitle": "New Map"
       }
     ]
   }
 }
 ```
 
 #### 5.3.4 `lobby.create_room`
 
 **请求**：
 ```json
 {
   "action": "lobby.create_room",
   "token": "...",
   "data": {
     "name": "我的房间",
     "password": "123",
     "allowSpectate": true,
     "fogMode": false,
     "randomSpawn": true,
     "mapId": 1,
     "timeSettings": { "stepTime": 30, "gameTime": 600, "additionalTime": 5 }
   }
 }
 ```
 
 **响应**：
 ```json
 {
   "action": "lobby.room_created",
   "success": true,
   "data": { "roomId": "room_xxx" }
 }
 ```
 
 #### 5.3.5 `lobby.join_room`
 
 **请求**：
 ```json
 {
   "action": "lobby.join_room",
   "token": "...",
   "data": { "roomId": "room_xxx", "password": "123", "asSpectator": false }
 }
 ```
 
 **响应**（成功后服务器主动推送 `lobby.joined_room`）：
 ```json
 {
   "action": "lobby.joined_room",
   "success": true,
   "data": {
     "roomId": "room_xxx",
     "allowSpectate": true,
     "fogMode": false,
     "randomSpawn": false,
     "mapInfo": { "id": 1, "title": "New Map", "author": "JuntingSu", "description": "...", "rows": 3, "cols": 5, "playerNum": 2, "playerList": [...] },
     "timeSettings": { "stepTime": 30, "gameTime": 600, "additionalTime": 5 },
     "players": [
       { "userId": 1, "username": "user123", "seat": 1, "flag": 1001, "state": "unready", "isHost": true }
     ]
   }
 }
 ```
 
 同时，房间内其他玩家会收到广播：
 ```json
 {
   "action": "room.player_joined",
   "data": { "username": "user123", "userId": 1 }
 }
 ```
 
 #### 5.3.6 房间内操作消息
 
 **准备/取消准备**：
 ```json
 // 请求
 { "action": "room.ready", "token": "...", "data": { "ready": true } }
 // 广播
 { "action": "room.player_ready", "data": { "userId": 1, "ready": true } }
 ```
 
 **选择势力**：
 ```json
 // 请求
 { "action": "room.select_force", "token": "...", "data": { "seat": 1 } }
 // 响应
 { "action": "room.force_selected", "data": { "userId": 1, "seat": 1 } }
 ```
 
 **开始游戏**：
 ```json
 { "action": "room.start_game", "token": "..." }
 ```
 
 #### 5.3.7 游戏操作消息
 
 **移动/进攻**：
 ```json
 { "action": "game.move", "token": "...", "data": { "from": 4, "to": 5 } }
 ```
 
 **加点**：
 ```json
 { "action": "game.add_point", "token": "...", "data": { "coordinate": 12, "amount": 1 } }
 ```
 
 **切换阶段**：
 ```json
 { "action": "game.switch_phase", "token": "..." }
 ```
 
 **投降**：
 ```json
 { "action": "game.surrender", "token": "..." }
 ```
 
 **游戏状态推送**（`game.state_update`）：
 ```json
 {
   "action": "game.state_update",
   "data": {
     "round": 1,
     "currentSeat": 2,
     "currentPhase": "action",
     "battlefield": [ ... ],
     "forces": [
       { "seat": 1, "alive": true, "team": 1, "name": "Red", "points": 3, "strongholdCount": 2, "connectedCount": 2 }
     ],
     "events": [ ... ]
   }
 }
 ```
 
 **游戏结束**（`game.over`）：
 ```json
 {
   "action": "game.over",
   "data": {
     "winnerTeam": 1,
     "winnerPlayers": [ { "userId": 1, "username": "user123" } ],
     "rounds": 15
   }
 }
 ```
 
 ## 6. WebSocket 连接管理
 
 ### 6.1 连接生命周期
 
 1. 客户端建立 WebSocket 连接（`ws://host:port/ws`）
 2. 连接建立后，客户端应首先发起 `auth.login` 认证（如果未登录，服务器将拒绝大部分操作）
 3. 服务器以 `ping/pong` 心跳维持连接活性
    - 客户端每 30 秒发送 `{"action": "ping"}`
    - 服务器回复 `{"action": "pong"}`
    - 服务器若 90 秒未收到 ping，判定连接断开
 4. 连接断开后，若玩家在房间中：
   - 标记为"离线"状态
   - 若游戏正在进行中，保留玩家的游戏状态，等待重连
   - 若游戏未开始，保留在房间中一定时间（如 60 秒）后自动踢出
 5. 重连流程：
   - 客户端重新建立 WebSocket 连接
   - 发送 `auth.login` 获取/验证 token
   - 服务器检测到玩家之前有活跃房间，恢复玩家上下文
 
 ### 6.2 连接管理器设计
 
 ```python
 class ConnectionManager:
     # 用户ID -> WebSocket 连接
     active_connections: dict[int, WebSocket]
     # 用户ID -> 当前所在房间ID
     user_rooms: dict[int, str]
     # 用户ID -> 用户在线状态
     user_status: dict[int, UserStatus]
 ```
 
 ## 7. 房间管理器设计
 
 ```python
 class Room:
     id: str                    # 唯一房间 ID (UUID)
     name: str                  # 房间名
     password_hash: str | None  # 密码哈希
     host: int                  # 房主用户ID
     allow_spectate: bool
     fog_mode: bool
     random_spawn: bool
     map_id: int                # 当前地图 ID
     map_data: dict             # 加载后的地图数据
     time_settings: TimeSettings
     status: RoomStatus         # waiting / playing
     players: list[RoomPlayer]  # 玩家列表（按进入顺序）
     spectators: list[RoomPlayer]  # 观战者列表
     game_instance: Game | None # 游戏实例（开始后创建）
 
 class RoomPlayer:
     user_id: int
     username: str
     seat: int | None           # 选择的势力座次（None 表示未选择）
     state: PlayerState         # unready / ready / offline / spectating
     is_host: bool
     joined_at: float           # 进入时间戳，用于房主转移
 
 class RoomManager:
     rooms: dict[str, Room]     # 所有房间（内存中）
     user_to_room: dict[int, str]  # 用户ID -> 房间ID
 ```
 
 ### 房间管理关键逻辑
 
 - **创建房间**：生成唯一 ID，房主自动加入，地图初始化为默认地图
 - **加入房间**：验证密码（如有），检查人数上限，玩家按顺序追加
 - **退出房间**：移除玩家，如果是房主则按进入顺序转移给下一个；若房间无人则销毁
 - **踢出玩家**：仅房主可操作，被踢玩家收到通知后返回大厅
 - **解散房间**：仅房主可操作，所有玩家收到解散通知后回到大厅
 - **准备状态**：已准备玩家不可更换势力；所有非观战玩家（除房主外）准备后，房主可开始游戏
 
 ## 8. 游戏引擎设计
 
 ### 8.1 核心概念
 
 游戏引擎以**事件驱动**方式工作。所有操作都转化为事件，放入事件队列中按优先级和入队顺序调度执行。
 
 ### 8.2 数据结构
 
 #### 8.2.1 棋盘 (`Board`)
 
 ```python
 class Tile:
     coordinate: int            # 坐标 (0 到 mn-1)
     terrain: Terrain           # 地形数据
     soldier: Soldier | None    # 当前地块上的兵
 
 class Terrain:
     name: str                  # 地形名称 (plain, stronghold, mountain, ocean, void)
     connectivity: str          # full_cut / half_cut / connectable / full_connect
     is_stronghold: bool        # 是否据点
     deactivation: Deactivation # 失活性
     counter_attacks: int       # 反击次数
 
 class Soldier:
     owner: int                 # 所属势力座次
     troop_type: str            # "connected" 或 "disconnected"
     strength: int              # 兵力
     mobility: bool             # 是否有移动力
     counter_attacks: int       # 当前反击次数
 ```
 
 #### 8.2.2 势力 (`Force`)
 
 ```python
 class Force:
     seat: int                  # 座次
     alive: bool                # 是否存活
     team: int                  # 队伍
     name: str                  # 势力名
     player_id: int | None      # 扮演玩家的用户ID (None 表示 AI)
     flag: int                  # 旗帜编号
     stronghold_count: int      # 据点数
     points: int                # 可支配点数
     computer: int              # AI 难度（仅作为标记）
 ```
 
 #### 8.2.3 事件 (`Event`)
 
 ```python
 @dataclass
 class Event:
     level: int                 # 等级：1-4
     content: EventContent      # 事件具体内容
 ```
 
 事件等级从低到高：
 - **一级事件**：移动、进攻、投降、切换阶段、结束回合、初始化
 - **二级事件**：兵生成、兵更新、兵消失
 - **三级事件**：重连、断连
 - **四级事件**：断连判定、势力清除、胜利判定
 
 ### 8.3 引擎调度逻辑
 
 ```
 1. 玩家通过 WebSocket 发送操作（如 move）
 2. 服务器创建对应的一级事件，放入事件队列
 3. 引擎循环：
    a. 从队列中选择等级最高、入队最早的事件
    b. 处理该事件（可能产生新的子事件，放入队列）
    c. 重复，直到队列为空
 4. 所有事件处理完毕后，计算最终的游戏状态
 5. 将最终状态通过 WebSocket 推送给房间内所有玩家和观战者
 ```
 
 ### 8.4 事件详细处理逻辑
 
 事件处理逻辑严格按照 `rules.md` 第 5 章定义实现。以下为各事件的接口设计：
 
 #### 一级事件
 
 | 事件 | 参数 | 说明 |
 |---|---|---|
 | MoveEvent | from: int, to: int | 移动兵，若目标有敌兵则转为进攻 |
 | AttackEvent | from: int, to: int | 进攻 |
 | SurrenderEvent | seat: int | 投降 |
 | SwitchPhaseEvent | 无 | 切换阶段 |
 | EndTurnEvent | 无 | 结束回合 |
 | InitEvent | 无 | 初始化兵状态 |
 
 #### 二级事件
 
 | 事件 | 参数 | 说明 |
 |---|---|---|
 | SpawnEvent | coord: int, params: dict | 生成兵 |
 | UpdateEvent | coord: int, params: dict | 更新兵 |
 | RemoveEvent | coord: int | 删除兵 |
 
 #### 三级事件
 
 | 事件 | 参数 | 说明 |
 |---|---|---|
 | ReconnectEvent | coord: int | 重连判定 |
 | DisconnectEvent | coord: int | 断连判定（图论） |
 
 #### 四级事件
 
 | 事件 | 参数 | 说明 |
 |---|---|---|
 | CutOffJudgeEvent | coord: int | BFS 断连区域判定 |
 | ForceClearEvent | seat: int | 清除势力（据点为0时） |
 | VictoryJudgeEvent | 无 | 胜利判定 |
 
 ### 8.5 回合流程
 
 ```
 [准备阶段]
   - 根据连兵数量给予点数
   - 给予敌方兵反击次数
   - 给予己方兵移动力
   - → 切换阶段事件 → [行动阶段]
 
 [行动阶段]
   - 玩家可移动/进攻
   - 玩家可手动切换到加点阶段
   - → 切换阶段事件 → [加点阶段]
 
 [加点阶段]
   - 玩家消耗点数为连兵加兵力
   - 玩家可手动切换到结束阶段
   - → 切换阶段事件 → [结束阶段]
 
 [结束阶段]
   - 清除己方所有兵的移动力
   - → 切换阶段事件 + 结束回合事件
   - 结束回合事件：寻找下一个存活势力
 ```
 
 ### 8.6 坐标与距离计算
 
 严格按 `rules.md` 第 3 章实现：
 
 ```python
 def tile_to_row_col(coord: int, cols: int) -> tuple[int, float]:
     row = coord // cols
     col = coord - row * cols + 0.25 * ((-1) ** row)
     return row, col
 
 def hex_distance(p: int, q: int, cols: int) -> int:
     p1, p2 = tile_to_row_col(p, cols)
     q1, q2 = tile_to_row_col(q, cols)
     return max(abs(p1 - q1), abs(p2 - q2) + 0.5 * abs(p1 - q1))
 
 def get_neighbors(coord: int, rows: int, cols: int) -> list[int]:
     # 根据 rules.md 3.3 节的规则筛选有效邻居
     ...
 ```
 
 ### 8.7 游戏初始化流程
 
 1. 从房间获取地图数据和设置
 2. 根据 `random_spawn` 决定是否随机分配势力
 3. 加载棋盘：根据地图的 `battlefield` 数据初始化每个地块
 4. 初始化势力信息
 5. 执行 `InitEvent`（将全接地块上的兵变为连兵）
 6. 查找第一个存活势力，进入其准备阶段
 7. 将初始游戏状态推送给所有玩家
 
 ## 9. 计时系统设计
 
 ### 9.1 计时参数
 
 - **步时 (stepTime)**：每回合每位玩家的可用时间（秒）
 - **局时 (gameTime)**：每位玩家整局总可用时间（秒）
 - **加时 (additionalTime)**：每结束一个自己的回合，局时增加的时间（秒）
 
 ### 9.2 计时实现
 
 ```python
 class PlayerTimer:
     user_id: int
     step_time_left: float      # 本回合剩余时间
     game_time_left: float      # 整局剩余时间
     step_timer_task: asyncio.Task | None  # 步时倒计时异步任务
     game_timer_task: asyncio.Task | None  # 局时倒计时异步任务
 ```
 
 - 当开始一个玩家的回合时，启动步时和局时倒计时
 - 每秒推送 `game.timer_tick` 给该玩家
 - 步时耗尽时自动触发 `SurrenderEvent`
 - 局时耗尽时自动触发 `SurrenderEvent`
 - 玩家结束回合时，步时重置，局时增加加时
 - 倒计时使用 `asyncio.create_task` 实现
 
 ## 10. 地图管理
 
 ### 10.1 地图文件存储
 
 - 所有地图 JSON 文件存储在 `maps/` 目录下
 - 文件命名格式：`{id}.json`，其中 id 为自增整数
 - 服务器启动时自动创建 `maps/` 目录（如果不存在）
 - 初始时包含一张示例地图
 
 ### 10.2 地图加载
 
 1. 服务器启动时，扫描 `maps/` 目录，将所有地图信息加载到 `map_catalog` 表中
 2. 如果 `map_catalog` 表为空且有地图文件，则自动导入
 3. 客户端通过 `lobby.get_map_list` 获取地图目录列表
 4. 选择地图时，服务器从文件系统读取完整的 JSON 数据
 
 ### 10.3 地图搜索
 
 - 通过 SQL 查询在 `title`、`author`、`description` 字段中模糊匹配关键词
 - 返回匹配的地图目录信息（不含完整 battlefield 数据）
 
 ### 10.4 地图格式（以 `map.json` 为准）
 
 ```json
 {
   "version": 1,
   "title": "New Map",
   "description": "This is a new map.",
   "author": "JuntingSu",
   "length": 5,
   "width": 3,
   "random_spawn": true,
   "cycling": false,
   "fog_mode": true,
   "star_mode": {
     "is_open": false,
     "three_star_turn": 0,
     "two_star_turn": 0
   },
   "player_num": 2,
   "player_list": [
     { "seat": 1, "team": 1, "name": "Red", "computer": 255, "flag": 1001 },
     { "seat": 2, "team": 2, "name": "Blue", "computer": 255, "flag": 1002 }
   ],
   "battlefield": [
     ["plain", { "owner": 0, "strength": 0 }],
     ...
   ]
 }
 ```
 
 - `battlefield` 是一个数组，索引对应坐标（0 到 length×width-1），按从左到右、从下到上排列
 - 每个元素为 `[terrain_string, {owner: int, strength: int}]`
 - terrain 可选值：`"stronghold"`, `"plain"`, `"ocean"`, `"mountain"`, `"void"`
 
 ## 11. 快照系统
 
 ### 11.1 触发时机
 
 每个玩家的回合结束时（即 `EndTurnEvent` 处理完毕后），保存一次游戏快照到数据库。
 
 ### 11.2 快照内容
 
 完整的游戏状态 JSON：
 - 棋盘数据（所有地块的 terrain、soldier 等）
 - 势力数据（存活、据点数、点数等）
 - 当前回合、座次、阶段
 - 房间设置和计时数据
 
 ### 11.3 快照的等待队列与推送机制
 
 快照不仅写入数据库持久化，还会在特定场景下推送给客户端。关键在于：**推送时机是当前玩家的回合结束时**。
 
 **断线重连流程**：
 1. 玩家检测到掉线，重新建立 WebSocket 连接
 2. 通过 `auth.login` 认证后，服务器发现该玩家之前有活跃对局
 3. 服务器不立即推送游戏状态，而是将该玩家加入房间的**等待队列**（`pending_snapshots`）
 4. 在等待期间，如果该玩家尝试发送任何游戏操作消息，服务器返回 `error: CURRENT_TURN_NOT_END`
 5. 当前玩家的回合结束时（`EndTurnEvent` 处理完毕），引擎检测等待队列
 6. 从数据库取出最新快照，以 `game.snapshot` 消息推送给该玩家
 7. 推送完毕后，将该玩家移出等待队列
 8. 玩家恢复正常游戏
 
 **观战者中途加入流程**：
 1. 观战者加入进行中的游戏
 2. 服务器将观战者加入同一房间的等待队列
 3. 观战者不发送游戏操作消息，因此不会收到 `CURRENT_TURN_NOT_END` 错误
 4. 当前玩家的回合结束时，引擎检测等待队列
 5. 从数据库取出最新快照，以 `game.snapshot` 消息推送给该观战者
 6. 推送完毕后，观战者移出等待队列，正常接收后续状态推送
 
 ### 11.4 等待队列数据结构
 
 ```python
 class WaitingSnapshotQueue:
     # 房间ID -> [需要推送快照的用户ID列表]
     pending_snapshots: dict[str, list[int]]
 ```
 
 - 断线重连玩家或观战者中途加入时，将用户 ID 加入 `pending_snapshots[room_id]`
 - 每次 `EndTurnEvent` 处理完毕后，检查该房间的等待队列
 - 向队列中所有用户推送快照，然后清空队列
 
 ## 12. 游戏结束与结算
 
 ### 12.1 触发条件
 
 - `VictoryJudgeEvent` 判定所有存活势力为同一队伍
 
 ### 12.2 结算流程
 
 1. 判定获胜队伍和获胜玩家
 2. 向房间内所有玩家推送 `game.over` 消息
 3. 更新数据库中所有参与玩家的 `matches` 和 `wins` 字段
 4. 启动 60 秒倒计时
 5. 60 秒后解散房间，所有玩家回到大厅（推送 `room.dismissed`）
 
 ## 13. 错误处理
 
 统一错误响应格式：
 ```json
 {
   "action": "error",
   "data": { "code": "ERROR_CODE", "message": "人类可读的错误描述" }
 }
 ```
 
 常见错误码：
 
 | code | 说明 |
 |---|---|
 | `AUTH_FAILED` | 认证失败/token 无效 |
 | `NOT_IN_ROOM` | 不在房间中 |
 | `NOT_HOST` | 不是房主 |
 | `ROOM_FULL` | 房间已满 |
 | `WRONG_PASSWORD` | 密码错误 |
 | `INVALID_ACTION` | 无效操作 |
 | `NOT_YOUR_TURN` | 不是你的回合 |
 | `MAP_NOT_FOUND` | 地图不存在 |
 | `FORCE_ALREADY_TAKEN` | 势力已被选择 |
 
 ## 14. 配置项
 
 ```python
 # config.py
 class Settings:
     DATABASE_URL: str = "postgresql+asyncpg://user:pass@localhost/numeral_lord"
     JWT_SECRET_KEY: str = "your-secret-key"
     JWT_ALGORITHM: str = "HS256"
     JWT_EXPIRE_HOURS: int = 24
     WS_HEARTBEAT_INTERVAL: int = 30      # 秒
     WS_HEARTBEAT_TIMEOUT: int = 90       # 秒
     GAME_END_WAIT_SECONDS: int = 60      # 游戏结束后等待时间
     DISCONNECT_KICK_DELAY: int = 60      # 离线玩家自动踢出延迟
     MAPS_DIR: str = "maps"               # 地图目录
     DEFAULT_MAP_ID: int = 1              # 默认地图ID
 ```
 
 ## 15. 开发与部署
 
 ### 15.1 开发环境启动
 
 ```bash
 pip install -r requirements.txt
 uvicorn main:app --reload --host 0.0.0.0 --port 8000
 ```
 
 ### 15.2 环境依赖
 
 - Python 3.11+
 - PostgreSQL 14+
 - 详见 `requirements.txt`
 
 ### 15.3 requirements.txt 内容
 
 ```
 fastapi>=0.110.0
 uvicorn[standard]>=0.27.0
 sqlalchemy[asyncio]>=2.0.0
 asyncpg>=0.29.0
 alembic>=1.13.0
 passlib[bcrypt]>=1.7.4
 pyjwt>=2.8.0
 pydantic>=2.0.0
 python-dotenv>=1.0.0
 ```
 
 ## 16. 模块间数据流总图
 
 ```
 [客户端 (WebSocket)] 
     ↕ (JSON 消息)
 [WebSocket  Handler] 
     → 路由到对应 handler
         ├── auth handler → auth_service → PostgreSQL (users 表)
         ├── lobby handler → room_manager (内存) + map_service → maps/ + PostgreSQL (map_catalog)
         ├── room handler  → room_manager
         └── game handler  → game engine → game state
                              → timer (asyncio)
                              → snapshot_service → PostgreSQL (game_snapshots)
 ```
