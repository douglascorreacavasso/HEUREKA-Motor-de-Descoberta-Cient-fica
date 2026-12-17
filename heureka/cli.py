import argparse,csv,json
from .experiments import investigate
from .core import record
from .adapters import availability

def main():
    p=argparse.ArgumentParser(description="HEUREKA — bancada científica alpha")
    p.add_argument("csv",nargs="?")
    p.add_argument("--db",default="heureka.sqlite")
    p.add_argument("--engines",action="store_true")
    a=p.parse_args()
    if a.engines:
        print(json.dumps(availability()));return
    if not a.csv: p.error("Informe CSV com colunas x,y")
    with open(a.csv,encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    result=investigate([r["x"] for r in rows],[r["y"] for r in rows])
    result["evidence_id"]=record(a.db,result["protocol"],result["observed"],result["candidates"])
    print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))

if __name__=="__main__":main()
