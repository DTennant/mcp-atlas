import json
import unittest
from subprocess import CompletedProcess
from unittest.mock import patch

from scrape_mcp_servers import scrape_github_topics


class ScrapeGitHubTopicsTest(unittest.TestCase):
    @patch("scrape_mcp_servers.subprocess.run")
    def test_maps_github_stargazer_count_to_stars(self, run):
        run.return_value = CompletedProcess(
            args=[],
            returncode=0,
            stdout=json.dumps(
                [
                    {
                        "description": "A useful MCP server",
                        "name": "useful-mcp",
                        "stargazersCount": 42,
                        "url": "https://github.com/example/useful-mcp",
                    }
                ]
            ),
            stderr="",
        )

        servers = scrape_github_topics()

        self.assertEqual(
            servers,
            [
                {
                    "description": "A useful MCP server",
                    "name": "useful-mcp",
                    "scraped_at": servers[0]["scraped_at"],
                    "source": "github_topics",
                    "stars": 42,
                    "url": "https://github.com/example/useful-mcp",
                }
            ],
        )
        run.assert_called_once_with(
            [
                "gh",
                "search",
                "repos",
                "--topic",
                "mcp-server",
                "--limit",
                "100",
                "--json",
                "name,url,description,stargazersCount",
            ],
            capture_output=True,
            text=True,
        )


if __name__ == "__main__":
    unittest.main()
