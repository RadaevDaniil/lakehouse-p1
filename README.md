# Практическая работа №1 · Lakehouse и TPC-H Q18

Радаев Даниил, вариант 3. Данные генерирует Trino, внешние наборы не нужны.

## Масштаб и результат

На всех слоях используется SF1. На Mac с 16 ГиБ памяти Docker выделено 7,75 ГиБ. При таком объёме можно одновременно запустить пять сервисов, обработать 6 001 215 позиций и сравнить четыре полные копии Bronze без увеличения ресурсов. Из 1 500 000 заказов только 57 прошли условие SUM(quantity) > 300. Все они попали в Gold.

[Отчёт по форме преподавателя](отчет.md) · [Q18 на полном Bronze](results/q18_bench.csv) · [Проверка Gold](results/check.csv)

[Снимки работающих сервисов](screenshots/)

## Проверка готовых результатов

Для просмотра отчёта и графиков достаточно GitHub. Команда `python3 scripts/summary.py` пересчитывает средние из сохранённых CSV без Docker и без новых измерений. Для обновления графиков из тех же CSV можно выполнить `python3 scripts/charts.py` с установленным Matplotlib (проверено на 3.11.2).

## Запуск

Запуск из корня проекта в Bash на Mac с Docker Desktop, Compose v2+ и Python 3.10+ без пакетов pip.
Для полного воспроизведения запустите команды ниже один раз. Они перезапишут локальные результаты. Если стенд уже создан, для запуска сервисов без повторных измерений достаточно `./scripts/start.sh` и `docker compose up -d --no-recreate metabase`. Параметр `--no-recreate` сохраняет имеющиеся контейнеры, поэтому новые настройки Compose к ним автоматически не применяются.

Оставьте Docker около 8 ГиБ ОЗУ и запас диска для образов и предыдущих снимков.

```bash
./scripts/start.sh
python3 scripts/run.py
python3 scripts/q18_bench.py
python3 scripts/summary.py
docker compose up -d --no-recreate metabase
python3 scripts/bi.py
docker ps --filter label=com.docker.compose.project=radaev-p1
```

Первый запуск создаёт локальный .env и выполняет bootstrap Lakekeeper с принятием условий использования. Сохраните .env вместе с томами. Не публикуйте его, логи и развёрнутый вывод docker compose config. Порты привязаны к loopback. У Trino и каталога нет аутентификации, стенд предназначен только для локального обучения.

- [Trino](http://localhost:18080) · CLI через `docker compose exec trino trino`.
- MinIO · S3 API на `127.0.0.1:19000`. В этой сборке веб-консоль на 19001 не отвечает. Для просмотра объектов используйте `docker compose exec -T minio mc ls --recursive local/lakehouse`.
- [Lakekeeper](http://localhost:18181/management/v1/info) · состояние REST-каталога.
- [Metabase](http://localhost:13000) · student@example.org, пароль MB из .env.

Этапы доступны отдельно через `python3 scripts/run.py layers`, `history`, `bench`. Первый заменяет учебные таблицы, второй меняет Silver и откатывает данные, третий заменяет тестовые копии lineitem. SQL с фигурными скобками заполняют скрипты. Идентификаторы снимков в results/history.sql относятся к конкретному запуску. При сбое после UPDATE выполните строку ALTER из этого файла до следующего запуска history.

Результаты находятся в results. При чтении Gold задавайте ORDER BY totalprice DESC, orderdate. Для остановки с сохранением данных выполните `docker compose stop`. Для продолжения — `docker compose start db minio lakekeeper trino metabase`.

[Все результаты](results/) · [Графики Q18](charts/q18_bench.png) · [Графики lineitem](charts/bench.png)


Скрипт q18_bench.py создаёт схемы ice.bronze_parquet_gzip, ice.bronze_parquet_zstd, ice.bronze_orc_gzip и ice.bronze_orc_zstd. Он заменяет только тестовые таблицы в этих схемах. Время Q18 на генераторе сохраняется в results/q18_source.csv. Для каждой конфигурации выполняются прогрев и три измерения с проверкой против исходного Q18.

После запуска bi.py откройте напечатанные ссылки. В Metabase доступны вопрос «Bronze — позиции по статусу» и дашборд «Gold · TPC-H Q18» с диаграммой и таблицей. Адреса localhost работают на машине со стендом.
