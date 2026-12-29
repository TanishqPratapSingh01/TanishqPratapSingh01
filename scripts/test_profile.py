from datetime import date, datetime, timedelta, timezone
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from generate import calendar, graphics, publish, streaks


class ProfileTests(unittest.TestCase):
    def test_streaks_use_dates_not_contribution_volume(self):
        self.assertEqual(streaks([0] * 365), (0, 0))
        self.assertEqual(streaks([2, 6, 4, 0, 1, 3]), (2, 3))
        self.assertEqual(streaks([1, 2, 0]), (2, 2))
        self.assertEqual(streaks([1, 2, 0, 0]), (0, 2))

    def test_one_building_per_date_including_leap_day(self):
        today = date(2024, 3, 3)
        counts = [0] * 363 + [1000, 1]
        images = graphics(counts, today)
        self.assertEqual(set(images), {
            "header.svg", "terrain.svg", "activity.svg", "link-portfolio.svg",
            "link-linkedin.svg", "link-email.svg", "link-leetcode.svg",
            "link-repositories.svg", "dakpay.svg", "springforge.svg",
            "interviewiq.svg", "buddy.svg",
        })
        for svg in images.values():
            self.assertNotIn("<script", svg)
            self.assertNotIn("href=", svg)
        city = ET.fromstring(images["terrain.svg"])
        titles = [node.text for node in city.findall(".//{*}title")]
        self.assertIn("Contributions 1001, Active days 2, Current streak 2, Best streak 2", titles[0])
        expected = [f"{today - timedelta(days=364-i)} · {n}" for i, n in enumerate(counts)]
        self.assertEqual(sorted(titles[1:]), expected)
        self.assertEqual(images, graphics(counts, today))

    @patch("generate.api")
    def test_missing_days_do_not_overwrite_the_calendar(self, api):
        api.return_value = {"data": {"user": {"contributionsCollection": {
            "contributionCalendar": {"weeks": []}
        }}}}
        with self.assertRaises(KeyError):
            calendar("example", datetime(2026, 1, 1, tzinfo=timezone.utc))

    @patch.dict("os.environ", {"GITHUB_REPOSITORY": "example/example"})
    @patch("generate.api")
    def test_unchanged_graphics_skip_commit(self, api):
        api.side_effect = [{"object": {"sha": "parent"}}, {"tree": {"sha": "a"}}, {"sha": "a"}]
        publish({"header.svg": "<svg/>"})
        self.assertEqual(api.call_count, 3)
        self.assertTrue(api.call_args.args[0].endswith("/git/trees"))
