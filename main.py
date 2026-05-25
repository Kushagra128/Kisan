import os
# Disable TensorFlow before any imports (prevents DLL errors on Windows)
os.environ['TRANSFORMERS_NO_TF'] = '1'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

from fastapi import FastAPI, Depends, HTTPException, Request, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
import services, models, schema
from db import engine, get_db, create_table
from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError, DatabaseError
from embedding_service import embedding_generator
from voice_service import voice_service
from sqlalchemy import text
import logging
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# Enable CORS for chatbot HTML
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with proper JSON response"""
    logger.error(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={
            "message": "Invalid request data",
            "errors": exc.errors(),
            "body": exc.body
        }
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch all unhandled exceptions and return JSON"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "message": "Internal server error",
            "error": str(exc),
            "path": str(request.url)
        }
    )

@app.on_event("startup")
async def startup_event():
    """Initialize model and database on startup"""
    logger.info("Starting application startup sequence...")
    logger.info("Application started - model will load on first request to save memory")
    # Model loading is deferred to first use to reduce startup memory

@app.get("/")
def whole_data():
    return {"message":"This is Kisan AI API"}

@app.get("/chatbot", include_in_schema=False)
def serve_chatbot():
    """Serve the chatbot HTML UI"""
    return FileResponse("chatbot.html", media_type="text/html")

@app.get("/health", response_model=schema.HealthResponse)
def health_check(db: Session = Depends(get_db)):
    """Health check endpoint"""
    model_loaded = embedding_generator.is_model_loaded()
    voice_loaded = voice_service.is_model_loaded()

    database_connected = False
    try:
        db.execute(text("SELECT 1"))
        database_connected = True
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}", exc_info=True)

    status = "healthy" if model_loaded and database_connected else "degraded"
    if not model_loaded or not database_connected:
        logger.warning(f"System degraded - model_loaded: {model_loaded}, db: {database_connected}")

    return schema.HealthResponse(
        status=status,
        model_loaded=model_loaded,
        database_connected=database_connected,
        voice_model_loaded=voice_loaded
    )

@app.post("/init-db")
def initialize_database():
    """Create all database tables"""
    try:
        create_table()
        return {"message": "Database tables created successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-embeddings")
def generate_missing_embeddings(db: Session = Depends(get_db)):
    """Generate embeddings for records that don't have them"""
    try:
        # Check if model is loaded
        if not embedding_generator.is_model_loaded():
            raise HTTPException(
                status_code=503, 
                detail="Embedding model not loaded. Please try again later."
            )
        
        # Get records without embeddings
        result = db.execute(text("""
            SELECT id, problem FROM solutions WHERE embedding IS NULL
        """))
        records = result.fetchall()
        
        if not records:
            return {
                "message": "All records already have embeddings",
                "processed": 0,
                "total": 0
            }
        
        logger.info(f"Found {len(records)} records without embeddings")
        
        processed = 0
        failed = 0
        
        for record_id, problem in records:
            try:
                # Generate embedding
                embedding = embedding_generator.generate_embedding(problem)
                
                if embedding:
                    # Update record with embedding
                    db.execute(
                        text("UPDATE solutions SET embedding = :embedding WHERE id = :id"),
                        {"embedding": embedding, "id": record_id}
                    )
                    processed += 1
                    logger.info(f"Generated embedding for record ID {record_id}")
                else:
                    failed += 1
                    logger.warning(f"Failed to generate embedding for record ID {record_id}")
                    
            except Exception as e:
                failed += 1
                logger.error(f"Error processing record ID {record_id}: {str(e)}")
                continue
        
        # Commit all changes
        db.commit()
        
        return {
            "message": f"Successfully generated embeddings for {processed} records",
            "processed": processed,
            "failed": failed,
            "total": len(records)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error generating embeddings: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/all", response_model=list[schema.CropQuestion])
def get_crop_questions(db: Session = Depends(get_db)):
    return services.get_all_crops(db)

@app.get("/search")
def search_solution(q: str, db: Session = Depends(get_db)):
    start_time = time.time()
    try:
        # Detect crop first - if not found, return clear message immediately
        detected_crop = services.detect_crop(q)
        if not detected_crop:
            return JSONResponse(
                status_code=400,
                content={
                    "message": "फसल का नाम स्पष्ट नहीं है। कृपया अपने प्रश्न में फसल का नाम लिखें।",
                    "hint": "उदाहरण: 'टमाटर में कीड़े लग गए हैं' या 'wheat disease treatment'",
                    "query": q
                }
            )

        response = services.search_crop_solution(db, q)
        response_time = time.time() - start_time

        for item in response:
            item.detected_crop = detected_crop

        logger.info(
            f"Search request - query: '{q}', crop: '{detected_crop}', "
            f"results: {len(response)}, response_time: {response_time:.3f}s"
        )

        if response:
            # Convert SQLAlchemy models to dicts for JSON serialization
            results = []
            for item in response:
                results.append({
                    "id": item.id,
                    "problem": item.problem,
                    "solution": item.solution,
                    "cropname": item.cropname,
                    "similarity_score": item.similarity_score,
                    "search_method": item.search_method,
                    "detected_crop": item.detected_crop
                })
            return JSONResponse(status_code=200, content=results)
        
        return JSONResponse(
            status_code=404,
            content={
                "message": "कोई समाधान नहीं मिला",
                "query": q,
                "detected_crop": detected_crop
            }
        )

    except (OperationalError, DatabaseError) as e:
        logger.error(f"Database connection failure - query: '{q}', error: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=503,
            content={
                "message": "Database temporarily unavailable",
                "error": "service_unavailable"
            }
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Search error - query: '{q}', error: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "message": "Internal server error",
                "error": str(e),
                "query": q
            }
        )

@app.post("/search")
def search_solution_post(request: schema.SearchRequest, db: Session = Depends(get_db)):
    start_time = time.time()
    try:
        # Detect crop first - if not found, return clear message immediately
        detected_crop = services.detect_crop(request.q)
        if not detected_crop:
            return JSONResponse(
                status_code=400,
                content={
                    "message": "फसल का नाम स्पष्ट नहीं है। कृपया अपने प्रश्न में फसल का नाम लिखें।",
                    "hint": "उदाहरण: 'टमाटर में कीड़े लग गए हैं' या 'wheat disease treatment'",
                    "query": request.q
                }
            )

        response = services.search_crop_solution(db, request.q)
        response_time = time.time() - start_time

        for item in response:
            item.detected_crop = detected_crop

        logger.info(
            f"Search request (POST) - query: '{request.q}', crop: '{detected_crop}', "
            f"results: {len(response)}, response_time: {response_time:.3f}s"
        )

        if response:
            # Convert SQLAlchemy model to dict for JSON serialization
            result = response[0]
            return JSONResponse(
                status_code=200,
                content={
                    "id": result.id,
                    "problem": result.problem,
                    "solution": result.solution,
                    "cropname": result.cropname,
                    "similarity_score": result.similarity_score,
                    "search_method": result.search_method,
                    "detected_crop": result.detected_crop
                }
            )
        
        # Return empty result with proper JSON response
        return JSONResponse(
            status_code=404,
            content={
                "message": "कोई समाधान नहीं मिला",
                "query": request.q,
                "detected_crop": detected_crop
            }
        )

    except (OperationalError, DatabaseError) as e:
        logger.error(f"Database connection failure - query: '{request.q}', error: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=503,
            content={
                "message": "Database temporarily unavailable",
                "error": "service_unavailable"
            }
        )
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Search error (POST) - query: '{request.q}', error: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "message": "Internal server error",
                "error": str(e),
                "query": request.q
            }
        )


@app.post("/voice", response_model=schema.VoiceResponse)
async def voice_to_text(audio: UploadFile = File(...)):
    """
    Convert uploaded audio to text using offline Vosk Hindi STT.
    Returns the transcribed text only. Use /voice-search to also get crop solutions.
    """
    if audio.content_type not in ("audio/wav", "audio/wave", "audio/x-wav", "application/octet-stream"):
        raise HTTPException(status_code=415, detail="Unsupported file type. Please upload a WAV audio file.")

    if not voice_service.is_model_loaded():
        if not voice_service.load_model():
            raise HTTPException(status_code=503, detail="Voice model not available. Place 'vosk-model-small-hi-0.22' in the project root.")

    try:
        audio_bytes = await audio.read()

        if len(audio_bytes) == 0:
            raise HTTPException(status_code=400, detail="Empty audio file received.")
        if len(audio_bytes) > 10 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Audio file too large. Maximum size is 10MB.")

        transcript = voice_service.transcribe(audio_bytes)

        if not transcript:
            return JSONResponse(status_code=422, content={
                "transcript": "",
                "success": False,
                "message": "कोई आवाज़ नहीं पहचानी गई। कृपया स्पष्ट रूप से बोलें।"
            })

        logger.info(f"Voice transcription: '{transcript}'")
        return schema.VoiceResponse(transcript=transcript, success=True)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice transcription error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")


@app.post("/voice-search")
async def voice_search(audio: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    One-shot endpoint: Upload audio → STT → Search crop solutions.

    Flow:
      1. Transcribe audio using Vosk offline Hindi model
      2. Detect crop from transcript
      3. Run semantic search and return results

    Accepts: WAV file (multipart/form-data, field name: audio)
    Returns: transcript + crop solutions
    """
    start_time = time.time()

    # ── Step 1: Transcribe ────────────────────────────────────────────────────
    if audio.content_type not in ("audio/wav", "audio/wave", "audio/x-wav", "application/octet-stream"):
        raise HTTPException(status_code=415, detail="Unsupported file type. Please upload a WAV audio file.")

    if not voice_service.is_model_loaded():
        if not voice_service.load_model():
            raise HTTPException(status_code=503, detail="Voice model not available. Place 'vosk-model-small-hi-0.22' in the project root.")

    audio_bytes = await audio.read()

    if len(audio_bytes) == 0:
        raise HTTPException(status_code=400, detail="Empty audio file received.")
    if len(audio_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Audio file too large. Maximum size is 10MB.")

    transcript = voice_service.transcribe(audio_bytes)

    if not transcript:
        return JSONResponse(status_code=422, content={
            "transcript": "",
            "success": False,
            "results": [],
            "message": "कोई आवाज़ नहीं पहचानी गई। कृपया स्पष्ट रूप से बोलें।"
        })

    logger.info(f"Voice-search transcript: '{transcript}'")

    # ── Step 2: Detect crop ───────────────────────────────────────────────────
    detected_crop = services.detect_crop(transcript)

    if not detected_crop:
        return JSONResponse(status_code=400, content={
            "transcript": transcript,
            "results": [],
            "message": "फसल का नाम स्पष्ट नहीं है। कृपया फसल का नाम बोलें।",
            "hint": "उदाहरण: 'टमाटर में कीड़े लग गए हैं'"
        })

    # ── Step 3: Search ────────────────────────────────────────────────────────
    try:
        response = services.search_crop_solution(db, transcript)
        response_time = time.time() - start_time

        for item in response:
            item.detected_crop = detected_crop

        logger.info(
            f"Voice-search - transcript: '{transcript}', crop: '{detected_crop}', "
            f"results: {len(response)}, time: {response_time:.3f}s"
        )

        results = [
            {
                "id": item.id,
                "problem": item.problem,
                "solution": item.solution,
                "cropname": item.cropname,
                "similarity_score": item.similarity_score,
                "search_method": item.search_method,
                "detected_crop": item.detected_crop,
            }
            for item in response
        ]

        if results:
            return JSONResponse(status_code=200, content={
                "transcript": transcript,
                "result": results[0]
            })

        return JSONResponse(status_code=404, content={
            "transcript": transcript,
            "result": None,
            "message": "कोई समाधान नहीं मिला"
        })

    except (OperationalError, DatabaseError) as e:
        logger.error(f"DB error in voice-search: {e}", exc_info=True)
        return JSONResponse(status_code=503, content={
            "transcript": transcript,
            "message": "Database temporarily unavailable"
        })
    except Exception as e:
        logger.error(f"Voice-search error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
