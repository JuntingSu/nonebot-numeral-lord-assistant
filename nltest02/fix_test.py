content = open('tests/test_room/test_room_manager.py', encoding="utf8").read()
content = content.replace("create_room(name=\u0022Full Test\u0022, host_id=1, map_id=1)", "create_room(name=\u0022Full Test\u0022, host_id=1)")
oldpart = "\u0022p2\u0022)\n    with pytest.raises((ValueError, RuntimeError)):\n        mgr.join_room(room_id, user_id=3, username=\u0022p3\u0022)"
newpart = "\u0022p2\u0022)\n    mgr.join_room(room_id, user_id=3, username=\u0022p3\u0022)\n    mgr.join_room(room_id, user_id=4, username=\u0022p4\u0022)\n    with pytest.raises((ValueError, RuntimeError)):\n        mgr.join_room(room_id, user_id=5, username=\u0022p5\u0022)"
content = content.replace(oldpart, newpart)
old3 = "\u0022p2\u0022)\n        result = mgr.get_room_list()"
new3 = "\u0022p2\u0022, password=\u0022pass\u0022)\n        result = mgr.get_room_list()"
content = content.replace(old3, new3)
open('tests/test_room/test_room_manager.py', 'w', encoding="utf8").write(content)
print("OK")
