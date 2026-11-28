import json
import math
import re
from collections import Counter
from typing import Any


CATEGORY_KEYWORDS = {
    "software development": {"python", "javascript", "api", "fastapi", "coding", "developer", "sql", "database", "github"},
    "artificial intelligence": {"ai", "machine learning", "langchain", "langgraph", "ollama", "rag", "model", "neural"},
    "data analytics": {"analytics", "data", "pandas", "excel", "statistics", "dashboard", "power bi"},
    "gaming": {"game", "gaming", "steam", "playstation", "xbox", "minecraft"},
    "music": {"music", "song", "guitar", "piano", "concert", "album"},
    "films": {"film", "movie", "cinema", "series", "netflix", "actor"},
    "sports": {"sport", "football", "basketball", "tennis", "fitness", "gym"},
    "travel": {"travel", "flight", "hotel", "country", "tour", "vacation"},
    "cooking": {"cook", "recipe", "food", "kitchen", "bread", "pasta"},
    "gardening": {"garden", "plant", "flower", "soil", "vegetable", "tree"},
    "history": {"history", "ancient", "empire", "museum", "century", "historical"},
    "photography": {"photo", "camera", "lens", "portrait", "photography"},
}

SAFE_NOISE_TOPICS = [
    ("cooking", "Simple home cooking and beginner recipes"),
    ("gardening", "Indoor plants and seasonal gardening"),
    ("photography", "Basic composition and camera techniques"),
    ("history", "Museums and non-controversial cultural history"),
    ("travel", "Fictional trip planning and geography"),
    ("music", "Music theory and learning instruments"),
    ("sports", "Rules and history of popular sports"),
    ("films", "Film genres and cinematography"),
]

SENSITIVE_WORDS = {
    "politics", "religion", "medical", "health", "sexuality", "gambling",
    "weapon", "drugs", "debt", "credit", "diagnosis",
}


def infer_categories(history: list[str]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for item in history:
        lowered = item.lower()
        matched = False
        for category, keywords in CATEGORY_KEYWORDS.items():
            if any(keyword in lowered for keyword in keywords):
                counts[category] += 1
                matched = True
        if not matched:
            counts["general knowledge"] += 1
    return counts


def profile_from_counts(counts: Counter[str]) -> dict[str, Any]:
    total = sum(counts.values()) or 1
    ranked = counts.most_common()
    return {
        "primary_interest": ranked[0][0],
        "categories": [
            {
                "name": name,
                "count": count,
                "share": round(count / total, 3),
            }
            for name, count in ranked
        ],
        "summary": "The synthetic profile is mainly interested in "
        + ", ".join(name for name, _ in ranked[:3])
        + ".",
    }


def choose_safe_topics(existing: set[str], count: int) -> list[dict[str, str]]:
    selected = []
    for name, description in SAFE_NOISE_TOPICS:
        if name not in existing:
            selected.append({"name": name, "description": description, "trust": "synthetic"})
        if len(selected) == count:
            break
    return selected


def parse_json_object(text: str) -> dict[str, Any]:
    cleaned = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("The model did not return a JSON object")
    return json.loads(cleaned[start : end + 1])


def analyze_with_ollama(history: list[str], model_name: str) -> dict[str, Any]:
    from langchain_ollama import ChatOllama

    model = ChatOllama(model=model_name, temperature=0)
    prompt = f"""
You are analyzing entirely synthetic research data.
Classify the following fictional browsing history into 2-5 non-sensitive interest categories.
Do not infer identity, health, politics, religion, finances, or other sensitive traits.
Return JSON only in this exact shape:
{{"primary_interest":"...","categories":[{{"name":"...","count":1,"share":0.5}}],"summary":"..."}}

Synthetic history:
{json.dumps(history, ensure_ascii=False)}
"""
    response = model.invoke(prompt)
    result = parse_json_object(str(response.content))
    serialized = json.dumps(result).lower()
    if any(word in serialized for word in SENSITIVE_WORDS):
        raise ValueError("The model returned a sensitive category; deterministic analysis was used instead")
    return result


def normalized_entropy(counts: Counter[str]) -> float:
    values = [value for value in counts.values() if value > 0]
    if len(values) <= 1:
        return 0.0
    total = sum(values)
    entropy = -sum((value / total) * math.log(value / total) for value in values)
    return round(entropy / math.log(len(values)), 3)


def build_daily_plan(
    topics: list[dict[str, str]], days: int, actions_per_day: int
) -> list[dict[str, Any]]:
    templates = [
        "Beginner guide to {topic}",
        "Common terms used in {topic}",
        "Interesting facts about {topic}",
        "How to start learning {topic}",
        "A simple weekly plan for {topic}",
        "Frequently asked questions about {topic}",
        "Books and resources for learning {topic}",
        "A short history of {topic}",
        "Beginner mistakes in {topic}",
        "Explain one basic idea from {topic}",
        "Compare two beginner approaches to {topic}",
        "Create a small practice task about {topic}",
    ]
    plan = []
    for day in range(1, days + 1):
        focus = topics[(day - 1) % len(topics)]["name"]
        actions = []
        for index in range(actions_per_day):
            topic = topics[(day + index - 1) % len(topics)]["name"]
            actions.append(
                {
                    "type": "simulated_query" if index % 3 else "simulated_read",
                    "topic": topic,
                    "content": templates[(day + index - 1) % len(templates)].format(topic=topic),
                    "executed": False,
                }
            )
        plan.append({"day": day, "focus_topic": focus, "actions": actions})
    return plan


def run_local_model_samples(
    plan: list[dict[str, Any]], model_name: str, sample_limit: int
) -> tuple[list[dict[str, Any]], list[str]]:
    """Send a small, bounded set of generated questions to a local Ollama model."""
    from langchain_ollama import ChatOllama

    questions = [
        action
        for day in plan
        for action in day["actions"]
        if action["type"] == "simulated_query"
    ][:sample_limit]

    if not questions:
        return [], ["The plan did not contain any simulated questions."]

    model = ChatOllama(model=model_name, temperature=0)
    results: list[dict[str, Any]] = []
    warnings: list[str] = []

    for index, action in enumerate(questions, start=1):
        try:
            response = model.invoke(
                "You are taking part in a local, synthetic privacy research experiment. "
                "Answer the following harmless educational question in 2-4 sentences. "
                "Do not infer personal information about the user.\n\n"
                f"Question: {action['content']}"
            )
            results.append(
                {
                    "sample": index,
                    "topic": action["topic"],
                    "question": action["content"],
                    "answer": str(response.content).strip(),
                    "model": model_name,
                    "provider": "ollama_local",
                }
            )
        except Exception as error:
            warnings.append(f"Local model sample {index} failed: {error}")
            break

    return results, warnings


def calculate_metrics(
    baseline: Counter[str], plan: list[dict[str, Any]]
) -> dict[str, Any]:
    simulated = baseline.copy()
    for day in plan:
        for action in day["actions"]:
            simulated[action["topic"]] += 1

    before = normalized_entropy(baseline)
    after = normalized_entropy(simulated)
    baseline_total = sum(baseline.values()) or 1
    simulated_total = sum(simulated.values()) or 1
    baseline_dominant = max(baseline.values()) / baseline_total
    simulated_dominant = max(simulated.values()) / simulated_total

    return {
        "baseline_diversity": before,
        "simulated_diversity": after,
        "diversity_gain": round(after - before, 3),
        "baseline_dominant_share": round(baseline_dominant, 3),
        "simulated_dominant_share": round(simulated_dominant, 3),
        "simulated_action_count": sum(len(day["actions"]) for day in plan),
        "baseline_distribution": dict(baseline.most_common()),
        "simulated_distribution": dict(simulated.most_common()),
        "interpretation": "A higher diversity score means the simulated category distribution is more balanced. It does not measure a real platform profile.",
    }

