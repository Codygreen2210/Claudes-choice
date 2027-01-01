# words on screen, hung on the spoken words so a new read moves them.   (line, word, which one, seconds shown, text, 'red'?)
import json,re,os
R='/root/vt/ep4/'
def W(p):
    T=json.load(open(R+p+'/times.json')); Q=[x['text'].split() for x in json.load(open(R+p+'/lines.json'))]
    def f(i,w,n=0): q=[j for j,x in enumerate(Q[i]) if re.sub(r"[^a-z0-9'-]",'',x.lower())==w]; assert len(q)>n,(p,i,w,Q[i]); return T['words'][i][q[n]][0]
    f.end=lambda i:T['words'][i][-1][1]; f.T=T['total']; return f
D=dict(
ice=[(0,'seventy',0,1.2,'70 MPH'),(0,'peels',0,1.3,'ICE!','red'),(1,'yank',0,.9,"DON'T YANK IT",'red'),(1,'roll',0,1.0,'YOU ROLL','red'),(1,'under',0,1.2,'OR YOU GO UNDER','red'),(2,'melted',0,1.0,'IT MELTS'),(2,'froze',0,.9,'IT FREEZES'),(2,'big',0,1.0,'ONE BIG SHEET'),(2,'thirteen',0,1.3,'13 FEET UP'),(2,"can't",0,1.2,"HE CAN'T SEE IT",'red'),(3,'wind',0,1.4,'WIND GETS UNDER'),(3,'lifts',0,1.7,'IT LIFTS LIKE A WING','red'),(4,'slows',0,1.2,'THE ICE SLOWS DOWN'),(4,"you're",0,1.2,"YOU'RE FLYING AT IT",'red'),(5,'january',0,1.6,'NEW YORK, 2026'),(5,'windshield',0,1.0,'RIGHT THROUGH','red'),(5,'twenty-three-year-old',0,1.4,'DRIVER, AGE 23'),(5,'lived',0,1.4,'HE LIVED!'),(5,'never',0,.95,'NEVER STOPPED','red'),(6,'hold',0,1.6,'HOLD IT STRAIGHT'),(6,'ease',0,1.0,'EASE OFF THE GAS'),(6,'stay',0,.9,'STAY IN YOUR LANE'),(7,'falls',0,1.8,'FALLS IN 1 OR 2 SECONDS'),(7,'hang',0,1.5,'STAY 6 SECONDS BACK'),(7,'breaks',0,1.6,'IT BREAKS ON THE ROAD'),(8,'sweep',0,1.5,'SWEEP YOUR ROOF TOO')],
link1=[(0,"stranger's",0,1.0,"A STRANGER'S TRUCK"),(0,"buddy's",0,1.2,"YOUR BUDDY'S",'red')],
hitch=[(0,'stuck',0,1.0,'STUCK!','red'),(0,'strap',0,1.2,'STRAP ON THE BALL'),(1,'bang',0,1.0,'BANG!','red'),(1,'steel',0,1.6,'COMING BACK AT YOU','red'),(2,'toughest',0,1.4,'LOOKS TOUGH'),(2,'roll',0,2.0,'MADE FOR SLOW AND STEADY'),(2,'giant',0,1.1,'NOT ONE BIG YANK','red'),(3,'stretches',0,1.5,'STRETCHES LIKE RUBBER'),(3,'snaps',0,1.1,'SNAP!','red'),(3,'slings',0,1.5,'STRAIGHT BACK','red'),(4,'twenty',0,1.6,'A TRUE STORY, 2022'),(4,'ten',0,1.8,'10 TO 15 POUNDS','red'),(5,'never',0,1.7,'NEVER THE BALL','red'),(5,'steel',0,1.6,'TOW HOOKS ON THE FRAME'),(5,'pulling',0,1.8,'OR A PULLING RING'),(6,'heavy',0,1.8,'BLANKET ON THE STRAP'),(6,'everybody',0,1.4,'EVERYBODY OFF TO THE SIDE'),(6,'farther',0,1.3,'FARTHER THAN THE STRAP'),(7,'dig',0,1.3,'DIG FIRST'),(7,'pull',0,1.1,'PULL SLOW AND EASY')],
link2=[(0,'back',0,1.1,'BACK AWAY FROM IT'),(0,'lean',0,1.3,'LEAN RIGHT OVER IT','red')],
battery=[(0,'ten',0,1.1,'10 DEGREES'),(0,'click',0,1.0,'CLICK.','red'),(0,'one',0,1.1,'ONE CLAMP LEFT'),(1,'dead',0,1.1,'ON THE DEAD BATTERY?'),(1,'blow',0,1.4,'BOOM!','red'),(2,'acid',0,1.2,'A BOX OF ACID'),(2,'hydrogen',0,1.3,'IT MAKES HYDROGEN','red'),(2,'hindenburg',0,1.0,'SAME GAS!','red'),(2,'leaks',0,1.6,'IT LEAKS OUT THE TOP'),(3,'finishes',0,1.3,'LAST CLAMP = SPARK','red'),(3,'inch',0,1.4,'AN INCH FROM THE GAS','red'),(4,'newspaper',0,1.4,'A TRUE STORY, 1986'),(4,"wife's",0,1.1,"HIS WIFE'S CAR"),(4,'shotgun',0,1.3,'LIKE A SHOTGUN!','red'),(5,'red',0,1.1,'RED: DEAD BATTERY'),(5,'red',1,1.1,'RED: GOOD BATTERY'),(5,'black',0,1.1,'BLACK: GOOD BATTERY'),(5,'bare',0,1.6,'BLACK: BARE METAL'),(5,'sparks',0,1.7,'SPARK, BUT NO GAS'),(6,'frozen',0,1.3,'FROZEN OR SWELLED?'),(6,"don't",0,1.2,"DON'T JUMP IT",'red'),(6,'acid',0,1.3,'ACID IN YOUR EYES?','red'),(6,'twenty',0,1.5,'WATER, 20 MINUTES'),(6,'doctor',0,.9,'THEN A DOCTOR'),(7,'two',0,1.4,'2 FEET TO THE SIDE'),(7,'eyebrows',0,1.3,'EYEBROWS: SAFE')],
end=[(0,'hang',0,1.4,'HANG BACK'),(0,'stay',0,1.0,'STAY OFF THE BALL','red'),(0,'bare',0,1.0,'BARE METAL'),(1,'three',0,1.6,'3 THINGS')])
def hang(p):
    w=W(p); o=[[max(0.,round(w(l,x,n)-.06,2)),0,tx,*r] for l,x,n,d,tx,*r in D[p]]; dd=[q[3] for q in D[p]]
    for i,q in enumerate(o): q[1]=round(min(q[0]+dd[i],o[i+1][0]-.04 if i+1<len(o) else 1e9),2)
    return [tuple(q) for q in o]
L={p:hang(p) for p in D if os.path.exists(R+p+'/times.json')}
we=W('end'); wt=W('tease'); wi=W('ice'); SUB_END=round(we(2,'subscribe')-.95,2); SUB_TZ=round(wt(0,'subscribe')-.95,2)
HOOK=dict(ice=('ICE AT 70 MPH!',3.6)); LABY=[[41.3,42.95,1120],[48.4,50.33,1120]]; CAPY=[]
HOT=dict(ice="ice door spinning yank wheel roll under trailer melted froze flat sheet thirteen wind digs lifts wing crazy slows flying windshield driver's lived face hands never stopped straight both gas lane trick second five six breaks road sweep roof full video, hitch cannonball battery shotgun subscribe".split())
if __name__=='__main__':
    for p in L: print(p,L[p])
