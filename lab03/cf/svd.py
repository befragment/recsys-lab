import numpy as np
from typing import Dict, List, Sequence, Tuple

# Для обратной совместимости импортируем ratings
from data.ratings import ratings as ratings_dict



class SVDPlusPlus:
    """
    Поддерживает явные рейтинги и неявный отклик (y-факторы).

    Формула предсказания:
        r̂_{ui} = μ + b_u + b_i + q_i^T (p_u + |N(u)|^{-1/2} * Σ_{j ∈ N(u)} y_j)

    где:
        μ      — глобальное среднее,
        b_u    — сдвиг пользователя,
        b_i    — сдвиг объекта,
        p_u    — вектор пользователя,
        q_i    — вектор объекта,
        y_j    — вектор объекта для неявного отклика,
        N(u)   — множество объектов, с которыми взаимодействовал пользователь u.
    """

    def __init__(
        self,
        n_factors: int = 20,
        lr: float = 0.01,
        reg: float = 0.02,
        n_epochs: int = 20,
        init_std: float = 0.1,
        verbose: bool = True,
    ) -> None:
        self.n_factors = n_factors
        self.lr = lr
        self.reg = reg
        self.n_epochs = n_epochs
        self.init_std = init_std
        self.verbose = verbose

        # Инициализируются в fit
        self.mu: float = 0.0
        self.bu: np.ndarray = np.array([])
        self.bi: np.ndarray = np.array([])
        self.P: np.ndarray = np.array([])
        self.Q: np.ndarray = np.array([])
        self.Y: np.ndarray = np.array([])
        self.n_users: int = 0
        self.n_items: int = 0

    def _init_params(self, ratings: Sequence[Tuple[int, int, float]]) -> None:
        users = {u for u, _, _ in ratings}
        items = {i for _, i, _ in ratings}

        self.n_users = max(users) + 1
        self.n_items = max(items) + 1

        # Глобальное среднее
        self.mu = np.mean([r for _, _, r in ratings])

        # Инициализация сдвигов нулями
        self.bu = np.zeros(self.n_users)
        self.bi = np.zeros(self.n_items)

        # Инициализация латентных факторов нормальным распределением
        self.P = np.random.normal(0, self.init_std, (self.n_users, self.n_factors))
        self.Q = np.random.normal(0, self.init_std, (self.n_items, self.n_factors))
        self.Y = np.random.normal(0, self.init_std, (self.n_items, self.n_factors))

    def fit(self, ratings: Sequence[Tuple[int, int, float]]) -> None:
        """
        Обучение модели SVD++.

        ratings: последовательность кортежей (user_id, item_id, rating)
        user_id и item_id должны быть int от 0 до n_users-1 / n_items-1.
        """
        if not ratings:
            return

        # Инициализация параметров
        self._init_params(ratings)

        # Для быстрого доступа: N(u) — множество объектов, с которыми взаимодействовал u
        user_items: Dict[int, List[int]] = {}
        for u, i, _ in ratings:
            user_items.setdefault(u, []).append(i)

        # Конвертируем ratings в список для shuffle
        ratings_list = list(ratings)

        for epoch in range(self.n_epochs):
            np.random.shuffle(ratings_list)
            total_loss = 0.0

            for u, i, r in ratings_list:
                Nu = user_items.get(u, [])
                sqrt_Nu = np.sqrt(len(Nu)) if Nu else 1.0

                # Сумма y_j по всем j ∈ N(u) - векторная операция
                if Nu:
                    sum_y = np.sum(self.Y[Nu], axis=0)
                else:
                    sum_y = np.zeros(self.n_factors)

                # user factor: p_u + |N(u)|^{-1/2} * Σ y_j
                pu = self.P[u]
                qi = self.Q[i]
                user_factor = pu + sum_y / sqrt_Nu

                # Предсказание - скалярное произведение
                pred = self.mu + self.bu[u] + self.bi[i] + np.dot(qi, user_factor)
                err = r - pred

                total_loss += err * err

                # Обновление сдвигов
                self.bu[u] += self.lr * (err - self.reg * self.bu[u])
                self.bi[i] += self.lr * (err - self.reg * self.bi[i])

                # Сохраняем qi до обновления для последующих вычислений
                qi_old = qi.copy()

                # Обновление факторов - векторные операции
                self.Q[i] += self.lr * (err * user_factor - self.reg * qi)
                self.P[u] += self.lr * (err * qi_old - self.reg * pu)

                # Обновление y_j для всех j ∈ N(u)
                if Nu:
                    self.Y[Nu] += self.lr * (
                        err * qi_old / sqrt_Nu - self.reg * self.Y[Nu]
                    )

            rmse = np.sqrt(total_loss / len(ratings_list))
            if self.verbose:
                print(f"SVD++ Epoch {epoch + 1}/{self.n_epochs}, RMSE={rmse:.4f}")

    def predict(self, u: int, i: int) -> float:
        """
        Возвращает предсказанный рейтинг пользователя u для объекта i.
        """
        if (
            u < 0
            or u >= self.n_users
            or i < 0
            or i >= self.n_items
            or self.P.size == 0
            or self.Q.size == 0
        ):
            # На всякий случай — если индексы вне диапазона или модель не обучена
            return self.mu

        # При предсказании без контекста неявного отклика берём только p_u
        pu = self.P[u]
        qi = self.Q[i]

        # Скалярное произведение через numpy
        return self.mu + self.bu[u] + self.bi[i] + np.dot(pu, qi)


def build_training_data_from_dict(
    ratings: Dict[int, Dict[int, float]] = None,
) -> Tuple[List[Tuple[int, int, float]], Dict[int, int], Dict[int, int]]:
    """
    Преобразует словарь рейтингов в формат для обучения SVD.

    Args:
        ratings: Словарь {user_id: {movie_id: rating}}
                 Если None, использует данные из data.ratings

    Returns:
        data: Список кортежей (user_idx, item_idx, rating)
              где user_idx и item_idx начинаются с 0
        user_index: Словарь {raw_user_id: user_idx}
        item_index: Словарь {raw_movie_id: item_idx}
    """
    if ratings is None:
        ratings = ratings_dict

    # Собираем уникальных пользователей и фильмы
    user_ids = sorted(ratings.keys())
    movie_ids = set()
    for user_movies in ratings.values():
        movie_ids.update(user_movies.keys())
    movie_ids = sorted(movie_ids)

    # Создаем маппинги raw_id -> internal_index
    user_index = {uid: idx for idx, uid in enumerate(user_ids)}
    item_index = {mid: idx for idx, mid in enumerate(movie_ids)}

    # Формируем список кортежей (user_idx, item_idx, rating)
    data: List[Tuple[int, int, float]] = []
    for raw_user_id, user_movies in ratings.items():
        user_idx = user_index[raw_user_id]
        for raw_movie_id, rating in user_movies.items():
            item_idx = item_index[raw_movie_id]
            data.append((user_idx, item_idx, rating))

    return data, user_index, item_index
