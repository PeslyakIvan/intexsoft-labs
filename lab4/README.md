# Задача 22: Расчёт BMI

**Студент:** Песляк И. В.

## Постановка

Реализовать функции:

- `bmi(weight_kg, height_m)` — индекс массы тела
- `bmi_category(weight_kg, height_m)` — категория: underweight < 18.5; normal < 25; overweight < 30; иначе obesity

Некорректные вес/рост ≤ 0 — `ValueError`.

## Red–Green–Refactor

**Функция `bmi`:**

**Red:** написал тест `test_bmi_normal_value`, реализация возвращала `0.0` — тест падал
**Green:** добавил формулу `weight_kg / height_m ** 2` — тест стал зеленым
**Refactor:** вынес проверки `weight_kg <= 0` и `height_m <= 0` в начало функции, добавил тесты на ошибки

**Граничный тест (`test_category_boundary_normal_to_overweight`):**

**Red:** тест `assert bmi_category(76.56, 1.75) == "overweight"` падал с
   `AssertionError: assert 'normal' == 'overweight'`, потому что
   `76.56 / 1.75² ≈ 24.999` — чуть меньше 25, функция вернула `"normal"`
**Green:** исправил входное значение на `76.57` (`76.57 / 1.75² ≈ 25.002` > 25),
   тест стал зеленым

## Запуск BDD
```bash
pytest features/ -v
```

## Запуск юнит-тестов

```bash
pip install pytest pytest-bdd
pytest test_main.py -v
