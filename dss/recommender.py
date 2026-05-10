"""
Treatment Recommendation Engine.

Generates actionable, severity-aware treatment recommendations for each
detected rice disease based on the knowledge base.
"""

from __future__ import annotations

from typing import Any

from dss.knowledge_base import get_disease_info


# ---------------------------------------------------------------------------
# Treatment database
# ---------------------------------------------------------------------------

_TREATMENTS: dict[str, dict[str, Any]] = {
    "bacterial_leaf_blight": {
        "chemical": [
            {
                "name": "Copper Oxychloride",
                "rate": "2.5 g/L water",
                "frequency": "Every 10–14 days",
                "notes": "Apply at first sign of disease; avoid during flowering.",
            },
            {
                "name": "Streptomycin Sulphate + Tetracycline",
                "rate": "0.5 g/L water",
                "frequency": "Every 7–10 days",
                "notes": "Effective bactericide; rotate to prevent resistance.",
            },
            {
                "name": "Bismerthiazol (Bismerthiazole)",
                "rate": "1.5 g/L water",
                "frequency": "Every 10 days",
                "notes": "Systemic bactericide; highly effective against Xanthomonas.",
            },
        ],
        "biological": [
            "Apply Pseudomonas fluorescens (10⁸ CFU/mL) as foliar spray.",
            "Seed treatment with Trichoderma viride reduces seedling infection.",
        ],
        "cultural": [
            "Use certified disease-free seeds from resistant varieties (e.g., IR64, IRRI 123).",
            "Avoid excessive nitrogen fertilisation — split applications recommended.",
            "Drain fields periodically to reduce humidity at canopy level.",
            "Remove and destroy infected plant debris after harvest.",
            "Maintain proper plant spacing to improve air circulation.",
        ],
        "prevention": [
            "Plant resistant varieties where available.",
            "Treat seeds with hot water (52–54 °C for 10 minutes) before sowing.",
            "Avoid flood irrigation during high-risk periods.",
            "Monitor fields regularly, especially after storms.",
        ],
        "severity_actions": {
            "mild": "Apply copper-based bactericide; improve drainage; reduce nitrogen.",
            "moderate": "Immediate chemical treatment; drain field; remove severely infected plants.",
            "severe": "Emergency chemical application; consider crop insurance claim; plan resistant variety for next season.",
        },
    },

    "blast": {
        "chemical": [
            {
                "name": "Tricyclazole",
                "rate": "0.6 g/L water",
                "frequency": "Every 10–14 days; 2–3 applications",
                "notes": "Most effective systemic fungicide for blast; apply preventively.",
            },
            {
                "name": "Isoprothiolane",
                "rate": "1.5 mL/L water",
                "frequency": "Every 14 days",
                "notes": "Systemic fungicide with good curative activity.",
            },
            {
                "name": "Propiconazole",
                "rate": "1 mL/L water",
                "frequency": "Every 10–14 days",
                "notes": "Broad-spectrum triazole fungicide; effective against neck blast.",
            },
            {
                "name": "Azoxystrobin",
                "rate": "1 mL/L water",
                "frequency": "Every 14 days",
                "notes": "Strobilurin fungicide; rotate with other classes to prevent resistance.",
            },
        ],
        "biological": [
            "Apply Bacillus subtilis (10⁸ CFU/mL) as preventive foliar spray.",
            "Silicon-based soil amendments strengthen cell walls against fungal penetration.",
        ],
        "cultural": [
            "Plant blast-resistant varieties (e.g., Swarna Sub1, IR72).",
            "Avoid excessive nitrogen — use split applications with potassium.",
            "Maintain adequate water depth (5 cm) during critical growth stages.",
            "Avoid planting in areas with history of severe blast.",
            "Ensure proper field drainage to reduce leaf wetness duration.",
        ],
        "prevention": [
            "Seed treatment with Carbendazim (2 g/kg seed) before sowing.",
            "Apply silicon fertiliser (silica gel or calcium silicate) to strengthen plants.",
            "Monitor weather forecasts — spray preventively before high-risk periods.",
            "Avoid late-evening irrigation to reduce overnight leaf wetness.",
        ],
        "severity_actions": {
            "mild": "Apply tricyclazole preventively; increase potassium fertilisation.",
            "moderate": "Immediate fungicide application; remove heavily infected tillers; adjust irrigation.",
            "severe": "Emergency fungicide spray (tricyclazole + propiconazole); assess economic viability of continued treatment.",
        },
    },

    "brown_spot": {
        "chemical": [
            {
                "name": "Mancozeb",
                "rate": "2.5 g/L water",
                "frequency": "Every 10–14 days",
                "notes": "Broad-spectrum protectant fungicide; highly effective.",
            },
            {
                "name": "Iprodione",
                "rate": "1.5 mL/L water",
                "frequency": "Every 14 days",
                "notes": "Systemic fungicide; effective against Cochliobolus.",
            },
            {
                "name": "Propiconazole",
                "rate": "1 mL/L water",
                "frequency": "Every 14 days",
                "notes": "Triazole fungicide with systemic activity.",
            },
        ],
        "biological": [
            "Apply Trichoderma harzianum as soil drench to reduce soilborne inoculum.",
            "Neem-based formulations (Azadirachtin 0.03%) as foliar spray.",
        ],
        "cultural": [
            "Correct soil nutrient deficiencies — apply potassium and silicon fertilisers.",
            "Maintain adequate soil moisture — avoid drought stress.",
            "Use balanced NPK fertilisation; avoid nitrogen excess.",
            "Remove and burn infected crop residues.",
            "Improve soil organic matter through composting.",
        ],
        "prevention": [
            "Conduct soil testing before planting and correct deficiencies.",
            "Use healthy, certified seeds treated with fungicide.",
            "Apply potassium silicate as foliar spray to strengthen leaf tissue.",
            "Ensure proper drainage to avoid waterlogging.",
        ],
        "severity_actions": {
            "mild": "Apply potassium fertiliser; foliar spray with mancozeb.",
            "moderate": "Systemic fungicide application; soil amendment with potassium and silicon.",
            "severe": "Intensive fungicide programme; soil testing and correction; consider replanting with resistant variety.",
        },
    },

    "sheath_blight": {
        "chemical": [
            {
                "name": "Hexaconazole",
                "rate": "1 mL/L water",
                "frequency": "Every 10–14 days",
                "notes": "Highly effective triazole fungicide against Rhizoctonia.",
            },
            {
                "name": "Validamycin",
                "rate": "2 mL/L water",
                "frequency": "Every 10 days",
                "notes": "Specific to Rhizoctonia; low toxicity; preferred option.",
            },
            {
                "name": "Propiconazole",
                "rate": "1 mL/L water",
                "frequency": "Every 14 days",
                "notes": "Broad-spectrum systemic fungicide.",
            },
            {
                "name": "Carbendazim",
                "rate": "1 g/L water",
                "frequency": "Every 10–14 days",
                "notes": "Systemic benzimidazole fungicide; rotate to prevent resistance.",
            },
        ],
        "biological": [
            "Apply Trichoderma viride (10⁸ CFU/g) as soil drench at transplanting.",
            "Pseudomonas fluorescens foliar spray reduces disease severity.",
            "Bacillus subtilis-based biocontrol agents are effective preventively.",
        ],
        "cultural": [
            "Reduce plant density — wider spacing improves air circulation.",
            "Avoid excessive nitrogen fertilisation.",
            "Drain fields periodically to reduce humidity.",
            "Remove sclerotia from field before planting.",
            "Avoid ratoon cropping in heavily infected fields.",
        ],
        "prevention": [
            "Use resistant or tolerant varieties where available.",
            "Deep ploughing to bury sclerotia below germination depth.",
            "Crop rotation with non-host crops (e.g., legumes).",
            "Apply Trichoderma to soil before transplanting.",
        ],
        "severity_actions": {
            "mild": "Apply validamycin; reduce nitrogen; improve drainage.",
            "moderate": "Systemic fungicide (hexaconazole); reduce plant density in next crop.",
            "severe": "Intensive fungicide programme; remove heavily infected plants; plan crop rotation.",
        },
    },

    "tungro": {
        "chemical": [
            {
                "name": "Imidacloprid (insecticide for vector control)",
                "rate": "0.5 mL/L water",
                "frequency": "Every 7–10 days during high leafhopper pressure",
                "notes": "Targets green leafhopper vector; does not cure viral infection.",
            },
            {
                "name": "Buprofezin",
                "rate": "1 mL/L water",
                "frequency": "Every 10–14 days",
                "notes": "Insect growth regulator; effective against leafhopper nymphs.",
            },
            {
                "name": "Thiamethoxam",
                "rate": "0.2 g/L water",
                "frequency": "Every 10 days",
                "notes": "Systemic neonicotinoid; seed treatment also effective.",
            },
        ],
        "biological": [
            "Encourage natural enemies of leafhoppers (spiders, parasitic wasps).",
            "Avoid broad-spectrum insecticides that kill natural enemies.",
            "Use light traps to monitor and reduce leafhopper populations.",
        ],
        "cultural": [
            "Remove and destroy infected plants immediately to reduce virus source.",
            "Plant synchronously with neighbouring farms to break leafhopper cycle.",
            "Avoid ratoon cropping — it serves as a virus reservoir.",
            "Maintain field hygiene — remove weed hosts around field borders.",
            "Use yellow sticky traps to monitor leafhopper populations.",
        ],
        "prevention": [
            "Plant tungro-resistant varieties (e.g., TKM6, IR36, IR64).",
            "Adjust planting date to avoid peak leafhopper season.",
            "Seed treatment with imidacloprid provides early protection.",
            "Establish leafhopper-free nurseries away from infected fields.",
        ],
        "severity_actions": {
            "mild": "Apply insecticide to control leafhoppers; remove infected plants.",
            "moderate": "Intensive vector control; remove all infected plants; consider replanting.",
            "severe": "Crop may not be economically viable — consider early harvest or replanting with resistant variety.",
        },
    },

    "healthy": {
        "chemical": [],
        "biological": [],
        "cultural": [
            "Continue current agronomic practices.",
            "Maintain balanced fertilisation schedule.",
            "Monitor regularly for early signs of disease or pest pressure.",
            "Ensure adequate irrigation and drainage.",
        ],
        "prevention": [
            "Scout fields weekly for early disease detection.",
            "Maintain field hygiene — remove weeds and crop debris.",
            "Keep records of inputs and observations for future reference.",
        ],
        "severity_actions": {},
    },
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_recommendations(
    class_name: str,
    confidence: float,
    severity: str | None = None,
) -> dict[str, Any]:
    """
    Return a structured recommendation dictionary for a detected disease.

    Parameters
    ----------
    class_name:
        The disease class name as returned by the model (or normalised key).
    confidence:
        Detection confidence (0–1).
    severity:
        Optional override for severity level ('mild', 'moderate', 'severe').
        If not provided, severity is inferred from confidence.

    Returns
    -------
    dict with keys: disease_info, severity, treatments, immediate_action
    """
    from dss.knowledge_base import get_disease_info, CLASS_ALIAS

    # Resolve to knowledge-base key
    kb_key = CLASS_ALIAS.get(class_name.lower().strip(), class_name.lower().strip())
    disease_info = get_disease_info(class_name)
    treatments = _TREATMENTS.get(kb_key, _TREATMENTS.get("healthy"))

    # Infer severity from confidence if not provided
    if severity is None:
        if confidence >= 0.80:
            severity = "severe"
        elif confidence >= 0.55:
            severity = "moderate"
        else:
            severity = "mild"

    immediate_action = ""
    if treatments and treatments.get("severity_actions"):
        immediate_action = treatments["severity_actions"].get(severity, "")

    return {
        "disease_info": disease_info,
        "severity": severity,
        "confidence_pct": round(confidence * 100, 1),
        "treatments": {
            "chemical": treatments.get("chemical", []) if treatments else [],
            "biological": treatments.get("biological", []) if treatments else [],
            "cultural": treatments.get("cultural", []) if treatments else [],
            "prevention": treatments.get("prevention", []) if treatments else [],
        },
        "immediate_action": immediate_action,
    }


def build_report(predictions: list[dict]) -> dict[str, Any]:
    """
    Build a full diagnostic report from a list of model predictions.

    Parameters
    ----------
    predictions:
        List of dicts with keys: class_name, confidence, bbox.

    Returns
    -------
    dict with keys: status, detections, summary
    """
    if not predictions:
        return {
            "status": "no_detection",
            "detections": [],
            "summary": "No rice disease was detected in the image. Ensure the image clearly shows rice plant leaves or panicles.",
        }

    detections = []
    for pred in predictions:
        rec = get_recommendations(pred["class_name"], pred["confidence"])
        detections.append(
            {
                "class_name": pred["class_name"],
                "display_name": rec["disease_info"]["display_name"] if rec["disease_info"] else pred["class_name"],
                "confidence": pred["confidence"],
                "confidence_pct": rec["confidence_pct"],
                "severity": rec["severity"],
                "bbox": pred.get("bbox", {}),
                "disease_info": rec["disease_info"],
                "treatments": rec["treatments"],
                "immediate_action": rec["immediate_action"],
            }
        )

    # Overall status
    top = detections[0]
    if top["class_name"].lower() == "healthy":
        status = "healthy"
        summary = "The rice plant appears healthy. No disease detected."
    else:
        status = "disease_detected"
        summary = (
            f"Detected {top['display_name']} with {top['confidence_pct']}% confidence "
            f"(severity: {top['severity']}). Immediate action: {top['immediate_action']}"
        )

    return {
        "status": status,
        "detections": detections,
        "summary": summary,
    }
