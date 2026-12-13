# Лабораторная работа № 3. Ansible и Caddy

Вариант А. Локальная фотогалерея «Атлас - Семь чудес света».

[Отчёт в PDF](lab3.pdf) · [Отчёт в Word](lab3.docx)

## Запуск на macOS с Apple Silicon

Для работы нужны Homebrew, Ansible с коллекцией community.general и Python 3.15 по пути `/opt/homebrew/bin/python3.15`. Если Caddy отсутствует, роль установит его через Homebrew.

Откройте Терминал в папке `lab3` и выполните команды по порядку.

```bash
export PATH="/opt/homebrew/bin:$PATH"
ansible my_servers -m ping
ansible-playbook file_operations.yml
bash Start.command
```

Первый плейбук создаёт, читает, изменяет и удаляет временный файл. Сценарий запускает второй плейбук, который размещает галерею и применяет конфигурацию Caddy.

Откройте [галерею](http://localhost:8085/) на том же компьютере. Для проверки HTTPS и заголовка `X-Lab-Task: 2a` используйте локальный сертификат Caddy.

```bash
curl -fsSI --cacert ../../work/wonders/data/caddy/pki/authorities/local/root.crt https://localhost:8443/
```
