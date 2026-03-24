

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-9ce612a867684ccdb360090745a8117d-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzQzNTE4NTYsInAiOnsicm9hIjp7Im5zIjpbIjAxOWQxZjljLTk3MDEtNzIwOS1iZWRlLTE5ZDhmN2QwZDQ2YiJdfSwicnciOnsibnMiOlsiMDE5ZDFmOWMtOTcwMS03MjA5LWJlZGUtMTlkOGY3ZDBkNDZiIl19fSwicmlkIjoiMTNiMDcxYWQtNjk5MC00YTZjLTk4MGMtOWRkMmRmOTdlZTNjIn0.iNebEnmXx9kgliV1joyKLhKcWeqqJezoJwPa_O7ueSz4Pt5fNHsbBeQkka2jcaBTz-vk6TwyjlxzEG0sigIcBA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

