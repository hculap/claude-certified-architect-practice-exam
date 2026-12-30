"""python3 -m unittest discover -s tests   (standard library only)"""
import errno
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

SKILL = Path(__file__).resolve().parents[1] / "skills" / "cert-coach"
EXAMS = ["ccao-f", "ccar-f", "ccar-p", "ccdv-f", "ccdv-p"]
LETTERS = "ABCDEFGH"


def data(kind, exam):
    return json.loads((SKILL / "data" / kind / f"{exam}.json").read_text(encoding="utf-8"))


def questions(exam):
    return {q["id"]: q for q in data("questions", exam)["questions"]}


def script():
    spec = importlib.util.spec_from_file_location("coach", SKILL / "scripts" / "coach.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


coach = script()


class Coach:
    def __init__(self, day="2027-01-04"):
        self.home = tempfile.mkdtemp()
        self.day = day
        self.env, self.cwd = {}, None

    def __call__(self, *args, ok=True, stdin=None):
        env = {**os.environ, "CERT_COACH_HOME": self.home, "CERT_COACH_TODAY": self.day}
        env.update(self.env)
        r = subprocess.run([sys.executable, str(SKILL / "scripts" / "coach.py"), *map(str, args)], cwd=self.cwd, env=env,
                           capture_output=True, input=stdin.encode("utf-8") if isinstance(stdin, str) else stdin)
        out, err = r.stdout.decode("utf-8"), r.stderr.decode("utf-8")
        assert (r.returncode == 0) == ok and "Traceback" not in err, out + err
        return out if ok else err

    @property
    def state(self):
        return json.loads((Path(self.home) / "progress.json").read_text(encoding="utf-8"))

    @property
    def open_id(self):
        s = self.state["set"]
        return s["questions"][len(s["answers"])]

    @property
    def token(self):
        return f"{self.open_id}-{self.state['set']['code']}"

    def answer(self, right=True, **kw):
        return self("answer", self.token, self.key(right), **kw)

    def put(self, state):
        (Path(self.home) / "progress.json").write_text(json.dumps(state), encoding="utf-8")

    def set_code(self, code):
        state = self.state
        state["set"]["code"] = code
        self.put(state)

    def key(self, right=True):
        q = questions(self.state["set"]["exam"])[self.open_id]
        if right:
            return "".join(LETTERS[i] for i in q["answer"])
        wrong = [i for i in range(len(q["options"])) if i not in q["answer"]]
        return "".join(LETTERS[i] for i in (wrong + q["answer"])[:len(q["answer"])])

    def run(self, *start, wrong=0):
        self("start", *start)
        total = len(self.state["set"]["questions"])
        for i in range(total):
            self.answer(right=i >= wrong)
        return self("finish")


class DataTest(unittest.TestCase):
    def test_every_exam_is_complete(self):
        self.assertEqual(sorted(p.stem for p in (SKILL / "data" / "questions").glob("*.json")), EXAMS)
        for exam in EXAMS:
            bank, topics = data("questions", exam), data("topics", exam)
            tasks = {t["id"]: t for d in topics["domains"] for t in d["tasks"]}
            self.assertAlmostEqual(sum(d["weight"] for d in topics["domains"]), 100, places=3)
            self.assertEqual([q["n"] for q in bank["questions"]], list(range(1, len(bank["questions"]) + 1)))
            self.assertEqual(len({q["id"] for q in bank["questions"]}), len(bank["questions"]))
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
        q = questions("ccar-f")[c.open_id]
        self.assertNotIn(q["explanation"][:40], out)
        self.assertNotIn("Correct", out)

    def test_diagnostic_covers_every_domain(self):
        def one(exam):
            c = Coach()
            c("start", exam, "--mode", "diagnostic")
            asked = c.state["set"]["questions"]
            return exam, len(set(asked)), {questions(exam)[i]["domain"] for i in asked}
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
        missed = {i for i, a in c.state["exams"]["ccdv-f"]["answers"].items() if not a["last"]}
        c.day = "2027-01-05"
        c("start", "ccdv-f", "--mode", "review")
        self.assertEqual(set(c.state["set"]["questions"]), missed)

    def test_review_starts_with_what_was_missed(self):
        c = Coach()
        c.run("ccao-f", "--count", 12)
        c.day = "2027-01-12"
        c("start", "ccao-f", "--count", 1)
        missed = c.open_id
        c("answer", c.token, "skip")
        c("finish")
        c.day = "2027-02-28"
        c("start", "ccao-f", "--mode", "review", "--count", 5)
        self.assertEqual(c.open_id, missed)

    def test_skip_shows_the_key_and_brings_the_question_back(self):
        c = Coach()
        c("start", "ccao-f")
        qid = c.open_id
        self.assertIn("Skipped, counted as missed. Correct: ", c("answer", c.token, "skip"))
        self.assertEqual(c.state["set"]["answers"], [[]])
        c("finish")
        c.day = "2027-01-05"
        c("start", "ccao-f", "--mode", "review")
        self.assertEqual(c.state["set"]["questions"], [qid])

    def test_mock_holds_back_until_the_end(self):
        c = Coach()
        c("start", "ccar-f", "--mode", "mock")
        self.assertEqual(len(c.state["set"]["questions"]), 60)
        q = questions("ccar-f")[c.open_id]
        told = c.answer(right=False) + c("status") + c("status", "ccar-f") + c("next")
        for word in ("Right", "Wrong", "Correct:", q["explanation"][:40]):
            self.assertNotIn(word, told)
        self.assertEqual(json.loads(c("export"))["exams"]["ccar-f"]["answers"], {})
        self.assertEqual(json.loads(c("export"))["set"]["answers"], [[LETTERS.index(x) for x in self.wrong(q)]])
        out = c("finish")
        self.assertIn("59 not answered", out)
        self.assertIn(q["explanation"], out)
        self.assertFalse(c.state["exams"]["ccar-f"]["answers"][q["id"]]["last"])

    @staticmethod
    def wrong(q):
        return LETTERS[next(i for i in range(len(q["options"])) if i not in q["answer"])]

    def test_an_abandoned_set_does_not_advertise(self):
        c = Coach()
        c("start", "ccar-f", "--mode", "mock")
        for _ in range(6):
            c.answer()
        self.assertNotIn("go/coach", c("finish"))
        c("start", "ccao-f", "--count", 6)
        for _ in range(6):
            c("answer", c.token, "skip")
        self.assertNotIn("go/coach", c("finish"))

    def test_an_answer_only_counts_for_the_open_question(self):
        c = Coach()
        c("start", "ccar-f", "--count", 3)
        first = c.token
        self.assertIn("ID LETTERS", c("answer", "B", ok=False))
        self.assertIn("ID LETTERS", c("answer", c.open_id, "B", ok=False))
        c.answer()
        self.assertIn("already answered", c("answer", first, "A", ok=False))
        self.assertIn("is open", c("start", "ccdv-f", ok=False))
        old = c.token
        c("start", "ccdv-f", "--discard")
        self.assertIn("say which question", c("answer", old, "A", ok=False))
        self.assertEqual(c.state["set"]["answers"], [])

    def test_two_chats_do_not_lose_each_others_progress(self):
        c = Coach()
        c("start", "ccar-f", "--count", 8)
        for i in range(8):
            with ThreadPoolExecutor() as pool:
                jobs = [pool.submit(c.answer), pool.submit(c, "plan", "ccdv-f", "--date", f"2027-02-{i + 1:02d}"), pool.submit(c, "quiet")]
                for job in jobs:
                    job.result()
            self.assertEqual(len(c.state["set"]["answers"]), i + 1)
            self.assertEqual(c.state["exams"]["ccdv-f"]["exam_date"], f"2027-02-{i + 1:02d}")

    def test_an_answer_from_a_closed_set_does_not_count_again(self):
        c = Coach()
        c("start", "ccar-f", "--count", 1)
        old, letter = c.token, c.key(right=False)
        c("answer", old, letter)
        c("finish")
        c("start", "ccar-f", "--mode", "review")
        self.assertEqual(c.open_id, old.split("-")[0])
        c.set_code("zz")  # the code is random: make sure that it differs here
        self.assertIn("another set", c("answer", old, letter, ok=False))
        self.assertEqual(c.state["set"]["answers"], [])

    def test_an_update_of_the_questions_stops_the_open_set(self):
        c = Coach()
        c("start", "ccar-f", "--mode", "mock")
        c.answer()
        state = c.state
        state["set"]["edition"] = "00000000"
        c.put(state)
        for command in (("next",), ("answer", c.token, "A"), ("finish",)):
            self.assertIn("--discard", c(*command, ok=False))
        self.assertIn("Open set", c("status"))
        state["set"]["answers"] = [[7]]  # an option that the update took away: the progress still has to open
        c.put(state)
        c("status")
        c("export")
        c("start", "ccar-f", "--discard")
        self.assertEqual(c.state["set"]["answers"], [])
        by_id = questions("ccar-f")
        some = list(by_id)[:3]
        before = coach.edition(by_id, some)
        by_id[some[1]]["options"].reverse()
        self.assertNotEqual(coach.edition(by_id, some), before)

    def test_the_same_questions_again_get_another_code(self):
        c = Coach()
        codes = set()
        for _ in range(6):
            c("start", "ccao-f", "--count", 1, "--seed", 1, "--discard")
            codes.add(c.state["set"]["code"])
        self.assertEqual({len(x) for x in codes}, {6})
        self.assertEqual(len(codes), 6)

    def test_no_lock_no_change(self):
        if os.name == "nt":
            self.skipTest("flock is POSIX")
        import fcntl
        with tempfile.TemporaryDirectory() as home, mock.patch.object(coach, "HOME", Path(home)), \
                mock.patch.object(fcntl, "flock", side_effect=OSError(errno.ENOLCK, "No locks available")):
            with self.assertRaisesRegex(SystemExit, "CERT_COACH_HOME"):
                with coach.locked():
                    self.fail("went on without a lock")

    def test_a_slow_import_does_not_block_the_other_chat(self):
        c = Coach()
        slow = subprocess.Popen([sys.executable, str(SKILL / "scripts" / "coach.py"), "import", "-"], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, env={**os.environ, "CERT_COACH_HOME": c.home})
        try:
            time.sleep(0.5)
            c("start", "ccar-f", "--count", 1)
        finally:
            slow.communicate(b"[]")
        self.assertEqual(slow.returncode, 1)
        self.assertIsNotNone(c.state["set"])

    def test_discard_holds_even_with_nothing_to_review(self):
        c = Coach()
        c("start", "ccar-f", "--mode", "mock")
        self.assertNotIn("No progress yet", c("status"))
        self.assertIn("Nothing to review", c("start", "ccar-f", "--mode", "review", "--discard"))
        self.assertIsNone(c.state["set"])

    def test_multiple_response_needs_every_pick(self):
        c = Coach()
        q = next(q for q in data("questions", "ccdv-p")["questions"] if len(q["answer"]) > 1)
        c("start", "ccdv-p", "--mode", "mock", "--domain", q["domain"])
        state = c.state
        state["set"].update(mode="practice", questions=[q["id"]], edition=coach.edition(questions("ccdv-p"), [q["id"]]))
        c.put(state)
        self.assertIn(f"Select {len(q['answer'])}", c("next"))
        self.assertIn("Nothing was recorded", c("answer", c.token, "A", ok=False))
        self.assertTrue(c("answer", c.token, ",".join(LETTERS[i] for i in q["answer"])).startswith("Right"))

    def test_bad_input_is_refused(self):
        c = Coach()
        for args in (["start", "cca"], ["start", "ccar-f", "--domain", 9], ["start", "ccar-f", "--count", 0], ["next"],
                     ["plan", "ccar-f", "--date", "2020-01-01"], ["plan", "ccar-f", "--date", "soon"], ["reset", "ccar-f"],
                     ["study", "ccar-f", "--task", "9.9"], ["study", "ccar-f", "--task", "MCP"], ["import", "-"]):
            c(*args, ok=False, stdin="[]")
        c("start", "ccar-f", "--count", 3)
        c("answer", c.token, "Z", ok=False)
        c.answer()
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

    def test_a_bad_import_never_replaces_progress(self):
        c = Coach()
        c.run("ccar-f", "--count", 3)
        good = c.state
        whole = json.loads(c("export"))
        qid = next(iter(whole["exams"]["ccar-f"]["answers"]))

        open_set = {"exam": "ccar-f", "mode": "mock", "questions": [qid], "answers": [], "started": 1, "code": "aa", "edition": "0"}

        def spoil(change):
            state = json.loads(json.dumps(whole))
            change(state)
            return json.dumps(state)
        for bad in ('{"version":1,"exams":{"ccar-f":{}}}', '{"version":2,"exams":{}}', "not json", "[]",
                    spoil(lambda s: s["exams"].update(cca=s["exams"]["ccar-f"])),
                    spoil(lambda s: s["exams"]["ccar-f"]["answers"][qid].update(due="soon")),
                    spoil(lambda s: s["exams"]["ccar-f"]["answers"][qid].pop("last")),
                    spoil(lambda s: s["exams"]["ccar-f"].update(exam_date="2027-13-01")),
                    spoil(lambda s: s["exams"]["ccar-f"]["sets"][0].update(right=999)),
                    spoil(lambda s: s["exams"]["ccar-f"]["answers"][qid].update(right=9)),
                    spoil(lambda s: s.update(set={**open_set, "questions": [qid, qid]})),
                    spoil(lambda s: s.update(set={**open_set, "answers": [[7]], "edition": coach.edition(questions("ccar-f"), [qid])})),
                    spoil(lambda s: s.update(set={**open_set, "answers": [[8]]})),
                    spoil(lambda s: s.update(set={"exam": "ccar-f", "mode": "mock", "questions": [], "answers": [], "started": 1}))):
            c("import", "-", "--yes", ok=False, stdin=bad)
            self.assertEqual(c.state, good)
        c("import", "-", "--yes", stdin='{"version":1,"exams":{}}')
        kept = list(Path(c.home).glob("progress-*.bak.json"))
        self.assertEqual([json.loads(p.read_text(encoding="utf-8")) for p in kept], [good])
        c("import", kept[0])
        self.assertEqual(c.state, good)

    def test_exports_saved_by_powershell_can_be_read(self):
        a = Coach()
        a.run("ccao-f", "--count", 2)
        for encoding in ("utf-8", "utf-8-sig", "utf-16"):
            b = Coach()
            b("import", "-", stdin=a("export").encode(encoding))
            self.assertEqual(b.state["exams"], a.state["exams"])
        file = Path(a.home) / "mine.json"
        a("export", file)
        self.assertEqual(json.loads(file.read_text(encoding="utf-8")), a.state)

    def test_a_folder_that_cannot_be_written(self):
        c = Coach()
        blocked = Path(c.home) / "file"
        blocked.write_text("", encoding="utf-8")  # a file where the home folder should be: no folder can be made in it
        project = tempfile.mkdtemp()
        c.env, c.cwd = {"CERT_COACH_HOME": "", "HOME": str(blocked), "USERPROFILE": str(blocked)}, project
        self.assertIn("Progress is kept in", c("start", "ccao-f"))
        c.home = str(Path(project) / ".cert-coach")
        c.answer()
        self.assertEqual((Path(c.home) / ".gitignore").read_text(encoding="utf-8"), "*\n")
        c.env.update(HOME=tempfile.mkdtemp())  # another agent in the same project finds the same progress
        self.assertIn("1 of 10 answered", c("status"))
        if os.name != "nt":
            self.assertEqual({p.name: p.stat().st_mode & 0o77 for p in Path(c.home).glob("progress*")}, {"progress.json": 0})
        c.env.update(CERT_COACH_HOME=str(blocked / "x"))
        self.assertIn("CERT_COACH_HOME", c("status", ok=False))

    def test_mock_time_does_not_depend_on_the_time_zone(self):
        if os.name == "nt":
            self.skipTest("TZ is a POSIX variable")
        c = Coach()
        c.env = {"TZ": "Europe/Warsaw"}
        c("start", "ccar-f", "--mode", "mock")
        c.env = {"TZ": "America/Los_Angeles"}
        self.assertIn("Time used: 0 of", c("next"))

    def test_status_remembers_the_exam_date_before_any_answer(self):
        c = Coach()
        c("plan", "ccar-p", "--date", "2027-01-20")
        self.assertIn("Exam date: 2027-01-20 (16 days)", c("status"))

    def test_questions_replaced_since_do_not_break_progress(self):
        c = Coach()
        c.run("ccao-f", "--count", 2)
        state = c.state
        answers = state["exams"]["ccao-f"]["answers"]
        answers["gone00"] = {**next(iter(answers.values())), "last": False, "streak": 0, "due": "2026-01-01"}
        state["set"] = {"exam": "ccao-f", "mode": "practice", "questions": ["gone00"], "answers": [], "started": 1, "code": "aa", "edition": "0"}
        c.put(state)
        self.assertIn("2 of 70 questions seen, 0 due", c("status"))
        self.assertIn("--discard", c("next", ok=False))
        c("start", "ccao-f", "--mode", "review", "--discard")

    def test_readiness_needs_enough_answers(self):
        c = Coach()
        self.assertIn("too early to tell", c.run("ccar-f", "--count", 10))
        self.assertIn("Readiness: on track", c.run("ccar-f", "--mode", "mock"))

    def test_repeats_alone_do_not_make_anyone_ready(self):
        c = Coach()
        self.assertIn("keep going", c.run("ccar-f", "--mode", "mock", wrong=18))
        c.day = "2027-01-05"
        c.run("ccar-f", "--mode", "review", "--count", 60)
        out = c("status", "ccar-f")
        self.assertIn("100% on the last try", out)
        self.assertNotIn("Readiness: on track", out)
        self.assertRegex(out, r"got (6\d|7\d)% right the first time.*another source")

    def test_the_first_answer_stays_and_a_later_drop_counts(self):
        for old in (False, True):  # old: saved by 1.0.0, without "first"
            c = Coach()
            self.assertIn("Readiness: on track", c.run("ccar-f", "--mode", "mock"))
            if old:
                state = c.state
                for a in state["exams"]["ccar-f"]["answers"].values():
                    del a["first"]
                c.put(state)
            self.assertIn("Readiness: on track", c("status", "ccar-f"))
            self.assertNotIn("Readiness: on track", c.run("ccar-f", "--mode", "mock", wrong=60))
            self.assertIn("100% right the first time, 0% on the last try", c("status", "ccar-f"))
            self.assertIn("Readiness: on track", c.run("ccar-f", "--mode", "mock"))

    def test_progress_of_1_0_0_can_be_imported(self):
        c, new = Coach(), Coach()
        c.run("ccar-f", "--mode", "mock", wrong=18)
        state = c.state
        for a in state["exams"]["ccar-f"]["answers"].values():
            del a["first"]
        c.put(state)
        c("export", Path(c.home) / "old.json")
        new("import", Path(c.home) / "old.json")
        self.assertRegex(new("status", "ccar-f"), r"(6\d|7\d)% right the first time, (6\d|7\d)% on the last try")

    def test_impossible_first_answers_are_refused(self):
        a = {"seen": 1, "right": 0, "streak": 0, "last": False, "due": "2027-01-05"}
        for first, ok in ((True, False), (False, True)):
            c = Coach()
            c.run("ccao-f", "--count", 1)
            state = c.state
            qid = next(iter(state["exams"]["ccao-f"]["answers"]))
            state["exams"]["ccao-f"]["answers"][qid] = {**a, "first": first}
            file = Path(c.home) / "in.json"
            file.write_text(json.dumps(state), encoding="utf-8")
            Coach()("import", file, ok=ok)

    def test_exactly_80_percent_is_enough(self):
        topics = data("topics", "ccao-f")
        self.assertEqual(coach.weighted(topics, {d["id"]: (n, n, r) for d, (r, n) in zip(
            topics["domains"], ((3, 3), (3, 4), (7, 9), (5, 7), (8, 9), (5, 7)))})[0], 0.8)


if __name__ == "__main__":
    unittest.main()
