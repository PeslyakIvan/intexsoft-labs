# Задача 22: Валидатор ISBN / инвентарного номера издания

**Студент:** Песляк И. В.

## Постановка задачи
Проверка контрольной суммы / формата ISBN. Тесты валидных и битых номеров. CI + деплой справочной страницы.

## Структура проекта
```text
├── .github/workflows/ci-cd.yml  # Конфигурация пайплайна
├── public/index.html            # Статика для деплоя (GitHub Pages)
├── main.py                      # Логика валидации
├── test_main.py                 # Тесты
├── requirements.txt
└── README.md


https://github.com/PeslyakIvan/intexsoft-labs/actions/runs/46500688263
https://peslyakivan.github.io/intexsoft-labs/