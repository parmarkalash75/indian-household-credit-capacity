"""
Step 4 solver test (needs the kmodes and scikit-learn packages, which the main pipeline does not).
On 20,000 sampled households, k = 4 and 6, unweighted and survey-weighted:
  1. same starting centres -> our solver reaches an equal or lower cost than kmodes
  2. kmodes started at our answer does not move (same cost to the paisa, ARI = 1, 1 iteration)
  3. our silhouette and adjusted-Rand functions equal scikit-learn's
"""
import sys; sys.path.insert(0,'src')
import numpy as np, pandas as pd, time
import kproto as kp
from kmodes.kprototypes import KPrototypes
from sklearn.metrics import adjusted_rand_score, silhouette_score
df=pd.read_csv('data/hh_segment_features.csv',usecols=['w','ln_mpce','ess_share_broad','ln_hhsize','internet_share','sector_label','livelihood','two_wheeler'])
NUM=['ln_mpce','ess_share_broad','ln_hhsize','internet_share']; CAT=['sector_label','livelihood','two_wheeler']
w=df.w.values
Xn,_,_=kp.wstandardise(df[NUM].values,w)
Xc=np.stack([pd.Categorical(df[c]).codes for c in CAT],1).astype(int)
rng=np.random.default_rng(1); s=rng.choice(len(df),20000,replace=False)
xn,xc,ws=Xn[s],Xc[s],np.ones(len(s))
for k in [4,6]:
  init=kp._init(xn,xc,ws,k,0.5,np.random.default_rng(k))
  mine=kp.fit_once(xn,xc,ws,k,0.5,None,init=init)
  km=KPrototypes(n_clusters=k,gamma=0.5,init=[init[0],init[1]],n_init=1,max_iter=100,random_state=0)
  X=np.concatenate([xn,xc],1)
  lab=km.fit_predict(X,categorical=[4,5,6])
  print(k,'unweighted: my cost',round(mine['cost'],1),'kmodes cost',round(km.cost_,1),'ARI',round(adjusted_rand_score(mine['labels'],lab),4), 'my ARI fn',round(kp.adjusted_rand(mine['labels'],lab),4))
  # weighted
  wsub=w[s]
  initw=kp._init(xn,xc,wsub,k,0.5,np.random.default_rng(k))
  minew=kp.fit_once(xn,xc,wsub,k,0.5,None,init=initw)
  kmw=KPrototypes(n_clusters=k,gamma=0.5,init=[initw[0],initw[1]],n_init=1,max_iter=100,random_state=0)
  labw=kmw.fit_predict(X,categorical=[4,5,6],sample_weight=wsub)
  print(k,'weighted: my cost',round(minew['cost']/1e3,1),'kmodes cost',round(kmw.cost_/1e3,1),'ARI',round(adjusted_rand_score(minew['labels'],labw),4))
  # silhouette check
  m=3000
  D=((xn[:m,None]-xn[None,:m])**2).sum(-1)+0.5*(xc[:m,None]!=xc[None,:m]).sum(-1)
  print(' silhouette mine',round(kp.silhouette(xn[:m],xc[:m],mine['labels'][:m],0.5),5),'sklearn',round(silhouette_score(D,mine['labels'][:m],metric='precomputed'),5))

print('--- fixed point tests')
for k in [4,6]:
  for weighted in [False,True]:
    wsub=w[s] if weighted else np.ones(len(s))
    init=kp._init(xn,xc,wsub,k,0.5,np.random.default_rng(k))
    mine=kp.fit_once(xn,xc,wsub,k,0.5,None,init=init)
    X=np.concatenate([xn,xc],1)
    km=KPrototypes(n_clusters=k,gamma=0.5,init=[mine['Cn'],mine['Cc']],n_init=1,max_iter=100,random_state=0)
    lab=km.fit_predict(X,categorical=[4,5,6],sample_weight=wsub if weighted else None)
    print(k,'weighted' if weighted else 'unweighted','kmodes started at my answer -> ARI',round(adjusted_rand_score(mine['labels'],lab),6),'cost mine',round(mine['cost'],2),'kmodes',round(km.cost_,2),'kmodes iters',km.n_iter_)
