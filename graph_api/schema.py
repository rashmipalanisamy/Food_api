import strawberry
from typing import List
from database.db_connection import get_connection

@strawberry.type
class FoodType:
    id: int
    name: str
    description: str
    price: float

@strawberry.type
class Query:
    @strawberry.field
    def all_foods(self) -> List[FoodType]:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM food_items")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [FoodType(id=row[0], name=row[1], description=row[2], price=float(row[3])) for row in rows]

@strawberry.type
class Mutation:
    @strawberry.mutation
    def add_food(self, name: str, description: str, price: float) -> FoodType:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO food_items (name, description, price) VALUES (%s, %s, %s)",
            (name, description, price)
        )
        conn.commit()
        food_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return FoodType(id=food_id, name=name, description=description, price=price)

# ✅ This line must exist — this is the schema FastAPI loads
schema = strawberry.Schema(query=Query, mutation=Mutation)

