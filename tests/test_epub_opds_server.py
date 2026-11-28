import os
import sys
import unittest
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "scripts"))

from epub_opds_server import start_epub_opds_server


class TestEpubOpdsServer(unittest.TestCase):
    def test_opds_and_eink_endpoints(self):
        base_dir = os.path.dirname(os.path.dirname(__file__))
        epub_dir = os.path.join(base_dir, "output", "epub")
        port = start_epub_opds_server(epub_dir, ports=[18088, 18089, 18090])
        base = f"http://127.0.0.1:{port}"

        # 1. OPDS Atom feed
        opds_xml = urllib.request.urlopen(f"{base}/opds").read().decode("utf-8")
        root = ET.fromstring(opds_xml)
        ns = "{http://www.w3.org/2005/Atom}"
        entries = root.findall(f"{ns}entry")
        self.assertGreaterEqual(len(entries), 1)

        # 2. OpenSearch descriptor
        os_xml = urllib.request.urlopen(f"{base}/opds/opensearch.xml").read().decode("utf-8")
        ET.fromstring(os_xml)

        # 3. E-Ink HTML page
        html_body = urllib.request.urlopen(f"{base}/").read().decode("utf-8")
        self.assertIn("Thư Viện EPUB", html_body)
        self.assertIn("/opds", html_body)

        # 4. First entry has a non-empty title
        first_title = entries[0].find(f"{ns}title").text
        self.assertTrue(first_title)


if __name__ == "__main__":
    unittest.main()
