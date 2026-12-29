# Практическая работа 1
Mac arm64, 10 ядер, 16 ГиБ, Docker 29.10.1 (7,75 ГиБ), Compose 5.8.1. Выбран SF1. Начата загрузка образов.
PostgreSQL и Lakekeeper 0.9.3 запущены, миграция успешна. SQL и scripts/run.py подготовлены, ожидают проверки.
Образ Trino ARM64 подтверждён manifest inspect. Загрузка слоя 797 МБ в процессе. Логи запуска start.log, mbstart.log, bi.log игнорируются Git.
Создано lab в Lakekeeper, бакет lakehouse. Metabase запущен, подключение повторить после появления Bronze. Ожидается Trino.
Все 5 контейнеров работают. Gold 57, EXCEPT ALL 0/0. Metabase вопрос 38. Откат проверен по $refs main. Замеры в bench.log и results/bench.csv.
Завершено. Все 16 прогонов сохранены, summary.py проверил число строк. Повторный запуск bi.py открыл вопрос 38. Подготовлен отчет.md. Публикации нет.
