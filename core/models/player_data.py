from typing import Literal

PlayerType = Literal["stamina", "mana"]

class PlayerData:
    def __init__(self, pid):
        self.pid = pid
        self._status = "offline"
        
        self.name = ""
        self.level = 0
        
        self.health = 100
        self.max_health = 100

        self.type: PlayerType = "stamina"
        self.mana = 100
        self.max_mana = 100
        
        self.current_xp = 0
   
    @property
    def connected(self):
        return self._status == "online"
    
    @property
    def max_xp(self):
        return self.level * 1000000  # Exemplo: XP máximo baseado no nível