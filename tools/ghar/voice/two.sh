cd /tmp/ghar/voice
(sed 's/^S,P=3,7/S,P=1,7/' lines.py > /dev/null; v/bin/python - <<'P'
import sys;sys.path.insert(0,'.');import lines
lines.LINES=[(k,{3:1,7:7}[w],t) for k,w,t in lines.LINES]
sys.argv=['mk.py','l_s1','0.80','1a,1b,3a,3b,4a,4b,5a,5b,8a,8b'];exec(open('mk.py').read())
P
) > l_s1.log 2>&1 &
(v/bin/python mk.py l_s3 0.80 > l_s3.log 2>&1) & wait
