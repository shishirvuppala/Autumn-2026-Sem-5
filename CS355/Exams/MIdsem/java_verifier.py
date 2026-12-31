#!/usr/bin/env python3
"""
Check your Java answers (Q5, Q6) against the exact tests used for grading.

Usage:
    Put this file in the same folder as your Q5.java and Q6.java, then run
        python3 java_verifier.py
    or point it at another folder:
        python3 java_verifier.py path/to/folder

Your mark for each question is the number of its tests that pass (out of 6).

A test PASSES iff the test driver compiles together with your file, runs, and its
stdout (with leading/trailing whitespace stripped) equals the expected string exactly.
For every test you will see the output, or expected vs got, or the compiler /
runtime error. The file names must be exactly Q5.java and Q6.java.

Requires a JDK (javac and java on PATH).
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

V = "Vehicle with top speed = "

Q5_TESTS = [
    (
        "sample",
        "List<Vehicle> vs = List.of(new Car(180, 1200), new Motorcycle(600));\n"
        "System.out.println(VehicleUtils.fastestVehicle(vs));",
        V + "150.0",
    ),
    (
        "fastest_middle",
        "List<Vehicle> vs = List.of(new Car(150, 1500), new Motorcycle(300), new Car(135, 750), new Motorcycle(750), new Car(250, 2000));\n"
        "System.out.println(VehicleUtils.fastestVehicle(vs));",
        V + "180.0",
    ),
    (
        "fastest_last_arraylist",
        "List<Vehicle> vs = new ArrayList<>();\n"
        "vs.add(new Car(108, 1200)); vs.add(new Motorcycle(100)); vs.add(new Car(200, 1000)); vs.add(new Motorcycle(1500));\n"
        "System.out.println(VehicleUtils.fastestVehicle(vs));",
        V + "270.0",
    ),
    (
        "close_speeds",
        "List<Vehicle> vs = List.of(new Car(180, 1200), new Motorcycle(834));\n"
        "System.out.println(VehicleUtils.fastestVehicle(vs));",
        V + "150.12",
    ),
    (
        "zero_speeds",
        "List<Vehicle> vs = List.of(new Motorcycle(0), new Car(0, 1000));\n"
        "System.out.println(VehicleUtils.fastestVehicle(vs));",
        V + "0.0",
    ),
    (
        "vehicle_methods",
        "Vehicle c = new Car(300, 1200);\n"
        "System.out.println(c.topSpeed());\n"
        "System.out.println(c.fuelEfficiency());\n"
        "System.out.println(c);\n"
        "Vehicle m = new Motorcycle(125);\n"
        "System.out.println(m.topSpeed());\n"
        "System.out.println(m.fuelEfficiency());\n"
        "System.out.println(m);",
        "250.0\n5.0\n" + V + "250.0\n22.5\n97.5\n" + V + "22.5",
    ),
]

Q6_TESTS = [
    (
        "sample",
        "FileSystemItem f1 = new File(100);\n"
        "FileSystemItem f2 = new File(250);\n"
        "FileSystemItem inner = new Folder(List.of(f1, f2));\n"
        "FileSystemItem f3 = new File(50);\n"
        "FileSystemItem outer = new Folder(List.of(inner, f3));\n"
        "System.out.println(outer.size());",
        "400",
    ),
    (
        "single_file",
        "FileSystemItem f = new File(12345);\n" "System.out.println(f.size());",
        "12345",
    ),
    (
        "empty_folders",
        "FileSystemItem e = new Folder(List.of());\n"
        "FileSystemItem a = new Folder(List.of());\n"
        "FileSystemItem b = new Folder(List.of(new Folder(List.of())));\n"
        "FileSystemItem d = new Folder(List.of(a, b));\n"
        "System.out.println(e.size());\n"
        "System.out.println(d.size());",
        "0\n0",
    ),
    (
        "deep_nesting_100",
        "FileSystemItem cur = new File(1);\n"
        "for (int i = 1; i <= 100; i++) {\n"
        "    FileSystemItem f = new File(i);\n"
        "    cur = new Folder(List.of(cur, f));\n"
        "}\n"
        "System.out.println(cur.size());",
        "5051",
    ),
    (
        "repeated_calls",
        "FileSystemItem inner = new Folder(List.of(new File(10), new File(20)));\n"
        "FileSystemItem outer = new Folder(List.of(inner, new File(5), inner));\n"
        "System.out.println(inner.size());\n"
        "System.out.println(outer.size());\n"
        "System.out.println(outer.size());\n"
        "System.out.println(inner.size());",
        "30\n65\n65\n30",
    ),
    (
        "arraylist_mixed_tree",
        "List<FileSystemItem> docs = new ArrayList<>();\n"
        "docs.add(new File(1024)); docs.add(new File(2048));\n"
        "List<FileSystemItem> root = new ArrayList<>();\n"
        "root.add(new File(1));\n"
        "root.add(new Folder(docs));\n"
        "root.add(new Folder(List.of(new Folder(List.of(new File(4096))), new File(3))));\n"
        "root.add(new Folder(new ArrayList<>()));\n"
        "FileSystemItem r = new Folder(root);\n"
        "System.out.println(r.size());",
        "7172",
    ),
]

QUESTIONS = {"Q5": Q5_TESTS, "Q6": Q6_TESTS}


def clean_java_error(raw, tmp_dir):
    text = raw.replace(str(tmp_dir) + "/", "")
    return text.strip()


def run_java(folder, src_names, driver_name, driver_code, run_class):
    for name in src_names:
        if not (folder / name).exists():
            return None, f"file not found: {name}"

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for name in src_names:
            (tmp_path / name).write_text((folder / name).read_text())
        (tmp_path / driver_name).write_text(driver_code)

        try:
            compile_result = subprocess.run(
                ["javac"]
                + [str(tmp_path / n) for n in src_names]
                + [str(tmp_path / driver_name)],
                capture_output=True,
                text=True,
                timeout=20,
                cwd=tmp_path,
            )
            if compile_result.returncode != 0:
                return None, clean_java_error(compile_result.stderr, tmp_path)

            run_result = subprocess.run(
                ["java", "-cp", str(tmp_path), run_class],
                capture_output=True,
                text=True,
                timeout=10,
                cwd=tmp_path,
            )
            if run_result.returncode != 0:
                return None, clean_java_error(run_result.stderr, tmp_path)
            return run_result.stdout.strip(), None
        except FileNotFoundError:
            return None, "javac/java not found - is a JDK installed and on PATH?"
        except subprocess.TimeoutExpired:
            return None, "timed out (possible infinite loop)"


def driver_source(cls, body):
    indented = "\n".join("        " + line for line in body.splitlines())
    return (
        "import java.util.*;\n\n"
        f"class {cls} {{\n"
        "    public static void main(String[] args) {\n"
        f"{indented}\n"
        "    }\n"
        "}\n"
    )


def grade_question(folder, q, tests):
    src = f"{q}.java"
    if src not in os.listdir(folder):
        return [(False, f"file not found: {src}")] * len(tests)

    drivers = [
        (f"{q}T{i + 1:02d}", driver_source(f"{q}T{i + 1:02d}", body))
        for i, (_, body, _) in enumerate(tests)
    ]

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / src).write_text((folder / src).read_text(errors="replace"))
        for cls, code in drivers:
            (tmp / f"{cls}.java").write_text(code)
        try:
            ok = (
                subprocess.run(
                    ["javac", "-nowarn", "-d", str(tmp)]
                    + [str(p) for p in tmp.glob("*.java")],
                    capture_output=True,
                    text=True,
                    timeout=60,
                    cwd=tmp,
                ).returncode
                == 0
            )
        except subprocess.TimeoutExpired:
            ok = False

        results = []
        for (cls, code), (_, _, expected) in zip(drivers, tests):
            if ok:
                out, err = run_class(tmp, cls)
            else:
                out, err = run_java(folder, [src], f"{cls}.java", code, cls)
            results.append(judge(out, err, expected))
        return results


def run_class(tmp, cls):
    try:
        r = subprocess.run(
            ["java", "-Xss8m", "-cp", str(tmp), cls],
            capture_output=True,
            text=True,
            timeout=10,
            cwd=tmp,
        )
    except subprocess.TimeoutExpired:
        return None, "timed out (possible infinite loop)"
    if r.returncode != 0:
        return None, clean_java_error(r.stderr, tmp)
    return r.stdout.strip(), None


def judge(out, err, expected):
    if err is not None:
        return False, "ERROR:\n" + err
    if out == expected:
        return True, "output: " + out.replace("\n", " | ")
    return False, f"expected: {expected!r}\ngot:      {out!r}"


def report(res):
    log = []
    for q, ts in QUESTIONS.items():
        log.append(f"=== {q}: {sum(p for p, _ in res[q])}/{len(ts)} ===")
        for (name, _, _), (passed, detail) in zip(ts, res[q]):
            log.append(f"[{'PASS' if passed else 'FAIL'}] {q} {name}")
            log.extend("    " + line for line in detail.splitlines())
        log.append("")
    return log


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    if not folder.is_dir():
        sys.exit(f"not a folder: {folder}")
    for tool in ("javac", "java"):
        if shutil.which(tool) is None:
            sys.exit(f"{tool} not found - is a JDK installed and on PATH?")

    print(f"checking {folder}\n")
    res = {q: grade_question(folder, q, ts) for q, ts in QUESTIONS.items()}
    print("\n".join(report(res)))
    print(
        "marks: "
        + "  ".join(f"{q} {sum(p for p, _ in r)}/{len(r)}" for q, r in res.items())
    )


if __name__ == "__main__":
    main()
