from datetime import datetime
import csv
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from xml.etree.ElementTree import parse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from archive_pages import generate
from build import ROOT
from import_workbook import classify, read_routes


class ArchiveTests(unittest.TestCase):
    def test_cross_years_leap_and_conflicts(self):
        self.assertEqual(classify(1999,datetime(1999,12,31),datetime(2000,3,1),61,{})[-1],"recorded")
        self.assertEqual(classify(2006,datetime(2007,11,9),datetime(2007,5,9),-184,{})[-1],"outside-season")
        self.assertEqual(classify(2024,datetime(2024,12,19),datetime(2025,4,10),111,{})[-1],"duration-differs")
        self.assertEqual(classify(2024,"..","..","..",{}),[None,None,None,"missing"])
        with self.assertRaises(ValueError):
            classify(2024,"??","??","??",{})

    def test_an_added_route_header_is_discovered(self):
        class Sheet:
            values = [(None,None,"First Road",None,None,None,"Second Road",None,None),
                      ("Date",None,"Open","Close","Days",None,"Open","Close","Days"),
                      ("2020/21",None,"..","..","..",None,datetime(2021,1,5),datetime(2021,1,15),10)]
        class Book(dict):
            sheetnames = ["Winter Roads"]
        config = {"sheets":Book.sheetnames,"display_names":{},"marker_notes":{}}
        routes = read_routes(Book({"Winter Roads":Sheet()}),config)
        self.assertEqual(routes["second-road"]["seasons"]["2020"],["2021-01-05","2021-01-15",10,"recorded"])

    def test_current_snapshot_tables_csv_and_sitemap_agree(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp) / "site"
            shutil.copytree(ROOT/"web",stage)
            tool = json.loads((ROOT/"tool.json").read_text())
            generate(stage,tool)
            archive = json.loads((stage/"data/history.json").read_text())
            reference = json.loads((stage/"data/reference-status.json").read_text())
            page = (stage/"index.html").read_text()
            self.assertIn(reference["workbook"], page)
            self.assertIn(reference["latest_winter"], page)
            self.assertIn('"datePublished": "' + archive["source"]["issued"] + '"', page)
            routes = archive["routes"]
            total = sum(len(r["seasons"]) for r in routes.values())
            with (stage/"data/winter-road-seasons.csv").open() as f:
                export = list(csv.DictReader(f))
            self.assertEqual(len(export),total)
            sitemap = parse(stage/"sitemap.xml")
            self.assertEqual(len(sitemap.getroot()),len(routes)+2)
            for slug,route in routes.items():
                path = stage / "results" / slug / "index.html"
                self.assertEqual(path.read_text().count('scope="row"'),len(route["seasons"]))
            row = next(r for r in export if r["workbook_route"].endswith("Tsiighetchic") and r["season"]=="2024–25")
            self.assertEqual((row["opening_date"],row["closing_date"],row["reported_days"]),("2024-11-30","2025-05-03","154"))
            self.assertEqual(row["worksheet"],"Ice Crossings")
