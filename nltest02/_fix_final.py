import os
base = r"D:\DATA\things\NumeralLordEverything\nl4ssh\nltest02"

# Fix test_room_manager.py
f = os.path.join(base, "tests/test_room/test_room_manager.py")
content = open(f, encoding="utf-8").read()

# Fix join_room_full: remove map_id=1, add 2 more joins
old = '    mgr.create_room(name="Full Test", host_id=1, map_id=1)\n    room_id = list(mgr.rooms.keys())[0]\n    mgr.join_room(room_id, user_id=2, username="p2")\n    with pytest.raises((ValueError, RuntimeError)):\n        mgr.join_room(room_id, user_id=3, username="p3")'
new = '    mgr.create_room(name="Full Test", host_id=1)\n    room_id = list(mgr.rooms.keys())[0]\n    mgr.join_room(room_id, user_id=2, username="p2")\n    mgr.join_room(room_id, user_id=3, username="p3")\n    mgr.join_room(room_id, user_id=4, username="p4")\n    with pytest.raises((ValueError, RuntimeError)):\n        mgr.join_room(room_id, user_id=5, username="p5")'
content = content.replace(old, new)

# Fix test_get_room_list_room_info_correct: add password
old2 = '    mgr.join_room(room_id, user_id=2, username="p2")\n        result = mgr.get_room_list()'
new2 = '    mgr.join_room(room_id, user_id=2, username="p2", password="pass")\n        result = mgr.get_room_list()'
content = content.replace(old2, new2)

open(f, "w", encoding="utf-8").write(content)
print("room_manager OK")

# Fix test_auth_middleware.py: error_code_room_full fill 4 players
f2 = os.path.join(base, "tests/test_ws/test_auth_middleware.py")
c2 = open(f2, encoding="utf-8").read()
old3 = '    mgr = RoomManager()\n    mgr.create_room(name="Full Check", host_id=1)\n    room_id = list(mgr.rooms.keys())[0]\n    mgr.join_room(room_id, user_id=2, username="p2")\n    with pytest.raises((ValueError, RuntimeError)):\n        mgr.join_room(room_id, user_id=3, username="p3")'
new3 = '    mgr = RoomManager()\n    mgr.create_room(name="Full Check", host_id=1)\n    room_id = list(mgr.rooms.keys())[0]\n    mgr.join_room(room_id, user_id=2, username="p2")\n    mgr.join_room(room_id, user_id=3, username="p3")\n    mgr.join_room(room_id, user_id=4, username="p4")\n    with pytest.raises((ValueError, RuntimeError)):\n        mgr.join_room(room_id, user_id=5, username="p5")'
c2 = c2.replace(old3, new3)
open(f2, "w", encoding="utf-8").write(c2)
print("auth_middleware OK")

# Fix test_map_service: seed map
f3 = os.path.join(base, "tests/test_map/test_map_service.py")
c3 = open(f3, encoding="utf-8").read()
old4 = 'async def test_get_map_detail_exists():'
new4 = 'async def test_get_map_detail_exists():'
# Insert a map seeding line after the def line
idx = c3.find(old4) + len(old4)
insert = '\n    svc.add_map_data(1, {"title": "Test Map", "author": "tester", "length": 5, "width": 3, "player_num": 2, "battlefield": []})'
c3 = c3[:idx] + insert + c3[idx:]
open(f3, "w", encoding="utf-8").write(c3)
print("map_service OK")

print("ALL DONE")
