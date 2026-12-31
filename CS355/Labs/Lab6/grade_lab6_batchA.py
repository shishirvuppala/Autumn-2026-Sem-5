#!/usr/bin/env python3
"""
Autograder for CS355 Lab 6 (Batch A, Haskell): Q1.hs, Q2.hs, Q3.hs  (3 marks total)

Layout it accepts (auto-detected):
  A)  submissions/Q1.hs Q2.hs Q3.hs                  -> one student
  B)  submissions/<student>/Q1.hs Q2.hs Q3.hs        -> one folder per student

Usage:
  python3 grade_lab6.py submissions/                 # grade everyone
  python3 grade_lab6.py submissions/ -o marks.csv -j 4 --verbose
  python3 grade_lab6.py --selftest                   # sanity-check grader with reference solutions

How it works:
  * Behaviour: each test is one `ghc -e "<Bool expr>" QN.hs` call, so a type error or
    missing function fails only that test (not the whole question).
  * Structure: light regex checks on the comment-stripped source (list comprehension used,
    popular/viral built on filterByListens, Square delegates to Rectangle, instances exist).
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
Q1 = [
    Part("Q1(a) filterByListens", 0.5, [
        T("example from sheet", 'filterByListens (>= 1000) [("A",500),("B",1500),("C",2000000)] == ["B","C"]'),
        T("empty list", 'null (filterByListens (> 10) [])'),
        T("different predicate", 'filterByListens (< 600) [("A",500),("B",1500)] == ["A"]'),
        T("order preserved", 'filterByListens (const True) [("z",1),("a",2),("m",3)] == ["z","a","m"]'),
        T("nothing matches", 'null (filterByListens (> 99) [("a",1),("b",2)])'),
        S("uses a list comprehension",
          lambda s: re.search(r"\[[^\]]*\|[^\]]*<-", get_def(s, "filterByListens")) is not None, 2.0),
    ]),
    Part("Q1(b) popularSongs / viralSongs", 0.5, [
        T("popularSongs boundary", 'popularSongs [("A",999),("B",1000),("C",1001)] == ["B","C"]'),
        T("popularSongs empty", 'null (popularSongs [])'),
        T("viralSongs boundary", 'viralSongs [("A",999999),("B",1000000),("C",5000000)] == ["B","C"]'),
        T("viralSongs excludes merely popular", 'viralSongs [("B",1500),("C",2000000)] == ["C"]'),
        S("popularSongs built on filterByListens (no comprehension)",
          lambda s: "filterByListens" in get_def(s, "popularSongs") and "<-" not in get_def(s, "popularSongs")),
        S("viralSongs built on filterByListens (no comprehension)",
          lambda s: "filterByListens" in get_def(s, "viralSongs") and "<-" not in get_def(s, "viralSongs")),
    ]),
]

Q2 = [
    Part("Q2(a) Shape + area", 0.4, [
        T("rectangle", 'area (Rectangle 3 4) == 12.0'),
        T("circle r=1", 'abs (area (Circle 1) - pi) < 1e-9'),
        T("circle r=2.5", 'abs (area (Circle 2.5) - pi*6.25) < 1e-9'),
        T("triangle", 'area (Triangle 6 4) == 12.0'),
        S("data Shape has Circle/Rectangle/Triangle",
          lambda s: re.search(r"data\s+Shape\b", s) and all(c in s for c in ("Circle", "Rectangle", "Triangle"))),
        S("area uses pattern matching per constructor",
          lambda s: all(re.search(rf"\barea\s*\(\s*{c}\b", s) for c in ("Circle", "Rectangle", "Triangle"))),
    ]),
    Part("Q2(b) totalArea", 0.3, [
        T("empty", 'totalArea [] == 0'),
        T("single", 'totalArea [Rectangle 2 5] == 10.0'),
        T("mixed", 'totalArea [Triangle 2 3, Rectangle 1 1, Rectangle 2 2] == 8.0'),
        T("circle sum", 'abs (totalArea [Circle 1, Circle 1] - 2*pi) < 1e-9'),
    ]),
    Part("Q2(c) Square", 0.3, [
        T("Square area", 'area (Square 3) == 9.0'),
        T("sheet example", 'totalArea [Rectangle 3 4, Square 5] == 37.0'),
        T("square in mixed list", 'totalArea [Triangle 2 3, Rectangle 1 1, Square 2] == 8.0'),
        S("Square delegates to Rectangle",
          lambda s: re.search(r"\barea\s*\(\s*Square\s+(\w+)\s*\)\s*=\s*area\s*(\(\s*Rectangle\s+\1\s+\1\s*\)|\$\s*Rectangle\s+\1\s+\1)", s) is not None, 2.0),
    ]),
]

Q3 = [
    Part("Q3(a) Summable class + instances", 0.6, [
        S("class Summable c with sumC",
          lambda s: re.search(r"class\s+Summable\s+\w+\s+where", s) is not None),
        S("instance for lists",
          lambda s: re.search(r"instance\s+Summable\s+(\[\s*\]|\(\s*\[\s*\]\s*\))", s) is not None),
        S("instance for Maybe",
          lambda s: re.search(r"instance\s+Summable\s+Maybe\b", s) is not None),
        T("list of Doubles", 'sumC [1.5,2.5] == (4.0 :: Double)'),
        T("empty list", 'sumC ([] :: [Int]) == 0'),
        T("Just Double", 'sumC (Just 2.5) == (2.5 :: Double)'),
        T("Nothing Double", 'sumC (Nothing :: Maybe Double) == 0'),
        T("longer list", 'sumC [1..100] == (5050 :: Integer)'),
    ]),
    Part("Q3(b) tests from sheet", 0.4, [
        T("sumC [1,2,3] == 6", 'sumC [1,2,3] == 6'),
        T("sumC (Just 42) == 42", 'sumC (Just 42) == 42'),
        T("sumC Nothing == 0", 'sumC (Nothing :: Maybe Int) == 0'),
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
"Q1.hs": '''filterByListens :: (Int -> Bool) -> [(String, Int)] -> [String]
filterByListens p songs = [t | (t, n) <- songs, p n]

popularSongs :: [(String, Int)] -> [String]
popularSongs = filterByListens (>= 1000)

viralSongs :: [(String, Int)] -> [String]
viralSongs = filterByListens (>= 1000000)
''',
"Q2.hs": '''data Shape = Circle Double | Rectangle Double Double | Triangle Double Double | Square Double

area :: Shape -> Double
area (Circle r) = pi * r * r
area (Rectangle w h) = w * h
area (Triangle b h) = 0.5 * b * h
area (Square s) = area (Rectangle s s)

totalArea :: [Shape] -> Double
totalArea = sum . map area
''',
"Q3.hs": '''class Summable c where
  sumC :: Num a => c a -> a

instance Summable [] where
  sumC = foldr (+) 0

instance Summable Maybe where
  sumC Nothing = 0
  sumC (Just x) = x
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
    ap = argparse.ArgumentParser(description="Autograder for CS355 Lab 6 Batch A (Haskell)")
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
