"""Route-level response accounting with status class summaries."""

from collections import Counter,defaultdict
from http_router import route

def analyze(data):
    routes=defaultdict(Counter)
    trace=[]
    for path in data["paths"]:
        response=route(path)
        # The server route returns a status and body.
        status=response[0]
        routes[path][str(status)]+=1
        trace.append({"path":path,"status":status})
    classes=Counter(str(row["status"]//100)+"xx" for row in trace)
    return {"routes":{path:dict(stats) for path,stats in routes.items()},
            "status_classes":dict(classes),"error_rate":sum(r["status"]>=400 for r in trace)/max(1,len(trace))}
