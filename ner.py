import spacy
from spacy import displacy
from collections import defaultdict
import json

# Load English NLP model
nlp = spacy.load("en_core_web_sm")

# Entity color mapping
ENTITY_COLORS = {
    "PERSON":   "#FFD700",
    "ORG":      "#87CEEB",
    "GPE":      "#90EE90",
    "LOC":      "#FFA07A",
    "DATE":     "#DDA0DD",
    "TIME":     "#F0E68C",
    "MONEY":    "#98FB98",
    "EVENT":    "#FF69B4",
    "NORP":     "#20B2AA",
    "PRODUCT":  "#FF7F50",
    "LAW":      "#778899",
    "PERCENT":  "#E0FFFF",
}

ENTITY_DESCRIPTIONS = {
    "PERSON":   "People, including fictional characters",
    "ORG":      "Companies, agencies, institutions",
    "GPE":      "Countries, cities, states",
    "LOC":      "Non-GPE locations (mountains, rivers, etc.)",
    "DATE":     "Absolute or relative dates/periods",
    "TIME":     "Times smaller than a day",
    "MONEY":    "Monetary values including units",
    "EVENT":    "Named events (wars, sports events, etc.)",
    "NORP":     "Nationalities, religious/political groups",
    "PRODUCT":  "Objects, vehicles, foods, etc.",
    "LAW":      "Named documents made into laws",
    "PERCENT":  "Percentage values",
}


def extract_entities(text: str) -> dict:
    """Run NER on input text and return structured results."""
    doc = nlp(text)

    entities = []
    entity_groups = defaultdict(list)

    for ent in doc.ents:
        entity_data = {
            "text":  ent.text,
            "label": ent.label_,
            "start": ent.start_char,
            "end":   ent.end_char,
            "description": spacy.explain(ent.label_) or ENTITY_DESCRIPTIONS.get(ent.label_, "Other entity")
        }
        entities.append(entity_data)
        entity_groups[ent.label_].append(ent.text)

    # Build highlighted HTML
    highlighted_html = build_highlighted_html(text, doc.ents)

    return {
        "entities":       entities,
        "entity_groups":  dict(entity_groups),
        "highlighted":    highlighted_html,
        "total_entities": len(entities),
        "entity_types":   list(entity_groups.keys()),
    }


def build_highlighted_html(text: str, ents) -> str:
    """Build HTML with highlighted entities."""
    result = []
    last_end = 0

    for ent in sorted(ents, key=lambda e: e.start_char):
        # Add text before entity
        result.append(text[last_end:ent.start_char])

        color = ENTITY_COLORS.get(ent.label_, "#E0E0E0")
        result.append(
            f'<mark style="background:{color};padding:2px 6px;border-radius:4px;'
            f'margin:0 2px;font-weight:600;" title="{ent.label_}">'
            f'{ent.text}'
            f'<sup style="font-size:9px;margin-left:3px;opacity:0.8">{ent.label_}</sup>'
            f'</mark>'
        )
        last_end = ent.end_char

    result.append(text[last_end:])
    return "".join(result)


def print_results(result: dict):
    """Pretty-print NER results to terminal."""
    print("\n" + "="*60)
    print(f"  Total Entities Found: {result['total_entities']}")
    print("="*60)

    for label, items in result["entity_groups"].items():
        desc = ENTITY_DESCRIPTIONS.get(label, "")
        print(f"\n  [{label}] — {desc}")
        for item in set(items):
            print(f"    • {item}")

    print("\n" + "="*60 + "\n")


# ── Sample news articles ─────────────────────────────────────────────────────

SAMPLE_TEXTS = {
    "tech_news": """
Apple Inc. announced on Monday that CEO Tim Cook will unveil the next generation
iPhone at an event in Cupertino, California on September 12th. The company,
headquartered in Silicon Valley, expects to generate over $10 billion in revenue
during the first quarter. Meanwhile, Google and Microsoft are also preparing major
product launches. Elon Musk commented on the announcement via Twitter, calling it
a pivotal moment for the technology industry.
""".strip(),

    "world_news": """
The United Nations held an emergency session in New York on Thursday to address
the ongoing conflict in Ukraine. Secretary-General António Guterres urged Russia
and NATO members to pursue diplomatic solutions. French President Emmanuel Macron
and German Chancellor Olaf Scholz both attended the summit. The European Union
pledged $5 billion in humanitarian aid, while the World Health Organization warned
of a growing health crisis affecting millions of people.
""".strip(),

    "sports_news": """
Manchester United defeated Arsenal 3-1 in the Premier League at Old Trafford on
Saturday. Portuguese striker Cristiano Ronaldo scored twice in the second half,
with manager Erik ten Hag praising the team's performance. The match, watched by
over 74,000 fans, puts United four points clear at the top of the table. The
Champions League quarter-finals are scheduled for March 2024.
""".strip(),
}


if __name__ == "__main__":
    print("\n🔍 Named Entity Recognizer — spaCy Demo\n")

    for name, text in SAMPLE_TEXTS.items():
        print(f"\n📰 Article: {name.replace('_', ' ').title()}")
        print(f"{'─'*60}")
        print(text[:120] + "...")

        result = extract_entities(text)
        print_results(result)
