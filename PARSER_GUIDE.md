# Руководство по доработке парсера

## Что нужно сделать

Сайт https://kyiv.energy-ua.info/grafik/Київ блокирует автоматические запросы, поэтому вам нужно вручную изучить структуру страницы и обновить код парсера.

## Шаги для доработки

### 1. Изучите структуру страницы

1. Откройте https://kyiv.energy-ua.info/grafik/Київ в браузере
2. Нажмите F12 для открытия инструментов разработчика
3. Перейдите на вкладку "Inspector" или "Elements"
4. Изучите HTML структуру страницы

### 2. Найдите нужные элементы

Определите, где на странице находятся:

- **Текущая активная группа отключений**
  - Какой HTML элемент содержит эту информацию?
  - Какие классы или ID у этого элемента?

- **Таблица с расписанием**
  - Как организована таблица?
  - Какие классы у таблицы и её строк?
  - Как обозначены часы и группы?

- **Статус электроснабжения**
  - Есть ли индикатор текущего статуса?
  - Как он обозначен в HTML?

### 3. Обновите файл coordinator.py

Откройте файл `custom_components/kyiv_energy/coordinator.py` и найдите метод `_parse_schedule()`.

#### Текущий код (заглушка):

```python
def _parse_schedule(self, html: str) -> dict[str, Any]:
    """Parse the HTML schedule page."""
    soup = BeautifulSoup(html, "html.parser")

    data = {
        "group": self.group,
        "status": "unknown",
        "current_outage": False,
        "next_outage": None,
        "schedule": {},
        "last_update": datetime.now().isoformat(),
    }

    try:
        # TODO: Parse the actual HTML structure of the website
        _LOGGER.debug("Parsed HTML length: %d", len(html))
    except Exception as err:
        _LOGGER.error("Error parsing schedule: %s", err)

    return data
```

#### Пример того, как может выглядеть доработанный код:

```python
def _parse_schedule(self, html: str) -> dict[str, Any]:
    """Parse the HTML schedule page."""
    soup = BeautifulSoup(html, "html.parser")

    data = {
        "group": self.group,
        "status": "unknown",
        "current_outage": False,
        "next_outage": None,
        "schedule": {},
        "last_update": datetime.now().isoformat(),
    }

    try:
        # Пример 1: Найти текущую группу отключений
        current_group_elem = soup.find("div", {"class": "current-group"})
        if current_group_elem:
            data["current_group"] = current_group_elem.text.strip()

        # Пример 2: Найти таблицу с расписанием
        schedule_table = soup.find("table", {"class": "schedule-table"})
        if schedule_table:
            # Получить строки таблицы
            rows = schedule_table.find_all("tr")

            # Пропустить заголовок
            for row in rows[1:]:
                cols = row.find_all("td")
                if len(cols) >= 2:
                    time = cols[0].text.strip()
                    group = cols[1].text.strip()
                    data["schedule"][time] = group

        # Пример 3: Определить текущий статус
        # Найти текущий час и проверить, есть ли отключение
        current_hour = datetime.now().hour
        if str(current_hour) in data["schedule"]:
            outage_group = data["schedule"][str(current_hour)]
            if outage_group == self.group:
                data["current_outage"] = True
                data["status"] = "off"
            else:
                data["status"] = "on"

        # Пример 4: Найти следующее отключение
        for hour in range(current_hour + 1, 24):
            if str(hour) in data["schedule"]:
                if data["schedule"][str(hour)] == self.group:
                    data["next_outage"] = f"{hour:02d}:00"
                    break

    except Exception as err:
        _LOGGER.error("Error parsing schedule: %s", err)

    return data
```

### 4. Возможные варианты структуры данных на сайте

Сайт может использовать один из следующих форматов:

#### Вариант A: Таблица с часами и группами

```html
<table class="schedule">
  <tr>
    <th>Час</th>
    <th>Група</th>
  </tr>
  <tr>
    <td>00:00-01:00</td>
    <td>Група 1</td>
  </tr>
  ...
</table>
```

#### Вариант B: JSON в JavaScript

Некоторые сайты встраивают данные в JavaScript:

```html
<script>
  var schedule = {
    "group1": ["00:00", "03:00", "06:00"],
    "group2": ["01:00", "04:00", "07:00"],
    ...
  };
</script>
```

В этом случае используйте регулярные выражения для извлечения JSON:

```python
import re
import json

# Найти JSON в script теге
script_pattern = r'var schedule = ({.*?});'
match = re.search(script_pattern, html, re.DOTALL)
if match:
    schedule_json = json.loads(match.group(1))
```

#### Вариант C: API endpoint

Возможно, сайт использует API для загрузки данных. Проверьте вкладку "Network" в инструментах разработчика:

1. Обновите страницу
2. Найдите запросы типа XHR или Fetch
3. Посмотрите, какие API endpoints используются
4. Если найдете API, обновите URL в `const.py`

### 5. Тестирование

После обновления парсера:

1. Перезапустите Home Assistant
2. Проверьте логи на наличие ошибок:
   ```
   tail -f /config/home-assistant.log | grep kyiv_energy
   ```
3. Проверьте, что сенсоры обновляются корректно
4. Убедитесь, что данные соответствуют информации на сайте

### 6. Дополнительные советы

- Используйте `_LOGGER.debug()` для отладки
- Добавьте обработку ошибок для каждого парсинга
- Учитывайте, что структура сайта может измениться
- Рассмотрите возможность кеширования данных

## Нужна помощь?

Если у вас возникли сложности:

1. Сделайте скриншот HTML структуры страницы
2. Скопируйте фрагмент HTML кода с таблицей расписания
3. Создайте issue в репозитории с этой информацией
4. Я помогу адаптировать парсер под конкретную структуру
