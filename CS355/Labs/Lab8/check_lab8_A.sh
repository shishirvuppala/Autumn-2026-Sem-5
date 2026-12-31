#!/usr/bin/env bash
# Self-check for Lab 8 (Batch A).
# Put this file in the same folder as Q1.scm, Q2.scm and Q3.scm and run:
#     bash check_lab8_A.sh
# It contains NO solutions: it only checks that your evaluators behave as the
# questions ask. It makes a few temporary files named .Q8Chk_* in this folder
# and deletes them when it finishes.
# (If racket is not on your PATH:  RACKET=/path/to/racket bash check_lab8_A.sh)

RACKET="${RACKET:-racket}"
BATCH="A"
pass=0; fail=0
if ! command -v "$RACKET" >/dev/null 2>&1; then
  echo "Cannot find the 'racket' command. Ask a TA (or set RACKET=/path/to/racket)."; exit 2
fi
cleanup() { rm -f .Q8Chk_*; }
trap cleanup EXIT
cleanup

ok()  { pass=$((pass+1)); printf '  PASS  %s\n' "$1"; }
bad() { fail=$((fail+1)); printf '  FAIL  %s\n' "$1"; [ -n "${2:-}" ] && printf '        -> %s\n' "$2"; [ -n "${3:-}" ] && printf '%s\n' "$3" | head -${LINES_SHOWN:-8} | sed 's/^/        | /'; }

# The harness loads your file as a module, then evaluates each test in it.
cat > .Q8Chk_harness.rkt <<'HARNESS'
#lang racket/base
(print-mpair-curly-braces #f)
(define file (vector-ref (current-command-line-arguments) 0))
(define tests-file (vector-ref (current-command-line-arguments) 1))
(define path (path->complete-path file))
(dynamic-require path #f)
(define ns (module->namespace path))
(eval '(define (ev~ e) (myeval e the-global-environment)) ns)
(define (run id body)
  (display "R:") (display id) (display ":")
  (display (with-handlers ((exn:fail? (lambda (e) (string-append "ERR " (exn-message e)))))
             (eval body ns)))
  (newline))
(call-with-input-file tests-file
  (lambda (in)
    (let loop ()
      (let ((t (read in)))
        (unless (eof-object? t)
          (run (car t) (cadr t))
          (loop))))))
HARNESS

# group FILE TITLE TESTS   (TESTS: lines  id|expected|description|hint|scheme-body)
group() {
  local file="$1" title="$2" tests="$3"
  echo
  echo "== $title"
  if [ ! -f "$file" ]; then bad "$file exists" "put $file in this folder"; return; fi
  if ! head -1 "$file" | grep -q '^#lang sicp'; then
    bad "$file starts with '#lang sicp'" "keep the first line of interpreter.scm: #lang sicp"; return
  fi
  printf '%s\n' "$tests" | while IFS='|' read -r id expected desc hint body; do
    [ -z "$id" ] && continue
    printf '(%s %s)\n' "$id" "$body"
  done | sed 's/^(\([A-Za-z0-9]*\) /(|\1| /' > .Q8Chk_tests.txt
  local out rc
  out=$(timeout 60 "$RACKET" .Q8Chk_harness.rkt "$file" .Q8Chk_tests.txt 2>&1); rc=$?
  if [ $rc -eq 124 ]; then bad "$file runs" "it did not finish within 60 seconds (an infinite loop?)"; return; fi
  if ! printf '%s\n' "$out" | grep -q '^R:'; then
    bad "$file runs" "it stopped with an error before the checks could run:" "$(printf '%s\n' "$out" | sed 's/\x1b\[[0-9;]*[A-Za-z]//g')"; return
  fi
  ok "$file runs"
  printf '%s\n' "$tests" | while IFS='|' read -r id expected desc hint body; do
    [ -z "$id" ] && continue
    got=$(printf '%s\n' "$out" | grep -a "^R:$id:" | tail -1 | sed "s/^R:$id://" | tr -cd '[:print:]')
    if [ "$expected" = "ERR" ]; then
      case "$got" in ERR*) echo "PASS|$desc" ;; *) echo "FAIL|$desc|${hint:+$hint; }got: ${got:-<nothing>}" ;; esac
    elif [ "$got" = "$expected" ]; then echo "PASS|$desc"
    else echo "FAIL|$desc|${hint:+$hint; }expected $expected, got: ${got:-<nothing>}"; fi
  done > .Q8Chk_results.txt
  while IFS='|' read -r verdict desc detail; do
    if [ "$verdict" = PASS ]; then ok "$desc"; else bad "$desc" "$detail"; fi
  done < .Q8Chk_results.txt
  rm -f .Q8Chk_results.txt .Q8Chk_tests.txt
}

echo "Lab 8 self-check (Batch $BATCH)"

group Q1.scm 'Q1  counters in the evaluator (Q1.scm)' "$(cat <<'TESTS_END'
1|7|the evaluator still computes (+ 3 4) = 7|your changes must not change what the evaluator returns|(ev~ '(+ 3 4))
2|(4 0 1)|counts for (+ 3 4): myeval calls, compound, primitive|expected (eval compound primitive) = (4 0 1)|(begin (reset-counts!) (ev~ '(+ 3 4)) (list eval-count compound-count primitive-count))
3|(4 1 0)|counts for ((lambda (x) x) 5)|expected (4 1 0)|(begin (reset-counts!) (ev~ '((lambda (x) x) 5)) (list eval-count compound-count primitive-count))
4|55|(sum-powers 1 5 2) still gives 55|your changes must not change what the evaluator returns|(ev~ '(sum-powers 1 5 2))
5|(151 17 21)|counts for (sum-powers 1 5 2)|see where myeval and myapply are called|(begin (reset-counts!) (ev~ '(sum-powers 1 5 2)) (list eval-count compound-count primitive-count))
6|(281 32 41)|counts for (sum-powers 1 10 2)|see where myeval and myapply are called|(begin (reset-counts!) (ev~ '(sum-powers 1 10 2)) (list eval-count compound-count primitive-count))
7|ok|define fib (given in the sheet)||(ev~ '(define (fib n) (if (> n 1) (+ (fib (- n 1)) (fib (- n 2))) n)))
8|(184 15 36)|counts for (fib 5)|count every call of myeval, including the ones made on the cond->if / sequence paths|(begin (reset-counts!) (ev~ '(fib 5)) (list eval-count compound-count primitive-count))
9|(309 25 61)|counts for (fib 6)||(begin (reset-counts!) (ev~ '(fib 6)) (list eval-count compound-count primitive-count))
10|(509 41 101)|counts for (fib 7)||(begin (reset-counts!) (ev~ '(fib 7)) (list eval-count compound-count primitive-count))
11|13|(fib 7) still gives 13||(ev~ '(fib 7))
12|(0 0 0)|reset-counts! sets all three counters back to 0|reset-counts! must reset all three counters|(begin (reset-counts!) (list eval-count compound-count primitive-count))
TESTS_END
)"

group Q2.scm 'Q2  a new special form (Q2.scm)' "$(cat <<'TESTS_END'
l1|7|(let ((x 3) (y 4)) (+ x y)) = 7|let = a lambda applied to the values|(ev~ '(let ((x 3) (y 4)) (+ x y)))
l2|1|let evaluates all values in the OUTER environment|(let ((x 2) (y x)) ...) must see the OUTER x for y|(ev~ '(let ((x 1)) (let ((x 2) (y x)) y)))
l3|5|(let () 5) = 5|an empty binding list must work|(ev~ '(let () 5))
l4|20|let with two body expressions|the body is a sequence|(ev~ '(let ((x 1)) (set! x (+ x 1)) (* x 10)))
l5|7|closure created inside a let||(begin (ev~ '(define (zadder n) (let ((m n)) (lambda (k) (+ k m))))) (ev~ '((zadder 3) 4)))
l6|ERR|let variables are not visible outside the let|the let variables must live only in the new frame|(begin (ev~ '(let ((zqq 1)) zqq)) (ev~ 'zqq))
r1|7|regression: (+ 3 4) = 7|the rest of the evaluator must keep working|(ev~ '(+ 3 4))
r2|55|regression: (sum-powers 1 5 2) = 55|the rest of the evaluator must keep working|(ev~ '(sum-powers 1 5 2))
r3|2|regression: cond with else|the rest of the evaluator must keep working|(ev~ '(cond ((> 1 2) 1) (else 2)))
r4|25|regression: lambda application|the rest of the evaluator must keep working|(ev~ '((lambda (x) (* x x)) 5))
TESTS_END
)"

group Q3.scm 'Q3  changed semantics (Q3.scm)' "$(cat <<'TESTS_END'
o1|6|(+ (znote 1) (znote 2) (znote 3)) = 6|the value must not change|(begin (ev~ '(define zlog '())) (ev~ '(define (znote x) (begin (set! zlog (cons x zlog)) x))) (ev~ '(+ (znote 1) (znote 2) (znote 3))))
o2|(1 2 3)|operands are evaluated RIGHT to LEFT (log of the calls)|the last operand must be evaluated first|(ev~ 'zlog)
o3|6|((lambda (a b) (- a b)) (znote 10) (znote 4)) = 6|each argument must still end up in its own parameter|(begin (ev~ '(set! zlog '())) (ev~ '((lambda (a b) (- a b)) (znote 10) (znote 4))))
o4|(10 4)|right-to-left also for compound procedures|the last operand must be evaluated first|(ev~ 'zlog)
o5|7|nested applications: (+ (znote 1) (* (znote 2) (znote 3))) ||(begin (ev~ '(set! zlog '())) (ev~ '(+ (znote 1) (* (znote 2) (znote 3)))))
o6|(1 2 3)|nested applications also go right to left|at every level, the last operand goes first|(ev~ 'zlog)
o7|(1 2 3)|operands stay in the right positions: (cons 1 (cons 2 (cons 3 '())))|the order of the VALUES list must not change|(ev~ '(cons 1 (cons 2 (cons 3 '()))))
o8|5|an application with no operands|an empty operand list must still work|(ev~ '((lambda () 5)))
r1|7|regression: (+ 3 4) = 7|the rest of the evaluator must keep working|(ev~ '(+ 3 4))
r2|55|regression: (sum-powers 1 5 2) = 55|the rest of the evaluator must keep working|(ev~ '(sum-powers 1 5 2))
r3|2|regression: cond with else|the rest of the evaluator must keep working|(ev~ '(cond ((> 1 2) 1) (else 2)))
r4|25|regression: lambda application|the rest of the evaluator must keep working|(ev~ '((lambda (x) (* x x)) 5))
TESTS_END
)"

echo
echo "Summary: $pass passed, $fail failed"
echo "(Passing this script is a good sign, not the grade: the TA will read your files and ask questions.)"
[ $fail -eq 0 ]
