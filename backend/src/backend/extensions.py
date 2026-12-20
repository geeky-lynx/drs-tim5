from flask import Flask, current_app
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from redis import Redis

from flask_socketio import SocketIO

class RedisExtension:
    def init_app(self, app: Flask) -> None:
        app.extensions["redis_client"] = Redis.from_url(
            app.config["REDIS_URL"],
            decode_responses=True,
            socket_timeout=5,
            socket_connect_timeout=5,
        )

    @property
    def client(self) -> Redis:
        return current_app.extensions["redis_client"]


db = SQLAlchemy()
migrate = Migrate()
redis_client = RedisExtension()

#SocketIO handles real-time connections
socketio = SocketIO(async_mode = "threading")
