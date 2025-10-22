# Kyiv Energy Monitor для Home Assistant

Интеграция для мониторинга графиков отключений электроэнергии в Киеве.

## Возможности

- Мониторинг текущего статуса электроснабжения
- Отслеживание графика отключений по группам
- Информация о следующем планируемом отключении
- Автоматическое обновление данных каждые 5 минут

## Установка

### Вариант 1: HACS (рекомендуется)

1. Откройте HACS в Home Assistant
2. Перейдите в "Integrations"
3. Нажмите на три точки в правом верхнем углу
4. Выберите "Custom repositories"
5. Добавьте URL этого репозитория
6. Найдите "Kyiv Energy Monitor" и установите

### Вариант 2: Ручная установка

1. Скопируйте папку `custom_components/kyiv_energy` в папку `custom_components` вашей установки Home Assistant
2. Перезапустите Home Assistant

## Настройка

1. Перейдите в Настройки → Устройства и службы
2. Нажмите "+ Добавить интеграцию"
3. Найдите "Kyiv Energy Monitor"
4. Введите номер вашей группы отключений (1-6)
5. Нажмите "Отправить"

## Сенсоры

Интеграция создает следующие сенсоры:

- **Power Status** - текущий статус электроснабжения (on/off)
- **Current Outage Group** - номер вашей группы отключений
- **Next Outage** - время следующего планового отключения
- **Last Update** - время последнего обновления данных

## Использование в автоматизациях

```yaml
automation:
  - alias: "Уведомление о отключении электричества"
    trigger:
      - platform: state
        entity_id: sensor.kyiv_energy_power_status
        to: "off"
    action:
      - service: notify.mobile_app
        data:
          title: "Отключение электричества"
          message: "Электричество отключено в вашей группе"
```

## Важные замечания

⚠️ **ВНИМАНИЕ**: Эта интеграция находится в стадии разработки.

### Требуется доработка парсера

Файл `coordinator.py` содержит заглушку для парсинга HTML страницы. Вам необходимо:

1. Открыть сайт https://kyiv.energy-ua.info/grafik/Київ в браузере
2. Изучить структуру HTML страницы (F12 → Inspector)
3. Обновить метод `_parse_schedule()` в файле `custom_components/kyiv_energy/coordinator.py`
4. Добавить логику парсинга для:
   - Определения текущей активной группы отключений
   - Извлечения расписания отключений
   - Определения текущего статуса (есть свет/нет света)
   - Расчета времени следующего отключения

### Пример парсинга (нужно адаптировать под реальную структуру)

```python
def _parse_schedule(self, html: str) -> dict[str, Any]:
    """Parse the HTML schedule page."""
    soup = BeautifulSoup(html, "html.parser")

    # Найти таблицу с расписанием
    schedule_table = soup.find("table", class_="schedule-class")

    # Найти текущую группу
    current_group_elem = soup.find("div", class_="current-group")
    current_group = current_group_elem.text if current_group_elem else "unknown"

    # Парсинг расписания
    schedule = {}
    if schedule_table:
        rows = schedule_table.find_all("tr")
        for row in rows:
            # Обработка строк таблицы
            pass

    # И так далее...
```

## Источник данных

Данные получаются с сайта: https://kyiv.energy-ua.info/grafik/Київ

## Поддержка

Если у вас возникли проблемы или вопросы, создайте issue в репозитории.

## Лицензия

MIT License
