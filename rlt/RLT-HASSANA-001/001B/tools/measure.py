"""measure.py OUT.json CMD...  run under the limits in env RLT_TIMEOUT (s) and RLT_MEM_GB; record exit, wall, CPU, peak RSS."""
import json,os,resource,signal,subprocess,sys,time
out,cmd=sys.argv[1],sys.argv[2:]; T=float(os.environ.get("RLT_TIMEOUT","7200")); M=float(os.environ.get("RLT_MEM_GB","6"))
def lim():
    os.setsid(); resource.setrlimit(resource.RLIMIT_DATA,(int(M*2**30),)*2)
t=time.time(); p=subprocess.Popen(cmd,preexec_fn=lim); to=False
try: p.wait(T)
except subprocess.TimeoutExpired: to=True; os.killpg(p.pid,signal.SIGKILL); p.wait()
r=resource.getrusage(resource.RUSAGE_CHILDREN)
json.dump({"command":cmd,"exit":p.returncode,"timed_out":to,"wall_s":round(time.time()-t,2),"cpu_s":round(r.ru_utime+r.ru_stime,2),"peak_rss_mib":round(r.ru_maxrss/1024,1),"limit_s":T,"limit_data_gib":M},open(out,"w"),indent=1)
sys.exit(p.returncode if p.returncode>=0 else 128-p.returncode)
