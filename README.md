# 🔍 Named Entity Recognizer (NER)

Extract **People**, **Organizations**, **Locations**, **Dates**, **Money** and more
from any news article using spaCy.

---

## 📁 Project Structure

```
ner_project/
├── ner.py           # Core NER logic (reusable functions)
├── app.py           # Flask web app with interactive UI
├── requirements.txt # Dependencies
└── README.md
```

---

## ⚙️ Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Download spaCy English model
```bash
python -m spacy download en_core_web_sm
```

---

## 🚀 Run

### Option A — Terminal demo
```bash
python ner.py
```

### Option B — Web UI (recommended)
```bash
python app.py
```
Then open **http://localhost:5000** in your browser.

---

## 🏷️ Entity Types Detected

| Label    | Description                              |
|----------|------------------------------------------|
| PERSON   | People, including fictional characters   |
| ORG      | Companies, agencies, institutions        |
| GPE      | Countries, cities, states                |
| LOC      | Non-GPE locations (mountains, rivers)    |
| DATE     | Absolute or relative dates/periods       |
| TIME     | Times smaller than a day                 |
| MONEY    | Monetary values including units          |
| EVENT    | Named events (wars, sports events)       |
| NORP     | Nationalities, religious/political groups|
| PRODUCT  | Objects, vehicles, foods                 |
| LAW      | Named documents made into laws           |
| PERCENT  | Percentage values                        |

---

## 🔧 Use NER in your own code

```python
from ner import extract_entities

text = "Elon Musk founded SpaceX in 2002 in Hawthorne, California."
result = extract_entities(text)

for entity in result["entities"]:
    print(entity["text"], "→", entity["label"])

# Output:
# Elon Musk → PERSON
# SpaceX → ORG
# 2002 → DATE
# Hawthorne → GPE
# California → GPE
```

---

## 📈 Upgrade Path

| Level      | What to add                                      |
|------------|--------------------------------------------------|
| Better     | Use `en_core_web_lg` for higher accuracy         |
| Production | Use `en_core_web_trf` (transformer-based model)  |
| Custom     | Fine-tune on your own domain data                |
| Multilingual | Use `xx_ent_wiki_sm` for 40+ languages        |
