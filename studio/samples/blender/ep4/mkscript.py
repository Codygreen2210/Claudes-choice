import json
S=dict(
open=dict(notes="The start of a tense, funny danger show. Fast, loud and urgent on the first three lines, like it is happening right now. The last line slows down, warm and sly, like he knows a secret. Never whisper.",tail=.5,L=[
"There's a sheet of ice flying straight at your windshield.",
"There's a chunk of steel coming back at you off your buddy's truck.",
"And the battery you're leaning over is about to blow up in your face.",
"All three can happen on one normal winter day, and for all three, there's one small thing that keeps you out of it."]),
ice=dict(notes="Tell it as one flowing story to a friend. The start is fast, loud and shocked. The middle is curious and a little amazed. The part about the young man in New York is lower and serious. The end is calm, sure and a bit playful. Never whisper, never drag.",tail=.9,L=[
"You're doing seventy behind a semi when a sheet of ice as big as a door peels off the roof and comes spinning right at you.",
"Your hands want to yank the wheel, but at that speed, a hard yank can roll your truck or put you under the one next to you.",
"That ice got up there while the trailer sat parked. The snow melted a little, froze again, and turned into one big flat sheet, thirteen feet up, where the driver can't even see it.",
"Then he gets up to speed, the wind digs under the edge, and it lifts that whole sheet off like a wing.",
"And here's the crazy part. Once it lets go, the air slows it way down, so that ice isn't really flying at you. You're flying at it.",
"In January of twenty twenty-six, one went through a pickup's windshield in New York and landed in the driver's seat, right where a twenty-three-year-old was sitting. He lived, with cuts on his face and hands, and the semi never even stopped.",
"So if one's coming, hold the wheel straight with both hands, ease off the gas, and stay in your lane.",
"But the real trick comes way before that. Ice falls off a roof that high in about a second or two, so if you hang back five or six, it breaks on the road instead of on you.",
"And sweep off your own roof before you leave, so you're not the one throwing it."]),
link1=dict(notes="Quick and sly, with a grin, leading into the next story.",tail=.45,L=[
"That one came off a stranger's truck. The next one comes off your buddy's, and he's only trying to help."]),
hitch=dict(notes="Tell it as one flowing story to a friend. The start is loose and easygoing, then sudden, fast and loud when it breaks. The middle explains it, interested and clear. The part about the dad is low, slow and serious. The end is firm, sure and warm. Never whisper, never drag.",tail=.8,L=[
"You're stuck in the mud, so your buddy backs up, drops a strap over his hitch ball, and hits the gas.",
"The strap goes tight, something goes bang, and now there's a chunk of steel coming at your face faster than you can blink.",
"That ball looks like the toughest thing on the truck, but it's made to roll a trailer down the road, nice and steady. It was never made to take one giant yank.",
"And the strap makes it worse, because it stretches like a rubber band. So when that steel snaps, the strap slings it straight back at the truck that's stuck.",
"In twenty twenty-two, a friend hooked on just like that to help a dad out of the mud. The whole hitch broke off, ten or fifteen pounds of it, and it came through the windshield and killed him, with his wife and three kids there in the truck.",
"So never hook a strap to a ball. Hook it to the steel tow hooks on the frame, or to a pulling ring that pins into the hitch where the ball goes.",
"Then lay a heavy blanket over the strap, so it drops if it breaks, and send everybody else way off to the side, farther than the strap is long.",
"Dig your tires out first, and pull slow and easy. Five minutes with a shovel beats one second with a flying hitch."]),
link2=dict(notes="Quick and sly, with a grin, leading into the last story.",tail=.4,L=[
"So that one, you can back away from. The last one, you have to lean right over."]),
battery=dict(notes="Tell it as one flowing story to a friend. The start is tense and quiet but clear. The bang is loud and shocked. The middle is curious, like sharing a secret. The newspaper part is amused. The steps are clear and sure. The very last line is dry and funny. Never whisper, never drag.",tail=1.0,L=[
"It's ten degrees out, your truck just goes click, and you've got the jumper cables in your hands with one clamp left.",
"Put that last clamp on the dead battery, and the whole thing can blow up right in your face.",
"Here's why. A car battery is a box of acid, and when power runs through it, it makes hydrogen, the same gas that filled the Hindenburg. It leaks out the top, right where you're leaning.",
"Now, the last clamp you hook up is the one that finishes the loop, so it likes to spark, and you just made that spark an inch from the gas.",
"A guy who wrote about cars for a newspaper knew all of that, and he still did it on his wife's car. He said it went off like a shotgun, and it threw pieces all over the yard.",
"So the order matters. Red on the dead one, red on the good one, black on the good one, and the last black clamp goes on bare metal, on the dead truck's engine, away from the battery. It still sparks, but now there's no gas there to light.",
"If the battery is frozen or swelled up, don't jump it at all. And if acid ever gets in your eyes, run water in them for twenty minutes, and get to a doctor.",
"One clamp, two feet to the side, and you get to keep your eyebrows."]),
end=dict(notes="Warm, sure and proud at first, then sly and a little cheeky on the last line, with a grin. Never whisper.",tail=1.05,L=[
"So hang back from the big trucks, stay off the ball, and put that last clamp on bare metal.",
"That's three things most folks only learn the hard way, and you got them sitting down.",
"Send this to somebody with a truck, and subscribe, so you know what to do when death tries to catch you slipping."]),
tease=dict(notes="Excited and quick, like the best part is still coming, warm at the end. Never whisper.",tail=.7,L=[
"In the full video, a tow hitch turns into a cannonball, and a car battery goes off like a shotgun. It's linked right down here, so go watch it, and subscribe for the next one."]))
json.dump(S,open('script.json','w'),indent=0); print({k:len(' '.join(v['L']).split()) for k,v in S.items()})
