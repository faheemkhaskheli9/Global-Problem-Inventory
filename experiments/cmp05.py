"""CPU arithmetic workload diagnostic; energy is explicitly unmeasured."""
import json
import platform
import random
import statistics
import time
import tracemalloc

SCALE = 128
BATCHES = (1, 16, 64)


def workload(seed=42, n=512, dim=64):
    rng = random.Random(seed)
    weights = [rng.uniform(-1, 1) for _ in range(dim)]
    inputs = [[rng.uniform(-1, 1) for _ in weights] for _ in range(n)]
    return inputs, weights


def infer(inputs, weights, mode, batch):
    if mode not in ("float", "fixed") or batch < 1:
        raise ValueError("invalid mode or batch")
    if mode == "fixed":
        w = [round(v*SCALE) for v in weights]
    else:
        w = weights
    out = []
    for start in range(0, len(inputs), batch):
        for x in inputs[start:start+batch]:
            if mode == "fixed":
                out.append(sum(round(v*SCALE)*a for v,a in zip(x,w))/SCALE**2)
            else:
                out.append(sum(v*a for v,a in zip(x,w)))
    return out


def error_metrics(actual, reference):
    if not reference or len(actual) != len(reference):
        raise ValueError("invalid output length")
    return {"mae": statistics.mean(abs(a-b) for a,b in zip(actual,reference)),
            "max_error": max(abs(a-b) for a,b in zip(actual,reference)),
            "sign_agreement": statistics.mean((a>=0)==(b>=0) for a,b in zip(actual,reference))}


def experiment():
    x,w = workload()
    reference = infer(x,w,"float",1)
    rows = []
    for mode in ("float","fixed"):
        for batch in BATCHES:
            actual = infer(x,w,mode,batch)
            times = []
            for _ in range(5):
                start = time.perf_counter_ns()
                infer(x,w,mode,batch)
                times.append((time.perf_counter_ns()-start)/1e9)
            # Separate allocation tracing from timing.
            tracemalloc.start()
            try:
                infer(x,w,mode,batch)
                _,peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            median = statistics.median(times)
            rows.append({"mode":mode,"batch":batch,"times_seconds":times,
                         "median_seconds":median,"samples_per_second":len(x)/median,
                         "peak_traced_python_bytes":peak,**error_metrics(actual,reference)})
    return {"python":platform.python_version(),"platform":platform.platform(),
            "workload":{"seed":42,"samples":len(x),"features":len(w),"scale":SCALE},
            "energy_joules":None,"energy_status":"unmeasured","rows":rows}


if __name__ == "__main__":
    print(json.dumps(experiment(),indent=2,allow_nan=False))
