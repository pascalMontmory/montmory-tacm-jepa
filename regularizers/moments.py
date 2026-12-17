def moment(h):
    x = h-h.mean(0)
    return h.mean(0).square().mean()+(x.square().mean(0)-1).square().mean()


def radial(h):
    return ((h.square().mean(1)-1)**2).mean()


def spectral(h):
    x = h-h.mean(0)
    c = x.T@x/len(x)
    return c.square().mean()-2*c.diag().mean()/len(c)+1/len(c)
