from app.game.board import hex_distance, is_valid_coord
from app.game.battlefield import Battlefield, Soldier, Force, GameState

class GameEngine:
    def __init__(self, map_data, settings=None):
        self.map_data = map_data; self.settings = settings or {}
        self.state = GameState(); self.pending_snapshots = []
        self._game_over = False; self._winner = None; self.event_queue = []

    async def initialize(self):
        bf = self.map_data.get("battlefield", [])
        if not bf: raise ValueError("Empty battlefield")
        rows = self.map_data.get("width", 0); cols = self.map_data.get("length", 0)
        if rows <= 0 or cols <= 0: raise ValueError("Invalid map")
        b = Battlefield(rows, cols)
        b.load_from_map_data(self.map_data, self.map_data.get("player_num", 2))
        self.state.battlefield = b
        for p in self.map_data.get("player_list", []):
            s = p["seat"]; f = Force(seat=s, team=p.get("team",s), name=p.get("name",""))
            f.stronghold_count = len(b.get_strongholds_for_force(s))
            self.state.forces.append(f)
        self.state.round = 1; self.state.current_seat = 1; self.state.current_phase = "prepare"
        for t in b.tiles:
            if t.soldier and t.soldier.owner > 0:
                t.soldier.troop_type = "connected"; t.soldier.mobility = True
        for f in self.state.forces:
            if f.alive:
                c = sum(1 for t in b.tiles if t.soldier and t.soldier.owner==f.seat and t.soldier.troop_type=="connected")
                f.points = c
                for t in b.tiles:
                    if t.soldier and t.soldier.owner==f.seat: t.soldier.mobility = True
                    if t.soldier and t.soldier.owner!=f.seat and t.soldier.owner>0: t.soldier.counter_attacks = t.terrain.counter_attacks
        return self.get_state()

    def get_state(self):
        return self.state.to_dict() if self.state else {}

    def push_event(self, event): self.event_queue.append((1, event))
    async def process_events(self): return []

    async def handle_move(self, from_coord, to_coord, seat):
        if self.get_pending_count()>0: return {"success":False,"data":{"code":"CURRENT_TURN_NOT_END"}}
        if self.state.current_seat!=seat: return {"success":False,"data":{"code":"NOT_YOUR_TURN"}}
        b=self.state.battlefield; ft=b.get_tile(from_coord)
        if not ft or not ft.soldier: return {"success":False,"data":{"code":"INVALID_ACTION"}}
        if ft.soldier.owner!=seat: return {"success":False,"data":{"code":"NOT_YOUR_TROOP"}}
        if not ft.soldier.mobility and self.state.current_phase!="prepare": return {"success":False,"data":{"code":"INVALID_ACTION"}}
        if hex_distance(fc,tc,b.cols)>1: return {"success":False,"data":{"code":"INVALID_ACTION"}}
        tt=b.get_tile(to_coord)
        if tt and tt.terrain.name in ("ocean","void"): return {"success":False,"data":{"code":"INVALID_ACTION"}}
        if tt and tt.soldier:
            if tt.soldier.owner==seat: return {"success":False,"data":{"code":"INVALID_ACTION"}}
            return await self._resolve_attack(from_coord,to_coord,ft,tt,seat)
        tt.soldier=ft.soldier; from_tile.soldier=None
        return {"success":True,"data":{}}

    async def _resolve_attack(self, from_c, to_c, from_tile, to_tile, seat):
        a,d=from_tile.soldier,to_tile.soldier
        if d.counter_attacks>0:
            d.counter_attacks-=1
            if a.strength<=d.strength:
                from_tile.soldier=None
                if a.strength<d.strength: d.strength-=a.strength
                else: tt.soldier=None
                return {"success":True,"data":{}}
        if a.strength>d.strength:
            to_tile.soldier=Soldier(owner=seat,strength=a.strength-d.strength,mobility=a.mobility)
            from_tile.soldier=None
        elif a.strength==d.strength:
            from_tile.soldier=None; tt.soldier=None
        else:
            from_tile.soldier=None; d.strength-=a.strength
        return {"success":True,"data":{}}

    async def handle_add_point(self, coordinate, amount, seat):
        if amt<=0: return {"success":False,"data":{"code":"INVALID_ACTION"}}
        if self.state.current_phase!="add_point": return {"success":False,"data":{"code":"INVALID_ACTION"}}
        t=self.state.battlefield.get_tile(coordinate)
        if not t or not t.soldier: return {"success":False,"data":{"code":"INVALID_ACTION"}}
        if t.soldier.owner!=seat: return {"success":False,"data":{"code":"INVALID_ACTION"}}
        f=self.state.get_force_by_seat(seat)
        if not f or f.points<amount: return {"success":False,"data":{"code":"INVALID_ACTION"}}
        t.soldier.strength+=amount; f.points-=amount
        return {"success":True,"data":{}}

    async def handle_switch_phase(self,seat):
        phases=["prepare","action","add_point","end"]
        cur=self.state.current_phase
        if cur in phases:
            idx=phases.index(cur); nxt=(idx+1)%len(phases)
            self.state.current_phase=phases[nxt]
            if nxt==3:
                for t in self.state.battlefield.tiles:
                    if t.soldier and t.soldier.owner==self.state.current_seat: t.soldier.mobility=False
            if nxt==0: self._advance_turn(); self._prepare_turn()
        return {"success":True,"data":{"phase":self.state.current_phase,"currentPhase":self.state.current_phase}}

    def _advance_turn(self):
        a=[f.seat for f in self.state.forces if f.alive]
        c=self.state.current_seat
        if c in a: self.state.current_seat=a[(a.index(c)+1)%len(a)]
        elif a: self.state.current_seat=a[0]

    def _prepare_turn(self):
        seat=self.state.current_seat; b=self.state.battlefield
        f=self.state.get_force_by_seat(seat)
        if f:
            f.points+=sum(1 for t in b.tiles if t.soldier and t.soldier.owner==seat and "connected" in t.soldier.troop_type)
            for t in b.tiles:
                if t.soldier and t.soldier.owner==seat: t.soldier.mobility=True
                if t.soldier and t.soldier.owner!=seat and t.soldier.owner>0: t.soldier.counter_attacks=t.terrain.counter_attacks

    async def handle_surrender(self, seat):
        f=self.state.get_force_by_seat(seat)
        if f: f.alive=False
        for t in self.state.battlefield.tiles:
            if t.soldier and t.soldier.owner==seat: t.soldier=None
        a=[f for f in self.state.forces if f.alive]
        if len(a)>=1 and len(set(f.team for f in a))<=1: self._game_over=True
        return {"success":True,"data":{}}

    def is_game_over(self):
        a=[f for f in self.state.forces if f.alive]
        if not a: return True
        return len(set(f.team for f in a))<=1

    def get_winner(self):
        a=[f for f in self.state.forces if f.alive]
        if not a: return None
        ts=set(f.team for f in a)
        if len(ts)<=1: return {"winnerTeam":list(ts)[0],"winnerPlayers":[],"rounds":self.state.round}
        return None

    def add_to_pending_snapshot(self,uid):
        if user_id not in self.pending_snapshots: self.pending_snapshots.append(user_id)

    def get_and_clear_pending(self):
        r=list(self.pending_snapshots); self.pending_snapshots=[]; return r

    def get_pending_count(self): return len(self.pending_snapshots)
    def update_player_stats(self): pass
    def to_snapshot_state(self): return self.get_state()
    def add_to_pending_snapshot(self, user_id: int):
        if user_id not in self.pending_snapshots:
            self.pending_snapshots.append(user_id)
