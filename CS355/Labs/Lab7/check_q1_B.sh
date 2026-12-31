#!/usr/bin/env bash
# Self-check for Lab 7, Q1 (Batch B).
# Put this file next to your Q1.hs and Q1Bad.hs and run:   bash check_q1_B.sh
# It contains NO solutions: it only checks that your files behave as the
# question asks. It creates a few temporary files named Q1Chk*.hs / .q1build
# in this folder and deletes them when it finishes.
# (Advanced: GHC_CMD="..." changes how files are checked; default below.)

BATCH="B"
GHC_CMD="${GHC_CMD:-ghc -fforce-recomp -outputdir .q1build}"
PLAIN="${PLAIN:-0}"           # maintainers only: skip LH, check plain compilation
if [ "$PLAIN" = 1 ]; then PRAGMA=""; else PRAGMA="{-# OPTIONS_GHC -fplugin=LiquidHaskell #-}"; fi
pass=0; fail=0; warn=0

if [ "$BATCH" = "A" ]; then
  CLAMP=clampPct;  LO=0; HI=100; MID=42
  DIV=splitBill;   CHECK=splitCheck; STEP=bumpUp
  DIV_OK="120 4";  DIV_ONE="0 1"; DIV_ZERO="120 0"; DIV_NEGP="120 (-3)"; DIV_NEGT="(-120) 4"
  CHECK_OK="120 4"; CHECK_OKV="Just 30"; CHECK_ZERO="120 0"; CHECK_NEGT="(-10) 2"
  STEP_OVER=101;   STEP_V1="95"; STEP_R1="100"; STEP_V2="40"; STEP_R2="50"; STEP_V3="100"; STEP_R3="100"
  DIV_NAME="splitBill"; STEP_NAME="bumpUp"; CLAMP_NAME="clampPct"
else
  CLAMP=clampHour; LO=0; HI=23;  MID=9
  DIV=perSlot;     CHECK=planSlots; STEP=nextHour
  DIV_OK="90 3";   DIV_ONE="0 1"; DIV_ZERO="90 0";  DIV_NEGP="90 (-3)";  DIV_NEGT="(-90) 3"
  CHECK_OK="90 3"; CHECK_OKV="Just 30"; CHECK_ZERO="90 0"; CHECK_NEGT="(-10) 2"
  STEP_OVER=24;    STEP_V1="23"; STEP_R1="0";   STEP_V2="7";  STEP_R2="8";  STEP_V3="0";   STEP_R3="1"
  DIV_NAME="perSlot"; STEP_NAME="nextHour"; CLAMP_NAME="clampHour"
fi

cleanup() { rm -rf .q1build Q1Chk*.hs Q1Chk*.hi Q1Chk*.o; }
trap cleanup EXIT
cleanup

ok()   { pass=$((pass+1)); printf '  PASS  %s\n' "$1"; }
bad()  { fail=$((fail+1)); printf '  FAIL  %s\n' "$1"; [ -n "${2:-}" ] && printf '        -> %s\n' "$2"; [ -n "${3:-}" ] && printf '%s\n' "$3" | head -${LINES_SHOWN:-18} | sed 's/^/        | /'; }
note() { warn=$((warn+1)); printf '  NOTE  %s\n' "$1"; }

run_ghc() { $GHC_CMD "$@" 2>&1 | sed $'s/\x1b\\[[0-9;]*[A-Za-z]//g' | tr -d '\r'; return ${PIPESTATUS[0]}; }

# expect_safe MODULEFILE description hint
expect_safe() {
  out=$(run_ghc "$1"); rc=$?
  if [ "$PLAIN" = 1 ]; then
    [ $rc -eq 0 ] && ok "$2" || bad "$2" "$3" "$out"
  elif [ $rc -eq 0 ] && printf '%s' "$out" | grep -q 'SAFE' && ! printf '%s' "$out" | grep -q 'UNSAFE'; then
    ok "$2"
  else bad "$2" "$3" "$out"; fi
}
# expect_unsafe MODULEFILE description hint
expect_unsafe() {
  out=$(run_ghc "$1"); rc=$?
  if [ "$PLAIN" = 1 ]; then
    [ $rc -eq 0 ] && ok "$2 (plain mode: compiles)" || bad "$2" "$3" "$out"
  elif [ $rc -ne 0 ] && printf '%s' "$out" | grep -q 'UNSAFE'; then
    ok "$2"
  elif [ $rc -ne 0 ]; then
    bad "$2" "this was rejected, but not by Liquid Haskell's refinement check (a compile error?): $3" "$out"
  else bad "$2" "$3" "$out"; fi
}

echo "Lab 7 Q1 self-check (Batch $BATCH)"
echo

# ---------------------------------------------------------------- files
echo "== Files"
for f in Q1.hs Q1Bad.hs; do
  [ -f "$f" ] && ok "$f exists" || bad "$f exists" "put $f in this folder"
done
if [ ! -f Q1.hs ]; then echo; echo "Cannot continue without Q1.hs."; exit 1; fi
[ "$PLAIN" = 1 ] || head -5 Q1.hs | grep -q 'fplugin=LiquidHaskell' && ok "Q1.hs starts with the LiquidHaskell plugin pragma" \
  || bad "Q1.hs pragma" "the first lines of every file must be {-# OPTIONS_GHC -fplugin=LiquidHaskell #-}"
grep -q '^module Q1 *where' Q1.hs && ok "Q1.hs has the header 'module Q1 where'" \
  || bad "Q1.hs module header" "add the line: module Q1 where"
if grep -n -E 'assume|ignore|lazy|--no-|trustworthy' Q1.hs | grep -v '^[0-9]*:[[:space:]]*--' >/dev/null; then
  bad "Q1.hs does not silence Liquid Haskell" "remove assume / ignore / lazy / --no-... from Q1.hs; the spec must be satisfied, not switched off" \
    "$(grep -n -E 'assume|ignore|lazy|--no-|trustworthy' Q1.hs)"
else ok "Q1.hs does not silence Liquid Haskell (no assume / ignore / lazy / --no-...)"; fi

# ---------------------------------------------------------------- Q1.hs accepted
echo
echo "== Your Q1.hs (all three parts) is accepted by Liquid Haskell"
out=$(run_ghc Q1.hs); rc=$?
if [ "$PLAIN" = 1 ]; then [ $rc -eq 0 ] && Q1_SAFE=1 || Q1_SAFE=0
elif [ $rc -eq 0 ] && printf '%s' "$out" | grep -q 'SAFE' && ! printf '%s' "$out" | grep -q 'UNSAFE'; then Q1_SAFE=1
else Q1_SAFE=0; fi
if [ "$Q1_SAFE" = 1 ]; then ok "Q1.hs is SAFE"
else bad "Q1.hs is SAFE" "read the error below: it shows the code, the type LH inferred, and the type it required" "$out"; fi

# ---------------------------------------------------------------- Q1Bad.hs rejected
echo
echo "== Your Q1Bad.hs is rejected (it should hold the versions LH must refuse)"
if [ -f Q1Bad.hs ]; then
  expect_unsafe Q1Bad.hs "Q1Bad.hs is UNSAFE" "Q1Bad.hs should contain the plain (unrefined) division and the buggy version from part (c); LH must reject them"
  out=$(run_ghc Q1Bad.hs)
  if [ "$PLAIN" != 1 ]; then
    lines=$(printf '%s' "$out" | grep -o -E 'Q1Bad\.hs:[0-9]+' | sort -u | wc -l | tr -d ' ')
    printf '        (Liquid Haskell flagged %s place(s) in Q1Bad.hs. Check that one is your division in part (b) and one is your function in part (c).)\n' "$lines"
  fi
  grep -q 'div' Q1Bad.hs && ok "Q1Bad.hs contains a division (part b)" || note "Q1Bad.hs has no 'div' - part (b) asks you to keep the plain division there"
fi

if [ "$Q1_SAFE" != 1 ] && [ "$PLAIN" != 1 ]; then
  echo
  echo "The remaining checks need Q1.hs to be SAFE first. Fix it and run this script again."
  echo "Summary: $pass passed, $fail failed"
  exit 1
fi

# ---------------------------------------------------------------- client programs
LOW_HIGH="{v:Int | $LO <= v && v <= $HI}"

# Calls that your specs must ACCEPT
cat > Q1ChkOk.hs <<EOF
$PRAGMA
module Q1ChkOk where
import Q1

{-@ clampLow :: $LOW_HIGH @-}
clampLow :: Int
clampLow = $CLAMP (-1000)

{-@ clampHigh :: $LOW_HIGH @-}
clampHigh :: Int
clampHigh = $CLAMP 1000

{-@ clampMid :: $LOW_HIGH @-}
clampMid :: Int
clampMid = $CLAMP $MID

divTypical :: Int
divTypical = $DIV $DIV_OK

divOneAndZero :: Int
divOneAndZero = $DIV $DIV_ONE

{-@ stepLow :: $LOW_HIGH @-}
stepLow :: Int
stepLow = $STEP $LO

{-@ stepHigh :: $LOW_HIGH @-}
stepHigh :: Int
stepHigh = $STEP $HI
EOF

mkclient() { # name expression-line
  cat > "Q1Chk$1.hs" <<EOF
$PRAGMA
module Q1Chk$1 where
import Q1

bad :: Int
bad = $2
EOF
}
mkclient DivZero  "$DIV $DIV_ZERO"
mkclient DivNegP  "$DIV $DIV_NEGP"
mkclient DivNegT  "$DIV $DIV_NEGT"
mkclient StepOver "$STEP $STEP_OVER"

echo
echo "== Part (a): $CLAMP_NAME  (result must be provably in $LO..$HI)"
expect_safe Q1ChkOk.hs "calls to $CLAMP_NAME are accepted, and the result is proved to lie in $LO..$HI (also for very negative / very large inputs)" \
  "your spec for $CLAMP_NAME must promise a result in $LO..$HI for ANY Int input; if the error mentions clamp*, fix part (a); if it mentions $DIV_NAME or $STEP_NAME, see parts (b)/(c)"

echo
echo "== Part (b): $DIV_NAME's precondition"
echo "   (each call below should be REJECTED by Liquid Haskell)"
expect_unsafe Q1ChkDivZero.hs  "$DIV_NAME $DIV_ZERO is rejected (division by zero)" "your spec must not allow the number of people/slots to be 0"
expect_unsafe Q1ChkDivNegP.hs  "$DIV_NAME $DIV_NEGP is rejected (negative divisor)" "the divisor must be strictly positive"
expect_unsafe Q1ChkDivNegT.hs  "$DIV_NAME $DIV_NEGT is rejected (negative amount)" "the first argument must be non-negative, as the question says"
echo "   (and the ordinary calls in the 'accepted' group above, e.g. $DIV_NAME $DIV_OK and $DIV_NAME $DIV_ONE, must still be ACCEPTED)"

echo
echo "== Part (c): $STEP_NAME keeps its spec"
expect_unsafe Q1ChkStepOver.hs "$STEP_NAME $STEP_OVER is rejected (argument outside $LO..$HI)" "the spec of $STEP_NAME must be the one in the question: it only accepts values in $LO..$HI"
echo "   ($STEP_NAME $LO and $STEP_NAME $HI are in the 'accepted' group above; the result is proved to stay in $LO..$HI.)"

# ---------------------------------------------------------------- run the code
echo
echo "== Actually running your functions"
mkexpr() { printf -- "-e putStrLn(\"R%s:\"++show(%s))" "$1" "$2"; }
exprs=(
  "$CLAMP (-5)|$LO"
  "$CLAMP 1000|$HI"
  "$CLAMP $MID|$MID"
  "$CHECK $CHECK_OK|$CHECK_OKV"
  "$CHECK $CHECK_ZERO|Nothing"
  "$CHECK $CHECK_NEGT|Nothing"
  "$STEP $STEP_V1|$STEP_R1"
  "$STEP $STEP_V2|$STEP_R2"
  "$STEP $STEP_V3|$STEP_R3"
)
args=(); i=0
for e in "${exprs[@]}"; do i=$((i+1)); args+=(-e "putStrLn (\"R$i:\" ++ show (${e%%|*}))"); done
raw=$(ghc -fforce-recomp -outputdir .q1build "${args[@]}" Q1.hs 2>&1 | sed $'s/\x1b\\[[0-9;]*[A-Za-z]//g' | tr -d '\r')
i=0
for e in "${exprs[@]}"; do
  i=$((i+1)); expr="${e%%|*}"; want="${e##*|}"
  got=$(printf '%s\n' "$raw" | grep -a "^R$i:" | tail -1 | sed "s/^R$i://" | tr -cd '[:print:]' | sed 's/^ *//;s/ *$//')
  if [ "$got" = "$want" ]; then ok "$expr = $want"
  else bad "$expr should be $want" "your function returned: ${got:-<nothing: did it fail to run?>}"; fi
done

echo
echo "Summary: $pass passed, $fail failed"
echo "(Passing this script is a good sign, not the grade: the TA will read your files and ask questions.)"
[ $fail -eq 0 ]
