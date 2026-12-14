import subprocess, pathlib
P = pathlib.Path("/data/data/com.termux/files/home/scout-swarm-20261213")
f = P/"scripts/final_check2.py"
if f.exists(): f.unlink(); print("removed final_check2.py")
def run(args):
    r = subprocess.run(["git","-C",str(P),*args], capture_output=True, text=True, timeout=90)
    print(args[0], "rc=", r.returncode, (r.stdout or "")[-400:], (r.stderr or "")[-400:])
run(["add","-A"])
run(["commit","-m","Cleanup: drop scratch final_check2, sync PHASE1_1 report json"])
run(["push"])
run(["status","--short"])
run(["log","--oneline","-2"])
