import os,sys
sys.path.insert(0,"Research/Pulp")
import run
run.binary=os.environ.get('BENCH','build/Pulp.app/Contents/MacOS/Pulp')
for g in sys.argv[1:]:run.main(g)
