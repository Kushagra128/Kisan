from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import ProgrammingError, OperationalError
import os
from dotenv import load_dotenv
import logging

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")

# Replace postgresql:// with postgresql+psycopg:// for psycopg3
if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autoflush=False,autocommit=False,bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def enable_pgvector():
    """Enable pgvector extension in the database"""
    try:
        with engine.connect() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            conn.commit()
        logging.info("pgvector extension enabled successfully")
    except ProgrammingError as e:
        logging.error(f"Failed to enable pgvector extension: {str(e)}", exc_info=True)
        logging.warning("Semantic search will not be available. Ensure pgvector is installed on the PostgreSQL server.")
        raise
    except OperationalError as e:
        logging.error(f"Database connection error while enabling pgvector: {str(e)}", exc_info=True)
        raise
    except Exception as e:
        logging.error(f"Unexpected error enabling pgvector: {str(e)}", exc_info=True)
        raise


def create_vector_index():
    """Create IVFFLAT index on embedding column for fast similarity search"""
    try:
        with engine.connect() as conn:
            # Check if index already exists
            result = conn.execute(text(
                "SELECT 1 FROM pg_indexes WHERE indexname = 'solutions_embedding_idx'"
            ))
            if result.fetchone():
                logging.info("Vector index already exists, skipping creation")
                return
            
            # Create IVFFLAT index for approximate nearest neighbor search
            conn.execute(text(
                "CREATE INDEX solutions_embedding_idx "
                "ON solutions USING ivfflat (embedding vector_cosine_ops) "
                "WITH (lists = 100)"
            ))
            conn.commit()
        logging.info("Vector index created successfully on embedding column")
    except ProgrammingError as e:
        logging.error(f"Failed to create vector index: {str(e)}", exc_info=True)
        logging.warning("Vector similarity search may be slow without index")
        # Don't raise - allow application to continue without index
    except OperationalError as e:
        logging.error(f"Database connection error while creating vector index: {str(e)}", exc_info=True)
        raise
    except Exception as e:
        logging.error(f"Unexpected error creating vector index: {str(e)}", exc_info=True)
        # Don't raise - allow application to continue without index


def create_table():
    """Create all tables and enable vector support"""
    try:
        # Enable pgvector extension first
        enable_pgvector()
        
        # Create all tables defined in models
        Base.metadata.create_all(bind=engine)
        logging.info("Database tables created successfully")
        
        # Create vector index on embedding column
        create_vector_index()
        
    except Exception as e:
        logging.error(f"Error during database initialization: {str(e)}", exc_info=True)
        raise