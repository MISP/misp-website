"""Check the homepage release link against a small Hugo site."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
HUGO = os.environ.get("HUGO_BINARY") or shutil.which("hugo")


@unittest.skipUnless(HUGO, "Hugo required; set HUGO_BINARY or add hugo to PATH")
class CarouselTests(unittest.TestCase):
    def test_latest_misp_release(self):
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            for path in ("layouts/partials/carousel.html", "data/carousel/threat_sharing.yaml"):
                (site / path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / path, site / path)
            (site / "hugo.toml").write_text('baseURL = "https://example.org/docs/"\n')
            (site / "layouts/index.html").write_text('{{ partial "carousel.html" . }}')
            blog = site / "content/blog"
            blog.mkdir(parents=True)

            def post(name, date, extra=""):
                (blog / f"{name}.md").write_text(
                    f'---\ntitle: "{name}"\ndate: {date}\ntags: ["release"]\n{extra}\n---\n'
                )

            def homepage():
                subprocess.run([HUGO, "--source", str(site)], check=True, capture_output=True)
                return (site / "public/index.html").read_text(encoding="utf-8")

            post("MISP-modules.4.0.0.released", "2024-06-01")
            post("MISP.3.0.2.released", "2024-05-01", "draft: true")
            self.assertIn('href="https://github.com/MISP/MISP/releases/latest"', homepage())

            post("MISP.3.0.0.released", "2024-01-01")
            post("MISP.3.0.1.released", "2024-02-01", "slug: update")
            html = homepage()
            self.assertIn("Latest release · MISP 3.0.1", html)
            self.assertIn('href="/docs/blog/update/"', html)


if __name__ == "__main__":
    unittest.main()
