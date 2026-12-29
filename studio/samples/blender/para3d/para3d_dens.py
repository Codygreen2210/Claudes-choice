# how thick the air is in the box part, same curve as DENS in web/para3d_box.js
def dens(t): x=min(1,max(0,(t-14.5)/2.4)); return x*x*(3-2*x)
