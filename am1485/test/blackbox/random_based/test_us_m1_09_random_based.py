import builtins
import io
import random
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from ingestion.menu import run_ingestion_menu


class TestUSM109RandomBased(unittest.TestCase):
    """US-M1-09: Seeded random-based multi-applicant menu round-trip."""

    def test_seeded_random_applicants_added_and_listed(self) -> None:
        rng = random.Random(109)
        names = ["Alice", "Bob", "Cara", "Dan"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applicants.txt"
            inputs: list[str] = []
            ids: list[str] = []
            for i, name in enumerate(names):
                app_id = f"APP-{1000 + rng.randint(10, 99)}{i}"
                ids.append(app_id)
                inputs.extend(
                    [
                        "1",
                        name,
                        app_id,
                        str(rng.randint(18, 80)),
                        "2500",
                        "",
                        "700",
                        "0",
                        "700",
                        "0",
                        "2000",
                        "200",
                        "25",
                        "done", "done",
                    ]
                )
            inputs.extend(["2", "0"])

            it = iter(inputs)
            trace: list[tuple[str, str]] = []

            def fake_input(prompt: str = "") -> str:
                try:
                    val = next(it)
                except StopIteration as exc:
                    raise AssertionError(
                        f"Ran out of inputs at {prompt!r}. Trace: {trace}"
                    ) from exc
                trace.append((prompt, val))
                return val

            buf = io.StringIO()
            with (
                patch.object(builtins, "input", side_effect=fake_input),
                redirect_stdout(buf),
            ):
                run_ingestion_menu(file_path=path)

            out = buf.getvalue()
            for app_id in ids:
                self.assertIn(app_id, out, msg=f"Trace: {trace}\nOutput:\n{out}")


if __name__ == "__main__":
    unittest.main()