"""Offline, explicitly synthetic, one-sided binomial multiple-test review."""
import math,re
from .motriz_veredito import motor,p_estat

def multiple_tests(data):
    def stop(reason):
        return {"estado":"abster","reason":reason,"scope":"synthetic_independent_binomial_only","homologated":False}
    if not isinstance(data,dict) or data.get("operation")!="multiplicity" or data.get("schema")!="heureka.synthetic-binomial-family/1" or data.get("synthetic") is not True:
        return stop("explicit_synthetic_contract")
    if data.get("assume_independent") is not True or data.get("predeclared_family") is not True:
        return stop("independence_and_predeclaration_required")
    alpha=data.get("alpha")
    if isinstance(alpha,bool) or not isinstance(alpha,(int,float)) or not math.isfinite(alpha) or not .01<=alpha<=.1:return stop("alpha_range")
    tests=data.get("tests")
    if not isinstance(tests,list) or not 2<=len(tests)<=128:return stop("family_size")
    names=set();inputs=[];nominal=[]
    for t in tests:
        if not isinstance(t,dict) or set(t)!={"id","n","k","p0"}:return stop("one_sided_binomial_only")
        name,n,k,p=t["id"],t["n"],t["k"],t["p0"]
        if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}",name) or name in names:return stop("unique_synthetic_ids")
        if type(n) is not int or type(k) is not int or not 12<=n<=512 or not 0<=k<=n:return stop("invalid_counts")
        if isinstance(p,bool) or not isinstance(p,(int,float)) or not math.isfinite(p) or not .05<=p<=.95:return stop("null_probability_range")
        names.add(name);inputs.append({"nome":name,"n":n,"acertos":k,"acaso":p})
        raw=p_estat.p_ao_menos_binomial(k,n,p)
        nominal.append(name if raw<=alpha and k/n>p else None)
    result=motor.executar({"testes":inputs},{"nivel":alpha})
    if "erro" in result:return stop("veredito_unavailable")
    rows=result.get("resultado",[]);approved=result.get("aprovados",[])
    if len(rows)!=len(tests) or not set(approved)<=set(nominal):return stop("veredito_contract_mismatch")
    out=[]
    for inp,row,nom in zip(inputs,rows,nominal):
        if row.get("nome")!=inp["nome"] or not all(isinstance(row.get(k),(int,float)) and math.isfinite(row[k]) and 0<=row[k]<=1 for k in ("p","p_ajustado")):return stop("veredito_result_invalid")
        out.append({"id":inp["nome"],"n":inp["n"],"k":inp["acertos"],"p0":inp["acaso"],"p":row["p"],"q_bh":row["p_ajustado"],"nominal_positive":nom is not None,"adjusted_positive":inp["nome"] in approved,"decision":"candidate_signal" if inp["nome"] in approved else "no_conclusion"})
    return {"estado":"reviewed","scope":"synthetic_independent_binomial_only","alpha":alpha,"family_size":len(tests),"nominal_positive":[x for x in nominal if x is not None],"adjusted_positive":approved,"results":out,"homologated":False,"assumptions":"IID per test and independent predeclared tests declared, not inferred; BH FDR not causal proof; non-rejection not absence"}
