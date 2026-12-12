# Лабораторная работа № 2. Мониторинг и логирование Nextcloud

[Отчёт команды АДМ 1.4 в PDF](АдмКомпСетейЛР2.pdf)

Promtail читает журнал Nextcloud из общего тома и отправляет записи в Loki.
Zabbix опрашивает `status.php` и проверяет флаг `maintenance`.
Grafana показывает журнал событий и последнее состояние режима обслуживания.

## Запуск

Понадобятся Docker Compose v2 и Python 3.9 или новее. Выполняйте команды из папки `lab2`.
Стенд рассчитан на локальную работу. Порты 3000, 3100, 8080 и 8082 должны быть свободны.

1. Скопируйте `.env.example` в `.env` и задайте три разных пароля. Файл `.env` исключён из Git.

   ```sh
   cp .env.example .env
   ```

2. Запустите контейнеры и дождитесь завершения установки [Nextcloud](http://localhost:8080/status.php). Поле `installed` должно стать `true`.

   ```sh
   docker compose up -d
   docker compose ps
   ```

3. При первом запуске установите плагин Zabbix в Grafana.

   ```sh
   docker compose exec grafana grafana cli plugins install alexanderzobnin-zabbix-app 6.13.0
   docker compose restart grafana
   ```

4. Когда [Zabbix](http://localhost:8082) и [Grafana](http://localhost:3000) откроются, запустите настройку.

   ```sh
   python3 setup.py
   ```

   Введите пароль Grafana из `GRAFANA_PASSWORD`, затем пароль учётной записи `Admin` в Zabbix. При чистой установке используется [стандартная учётная запись Zabbix](https://www.zabbix.com/documentation/6.4/en/manual/quickstart/login). Пароль PostgreSQL для этого не подходит.

   Скрипт импортирует [шаблон](template.yml), создаёт хост `nextcloud`, подключает Zabbix и загружает [два дашборда](dashboards/). Повторный запуск перезапишет панели с идентификаторами `nc-state` и `nc-logs`.

5. Создайте пять контрольных записей в журнале.

   ```sh
   docker compose exec -T -u www-data nextcloud php occ log:manage --level=info
   docker compose exec -T -u www-data nextcloud php < check.php
   ```

## Проверка

- [Состояние Nextcloud](http://localhost:3000/d/nc-state/nextcloud) — зелёное `healthy` при выключенном режиме обслуживания и красное `unhealthy` при включённом. Интервал опроса составляет одну минуту.
- [Журнал Nextcloud](http://localhost:3000/d/nc-logs/nextcloud) — таблица с записями Loki. Для поиска контрольных событий в Explore используйте `{job="nextcloud_logs"} |= "lab-check"`.

Для проверки триггера на учебном стенде включите режим обслуживания. Это временно ограничит доступ к Nextcloud.

```sh
docker compose exec -u www-data nextcloud php occ maintenance:mode --on
```

После появления события в Monitoring → Problems выключите режим обслуживания и проверьте возврат к `healthy`.

```sh
docker compose exec -u www-data nextcloud php occ maintenance:mode --off
```

Остановить стенд с сохранением данных можно командой `docker compose stop`.
