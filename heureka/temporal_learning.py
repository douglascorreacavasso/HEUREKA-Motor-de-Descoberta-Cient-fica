"""Bounded online weighting of transparent one-step forecasting hypotheses."""
import math
import numpy as np
from .engines import vector,rmse
from .validation import _ar_fit,_ar_predict,rolling_forecast

EXPERTS=('persistencia','media_curta','tendencia_limitada','AR_ridge')
LIMITATION=('Previsão de um passo com passado já observado; pesos não neurais. '
            'Não comprova causalidade, não extrapola vários passos nem substitui o método original.')

def forecast(data,prior=None):
    x=vector(data['x'],'tempo',80);y=vector(data['y'],'série',80)
    if len(x)!=len(y) or len(x)>4096:
        raise ValueError('Série pareada de 80 a 4096 observações')
    dt=np.diff(x)
    if not np.isfinite(dt).all() or dt[0]<=0 or not np.allclose(dt,dt[0],atol=0,rtol=1e-8):
        raise ValueError('Amostras regulares em ordem crescente')
    if np.abs(y).max()>1e12:raise ValueError('Magnitude fora do limite experimental')
    baseline=rolling_forecast(y.tolist())
    n,lag,penalty=baseline['train_n'],baseline['lag'],baseline['penalty']
    ar=_ar_fit(y,lag,n,penalty)
    ar_test=_ar_predict(y,lag,n,len(y),ar)
    scale=max(float(np.median(np.abs(np.diff(y[:n])))),float(np.std(y[:n]))*.02,1e-9)
    if prior is None: w=np.full(len(EXPERTS),.25)
    else:
        w=np.asarray(prior,dtype=float).copy()
        if w.shape!=(len(EXPERTS),) or not np.isfinite(w).all() or np.any(w<=0) or not math.isclose(float(w.sum()),1,abs_tol=1e-7):
            raise ValueError('Prior de hipóteses inválido')
    initial=w.tolist(); predictions=[]; evidence=[]; all_preds=[]
    for i in range(n,len(y)):
        prev=float(y[i-1])
        delta=float(np.clip(prev-y[i-2],-3*scale,3*scale))
        p=np.array([prev,np.mean(y[i-4:i]),prev+delta,ar_test[i-n]],dtype=float)
        prediction=float(w@p)
        evidence.append({'index':i,'prediction':prediction,'weights':w.tolist()})
        predictions.append(prediction);all_preds.append(p)
        # Reveal and score the actual observation only after its prediction.
        losses=np.minimum(np.square((p-y[i])/scale),9.)
        w=w*np.exp(-.8*losses);w=.98*w/w.sum()+.02/len(EXPERTS)
    scores={k:rmse(y[n:],np.asarray(all_preds)[:,j]) for j,k in enumerate(EXPERTS)}
    scores['combinacao_adaptativa']=rmse(y[n:],predictions)
    scores['media_treino']=baseline['rmse']['media_treino']
    return {'schema':'heureka.temporal-learning/1','experts':list(EXPERTS),'training_n':n,
            'holdout_n':len(y)-n,'initial_weights':initial,'final_weights':w.tolist(),
            'observations':evidence,'rmse':scores,
            'holdout_beats_ar_ridge':scores['combinacao_adaptativa']<scores['AR_ridge'],
            'benchmark_only':True,'limitation':LIMITATION}

def evidence_prior(records):
    """Use one prior per distinct series; shrink imported knowledge towards neutral."""
    if not records:return None
    weights=[]
    for r in records:
        if r.get('schema')!='heureka.temporal-learning/1' or tuple(r.get('experts',[]))!=EXPERTS:
            raise ValueError('Evidência de método incompatível')
        w=np.asarray(r['final_weights'],dtype=float)
        if w.shape!=(len(EXPERTS),) or not np.isfinite(w).all() or np.any(w<=0) or not math.isclose(float(w.sum()),1,abs_tol=1e-7):
            raise ValueError('Pesos de origem inválidos')
        weights.append(w)
    # Restrict influence of historical (possibly off-domain) evidence.
    return (.75*np.full(len(EXPERTS),.25)+.25*np.mean(weights,axis=0)).tolist()
