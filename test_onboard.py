import json
import unittest
from unittest.mock import patch

from onboard import check_edition, latest, reading_list


class Releases(unittest.TestCase):
    def test_stable_numeric_and_peeled(self):
        refs = """a refs/tags/v1.9.0
b refs/tags/v1.10.0
c refs/tags/v1.10.0^{}
d refs/tags/v2.0.0-draft
e refs/tags/legacy"""
        self.assertEqual(latest(refs), ("v1.10.0", "c"))

    def test_no_stable(self):
        with self.assertRaises(ValueError):
            latest("a refs/tags/v2.1.0-beta")


class Discovery(unittest.TestCase):
    def test_edition(self):
        check_edition("msn", "v2.1.1", "<div>MSN 2.1.1 · Reference for language 2.1.0</div>")
        for heading in ("MSM 2.1.1", "MSN 2.1.10", "MSN 2.1.1-draft"):
            with self.assertRaisesRegex(ValueError, "heading"):
                check_edition("msn", "v2.1.1", heading)

    def run_graph(self, edges, prefix="https://github.com/microships", context=True):
        def resolve(key, workspace):
            refs = {}
            for target in edges.get(key, []):
                url = f"{prefix}/{target}"
                folder = "sigil" if target == "msp" else "msd"
                refs[target] = dict(github=url, index=f"{url}/blob/main/{folder}/index.toml",
                                    selection="latest-stable", topic=f"Read {target}")
            return {"references": refs, "document": {"phase": "Design"}}, "v1.0.0", f"https://example.org/{key}"

        with patch("onboard.resolve", side_effect=resolve) as mock:
            output = reading_list(None, context)
        self.assertEqual(mock.call_count, 5)
        return output

    def test_breadth_first_across_repositories_and_cycles(self):
        graph = {"msp": ["msn", "msa"], "msn": ["msp", "msm"], "msa": ["msm", "mst"]}
        data = json.loads(self.run_graph(graph))
        self.assertEqual(data["origin"], "github")
        self.assertEqual(data["selection"], "latest-stable")
        papers = data["protocols"]
        self.assertEqual([p["key"] for p in papers], ["msp", "msn", "msa", "msm", "mst"])
        self.assertEqual(papers[1]["references"]["msp"], "Read msp")
        self.assertTrue(papers[0]["index"].endswith("/sigil/index.toml"))
        self.assertTrue(papers[1]["index"].endswith("/msd/index.toml"))
        self.assertEqual(papers[0]["source"], "https://example.org/msp")

    def test_markdown_remains_the_default(self):
        graph = {"msp": ["msn", "msm", "msa", "mst"]}
        lines = self.run_graph(graph, context=False).splitlines()
        self.assertEqual(len(lines), 5)
        self.assertEqual(lines[0], "- [MSP v1.0.0](https://example.org/msp)")

    def test_missing_paper(self):
        with self.assertRaisesRegex(ValueError, "unreachable"):
            self.run_graph({"msp": ["msn"]})

    def test_untrusted_edge(self):
        with self.assertRaisesRegex(ValueError, "invalid reference"):
            self.run_graph({"msp": ["msn"]}, prefix="https://example.org")
