"""Ajusta conjuntamente la localización, dispersión y frecuencia de sobreprecios en log-precio."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit, logsumexp
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from niveles_precio import design


def estimate(train, test, mode):
    x, z = design(train, test)
    scaler = StandardScaler().fit(x)
    x = np.column_stack([np.ones(len(x)), scaler.transform(x)])
    z = np.column_stack([np.ones(len(z)), scaler.transform(z)])
    def effects(d):
        tier = pd.get_dummies(pd.Categorical(d.brand_tier, categories=['Budget','Media','Premium']),drop_first=True)
        numeric = np.column_stack([np.log(d.weight_kg), (d.margin-.28)*5, d.discount*5-.8])
        basis = np.column_stack([np.ones(len(d)), tier])
        if mode != 'gama':
            basis = np.column_stack([basis, numeric])
        return basis
    h, j = effects(train), effects(test)
    y = np.log(train.price.to_numpy())
    initial = Ridge(alpha=2,fit_intercept=False).fit(x,y).coef_
    k, m = x.shape[1], h.shape[1]
    sizes = [k,m,m,1,1]
    starts = np.cumsum(sizes)[:-1]
    init = np.r_[initial, -1.45, np.zeros(m-1), -3.1, np.zeros(m-1), .58, -1.1]
    # Se regularizan más los efectos de cola, donde hay muchas menos observaciones.
    penalties = np.r_[0,np.full(k-1,.0006),0,np.full(m-1,.012),0,np.full(m-1,.022),.001,.001]
    def loss(theta):
        beta, sigma, gate, shift, tail_log_sd = np.split(theta,starts)
        mu, log_sd, logit = x@beta, h@sigma, h@gate
        sd, p = np.exp(log_sd), expit(logit)
        e0, e1 = (y-mu)/sd, (y-mu-shift)/np.exp(tail_log_sd)
        l0 = -np.logaddexp(0,logit)-log_sd-.5*e0**2
        l1 = -np.logaddexp(0,-logit)-tail_log_sd-.5*e1**2
        norm = np.logaddexp(l0,l1)
        q = np.exp(l1-norm)
        dmu = (1-q)*e0/sd+q*e1/np.exp(tail_log_sd)
        grads = np.r_[x.T@dmu, h.T@((1-q)*(e0**2-1)), h.T@(q-p),
                      np.sum(q*e1/np.exp(tail_log_sd)), np.sum(q*(e1**2-1))]
        return -norm.mean()+.5*np.sum(penalties*theta**2), -grads/len(y)+penalties*theta
    bounds = [(None,None)]*k + [(-2.8,-.6)]+[(-.35,.35)]*(m-1)+[(-5,-1)]+[(-.7,.7)]*(m-1)+[(.15,1.35),(-2,-.3)]
    fit = minimize(loss, init, jac=True, method='L-BFGS-B', bounds=bounds,options={'maxiter':400,'ftol':1e-9})
    if not np.isfinite(fit.fun):
        raise ValueError(fit.message)
    beta,sigma,gate,shift,tail_log_sd = np.split(fit.x,starts)
    p = expit(j@gate)
    return np.exp(z@beta)*((1-p)*np.exp(.5*np.exp(2*j@sigma))+p*np.exp(shift+.5*np.exp(2*tail_log_sd)))


if __name__ == '__main__':
    root, parent, prefix = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    train,test = [pd.read_csv(root/'data/raw'/name) for name in ['train.csv','test.csv']]
    dest = root/'submissions'
    base = pd.read_csv(dest/(parent+'_Alberto_Conesa.csv'))
    assert base.id.equals(test.id)
    with threadpool_limits(limits=2):
        for mode in ['gama','continua']:
            output = .75*base.prediction+.25*estimate(train,test,mode)
            assert np.isfinite(output).all() and (output>0).all()
            pd.DataFrame({'id':test.id,'prediction':output}).to_csv(dest/(prefix+'_'+mode+'_Alberto_Conesa.csv'),index=False)
