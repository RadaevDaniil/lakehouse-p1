# Практическая работа №1 · Lakehouse и TPC-H Q18

Радаев Даниил, вариант 3. Данные генерирует Trino, внешние наборы не нужны.
Запуск из корня проекта в Bash на Mac с Docker Desktop, Compose v2+ и Python 3.10+ без пакетов pip.
Оставьте Docker около 8 ГиБ ОЗУ и запас диска для образов и предыдущих снимков.

```bash
./scripts/start.sh
python3 scripts/run.py
docker compose up -d metabase
python3 scripts/bi.py
docker ps --filter label=com.docker.compose.project=radaev-p1
```

Первый запуск создаёт локальный .env и выполняет bootstrap Lakekeeper с принятием условий использования. Сохраните .env вместе с томами. Не публикуйте его, логи и развёрнутый вывод docker compose config. Порты привязаны к loopback. У Trino и каталога нет аутентификации, стенд предназначен только для локального обучения.

- [Trino](http://localhost:18080) · CLI через `docker compose exec trino trino`.
- [MinIO](http://localhost:19001) · lakeadmin, пароль S3 из .env.
- [Lakekeeper](http://localhost:18181/management/v1/info) · состояние REST-каталога.
- [Metabase](http://localhost:13000) · student@example.org, пароль MB из .env.

Этапы доступны отдельно через `python3 scripts/run.py layers`, `history`, `bench`. Первый заменяет учебные таблицы, второй меняет Silver и откатывает данные, третий заменяет тестовые копии lineitem. SQL с фигурными скобками заполняют скрипты. Идентификаторы снимков в results/history.sql относятся к конкретному запуску. При сбое после UPDATE выполните строку ALTER из этого файла до следующего запуска history.

Результаты находятся в results. При чтении Gold задавайте ORDER BY totalprice DESC, orderdate. Для остановки с сохранением данных выполните `docker compose stop`. Для продолжения — `docker compose start db minio lakekeeper trino metabase`.

Для пересчёта средних по CSV выполните `python3 scripts/summary.py`. См. [отчёт](отчет.md) и [результаты](results/).
