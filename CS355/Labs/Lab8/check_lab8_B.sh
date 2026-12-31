#!/usr/bin/env bash
# Self-check for Lab 8 (Batch B).
# Put this file in the same folder as Q1.scm, Q2.scm and Q3.scm and run:
#     bash check_lab8_B.sh
# It contains NO solutions: it only checks that your evaluators behave as the
# questions ask. It makes a few temporary files named .Q8Chk_* in this folder
# and deletes them when it finishes.
# (If racket is not on your PATH:  RACKET=/path/to/racket bash check_lab8_B.sh)

RACKET="${RACKET:-racket}"
BATCH="B"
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
2|(4 1)|(+ 3 4): eval-count and lookup-count|expected (eval-count lookup-count) = (4 1): only + is a variable lookup|(begin (reset-counts!) (ev~ '(+ 3 4)) (list eval-count lookup-count))
3|(4 1 1)|((lambda (x) x) 5): eval, lookup, scan counts|expected (4 1 1)|(begin (reset-counts!) (ev~ '((lambda (x) x) 5)) (list eval-count lookup-count scan-count))
4|(5 1 2)|((lambda (a b) b) 1 2): eval, lookup, scan counts|expected (5 1 2): scan is called once per slot examined|(begin (reset-counts!) (ev~ '((lambda (a b) b) 1 2)) (list eval-count lookup-count scan-count))
5|(7 1 3)|nested lambdas, looking up a in the outer frame|expected (7 1 3): scan is also called on the frame that is exhausted|(begin (reset-counts!) (ev~ '((lambda (a) ((lambda (b) a) 2)) 1)) (list eval-count lookup-count scan-count))
6|ok|define sum-list||(ev~ '(define (sum-list lst) (if (null? lst) 0 (+ (car lst) (sum-list (cdr lst))))))
7|15|(sum-list '(1 2 3 4 5)) still gives 15|your changes must not change what the evaluator returns|(ev~ '(sum-list (quote (1 2 3 4 5))))
8|(78 43)|(sum-list '(1 2 3 4 5)): eval-count and lookup-count|count every call of lookup-variable-value|(begin (reset-counts!) (ev~ '(sum-list (quote (1 2 3 4 5)))) (list eval-count lookup-count))
9|(148 83)|(sum-list '(1 2 ... 10)): eval-count and lookup-count||(begin (reset-counts!) (ev~ '(sum-list (quote (1 2 3 4 5 6 7 8 9 10)))) (list eval-count lookup-count))
10|(0 0 0)|reset-counts! sets all three counters back to 0|reset-counts! must reset all three counters|(begin (reset-counts!) (list eval-count lookup-count scan-count))
TESTS_END
)"

group Q2.scm 'Q2  a new special form (Q2.scm)' "$(cat <<'TESTS_END'
a1|#t|(and) = true|(and) with no operands is true|(ev~ '(and))
a2|5|(and 5) = 5|a single operand: its value|(ev~ '(and 5))
a3|3|(and 1 2 3) = 3  (value of the last operand)|if all are true, the value of the last operand|(ev~ '(and 1 2 3))
a4|#f|(and 1 false 3) = false|any false operand makes the whole and false|(ev~ '(and 1 false 3))
a5|0|and stops at the first false operand|operands after the first false one must not be evaluated|(begin (ev~ '(define za 0)) (ev~ '(and false (set! za 1))) (ev~ 'za))
a6|10|and evaluates operands left to right|left to right: (0+1) then *10|(begin (ev~ '(and (set! za (+ za 1)) (set! za (* za 10)))) (ev~ 'za))
a7|#t|(and (> 2 1) (> 3 2)) = true||(ev~ '(and (> 2 1) (> 3 2)))
r1|7|regression: (+ 3 4) = 7|the rest of the evaluator must keep working|(ev~ '(+ 3 4))
r2|55|regression: (sum-powers 1 5 2) = 55|the rest of the evaluator must keep working|(ev~ '(sum-powers 1 5 2))
r3|2|regression: cond with else|the rest of the evaluator must keep working|(ev~ '(cond ((> 1 2) 1) (else 2)))
r4|25|regression: lambda application|the rest of the evaluator must keep working|(ev~ '((lambda (x) (* x x)) 5))
TESTS_END
)"

group Q3.scm 'Q3  changed semantics (Q3.scm)' "$(cat <<'TESTS_END'
g1|ok|top level: (set! zq 10) on an unbound name is accepted|set! of an unbound name must no longer be an error|(ev~ '(set! zq 10))
g2|10|... and zq is now 10|the new variable must live in the global frame|(ev~ 'zq)
g3|20|inside a procedure: set! of an unbound name creates a global|the new binding goes into the GLOBAL frame, not the procedure's frame|(begin (ev~ '(define (zset) (set! zr 20))) (ev~ '(zset)) (ev~ 'zr))
g4|2|set! of an existing global still updates it||(begin (ev~ '(define zy 1)) (ev~ '(set! zy 2)) (ev~ 'zy))
g5|5|set! of a parameter changes the parameter|an existing local binding must be updated as before|(begin (ev~ '(define (zg x) (set! x 5) x)) (ev~ '(define zx0 1)) (ev~ '(zg zx0)))
g6|1|... and does not touch the global with the same value||(ev~ 'zx0)
g7|99|a parameter shadows a global of the same name||(begin (ev~ '(define zw 1)) (ev~ '(define (zh zw) (set! zw 99) zw)) (ev~ '(zh 5)))
g8|1|... and the global zw is unchanged|set! must find the NEAREST binding first|(ev~ 'zw)
g9|2|a counter closure still works|set! on a local of an enclosing procedure must update that local|(begin (ev~ '(define (zmake) (define n 0) (lambda () (set! n (+ n 1)) n))) (ev~ '(define zc (zmake))) (ev~ '(zc)) (ev~ '(zc)))
g10|ERR|n (local to zmake) did not leak into the global frame|only genuinely unbound names get a new global|(ev~ 'n)
g11|7|a procedure sees the new global||(begin (ev~ '(define (zread) zs)) (ev~ '(set! zs 7)) (ev~ '(zread)))
g12|ERR|reading an unbound variable is still an error|only set! changes; looking up an unbound name must still be an error|(ev~ 'zundefined)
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
