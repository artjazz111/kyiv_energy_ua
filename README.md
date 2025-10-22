[![SWUbanner](https://raw.githubusercontent.com/vshymanskyy/StandWithUkraine/main/banner-direct-single.svg)](https://stand-with-ukraine.pp.ua/)

# ⚡️ Home Assistant Kyiv PowerOff

Интеграция для мониторинга графиков отключений электроэнергии в Киеве на основе данных с [EnergyUA][energyua].

Эта интеграция для [Home Assistant][home-assistant] предоставляет информацию о плановых отключениях электроэнергии в Киеве: календарь плановых отключений, сенсоры времени следующего включения и отключения электричества.

**💡 Примечание:** Этот проект не связан с [EnergyUA][energyua] или энергопоставщиками. Интеграция разработана независимо. Предоставляемые данные могут быть неточными или вводящими в заблуждение, следуйте официальным каналам для получения надежной информации.

> Эта интеграция основана на [ha-lviv-poweroff](https://github.com/tsdaemon/ha-lviv-poweroff) от [tsdaemon](https://github.com/tsdaemon) и адаптирована для Киева.

## Возможности

- 📊 **Сенсоры статуса электроэнергии**
  - Текущий статус электроснабжения (Power ON/OFF)
  - Время следующего отключения
  - Время следующего включения

- 📅 **Календарь отключений**
  - Визуализация графика отключений
  - Интеграция с календарем Home Assistant

- 🔄 **Автоматическое обновление**
  - Данные обновляются каждые 10 минут
  - Поддержка всех 6 очередей отключений (групп 1.1-6.2)

## Установка

### Вариант 1: HACS (рекомендуется)

1. Откройте HACS в Home Assistant
2. Перейдите в **Integrations** → **...** (три точки) → **Custom repositories**
3. Добавьте URL этого репозитория: `https://github.com/artjazz111/kyiv_energy_ua`
4. Выберите **Integration** в качестве категории
5. Найдите **Kyiv Power Offline** и установите

### Вариант 2: Ручная установка

1. Скопируйте папку `custom_components/kyiv_poweroff` в папку `custom_components` вашей установки Home Assistant
2. Перезапустите Home Assistant

## Настройка

1. Перейдите в **Настройки** → **Устройства и службы**
2. Нажмите **+ Добавить интеграцию**
3. Найдите **Kyiv Power Offline**
4. Выберите вашу группу отключений (1.1, 1.2, 2.1, 2.2, 3.1, 3.2, 4.1, 4.2, 5.1, 5.2, 6.1, 6.2)

### Как узнать свою группу?

Посетите сайт [EnergyUA для Киева][energyua] и введите ваш адрес в поле поиска. Сайт покажет вашу группу отключений.

## Использование

### Сенсоры

После настройки интеграция создаст следующие сенсоры:

- **Power state** (`sensor.kyiv_poweroff_[группа]_electricity`) - текущий статус электричества
- **Next power off** (`sensor.kyiv_poweroff_[группа]_next_poweroff`) - время следующего отключения
- **Next power on** (`sensor.kyiv_poweroff_[группа]_next_poweron`) - время следующего включения

### Календарь

Календарь отображает все запланированные отключения. Добавьте его на панель управления через [Calendar card][calendar-card].

### Автоматизации

Пример автоматизации для уведомления о скором отключении:

```yaml
automation:
  - alias: "Уведомление за 30 минут до отключения"
    trigger:
      - platform: template
        value_template: >
          {{ (as_timestamp(states('sensor.kyiv_poweroff_1_1_next_poweroff')) -
             as_timestamp(now())) < 1800 }}
    action:
      - service: notify.mobile_app
        data:
          title: "Внимание!"
          message: "Отключение электричества через 30 минут"
```

Пример включения устройств при появлении электричества:

```yaml
automation:
  - alias: "Включить свет при появлении электричества"
    trigger:
      - platform: state
        entity_id: sensor.kyiv_poweroff_1_1_electricity
        from: "Power OFF"
        to: "Power ON"
    action:
      - service: light.turn_on
        target:
          entity_id: light.living_room
```

## Источник данных

Данные получаются с сайта: https://kyiv.energy-ua.info/

## Технические детали

- **Интервал обновления**: 10 минут (600 секунд)
- **Поддерживаемые группы**: 1.1, 1.2, 2.1, 2.2, 3.1, 3.2, 4.1, 4.2, 5.1, 5.2, 6.1, 6.2 (всего 12 групп в 6 очередях)
- **Метод парсинга**: BeautifulSoup (HTML scraping)
- **Требования**: beautifulsoup4>=4.12.0

## Поддержка

Если у вас возникли проблемы или вопросы:
1. Проверьте, что вы выбрали правильную группу отключений
2. Убедитесь, что сайт kyiv.energy-ua.info доступен
3. Проверьте логи Home Assistant на наличие ошибок
4. Создайте issue в репозитории

## Благодарности

- Оригинальная интеграция для Львова: [ha-lviv-poweroff](https://github.com/tsdaemon/ha-lviv-poweroff) by [@tsdaemon](https://github.com/tsdaemon)
- Вдохновлено проектом [ha-yasno-outages](https://github.com/denysdovhan/ha-yasno-outages) by [@denysdovhan](https://github.com/denysdovhan)
- Данные предоставлены [EnergyUA][energyua]

## Лицензия

MIT License

---

**Слава Україні!** 🇺🇦

<!-- References -->
[energyua]: https://kyiv.energy-ua.info/
[home-assistant]: https://www.home-assistant.io/
[calendar-card]: https://www.home-assistant.io/dashboards/calendar/
