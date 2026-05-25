from models import CropQuestions
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Tuple, Optional
from embedding_service import embedding_generator
import logging
import re
import time

logger = logging.getLogger(__name__)

# ── Crop name mappings ────────────────────────────────────────────────────────
CROP_ALIASES: dict[str, str] = {
    # Hindi names
    "आम": "आम",
    "गेहूँ": "गेहूँ", "गेहूं": "गेहूँ", "गेहु": "गेहूँ",
    "टमाटर": "टमाटर",
    "बैंगन": "बैंगन",
    "आलू": "आलू",
    "अमरुद": "अमरुद",
    "अरहर": "अरहर",
    "धान": "धान",
    "खीरा": "खीरा",
    "अनार": "अनार",
    "बाजरा": "बाजरा",
    "नीबू": "नीबू", "नींबू": "नीबू",
    "करेला": "करेला",
    "गोभी": "गोभी",
    "पपीता": "पपीता",
    "कद्दू": "कद्दू",
    "अरवी": "अरवी",
    "गेंदा": "गेंदा",
    "तरोई": "तरोई",
    "प्याज़": "प्याज़", "प्याज": "प्याज़",
    "केला": "केला",
    "फूलगोभी": "फूलगोभी",
    "चना": "चना",
    "आँवला": "आँवला", "आंवला": "आँवला",
    "उर्द": "उर्द",
    "गुलाब": "गुलाब",
    "तरबूज़": "तरबूज़", "तरबूज": "तरबूज़",
    "कटहल": "कटहल",
    "तिल": "तिल",
    "धनिया": "धनिया",
    "कपास": "कपास",
    "ख़रबूज़ा": "ख़रबूज़ा", "खरबूजा": "ख़रबूज़ा",
    "ज्वार": "ज्वार",
    "किन्नू": "किन्नू",
    "जामुन": "जामुन",
    "नेनुआ": "नेनुआ",
    "परवल": "परवल",
    "पालक": "पालक",
    "गाजर": "गाजर",
    "जौ": "जौ",
    "अंगूर": "अंगूर",
    "नारियल": "नारियल",
    "अदरक": "अदरक",
    # English → Hindi
    "mango": "आम",
    "wheat": "गेहूँ",
    "tomato": "टमाटर",
    "brinjal": "बैंगन", "eggplant": "बैंगन",
    "potato": "आलू",
    "guava": "अमरुद",
    "pigeon pea": "अरहर", "arhar": "अरहर", "tur": "अरहर",
    "rice": "धान", "paddy": "धान",
    "cucumber": "खीरा",
    "pomegranate": "अनार",
    "pearl millet": "बाजरा", "bajra": "बाजरा",
    "lemon": "नीबू", "lime": "नीबू",
    "bitter gourd": "करेला",
    "cauliflower": "फूलगोभी",
    "cabbage": "पत्तागोभी",
    "papaya": "पपीता",
    "pumpkin": "कद्दू",
    "onion": "प्याज़",
    "banana": "केला",
    "chickpea": "चना", "gram": "चना",
    "black gram": "उर्द", "urad": "उर्द",
    "rose": "गुलाब",
    "watermelon": "तरबूज़",
    "jackfruit": "कटहल",
    "sesame": "तिल",
    "coriander": "धनिया",
    "cotton": "कपास",
    "sorghum": "ज्वार",
    "barley": "जौ",
    "grapes": "अंगूर", "grape": "अंगूर",
    "coconut": "नारियल",
    "ginger": "अदरक",
    "maize": "मक्का", "corn": "मक्का",
    "mustard": "सरसों",
    "spinach": "पालक",
    "carrot": "गाजर",
}

# ── Agricultural symptom keyword groups ──────────────────────────────────────
# Each category has Hindi + English keywords.
# When a keyword appears in BOTH query and candidate problem → boost score.
SYMPTOM_KEYWORDS: dict[str, list[str]] = {
    "fruit_drop":    ["गिर", "झड़", "टूट", "drop", "fall", "falling"],
    "insect":        ["कीड़", "कीट", "माहू", "सुंडी", "बेधक", "insect", "pest", "bug", "worm"],
    "hole":          ["छेद", "hole", "borer"],
    "crack":         ["फट", "दरार", "crack", "split"],
    "black_spot":    ["काल", "धब्ब", "black", "spot", "dark"],
    "yellow":        ["पील", "yellow", "yellowing"],
    "dry":           ["सूख", "dry", "wilt", "wilting"],
    "rot":           ["सड़", "गल", "rot", "decay"],
    "flower_drop":   ["फूल", "flower", "bloom"],
    "no_fruit":      ["फल नहीं", "फल नही", "no fruit", "not fruiting"],
    "leaf_curl":     ["सिकुड़", "मुड़", "curl", "curling"],
    "white_fly":     ["सफ़ेद", "सफेद", "white", "whitefly"],
    "fungus":        ["फफूंद", "fungus", "fungal", "mold"],
    "termite":       ["दीमक", "termite"],
    "growth":        ["बढ़", "growth", "grow", "नहीं बढ़"],
    "seed":          ["बीज", "seed", "sowing", "बुवाई", "बोन"],
    "irrigation":    ["सिंचाई", "पानी", "irrigation", "water"],
    "fertilizer":    ["खाद", "उर्वरक", "fertilizer", "nutrient"],
    "sour":          ["खट्टा", "खट्टे", "खट्टापन", "sour", "acidic"],
    "sweet":         ["मीठा", "मीठे", "मिठास", "sweet", "sweetness"],
    "taste":         ["स्वाद", "taste", "flavor", "पकने"],
}

BOOST_PER_MATCH = 0.30   # score added per matching symptom category (increased significantly)
MAX_BOOST      = 0.90    # cap total boost (increased significantly)


def detect_crop(query: str) -> Optional[str]:
    """Detect crop name from query using exact, prefix, and substring matching."""
    query_stripped = query.strip()
    query_lower    = query_stripped.lower()

    # 1. Full query exact match
    if query_lower in CROP_ALIASES:
        return CROP_ALIASES[query_lower]
    if query_stripped in CROP_ALIASES:
        return CROP_ALIASES[query_stripped]

    tokens = [t for t in re.split(r'[\s,।?!]+', query_stripped) if t]

    # 2. Exact token match
    for token in tokens:
        if token.lower() in CROP_ALIASES:
            logger.info(f"Crop detected (exact): '{token}' → '{CROP_ALIASES[token.lower()]}'")
            return CROP_ALIASES[token.lower()]
        if token in CROP_ALIASES:
            logger.info(f"Crop detected (exact): '{token}' → '{CROP_ALIASES[token]}'")
            return CROP_ALIASES[token]

    # 3. Prefix match (token length >= 3)
    for token in tokens:
        if len(token) < 3:
            continue
        token_lower = token.lower()
        for alias, canonical in CROP_ALIASES.items():
            if alias.startswith(token_lower) or alias.startswith(token):
                logger.info(f"Crop detected (prefix): '{token}' → '{canonical}'")
                return canonical

    # 4. Substring match
    for token in tokens:
        if len(token) < 3:
            continue
        for alias, canonical in CROP_ALIASES.items():
            if len(alias) >= 3 and (alias in token or alias.lower() in token.lower()):
                logger.info(f"Crop detected (substring): '{token}' contains '{alias}' → '{canonical}'")
                return canonical

    logger.info(f"No crop detected in query: '{query}'")
    return None


def keyword_boost(query: str, problem: str) -> float:
    """
    Calculate symptom keyword boost score.

    For each symptom category, if ANY keyword from that category appears
    in BOTH the query AND the candidate problem → add BOOST_PER_MATCH.

    Args:
        query:   User search query
        problem: Candidate problem text from DB

    Returns:
        Boost value between 0.0 and MAX_BOOST
    """
    query_lower   = query.lower()
    problem_lower = problem.lower()
    boost         = 0.0
    matched_categories = []

    for category, keywords in SYMPTOM_KEYWORDS.items():
        query_hit   = any(kw in query_lower   for kw in keywords)
        problem_hit = any(kw in problem_lower for kw in keywords)
        if query_hit and problem_hit:
            boost += BOOST_PER_MATCH
            matched_categories.append(category)
            logger.debug(f"Keyword boost +{BOOST_PER_MATCH} for category '{category}'")

    if matched_categories:
        logger.info(f"Keyword matches: {', '.join(matched_categories)} → boost = {boost}")
    
    return min(boost, MAX_BOOST)


def hybrid_score(embedding_score: float, query: str, problem: str) -> float:
    """
    Final hybrid score = embedding + keyword boost (additive).
    
    Keyword matches are heavily weighted to ensure exact symptom matches
    rank higher than pure semantic similarity.

    Args:
        embedding_score: Raw cosine similarity (0–1)
        query:           User query
        problem:         Candidate problem text

    Returns:
        Final score (can exceed 1.0 to prioritize keyword matches)
    """
    boost = keyword_boost(query, problem)
    # Additive combination - keyword matches can significantly boost score
    # Don't cap at 1.0 to allow keyword matches to dominate
    score = embedding_score + boost
    return round(score, 6)


def search_crop_solution_semantic(
    db: Session,
    user_question: str,
    limit: int = 10,
    threshold: float = 0.15,  # Lowered from 0.2 to include more candidates
    crop_filter: Optional[str] = None,
) -> List[Tuple[CropQuestions, float]]:
    """
    Hybrid retrieval:
      Step 1 — Vector search (top K=30) filtered by crop if detected
      Step 2 — Keyword boost re-ranking
      Step 3 — Return top `limit` by final score

    Args:
        db:           Database session
        user_question: User query
        limit:        Final result count (default 10)
        threshold:    Minimum embedding score to enter candidate pool (default 0.2)
        crop_filter:  Detected crop name (optional)

    Returns:
        List of (CropQuestions, final_score) sorted by final_score DESC
    """
    try:
        query_embedding = embedding_generator.generate_embedding(user_question)
        if query_embedding is None:
            logger.info("Embeddings disabled or failed, skipping semantic search")
            return []
    except Exception as e:
        logger.warning(f"Embedding generation error: {e}, skipping semantic search")
        return []

    emb_str  = str(query_embedding)
    top_k    = limit * 5   # fetch 5× candidates for re-ranking (increased from 3×)

    # ── Step 1: Vector search ─────────────────────────────────────────────────
    if crop_filter:
        sql = text("""
            SELECT id, problem, solution, cropname,
                   (1 - (embedding <=> :emb)) AS emb_score
            FROM solutions
            WHERE embedding IS NOT NULL
              AND cropname = :crop
              AND (1 - (embedding <=> :emb)) >= :threshold
            ORDER BY emb_score DESC
            LIMIT :top_k
        """)
        params = {"emb": emb_str, "crop": crop_filter,
                  "threshold": threshold, "top_k": top_k}
    else:
        sql = text("""
            SELECT id, problem, solution, cropname,
                   (1 - (embedding <=> :emb)) AS emb_score
            FROM solutions
            WHERE embedding IS NOT NULL
              AND (1 - (embedding <=> :emb)) >= :threshold
            ORDER BY emb_score DESC
            LIMIT :top_k
        """)
        params = {"emb": emb_str, "threshold": threshold, "top_k": top_k}

    rows = db.execute(sql, params).fetchall()

    if not rows:
        logger.warning(f"No candidates found (crop='{crop_filter}', threshold={threshold})")
        return []

    logger.info(f"Vector search returned {len(rows)} candidates for re-ranking")

    # ── Step 2: Keyword boost re-ranking ──────────────────────────────────────
    scored: List[Tuple[CropQuestions, float]] = []
    for row in rows:
        crop_obj = CropQuestions(
            id=row.id,
            problem=row.problem,
            solution=row.solution,
            cropname=row.cropname,
        )
        final = hybrid_score(float(row.emb_score), user_question, row.problem)
        scored.append((crop_obj, final))
        
        # Log top candidates with their scores
        if len(scored) <= 5:
            logger.info(f"  Candidate ID {row.id}: emb={row.emb_score:.4f} → final={final:.4f}")

    # Sort by final score descending
    scored.sort(key=lambda x: x[1], reverse=True)

    # ── Step 3: Return top limit ───────────────────────────────────────────────
    top = scored[:limit]
    logger.info(
        f"After re-ranking: top score={top[0][1]:.4f}, "
        f"bottom score={top[-1][1]:.4f}"
    )
    return top


def get_all_crops(db: Session):
    from sqlalchemy import text as sql_text
    result = db.execute(sql_text(
        "SELECT id, problem, solution, cropname FROM solutions ORDER BY id ASC"
    ))
    return [
        CropQuestions(id=r.id, problem=r.problem, solution=r.solution, cropname=r.cropname)
        for r in result
    ]


def search_crop_solution(db: Session, user_question: str) -> List[CropQuestions]:
    """
    Main search entry point.

    Flow:
      1. Detect crop
      2. Hybrid retrieval (vector + keyword boost)
      3. ILIKE fallback if semantic returns nothing

    Returns:
        List[CropQuestions] with similarity_score, search_method, detected_crop attached
    """
    start_time = time.time()

    detected_crop = detect_crop(user_question)
    if detected_crop:
        logger.info(f"Detected crop: '{detected_crop}'")

    # ── Semantic + keyword hybrid ─────────────────────────────────────────────
    try:
        results_raw = search_crop_solution_semantic(
            db,
            user_question,
            crop_filter=detected_crop,
            threshold=0.2,
            limit=10,
        )

        if results_raw:
            elapsed_ms = (time.time() - start_time) * 1000
            logger.info(
                f"Hybrid search: {len(results_raw)} results in {elapsed_ms:.2f}ms"
            )
            if elapsed_ms > 500:
                logger.warning(f"Search exceeded 500ms: {elapsed_ms:.2f}ms")

            output = []
            for crop_obj, score in results_raw:
                crop_obj.similarity_score = score
                crop_obj.search_method = (
                    "semantic_crop" if detected_crop and crop_obj.cropname == detected_crop
                    else "semantic"
                )
                output.append(crop_obj)
            return output

        logger.warning("Hybrid search returned no results, falling back to ILIKE")

    except Exception as e:
        logger.warning(f"Hybrid search failed: {e}, falling back to ILIKE")

    # ── ILIKE fallback ────────────────────────────────────────────────────────
    try:
        if detected_crop:
            result = (
                db.query(CropQuestions)
                .filter(CropQuestions.cropname == detected_crop)
                .order_by(CropQuestions.id.asc())
                .limit(10)
                .all()
            )
            fallback_method = "fallback_crop"
        else:
            result = (
                db.query(CropQuestions)
                .filter(CropQuestions.problem.ilike(f"%{user_question}%"))
                .order_by(CropQuestions.id.asc())
                .limit(10)
                .all()
            )
            fallback_method = "fallback"

        for r in result:
            r.similarity_score = None
            r.search_method    = fallback_method

        elapsed_ms = (time.time() - start_time) * 1000
        logger.info(f"Fallback: {len(result)} results in {elapsed_ms:.2f}ms")
        return result
    except Exception as e:
        logger.error(f"Fallback search failed: {e}", exc_info=True)
        return []
