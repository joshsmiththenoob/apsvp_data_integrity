# base DAO for all DAO base setting
from dotenv import load_dotenv
from dataclasses import dataclass
from typing import Any
from collections.abc import Sequence

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, URL, RowMapping
from sqlalchemy.exc import SQLAlchemyError
from urllib.parse import quote_plus as urlquote
from sys import exc_info
import os

# Load .env file
load_dotenv()

## dataclass : don't need to write __init__ method anymore!! Also we can use type hints for better code readaility and maintainability.
@dataclass 
class PostgresConfig:
    host: str
    port: int
    db: str
    user: str
    password: str

def get_postgres_config() -> PostgresConfig:
    return PostgresConfig(
        host=os.getenv("POSTGRES_HOST"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        db=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD")
    )


def create_postgres_engine() -> Engine:
    config = get_postgres_config()

    # Compose the url used to connect to database
    url = URL.create(
        drivername= "postgresql+psycopg",
        username=config.user,
        password=config.password,
        host=config.host,
        port=config.port,
        database=config.db,
    )

    return create_engine(url)

class BaseDAO:
    def __init__(self, engine: Engine):
        # protected access specifier: let class memeber could be accessed by class itself and its subclasses
        # -- For MySQL
        # self._engine = create_engine(
        #                 "mysql+pymysql://{}:{}@{}/{}?charset=utf8mb4".format(
        #                         os.getenv("DB_USER"), 
        #                         urlquote(os.getenv("DB_PASSWORD")), 
        #                         os.getenv("DB_HOST"), 
        #                         os.getenv("DB_NAME")
        #                     ),
        #                     echo=False,
        #                 )

        # -- For PostgreSQL
        self._engine = engine

    def query(self, sql: str, params: dict[str, Any] | None = None) -> Sequence[RowMapping]:
        try:
            with self._engine.connect() as conn:
                response = conn.execute(text(sql), params)
                return response.mappings().all() # return sequence of RowMapping(python dictionary access to the content of the row.)
        except SQLAlchemyError:
            print("Database query failed.")
            # logger.exception("Database query failed.")
            raise 


# def func1(engine: Engine, name: str):
#     print("------------ Function -------------")
#     print(id(engine))
#     print(id(name))



if __name__ == "__main__":
    engine = create_postgres_engine()
    print(id(engine))

    # Create BaseDAO object instantiated from database engine.
    user_name = "Josh"
    base_dao = BaseDAO(engine)
    # base_dao = BaseDAO(engine, user_name)
    print(id(base_dao))
    print(id(base_dao._engine))

    # print("username ouside: ", user_name, id(user_name))
    # print("username in obj: ", base_dao.name, id(base_dao.name))
    # base_dao.name += " Smith"
    # print("username in object after modified: ", id(base_dao.name))
    # print("Is the name the same between outside and inside?: ", base_dao.name == user_name)

    print(base_dao._engine is engine)


    # func1(engine, user_name)
    # with engine.connect() as conn:
    #     database_name = conn.execute(text("SELECT current_database()")).scalar_one()
    #     print(database_name)
