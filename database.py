

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-142d45af04644886b4e81fdb6d8a254d-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE1MzMyNDQsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjYmE3LWYxMDEtNzVhNi04NjgyLTBmNWIwZmY2Mzg3OSJdfSwicnciOnsibnMiOlsiMDE5ZWNiYTctZjEwMS03NWE2LTg2ODItMGY1YjBmZjYzODc5Il19fSwicmlkIjoiMWFjY2NmODktYjcyNi00ODM4LWJmZTktZGQ4NjhjYjJhMzZiIn0.ICkOabxGtMT3C7rU-N9zoxKal-KOst03SIwUXwZHNh8ym9u3UV_R0FVBxHyRFmIsYVcbVhKmQXp-U5zsXD-eCg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

