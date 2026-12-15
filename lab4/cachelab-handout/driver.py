#!/usr/bin/env python3
#
# driver.py - The driver tests the correctness of the student's cache
#     simulator and the correctness and performance of their transpose
#     function. It uses ./test-csim to check the correctness of the
#     simulator and it runs ./test-trans on three different sized
#     matrices (32x32, 64x64, and 61x67) to test the correctness and
#     performance of the transpose function.
#
import optparse
import re
import subprocess
from decimal import Decimal, ROUND_HALF_UP


def run_test(cmd, marker, fields, verbose=False):
    # The handout can emit a valid zero score before exiting with an error.
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, text=True)
    except OSError as exc:
        raise SystemExit(f"{cmd[0]}: {exc}") from exc
    values = []
    for line in result.stdout.splitlines():
        if line.startswith(marker):
            values = [int(v) for v in re.findall(r'\d+', line)]
        elif verbose:
            print(line)
    if len(values) < fields:
        raise SystemExit(f"{cmd[0]}: missing or invalid {marker} (exit {result.returncode})")
    return values[:fields]

#
# computeMissScore - compute the score depending on the number of
# cache misses
#
def computeMissScore(miss, lower, upper, full_score):
    if miss <= lower:
        return full_score
    if miss >= upper: 
        return 0

    score = (miss - lower) * 1.0 
    range = (upper- lower) * 1.0
    # Preserve Python 2's tie-breaking rule for scores such as 9.25.
    points = Decimal.from_float((1 - score / range) * full_score)
    return float(points.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))

#
# main - Main function
#
def main():

    # Configure maxscores here
    maxscore= {};
    maxscore['csim'] = 27
    maxscore['transc'] = 1
    maxscore['trans32'] = 8
    maxscore['trans64'] = 8
    maxscore['trans61'] = 10

    # Parse the command line arguments 
    p = optparse.OptionParser()
    p.add_option("-A", action="store_true", dest="autograde", 
                 help="emit autoresult string for Autolab");
    opts, args = p.parse_args()
    autograde = opts.autograde

    # Check the correctness of the cache simulator
    print("Part A: Testing cache simulator")
    print("Running ./test-csim")
    csim_cscore, = run_test(["./test-csim"], "TEST_CSIM_RESULTS", 1, verbose=True)

    print("Part B: Testing transpose function")
    scores = []
    misses = []
    for m, n, lower, upper in ((32, 32, 300, 600), (64, 64, 1300, 2000),
                               (61, 67, 2000, 3000)):
        cmd = ["./test-trans", "-M", str(m), "-N", str(n)]
        print("Running " + " ".join(cmd))
        correct, miss = run_test(cmd, "TEST_TRANS_RESULTS", 2)
        scores.append(correct * computeMissScore(miss, lower, upper, maxscore['trans%d' % m]))
        misses.append(miss)
    trans32_score, trans64_score, trans61_score = scores
    miss32, miss64, miss61 = misses
    total_score = csim_cscore + trans32_score + trans64_score + trans61_score

    # Summarize the results
    print("\nCache Lab summary:")
    print("%-22s%8s%10s%12s" % ("", "Points", "Max pts", "Misses"))
    print("%-22s%8.1f%10d" % ("Csim correctness", csim_cscore,
                              maxscore['csim']))

    misses = str(miss32)
    if miss32 == 2**31-1 :
        misses = "invalid"
    print("%-22s%8.1f%10d%12s" % ("Trans perf 32x32", trans32_score,
                                  maxscore['trans32'], misses))

    misses = str(miss64)
    if miss64 == 2**31-1 :
        misses = "invalid"
    print("%-22s%8.1f%10d%12s" % ("Trans perf 64x64", trans64_score,
                                  maxscore['trans64'], misses))

    misses = str(miss61)
    if miss61 == 2**31-1 :
        misses = "invalid"
    print("%-22s%8.1f%10d%12s" % ("Trans perf 61x67", trans61_score,
                                  maxscore['trans61'], misses))

    print("%22s%8.1f%10d" % ("Total points", total_score,
                             maxscore['csim'] +
                             maxscore['trans32'] +
                             maxscore['trans64'] +
                             maxscore['trans61']))

    # Emit autoresult string for Autolab if called with -A option
    if autograde:
        autoresult="%.1f:%d:%d:%d" % (total_score, miss32, miss64, miss61)
        print("\nAUTORESULT_STRING=%s" % autoresult)


# execute main only if called as a script
if __name__ == "__main__":
    main()

