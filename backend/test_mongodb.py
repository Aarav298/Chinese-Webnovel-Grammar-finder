import asyncio
from uuid import uuid4
from app.database import create_mongodb_client, get_database_name

async def main():
    client = create_mongodb_client()
    database = client[get_database_name()]

    collection_name = f"_connection_test_{uuid4().hex}"
    collection = database[collection_name]

    try:
        document = {
            "name": "虽然……但是……",
            "meaning": "Although... nevertheless..."
        }

        result = await collection.insert_one(document)
        document_id = result.inserted_id

        print("Document inserted: ",document_id)

        retrieved = await collection.find_one({"_id": document_id})

        assert retrieved is not None
        assert retrieved["name"]==document["name"]
        assert retrieved["meaning"]==document["meaning"]

        print("Document retrieved and verified successfully!")
        print("MongoDB integration test PASSED!")

    finally:
        try:
            await database.drop_collection(collection_name)
            print("Temporary collection cleaned up")

        except Exception as cleanup_error:
            print(f"Cleanup failed: {cleanup_error}")

        finally:
            await client.close()
            print("MongoDB connection closed")

if __name__ == "__main__":
    asyncio.run(main())