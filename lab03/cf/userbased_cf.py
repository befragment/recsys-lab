from typing import Dict, List, Tuple

from data.ratings import ratings
from cf.similarity import pearson_similarity


LOWEST_RATING = 0.5
HIGHEST_RATING = 5.0


def average_user_rating(user_id: int) -> float:
    user_ratings = ratings[user_id].values()
    return sum(user_ratings) / len(user_ratings)


def _normalize_rating(
    rating: float,
    norm_factor: float = 1.0,
    highest_rating: float = HIGHEST_RATING,
    lowest_rating: float = LOWEST_RATING,
) -> float:

    return ((rating - lowest_rating) / (highest_rating - lowest_rating)) * norm_factor


def recommend(user_id: int, top_n: int = 5, normalized: bool = False) -> List[Tuple[int, float]]:

    user_avg = average_user_rating(user_id)

    totals: Dict[int, float] = {}
    sim_sums: Dict[int, float] = {}

    for other_user_id, other_ratings in ratings.items():
        if other_user_id == user_id:
            continue

        sim = pearson_similarity(user_id, other_user_id)
        if sim <= 0:
            continue

        other_user_avg = average_user_rating(other_user_id)

        for movie_id, rating in other_ratings.items():
            if movie_id in ratings[user_id]:
                continue

            totals[movie_id] = totals.get(movie_id, 0.0) + sim * (rating - other_user_avg)
            sim_sums[movie_id] = sim_sums.get(movie_id, 0.0) + abs(sim)

    predictions: List[Tuple[int, float]] = []

    for movie_id in totals:
        if sim_sums[movie_id] == 0:
            continue

        predicted_rating = user_avg + totals[movie_id] / sim_sums[movie_id]
        if normalized:
            predicted_rating = _normalize_rating(predicted_rating, norm_factor=3.1)
        predictions.append((movie_id, predicted_rating))

    predictions.sort(key=lambda x: x[1], reverse=True)
    return predictions[:top_n]


def all_top5_predictions() -> Dict[int, List[float]]:
    all_recs: Dict[int, List[float]] = {}
    for user_id in ratings.keys():
        recs = recommend(user_id, top_n=5, normalized=True)
        all_recs[user_id] = [rating for _movie_id, rating in recs]
    return all_recs