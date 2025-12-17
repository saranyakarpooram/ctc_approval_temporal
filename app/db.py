from tortoise import Tortoise

async def init_db():
    await Tortoise.init(
        db_url="postgres://postgres:postgres@localhost:5432/ctc_approval_db",
        modules={"models": ["app.models"]}
    )
    await Tortoise.generate_schemas()
