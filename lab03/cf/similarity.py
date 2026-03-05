from typing import Dict
from data.ratings import ratings


def pearson_similarity(user1_id: int, user2_id: int) -> float:

    user1_ratings: Dict[int, float] = ratings[user1_id]
    user2_ratings: Dict[int, float] = ratings[user2_id]

    common_items = set(user1_ratings.keys()) & set(user2_ratings.keys())

    if not common_items:
        return 0.0

    ratings1 = [user1_ratings[m] for m in common_items]
    ratings2 = [user2_ratings[m] for m in common_items]

    avg1 = sum(ratings1) / len(ratings1)
    avg2 = sum(ratings2) / len(ratings2)

    num = sum(
        (r1 - avg1) * (r2 - avg2)
        for r1, r2 in zip(ratings1, ratings2)
    )

    den1 = sum((r1 - avg1) ** 2 for r1 in ratings1)
    den2 = sum((r2 - avg2) ** 2 for r2 in ratings2)

    denom = (den1 * den2) ** 0.5
    if denom == 0:
        return 0.0

    return num / denom