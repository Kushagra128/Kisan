from db import Base
from sqlalchemy import Column, Integer, String, event
from pgvector.sqlalchemy import Vector
import logging

logger = logging.getLogger(__name__)

class CropQuestions(Base):
    __tablename__ = "solutions"
    id = Column(Integer, primary_key = True, index = True)
    problem = Column(String, index = True)
    solution = Column(String)
    cropname = Column(String, index = True)
    embedding = Column(Vector(384), nullable=True)


# Event listeners for automatic embedding generation
@event.listens_for(CropQuestions, 'before_insert')
def generate_embedding_on_insert(mapper, connection, target):
    """
    Generate embedding for problem field before insert
    
    Args:
        mapper: The mapper which is the target of the event
        connection: The database connection
        target: The CropQuestions instance being inserted
    """
    # Import here to avoid circular dependency
    from embedding_service import embedding_generator
    
    try:
        if target.problem and target.problem.strip():
            logger.info(f"Generating embedding for new record with problem: {target.problem[:50]}...")
            embedding = embedding_generator.generate_embedding(target.problem)
            
            if embedding:
                target.embedding = embedding
                logger.info("Embedding generated successfully for new record")
            else:
                logger.warning("Embedding generation returned None, record will be inserted without embedding")
        else:
            logger.warning("Empty problem field, skipping embedding generation")
    except Exception as e:
        logger.error(f"Error generating embedding on insert: {str(e)}", exc_info=True)
        # Allow insert to proceed without embedding


@event.listens_for(CropQuestions, 'before_update')
def generate_embedding_on_update(mapper, connection, target):
    """
    Regenerate embedding when problem field changes
    
    Args:
        mapper: The mapper which is the target of the event
        connection: The database connection
        target: The CropQuestions instance being updated
    """
    # Import here to avoid circular dependency
    from embedding_service import embedding_generator
    from sqlalchemy import inspect
    
    try:
        # Check if problem field has been modified
        state = inspect(target)
        history = state.get_history('problem', passive=True)
        
        # history.has_changes() returns True if the attribute has been modified
        if history.has_changes():
            if target.problem and target.problem.strip():
                logger.info(f"Problem field changed, regenerating embedding: {target.problem[:50]}...")
                embedding = embedding_generator.generate_embedding(target.problem)
                
                if embedding:
                    target.embedding = embedding
                    logger.info("Embedding regenerated successfully for updated record")
                else:
                    logger.warning("Embedding generation returned None, record will be updated without embedding")
            else:
                logger.warning("Problem field updated to empty value, setting embedding to None")
                target.embedding = None
    except Exception as e:
        logger.error(f"Error generating embedding on update: {str(e)}", exc_info=True)
        # Allow update to proceed without embedding change
    