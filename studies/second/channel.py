"""Controlled observation channel for 02.second."""
import itertools

def filters(study,p,phase):
    """Controlled prefixes, conditional on the availability of each named channel."""
    def packet(label,likelihood,obs,persist=1.0):
        return dict(generated_model=f"{study}/{phase}/{label}",prior=[0.5,0.5],likelihood=likelihood,
            transition=[[persist,1-persist],[1-persist,persist]],observations=obs)
    def binary(x):return [[x,1-x],[1-x,x]]
    def cells(effect):
        q=.5+p["signal"]*effect
        plus=q*p["publish_positive"]; minus=(1-q)*p["publish_negative"]
        return [plus,minus,1-plus-minus]
    return [packet("registered-track-zero",list(map(list,zip(cells(-1),cells(1)))),[2,0])]
