#!/usr/bin/env python3
"""
Autograder for CS355 Lab 6 (Batch B, Haskell): Q1.hs, Q2.hs, Q3.hs  (3 marks total)

Layout it accepts (auto-detected):
  A)  submissions/Q1.hs Q2.hs Q3.hs                  -> one student
  B)  submissions/<student>/Q1.hs Q2.hs Q3.hs        -> one folder per student

Usage:
  python3 grade_lab6_batchB.py submissions/                 # grade everyone
  python3 grade_lab6_batchB.py submissions/ -o marks.csv -j 4 --verbose
  python3 grade_lab6_batchB.py --selftest                   # sanity-check grader with reference solutions

How it works:
  * Behaviour: each test is one `ghc -e "<Bool expr>" QN.hs` call, so a type error or
    missing function fails only that test (not the whole question).
  * Structure: light regex checks on the comment-stripped source (list comprehension used,
    wellRated/topRated built on filterByRating, SalariedWithBonus delegates to Salaried, instances exist).
  * Each part's marks = part_marks * (sum of passed check weights / sum of all weights).
Requires `ghc` on PATH (or pass --ghc /path/to/ghc).
"""
import argparse, csv, re, shutil, subprocess, sys, tempfile, os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

TEST_TIMEOUT = 20  # seconds per ghc -e call


# ----------------------------------------------------------------------------- helpers
def strip_comments(src: str) -> str:
    src = re.sub(r"\{-.*?-\}", "", src, flags=re.S)       # block comments (non-nested)
    src = re.sub(r"--.*", "", src)                        # line comments
    return src


def get_def(src: str, name: str) -> str:
    """Concatenate all top-level equations of `name` (type signature excluded)."""
    out, cur = [], False
    for line in src.splitlines():
        if line and not line[0].isspace():
            cur = bool(re.match(rf"{re.escape(name)}(\s|$)", line)) and not re.match(
                rf"{re.escape(name)}\s*::", line)
        if cur:
            out.append(line)
    return "\n".join(out)


@dataclass
class Check:
    desc: str
    weight: float = 1.0
    expr: str = None          # Haskell Bool expression (behaviour test)
    pred: callable = None     # python predicate on cleaned source (structure test)


@dataclass
class Part:
    name: str
    marks: float
    checks: list = field(default_factory=list)


def T(desc, expr, w=1.0):
    return Check(desc, w, expr=expr)


def S(desc, pred, w=1.0):
    return Check(desc, w, pred=pred)


# ----------------------------------------------------------------------------- rubric
CLOSE = lambda e, v: f"abs (({e}) - ({v})) < 1e-9"

Q1 = [
    Part("Q1(a) filterByRating", 0.5, [
        T("example from sheet", 'filterByRating (>= 70) [("X",65),("Y",70),("Z",95)] == ["Y","Z"]'),
        T("empty list", 'null (filterByRating (> 10) [])'),
        T("different predicate", 'filterByRating (< 80) [("X",65),("Y",70),("Z",95)] == ["X","Y"]'),
        T("order preserved", 'filterByRating (const True) [("z",1),("a",2),("m",3)] == ["z","a","m"]'),
        T("nothing matches", 'null (filterByRating (> 99) [("a",1),("b",2)])'),
        S("uses a list comprehension",
          lambda s: re.search(r"\[[^\]]*\|[^\]]*<-", get_def(s, "filterByRating")) is not None, 2.0),
    ]),
    Part("Q1(b) wellRated / topRated", 0.5, [
        T("wellRated boundary", 'wellRated [("A",69),("B",70),("C",71)] == ["B","C"]'),
        T("wellRated empty", 'null (wellRated [])'),
        T("topRated boundary", 'topRated [("A",89),("B",90),("C",100)] == ["B","C"]'),
        T("topRated excludes merely well-rated", 'topRated [("X",65),("Y",70),("Z",95)] == ["Z"]'),
        S("wellRated built on filterByRating (no comprehension)",
          lambda s: "filterByRating" in get_def(s, "wellRated") and "<-" not in get_def(s, "wellRated")),
        S("topRated built on filterByRating (no comprehension)",
          lambda s: "filterByRating" in get_def(s, "topRated") and "<-" not in get_def(s, "topRated")),
    ]),
]

Q2 = [
    Part("Q2(a) Pay + pay", 0.4, [
        T("hourly", 'pay (Hourly 20 10) == 200.0'),
        T("salaried", 'pay (Salaried 50000) == 50000.0'),
        T("commission = base + 5% of sales", CLOSE("pay (Commission 1000 20000)", "2000")),
        T("commission, zero sales", 'pay (Commission 1500 0) == 1500.0'),
        S("data Pay has Hourly/Salaried/Commission",
          lambda s: re.search(r"data\s+Pay\b", s) and all(c in s for c in ("Hourly", "Salaried", "Commission"))),
        S("pay uses pattern matching per constructor",
          lambda s: all(re.search(rf"\bpay\s*\(\s*{c}\b", s) for c in ("Hourly", "Salaried", "Commission"))),
    ]),
    Part("Q2(b) totalPay", 0.3, [
        T("empty", 'totalPay [] == 0'),
        T("single", 'totalPay [Hourly 20 10] == 200.0'),
        T("mixed", 'totalPay [Hourly 20 10, Salaried 1000, Hourly 5 2] == 1210.0'),
        T("with commission", CLOSE("totalPay [Commission 100 1000, Salaried 10]", "160")),
    ]),
    Part("Q2(c) SalariedWithBonus", 0.3, [
        T("bonus pay", 'pay (SalariedWithBonus 50000 5000) == 55000.0'),
        T("sheet example", 'totalPay [Hourly 20 10, SalariedWithBonus 50000 5000] == 55200.0'),
        T("zero bonus", 'pay (SalariedWithBonus 100 0) == 100.0'),
        S("delegates to Salaried",
          lambda s: re.search(r"\bpay\s*\(\s*SalariedWithBonus\s+(\w+)\s+(\w+)\s*\)\s*=.*\bpay\s*(\(\s*Salaried\s+\1\s*\)|\$\s*Salaried\s+\1)", s) is not None, 2.0),
    ]),
]

Q3 = [
    Part("Q3(a) Maximal class + instances", 0.6, [
        S("class Maximal with maxC",
          lambda s: re.search(r"class\s+Maximal\s+\w+\s+where", s) is not None),
        S("instance for lists",
          lambda s: re.search(r"instance\s+Maximal\s+(\[\s*\]|\(\s*\[\s*\]\s*\))", s) is not None),
        S("instance for Maybe",
          lambda s: re.search(r"instance\s+Maximal\s+Maybe\b", s) is not None),
        T("list max (default ignored when non-empty)", 'maxC 100 [3,7,2] == (7 :: Int)'),
        T("empty list gives default", 'maxC 5 ([] :: [Int]) == 5'),
        T("Just gives contents", 'maxC 100 (Just 9) == (9 :: Int)'),
        T("Nothing gives default", 'maxC 5 (Nothing :: Maybe Int) == 5'),
        T("works on Char", "maxC 'a' \"hello\" == 'o'"),
        T("all-negative list", 'maxC 0 [-5,-2,-9] == (-2 :: Int)'),
    ]),
    Part("Q3(b) tests from sheet", 0.4, [
        T("maxC 0 [3,7,2] == 7", 'maxC 0 [3,7,2] == 7'),
        T("maxC 0 [] == 0", 'maxC 0 ([] :: [Int]) == 0'),
        T("maxC 0 (Just 9) == 9", 'maxC 0 (Just 9) == 9'),
        T("maxC 0 Nothing == 0", 'maxC 0 (Nothing :: Maybe Int) == 0'),
    ]),
]

RUBRIC = {"Q1": Q1, "Q2": Q2, "Q3": Q3}


# ----------------------------------------------------------------------------- running
def run_ghc_e(ghc, workdir, fname, expr):
    try:
        p = subprocess.run([ghc, "-e", expr, fname], cwd=workdir, capture_output=True,
                           text=True, timeout=TEST_TIMEOUT)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    out = (p.stdout or "").strip().splitlines()
    if p.returncode == 0 and out and out[-1].strip() == "True":
        return True, ""
    msg = (p.stderr or "").strip() or ("; ".join(out[-2:]) if out else "no output")
    return False, msg.splitlines()[0][:160] if msg else "failed"


def find_file(folder: Path, q: str):
    for f in folder.iterdir():
        if f.is_file() and f.name.lower() == f"{q.lower()}.hs":
            return f
    return None


def grade_question(ghc, folder: Path, q: str):
    """Return (list of (part, earned, max, [detail lines]))."""
    parts = RUBRIC[q]
    f = find_file(folder, q)
    if f is None:
        return [(p.name, 0.0, p.marks, ["file missing"]) for p in parts]
    raw = f.read_text(errors="replace")
    src = strip_comments(raw)
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(f, Path(tmp) / f"{q}.hs")
        # does the file load at all?
        ok, msg = run_ghc_e(ghc, tmp, f"{q}.hs", "True")
        load_err = None if ok else f"does not compile/load: {msg}"
        for p in parts:
            got = tot = 0.0
            det = [load_err] if load_err else []
            for c in p.checks:
                tot += c.weight
                if c.expr is not None:
                    passed, why = (False, "load error") if load_err else run_ghc_e(ghc, tmp, f"{q}.hs", c.expr)
                else:
                    try:
                        passed, why = bool(c.pred(src)), ""
                    except Exception as e:  # noqa
                        passed, why = False, f"check error {e}"
                if passed:
                    got += c.weight
                elif not load_err:
                    det.append(f"FAIL {c.desc}" + (f"  [{why}]" if why else ""))
            results.append((p.name, round(p.marks * got / tot, 3), p.marks, det))
    return results


def grade_student(ghc, folder: Path):
    rows = []
    for q in ("Q1", "Q2", "Q3"):
        rows += grade_question(ghc, folder, q)
    return rows


def discover(root: Path):
    if any(re.fullmatch(r"q\d\.hs", f.name.lower()) for f in root.iterdir() if f.is_file()):
        return [(root.name, root)]
    return sorted((d.name, d) for d in root.iterdir() if d.is_dir() and not d.name.startswith("."))


# ----------------------------------------------------------------------------- selftest
REFERENCE = {
"Q1.hs": '''filterByRating :: (Int -> Bool) -> [(String, Int)] -> [String]
filterByRating p items = [n | (n, r) <- items, p r]

wellRated :: [(String, Int)] -> [String]
wellRated = filterByRating (>= 70)

topRated :: [(String, Int)] -> [String]
topRated = filterByRating (>= 90)
''',
"Q2.hs": '''data Pay = Hourly Double Double | Salaried Double | Commission Double Double | SalariedWithBonus Double Double

pay :: Pay -> Double
pay (Hourly r h) = r * h
pay (Salaried s) = s
pay (Commission b s) = b + 0.05 * s
pay (SalariedWithBonus b x) = pay (Salaried b) + x

totalPay :: [Pay] -> Double
totalPay = sum . map pay
''',
"Q3.hs": '''class Maximal c where
  maxC :: Ord a => a -> c a -> a

instance Maximal [] where
  maxC d [] = d
  maxC _ xs = maximum xs

instance Maximal Maybe where
  maxC d Nothing = d
  maxC _ (Just x) = x
''',
}


def selftest(ghc):
    with tempfile.TemporaryDirectory() as tmp:
        for n, s in REFERENCE.items():
            (Path(tmp) / n).write_text(s)
        rows = grade_student(ghc, Path(tmp))
        total = sum(r[1] for r in rows)
        for name, got, mx, det in rows:
            print(f"{name:40s} {got:.2f}/{mx:.2f}  {'; '.join(det)}")
        print(f"TOTAL {total:.2f}/3.00")
        return abs(total - 3.0) < 1e-6


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Autograder for CS355 Lab 6 Batch B (Haskell)")
    ap.add_argument("root", nargs="?", help="folder with submissions")
    ap.add_argument("-o", "--out", default="marks.csv")
    ap.add_argument("-j", "--jobs", type=int, default=4)
    ap.add_argument("--ghc", default="ghc")
    ap.add_argument("--verbose", action="store_true", help="print failed checks per student")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if shutil.which(a.ghc) is None:
        sys.exit(f"error: '{a.ghc}' not found on PATH (use --ghc)")
    if a.selftest:
        sys.exit(0 if selftest(a.ghc) else 1)
    if not a.root:
        ap.error("give a submissions folder (or --selftest)")

    students = discover(Path(a.root))
    with ThreadPoolExecutor(max_workers=a.jobs) as ex:
        results = list(ex.map(lambda s: (s[0], grade_student(a.ghc, s[1])), students))

    cols = [p.name for q in RUBRIC.values() for p in q]
    with open(a.out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["student"] + cols + ["Q1", "Q2", "Q3", "total", "remarks"])
        for name, rows in results:
            m = [r[1] for r in rows]
            qs = [round(sum(m[0:2]), 2), round(sum(m[2:5]), 2), round(sum(m[5:7]), 2)]
            remarks = " | ".join(f"{r[0]}: {d}" for r in rows for d in r[3])
            w.writerow([name] + m + qs + [round(sum(m), 2), remarks])
            print(f"{name:25s} {sum(m):.2f}/3.00   Q1={qs[0]:.2f} Q2={qs[1]:.2f} Q3={qs[2]:.2f}")
            if a.verbose:
                for r in rows:
                    for d in r[3]:
                        print(f"    {r[0]}: {d}")
    print(f"\nWrote {a.out}")


if __name__ == "__main__":
    main()
