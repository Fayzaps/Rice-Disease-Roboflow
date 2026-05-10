"""
Rice Disease Knowledge Base.

Contains structured information about common rice diseases including
symptoms, severity levels, environmental triggers, and affected growth stages.
"""

from __future__ import annotations

from typing import TypedDict


class DiseaseInfo(TypedDict):
    display_name: str
    scientific_name: str
    pathogen: str
    description: str
    symptoms: list[str]
    affected_parts: list[str]
    growth_stages: list[str]
    environmental_triggers: list[str]
    severity_levels: dict[str, str]
    economic_impact: str


# ---------------------------------------------------------------------------
# Disease definitions
# ---------------------------------------------------------------------------

KNOWLEDGE_BASE: dict[str, DiseaseInfo] = {
    # ── Bacterial Leaf Blight ──────────────────────────────────────────────
    "bacterial_leaf_blight": {
        "display_name": "Bacterial Leaf Blight",
        "scientific_name": "Xanthomonas oryzae pv. oryzae",
        "pathogen": "Bacterium",
        "description": (
            "One of the most destructive rice diseases worldwide, causing "
            "significant yield losses especially in irrigated and flood-prone areas."
        ),
        "symptoms": [
            "Water-soaked to yellowish stripes on leaf margins",
            "Lesions turn white to yellow and eventually grey",
            "Wilting and drying of entire leaves (kresek phase in seedlings)",
            "Milky or opaque exudate on lesions in humid conditions",
            "Yellowing progresses from leaf tip downward",
        ],
        "affected_parts": ["Leaves", "Leaf sheaths", "Vascular system"],
        "growth_stages": ["Tillering", "Booting", "Heading", "Grain filling"],
        "environmental_triggers": [
            "High humidity (>80%)",
            "Warm temperatures (25–34 °C)",
            "Heavy rainfall and flooding",
            "Strong winds causing leaf wounds",
            "Excessive nitrogen fertilisation",
        ],
        "severity_levels": {
            "mild": "Less than 25% leaf area affected; minimal yield impact.",
            "moderate": "25–50% leaf area affected; 10–30% yield loss possible.",
            "severe": "More than 50% leaf area affected; up to 75% yield loss.",
        },
        "economic_impact": "Can cause 20–30% yield loss under epidemic conditions.",
    },

    # ── Blast ──────────────────────────────────────────────────────────────
    "blast": {
        "display_name": "Rice Blast",
        "scientific_name": "Magnaporthe oryzae",
        "pathogen": "Fungus",
        "description": (
            "The most economically important fungal disease of rice, capable of "
            "destroying entire crops under favourable conditions."
        ),
        "symptoms": [
            "Diamond-shaped lesions with grey or white centres and brown borders",
            "Lesions may coalesce, killing entire leaves",
            "Neck rot — dark brown lesion at the base of the panicle",
            "Node blast — dark brown to black discolouration of nodes",
            "Collar rot at the base of the leaf blade",
        ],
        "affected_parts": ["Leaves", "Nodes", "Neck", "Panicle", "Collar"],
        "growth_stages": ["Seedling", "Tillering", "Booting", "Heading"],
        "environmental_triggers": [
            "Cool nights (below 20 °C) followed by warm days",
            "High relative humidity (>90%)",
            "Prolonged leaf wetness (>10 hours)",
            "Excessive nitrogen application",
            "Silicon-deficient soils",
        ],
        "severity_levels": {
            "mild": "Scattered lesions on lower leaves; minimal yield impact.",
            "moderate": "Multiple lesions on upper leaves; 10–30% yield loss.",
            "severe": "Neck blast present; 50–100% yield loss in affected panicles.",
        },
        "economic_impact": "Responsible for losses equivalent to feeding 60 million people annually.",
    },

    # ── Brown Spot ─────────────────────────────────────────────────────────
    "brown_spot": {
        "display_name": "Brown Spot",
        "scientific_name": "Cochliobolus miyabeanus",
        "pathogen": "Fungus",
        "description": (
            "A historically significant disease associated with the 1943 Bengal famine. "
            "Commonly occurs in nutrient-deficient soils."
        ),
        "symptoms": [
            "Small, circular to oval brown spots on leaves",
            "Spots have a light brown centre with a dark brown border",
            "Yellow halo may surround lesions",
            "Spots on glumes cause discolouration of grains (pecky rice)",
            "Seedling blight in severe cases",
        ],
        "affected_parts": ["Leaves", "Leaf sheaths", "Glumes", "Grains"],
        "growth_stages": ["Seedling", "Tillering", "Booting", "Grain filling"],
        "environmental_triggers": [
            "Nutrient-deficient soils (especially potassium and silicon)",
            "Drought stress",
            "High humidity and temperature fluctuations",
            "Poorly drained or waterlogged soils",
        ],
        "severity_levels": {
            "mild": "Few spots on lower leaves; negligible yield impact.",
            "moderate": "Numerous spots on multiple leaves; 5–15% yield loss.",
            "severe": "Extensive spotting and grain discolouration; up to 45% yield loss.",
        },
        "economic_impact": "Causes 5–45% yield loss; also reduces grain quality.",
    },

    # ── Sheath Blight ─────────────────────────────────────────────────────
    "sheath_blight": {
        "display_name": "Sheath Blight",
        "scientific_name": "Rhizoctonia solani",
        "pathogen": "Fungus",
        "description": (
            "A major rice disease that has increased in importance with the adoption "
            "of high-yielding varieties and intensive cultivation practices."
        ),
        "symptoms": [
            "Oval or elliptical lesions on leaf sheaths near the waterline",
            "Lesions have a greyish-white centre with a brown border",
            "Lesions may extend to leaves and panicles",
            "Sclerotia (small, dark, seed-like structures) on infected tissue",
            "Lodging in severe infections",
        ],
        "affected_parts": ["Leaf sheaths", "Leaves", "Panicles", "Culms"],
        "growth_stages": ["Tillering", "Booting", "Heading", "Grain filling"],
        "environmental_triggers": [
            "High humidity and temperature (28–32 °C)",
            "Dense plant canopy",
            "High nitrogen fertilisation",
            "Continuous flooding",
            "Presence of sclerotia in soil from previous crops",
        ],
        "severity_levels": {
            "mild": "Lesions confined to lower sheaths; minimal yield impact.",
            "moderate": "Lesions reaching upper sheaths; 10–25% yield loss.",
            "severe": "Lesions on flag leaf and panicle; up to 50% yield loss.",
        },
        "economic_impact": "Second most important rice disease after blast; causes 10–50% yield loss.",
    },

    # ── Tungro ────────────────────────────────────────────────────────────
    "tungro": {
        "display_name": "Rice Tungro Disease",
        "scientific_name": "Rice Tungro Bacilliform Virus (RTBV) + Rice Tungro Spherical Virus (RTSV)",
        "pathogen": "Virus complex",
        "description": (
            "A viral disease transmitted by the green leafhopper. One of the most "
            "destructive rice diseases in South and Southeast Asia."
        ),
        "symptoms": [
            "Yellow to orange-yellow discolouration of leaves",
            "Stunted plant growth and reduced tillering",
            "Interveinal chlorosis on younger leaves",
            "Delayed flowering and sterile panicles",
            "Mottled or striped appearance on leaves",
        ],
        "affected_parts": ["Leaves", "Whole plant", "Panicles"],
        "growth_stages": ["Seedling", "Tillering", "Booting"],
        "environmental_triggers": [
            "High green leafhopper (Nephotettix virescens) populations",
            "Presence of infected ratoon or weed hosts",
            "Synchronous planting in a region",
            "Warm temperatures favouring leafhopper breeding",
        ],
        "severity_levels": {
            "mild": "Few plants affected; less than 10% incidence.",
            "moderate": "10–50% plant incidence; significant yield reduction.",
            "severe": "More than 50% plant incidence; near-total crop failure possible.",
        },
        "economic_impact": "Can cause 20–100% yield loss depending on infection timing.",
    },

    # ── Healthy ───────────────────────────────────────────────────────────
    "healthy": {
        "display_name": "Healthy Rice Plant",
        "scientific_name": "Oryza sativa",
        "pathogen": "None",
        "description": "No disease detected. The rice plant appears healthy.",
        "symptoms": [],
        "affected_parts": [],
        "growth_stages": ["All stages"],
        "environmental_triggers": [],
        "severity_levels": {},
        "economic_impact": "No impact — maintain current agronomic practices.",
    },
}

# Alias map: normalise model class names → knowledge base keys
CLASS_ALIAS: dict[str, str] = {
    # Bacterial Leaf Blight variants
    "bacterial_leaf_blight": "bacterial_leaf_blight",
    "bacterial leaf blight": "bacterial_leaf_blight",
    "bacterialleafblight": "bacterial_leaf_blight",
    "blight": "bacterial_leaf_blight",
    "bb": "bacterial_leaf_blight",
    # Blast variants
    "blast": "blast",
    "rice_blast": "blast",
    "rice blast": "blast",
    "leaf_blast": "blast",
    "neck_blast": "blast",
    # Brown Spot variants
    "brown_spot": "brown_spot",
    "brown spot": "brown_spot",
    "brownspot": "brown_spot",
    "helminthosporium": "brown_spot",
    # Sheath Blight variants
    "sheath_blight": "sheath_blight",
    "sheath blight": "sheath_blight",
    "sheathblight": "sheath_blight",
    "rhizoctonia": "sheath_blight",
    # Tungro variants
    "tungro": "tungro",
    "rice_tungro": "tungro",
    "rice tungro": "tungro",
    # Healthy
    "healthy": "healthy",
    "normal": "healthy",
}


def get_disease_info(class_name: str) -> DiseaseInfo | None:
    """
    Return disease information for a given model class name.
    Returns None if the class name is not recognised.
    """
    key = CLASS_ALIAS.get(class_name.lower().strip())
    if key is None:
        # Fuzzy fallback: check if any alias contains the class name
        for alias, kb_key in CLASS_ALIAS.items():
            if class_name.lower() in alias or alias in class_name.lower():
                key = kb_key
                break

    return KNOWLEDGE_BASE.get(key) if key else None
