"""Fix the _paste function to use manual player appending instead of player_add"""
import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

with open("plugins/paste_handler.py", "r", encoding="utf-8") as f:
    content = f.read()

old = '''    if struct.contain_player and struct.playerinfo:
        for player in struct.playerinfo:
            old_seat = player["seat"]
            new_seat = m.player_num
            seat_map[old_seat] = new_seat
            new_player = dict(player)
            new_player["seat"] = new_seat
            m.player_add(seat=new_seat, player_info=new_player)'''

new = '''    if struct.contain_player and struct.playerinfo:
        max_seat = max((p["seat"] for p in m.player_list), default=0)
        for player in struct.playerinfo:
            old_seat = player["seat"]
            max_seat += 1
            new_seat = max_seat
            seat_map[old_seat] = new_seat
            new_player = dict(player)
            new_player["seat"] = new_seat
            m.player_list.append(new_player)
            m.player_num += 1'''

if old in content:
    content = content.replace(old, new)
    with open("plugins/paste_handler.py", "w", encoding="utf-8") as f:
        f.write(content)
    print("Fixed: replaced player_add with manual appending")
else:
    print("Old block not found - checking content...")
    # Find where _paste function starts and show surrounding text
    idx = content.find("def _paste")
    if idx >= 0:
        print(content[idx:idx+800])
    else:
        print("def _paste not found at all!")
