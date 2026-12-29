"""python3 -m unittest discover -s tests   (standard library only)"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "cert-coach"
EXAMS = ["ccao-f", "ccar-f", "ccar-p", "ccdv-f", "ccdv-p"]
LETTERS = "ABCDEFGH"


def data(kind, exam):
    return json.loads((SKILL / "data" / kind / f"{exam}.json").read_text(encoding="utf-8"))


class Coach:
    def __init__(self, day="2027-01-04"):
        self.home = tempfile.mkdtemp()
        self.day = day

    def __call__(self, *args, ok=True, stdin=None):
        env = {**os.environ, "CERT_COACH_HOME": self.home, "CERT_COACH_TODAY": self.day}
        r = subprocess.run([sys.executable, str(SKILL / "scripts" / "coach.py"), *map(str, args)],
                           capture_output=True, text=True, encoding="utf-8", env=env, input=stdin)
        assert (r.returncode == 0) == ok, r.stdout + r.stderr
        return r.stdout if ok else r.stderr

    @property
    def state(self):
        return json.loads((Path(self.home) / "progress.json").read_text(encoding="utf-8"))

    def key(self, right=True):
        s = self.state["set"]
        q = {q["n"]: q for q in data("questions", s["exam"])["questions"]}[s["questions"][len(s["answers"])]]
        if right:
            return "".join(LETTERS[i] for i in q["answer"])
        wrong = [i for i in range(len(q["options"])) if i not in q["answer"]]
        return "".join(LETTERS[i] for i in (wrong + q["answer"])[:len(q["answer"])])

    def run(self, *start, wrong=0):
        self("start", *start)
        total = len(self.state["set"]["questions"])
        for i in range(total):
            self("answer", self.key(right=i >= wrong))
        return self("finish")


class DataTest(unittest.TestCase):
    def test_every_exam_is_complete(self):
        self.assertEqual(sorted(p.stem for p in (SKILL / "data" / "questions").glob("*.json")), EXAMS)
        for exam in EXAMS:
            bank, topics = data("questions", exam), data("topics", exam)
            tasks = {t["id"]: t for d in topics["domains"] for t in d["tasks"]}
            self.assertAlmostEqual(sum(d["weight"] for d in topics["domains"]), 100, places=3)
            self.assertEqual([q["n"] for q in bank["questions"]], list(range(1, len(bank["questions"]) + 1)))
            for q in bank["questions"]:
                self.assertIn(q["task"], tasks)
                self.assertTrue(q["answer"] and all(0 <= i < len(q["options"]) for i in q["answer"]))
            for d in topics["domains"]:
                self.assertEqual(len(d["study"]), 3)
            for t in tasks.values():
                self.assertTrue(t["notes"], f"{exam} {t['id']} has no note")
                for note in t["notes"]:
                    self.assertTrue(note["sources"])


class CoachTest(unittest.TestCase):
    def test_question_never_shows_its_key(self):
        c = Coach()
        out = c("start", "ccar-f", "--mode", "diagnostic") + c("next")
        q = data("questions", "ccar-f")["questions"][c.state["set"]["questions"][0] - 1]
        self.assertNotIn(q["explanation"][:40], out)
        self.assertNotIn("Correct", out)

    def test_diagnostic_covers_every_domain(self):
        def one(exam):
            c = Coach()
            c("start", exam, "--mode", "diagnostic")
            by_n = {q["n"]: q["domain"] for q in data("questions", exam)["questions"]}
            asked = c.state["set"]["questions"]
            return exam, len(set(asked)), {by_n[n] for n in asked}
        with ThreadPoolExecutor() as pool:
            for exam, count, domains in pool.map(one, EXAMS):
                self.assertEqual(count, 10)
                self.assertEqual(domains, {d["id"] for d in data("topics", exam)["domains"]})

    def test_summary_names_the_maker_once_a_day_and_can_be_silenced(self):
        c = Coach()
        self.assertIn("szymonpaluch.com/go/coach", c.run("ccao-f", "--count", 5))
        self.assertNotIn("go/coach", c.run("ccao-f", "--count", 5))
        c.day = "2027-01-05"
        self.assertNotIn("go/coach", c.run("ccao-f", "--count", 2))
        c("quiet")
        self.assertNotIn("go/coach", c.run("ccao-f", "--count", 5))
        c("quiet", "--off")
        self.assertIn("go/coach", c.run("ccao-f", "--count", 5))

    def test_missed_questions_come_back(self):
        c = Coach()
        self.assertIn("Nothing to review", c("start", "ccdv-f", "--mode", "review"))
        out = c.run("ccdv-f", "--count", 6, wrong=2)
        self.assertIn("4 of 6 right", out)
        self.assertIn("Topics to go over", out)
        missed = {int(n) for n, a in c.state["exams"]["ccdv-f"]["answers"].items() if not a["last"]}
        c.day = "2027-01-05"
        c("start", "ccdv-f", "--mode", "review")
        self.assertEqual(set(c.state["set"]["questions"]), missed)

    def test_skip_shows_the_key_and_brings_the_question_back(self):
        c = Coach()
        c("start", "ccao-f")
        n = c.state["set"]["questions"][0]
        self.assertIn("Skipped, counted as missed. Correct: ", c("answer", "skip"))
        self.assertEqual(c.state["set"]["answers"], [{"picked": [], "right": False}])
        c("finish")
        c.day = "2027-01-05"
        c("start", "ccao-f", "--mode", "review")
        self.assertEqual(c.state["set"]["questions"], [n])

    def test_mock_holds_back_until_the_end(self):
        c = Coach()
        c("start", "ccar-f", "--mode", "mock")
        self.assertEqual(len(c.state["set"]["questions"]), 60)
        out = c("answer", c.key(right=False))
        self.assertIn("Recorded", out)
        self.assertNotIn("Wrong", out)
        self.assertIn("59 not answered", c("finish"))

    def test_multiple_response_needs_every_pick(self):
        c = Coach()
        q = next(q for q in data("questions", "ccdv-p")["questions"] if len(q["answer"]) > 1)
        c("start", "ccdv-p", "--mode", "mock", "--domain", q["domain"])
        state = c.state
        state["set"].update(mode="practice", questions=[q["n"]])
        (Path(c.home) / "progress.json").write_text(json.dumps(state), encoding="utf-8")
        self.assertIn(f"Select {len(q['answer'])}", c("next"))
        self.assertIn("Nothing was recorded", c("answer", "A", ok=False))
        self.assertTrue(c("answer", ",".join(LETTERS[i] for i in q["answer"])).startswith("Right"))

    def test_bad_input_is_refused(self):
        c = Coach()
        for args in (["start", "cca"], ["start", "ccar-f", "--domain", 9], ["start", "ccar-f", "--count", 0], ["next"],
                     ["plan", "ccar-f", "--date", "2020-01-01"], ["plan", "ccar-f", "--date", "soon"], ["reset", "ccar-f"],
                     ["study", "ccar-f", "--task", "9.9"], ["import", "-"]):
            c(*args, ok=False, stdin="[]")
        c("start", "ccar-f", "--count", 3)
        c("answer", "Z", ok=False)
        c("answer", c.key())
        self.assertIn("is open", c("start", "ccar-f", ok=False))
        c("start", "ccar-f", "--count", 3, "--discard")

    def test_plan_fills_every_day_once(self):
        def one(days):
            c = Coach()
            out = c("plan", "ccdv-f", "--date", f"2027-{1 + (3 + days) // 31:02d}-{(3 + days) % 31 + 1:02d}")
            spans = [line.split(": ")[0].split(" to ") for line in out.splitlines() if line.startswith("2027-")]
            return days, spans
        from datetime import date, timedelta
        with ThreadPoolExecutor() as pool:
            for days, spans in pool.map(one, (1, 2, 3, 7, 10, 21)):
                got = []
                for s in spans:
                    d, last = date.fromisoformat(s[0]), date.fromisoformat(s[-1])
                    while d <= last:
                        got.append(d)
                        d += timedelta(days=1)
                self.assertEqual(got, [date(2027, 1, 4) + timedelta(days=i) for i in range(days)])

    def test_progress_moves_between_machines(self):
        a, b = Coach(), Coach()
        a.run("ccar-p", "--count", 5)
        b("import", "-", stdin=a("export"))
        self.assertEqual(b.state["exams"], a.state["exams"])
        b("import", "-", ok=False, stdin=a("export"))

    def test_readiness_needs_enough_answers(self):
        c = Coach()
        self.assertIn("too early to tell", c.run("ccar-f", "--count", 10))
        self.assertIn("on track", c.run("ccar-f", "--mode", "mock"))


if __name__ == "__main__":
    unittest.main()
