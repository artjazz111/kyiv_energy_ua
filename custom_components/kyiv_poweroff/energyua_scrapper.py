"""Provides classes for scraping power off periods from the Energy UA website.

Note: Kyiv website uses a different URL format compared to Lviv:
- Path: /cherga/ instead of /grupa/
- Group format: "2-1" instead of "2.1" (dash instead of dot)
Example: https://kyiv.energy-ua.info/cherga/6-1 for group 6.1
"""

import re

import aiohttp
from bs4 import BeautifulSoup

from .const import PowerOffGroup
from .entities import PowerOffPeriod

URL = "https://kyiv.energy-ua.info/cherga/{}"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

class EnergyUaScrapper:
    """Class for scraping power off periods from the Energy UA website."""

    def __init__(self, group: PowerOffGroup) -> None:
        """Initialize the EnergyUaScrapper object."""
        self.group = group
        # Convert group format from "2.1" to "2-1" for Kyiv URL
        self.group_url = str(group).replace(".", "-")

    async def validate(self) -> bool:
        async with (
            aiohttp.ClientSession(headers={"User-Agent": USER_AGENT}) as session,
            session.get(URL.format(self.group_url)) as response,
        ):
            return response.status == 200

    @staticmethod
    def merge_periods(periods: list[PowerOffPeriod]) -> list[PowerOffPeriod]:
        if not periods:
            return []

        periods.sort(key=lambda x: x.start)

        merged_periods = [periods[0]]
        for current in periods[1:]:
            last = merged_periods[-1]
            if current.start <= last.end:  # Overlapping or contiguous periods
                last.end = max(last.end, current.end)
                continue
            merged_periods.append(current)

        return merged_periods

    async def get_power_off_periods(self) -> list[PowerOffPeriod]:
        async with (
            aiohttp.ClientSession(headers={"User-Agent": USER_AGENT}) as session,
            session.get(URL.format(self.group_url)) as response,
        ):
            content = await response.text()
            soup = BeautifulSoup(content, "html.parser")
            results = []

            # Find all scale_hours blocks
            scale_hours = soup.find_all("div", class_="scale_hours")

            # Try to find blocks by looking for date/day markers
            today_idx = -1
            tomorrow_idx = -1

            # Search for "Сьогодні" (today) and "Завтра" (tomorrow) markers
            page_text = soup.get_text()

            # Method 1: Find by text markers near scale_hours blocks
            for idx, block in enumerate(scale_hours):
                # Get text before this block
                prev_text = ""
                prev_sibling = block.find_previous_sibling()
                if prev_sibling:
                    prev_text = prev_sibling.get_text().lower()

                parent_text = ""
                if block.parent:
                    parent_text = block.parent.get_text().lower()

                combined_text = prev_text + " " + parent_text

                if "сьогодні" in combined_text or "today" in combined_text:
                    today_idx = idx
                elif "завтра" in combined_text or "tomorrow" in combined_text:
                    tomorrow_idx = idx

            # Method 2: If markers not found, use simple logic:
            # - If only 1 block: it's today
            # - If 2 blocks: first is today, second is tomorrow
            # - If 3+ blocks: take last 2 (second-to-last is today, last is tomorrow)
            if today_idx == -1 and tomorrow_idx == -1:
                if len(scale_hours) == 1:
                    today_idx = 0
                elif len(scale_hours) == 2:
                    today_idx = 0
                    tomorrow_idx = 1
                elif len(scale_hours) >= 3:
                    # Likely has old data, take last 2 blocks
                    today_idx = len(scale_hours) - 2
                    tomorrow_idx = len(scale_hours) - 1

            # Parse today's schedule
            if today_idx >= 0 and today_idx < len(scale_hours):
                scale_hours_el = scale_hours[today_idx].find_all("div", class_="scale_hours_el")
                for item in scale_hours_el:
                    if item.find("span", class_="hour_active"):
                        start, end = self._parse_item(item)
                        results.append(PowerOffPeriod(start, end, today=True))
                results = self.merge_periods(results)

            # Parse tomorrow's schedule
            if tomorrow_idx >= 0 and tomorrow_idx < len(scale_hours):
                tomorrow_results = []
                scale_hours_el_tomorrow = scale_hours[tomorrow_idx].find_all("div", class_="scale_hours_el")
                for item in scale_hours_el_tomorrow:
                    if item.find("span", class_="hour_active"):
                        start, end = self._parse_item(item)
                        tomorrow_results.append(PowerOffPeriod(start, end, today=False))
                results += self.merge_periods(tomorrow_results)

            return results

    def _parse_item(self, item: BeautifulSoup) -> tuple[int, int]:
        start_hour = item.find("i", class_="hour_info_from")
        end_hour = item.find("i", class_="hour_info_to")
        if start_hour and end_hour:
            return int(start_hour.text.split(':')[0]), int(end_hour.text.split(':')[0])
        raise ValueError(f"Time period not found in the input string: {item.text}")
