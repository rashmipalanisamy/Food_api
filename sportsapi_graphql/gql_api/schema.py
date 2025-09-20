import strawberry
from typing import List, Optional
from database.mysql_connect import get_db_connection

# 🧩 Types
@strawberry.type
class PlayerDetailsType:
    team: str
    total_matches: int
    native: str

@strawberry.type
class SportsType:
    id: int
    player_name: str
    sport_name: str
    winning_matches: int

    @strawberry.field
    def player_details(self) -> Optional[PlayerDetailsType]:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT team, total_matches, native FROM playerdetails WHERE id = %s", (self.id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return PlayerDetailsType(**row)
        return None

# ✅ QUERY
@strawberry.type
class Query:

    @strawberry.field
    def all_sports(self) -> List[SportsType]:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM sports")
        result = cursor.fetchall()
        conn.close()
        return [SportsType(**row) for row in result]

    @strawberry.field
    def get_sport_by_id(self, id: int) -> Optional[SportsType]:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM sports WHERE id = %s", (id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return SportsType(**row)
        return None

# ✅ MUTATION
@strawberry.type
class Mutation:

    @strawberry.mutation
    def add_sport_with_details(
        self, id: int, player_name: str, sport_name: str, winning_matches: int,
        team: str, total_matches: int, native: str
    ) -> str:
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO sports (id, player_name, sport_name, winning_matches) VALUES (%s, %s, %s, %s)",
                           (id, player_name, sport_name, winning_matches))
            cursor.execute("INSERT INTO playerdetails (id, team, total_matches, native) VALUES (%s, %s, %s, %s)",
                           (id, team, total_matches, native))
            conn.commit()
            return "Sport and player details added successfully!"
        except Exception as e:
            conn.rollback()
            return f"Failed: {str(e)}"
        finally:
            conn.close()

    @strawberry.mutation
    def update_winning_matches(self, id: int, winning_matches: int) -> str:
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE sports SET winning_matches = %s WHERE id = %s", (winning_matches, id))
            conn.commit()
            return "Winning matches updated!"
        except Exception as e:
            conn.rollback()
            return f"Update failed: {str(e)}"
        finally:
            conn.close()

    @strawberry.mutation
    def delete_player(self, id: int) -> str:
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM playerdetails WHERE id = %s", (id,))
            cursor.execute("DELETE FROM sports WHERE id = %s", (id,))
            conn.commit()
            return "Player deleted successfully!"
        except Exception as e:
            conn.rollback()
            return f"Deletion failed: {str(e)}"
        finally:
            conn.close()

# ✅ Final Schema
schema = strawberry.Schema(query=Query, mutation=Mutation)
