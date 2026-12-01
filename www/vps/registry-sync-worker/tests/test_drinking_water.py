import unittest
from pathlib import Path

import httpx
from db_support import DatabaseCase
from drinking_water import (
    import_ewr_drinking_water,
    parse_ewr_analysis,
    parse_ewr_waterworks,
)

FIXTURES = Path(__file__).with_name("fixtures") / "drinking_water"
PAGE_URL = "https://www.ewr-netz.de/unternehmen/ueber-uns/standorte/wasserwerk/"
PAGE = (FIXTURES / "ewr-wasserwerk.html").read_bytes()
PDF = (FIXTURES / "Kundenanalyse_Worms_Stand_2026-04-09.pdf").read_bytes()


class EwrPageTests(unittest.TestCase):
    def test_traffic_light_hardness_and_current_analysis(self):
        status = parse_ewr_waterworks(PAGE, PAGE_URL)
        self.assertEqual((status["level"], status["label"]), ("green", "GRÜN"))
        self.assertEqual(status["hardness"][0]["range"], "hart")
        self.assertEqual(status["hardness"][0]["total_hardness_dh"], 17.6)
        self.assertEqual(status["analysis"]["published_on"], "2026-04-09")
        self.assertTrue(status["analysis"]["url"].startswith("https://www.ewr-netz.de/fileadmin/"))
        self.assertNotIn("Ibersheim", status["analysis"]["url"])

    def test_other_levels_are_recognised(self):
        for label, level in (("GELB", "yellow"), ("ROT", "red")):
            page = PAGE.replace("<strong>GRÜN</strong>".encode(), f"<strong>{label}</strong>".encode())
            self.assertEqual(parse_ewr_waterworks(page, PAGE_URL)["level"], level)

    def test_missing_traffic_light_fails(self):
        with self.assertRaises(ValueError):
            parse_ewr_waterworks(PAGE.replace("<strong>GRÜN</strong>".encode(), b""), PAGE_URL)


class EwrAnalysisTests(unittest.TestCase):
    def test_parameters_units_and_detection_limits(self):
        sampled, rows = parse_ewr_analysis(PDF)
        self.assertEqual(sampled, "2026-02")
        by_id = {row["id"]: row for row in rows}
        self.assertGreaterEqual(len(rows), 50)
        self.assertEqual(by_id["10160"]["value"], 7.46)
        self.assertEqual(by_id["10210"]["unit"], "µS/cm")
        self.assertEqual(by_id["10210"]["value"], 624)
        self.assertTrue(by_id["12070"]["below_detection_limit"])
        self.assertEqual(by_id["12070"]["limit"], "50")
        self.assertEqual(by_id["12183"]["limit"], "10")
        self.assertEqual(by_id["14121"]["secondary"], {"unit": "mmol/l", "value": 3.15})
        self.assertEqual(by_id["14219"]["unit"], "µg/l")
        self.assertEqual(by_id["17031"]["unit"], "KBE/ml")

    def test_unrelated_pdf_fails(self):
        with self.assertRaises(ValueError):
            parse_ewr_analysis(b"%PDF-1.4 not a table")


class EwrDatabaseTests(DatabaseCase):
    async def test_status_and_analysis_are_published(self):
        def handler(request):
            return httpx.Response(200, content=PDF if request.url.path.endswith(".pdf") else PAGE)

        source = {"id": "ewr-drinking-water-test", "url": PAGE_URL, "max_age_seconds": 172800}
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            await import_ewr_drinking_water(self.conn, client, source)
        status = await self.scalar(
            "SELECT data FROM collected_datasets WHERE dataset='environment/drinking-water/status'")
        self.assertEqual(status[0]["traffic_light"], "green")
        self.assertEqual(status[0]["analysis_sampled_month"], "2026-02")
        analysis = await self.scalar(
            "SELECT data FROM collected_datasets WHERE dataset='environment/drinking-water/analysis'")
        self.assertEqual({row["id"] for row in analysis} >= {"12070", "14121"}, True)
        url = await self.scalar(
            "SELECT source_url FROM collected_datasets WHERE dataset='environment/drinking-water/analysis'")
        self.assertTrue(url.endswith(".pdf"))
        self.assertEqual(await self.scalar(
            "SELECT count(*) FROM collection_attempts WHERE status='success'"), 2)

    async def test_unparseable_page_publishes_nothing(self):
        source = {"id": "ewr-drinking-water-test", "url": PAGE_URL}
        transport = httpx.MockTransport(lambda request: httpx.Response(200, content=b"<html></html>"))
        async with httpx.AsyncClient(transport=transport) as client:
            with self.assertRaises(ValueError):
                await import_ewr_drinking_water(self.conn, client, source)
        self.assertEqual(await self.scalar("SELECT count(*) FROM collected_datasets"), 0)
