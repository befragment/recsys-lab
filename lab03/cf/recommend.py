import os
import pickle
from typing import Callable, Dict, List, Tuple

from data.ratings import ratings as ratings_dict

from cf import userbased_cf
from cf.svd import SVDPlusPlus, build_training_data_from_dict


RecommenderCallable = Callable[[int, int, bool], List[Tuple[int, float]]]

_SVD_MODEL_PATH = os.path.join(os.path.dirname(__file__), "svd++_model.pkl")


def _build_svd_model(retrain: bool = False) -> Tuple[SVDPlusPlus, Dict[int, int], Dict[int, int]]:
    """
    Загружает модель svd++ из pickle, если она уже сохранена,
    иначе обучает на всех имеющихся рейтингах, сохраняет и
    возвращает модель и маппинги raw_id -> внутренний индекс.
    """
    if not retrain and os.path.exists(_SVD_MODEL_PATH):
        with open(_SVD_MODEL_PATH, "rb") as f:
            model, user_index, item_index = pickle.load(f)
        return model, user_index, item_index

    print("Обучаем модель SVD++...")
    data, user_index, item_index = build_training_data_from_dict()
    print(f"Загружено {len(data)} рейтингов от {len(user_index)} пользователей для {len(item_index)} фильмов")

    model = SVDPlusPlus(
        n_factors=20,
        lr=0.01,
        reg=0.02,
        n_epochs=20,
        verbose=True,
    )
    model.fit(data)
    print("Модель обучена!")

    # сохраняем модель и индексы на диск для повторного использования
    with open(_SVD_MODEL_PATH, "wb") as f:
        pickle.dump((model, user_index, item_index), f)

    return model, user_index, item_index


def _svd_recommend(user_id: int, top_n: int = 5, normalized: bool = False) -> List[Tuple[int, float]]:
    """
    Рекомендации на основе SVD++.

    Параметр normalized присутствует ради совместимости с userbased_cf.recommend
    и здесь не используется.
    """
    if user_id not in ratings_dict:
        return []

    model, user_index, item_index = _build_svd_model()

    # Если пользователя нет в обучающем сете (на всякий случай)
    if user_id not in user_index:
        return []

    u_idx = user_index[user_id]

    user_rated_movies = ratings_dict.get(user_id, {})

    predictions: List[Tuple[int, float]] = []

    for raw_movie_id, i_idx in item_index.items():
        # Пропускаем фильмы, которые пользователь уже оценивал
        if raw_movie_id in user_rated_movies:
            continue

        score = model.predict(u_idx, i_idx)
        predictions.append((raw_movie_id, score))

    predictions.sort(key=lambda x: x[1], reverse=True)
    return predictions[:top_n]


def get_recommender(method: str = "userbased") -> RecommenderCallable:
    method = method.lower()

    if method == "userbased":
        return userbased_cf.recommend
    if method == "svd":
        return _svd_recommend

    raise ValueError(f"Unknown recommender method: {method}")


def recommend(
    user_id: int,
    top_n: int = 5,
    normalized: bool = False,
    method: str = "userbased",
) -> List[Tuple[int, float]]:
    """
    Унифицированная точка входа для получения рекомендаций.
    Внутри использует фабрику get_recommender.
    """
    recommender = get_recommender(method)
    return recommender(user_id, top_n, normalized)


def all_top5_predictions(method: str = "userbased") -> Dict[int, List[float]]:
    """
    Возвращает топ-5 предсказаний для всех пользователей.

    method:
        - "userbased" — использует userbased_cf.all_top5_predictions()
        - "svd"       — обучает одну SVD-модель и считает топ-5
                        предсказаний для каждого пользователя
    """
    method = method.lower()

    if method == "userbased":
        return userbased_cf.all_top5_predictions()

    if method == "svd":
        # Обучаем одну общую модель на всех рейтингах
        model, user_index, item_index = _build_svd_model()

        result: Dict[int, List[float]] = {}

        for raw_user_id in ratings_dict.keys():
            # Пользователь может не попасть в обучающую выборку
            if raw_user_id not in user_index:
                continue

            u_idx = user_index[raw_user_id]
            user_rated_movies = ratings_dict.get(raw_user_id, {})

            movie_scores: List[Tuple[int, float]] = []
            for raw_movie_id, i_idx in item_index.items():
                if raw_movie_id in user_rated_movies:
                    continue
                score = model.predict(u_idx, i_idx)
                movie_scores.append((raw_movie_id, score))

            movie_scores.sort(key=lambda x: x[1], reverse=True)

            # Берём только значения прогнозов (как в userbased-версии)
            result[raw_user_id] = [score for _mid, score in movie_scores[:5]]

        return result

    raise NotImplementedError("all_top5_predictions поддерживает только 'userbased' и 'svd'")


