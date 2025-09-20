from pydantic import BaseModel

class Sports(BaseModel):
    id: int
    player_name: str
    sport_name: str
    winning_matches: int

class PlayerDetails(BaseModel):
    id: int  # foreign key to Sports.id
    team: str
    total_matches: int
    native: str
