from motor.motor_asyncio import AsyncIOMotorClient
from config import MONGO_URI, DB_NAME


class Database:
    def __init__(self):
        self.client = AsyncIOMotorClient(MONGO_URI)
        self.db = self.client[DB_NAME]
        self.mappings = self.db["channel_mappings"]

    async def add_target(self, source_id: int, target_id: int):
        await self.mappings.update_one(
            {"source_id": source_id},
            {"$addToSet": {"targets": target_id}},
            upsert=True,
        )

    async def remove_target(self, source_id: int, target_id: int) -> bool:
        res = await self.mappings.update_one(
            {"source_id": source_id},
            {"$pull": {"targets": target_id}},
        )
        doc = await self.mappings.find_one({"source_id": source_id})
        if doc and not doc.get("targets"):
            await self.mappings.delete_one({"source_id": source_id})
        return res.modified_count > 0

    async def get_targets(self, source_id: int) -> list[int]:
        doc = await self.mappings.find_one({"source_id": source_id})
        return doc.get("targets", []) if doc else []

    async def get_all_mappings(self) -> list[dict]:
        cursor = self.mappings.find({})
        return [doc async for doc in cursor]


db = Database()
