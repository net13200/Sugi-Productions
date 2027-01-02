# Makes the copies of the apps that are filmed: no splash, no service worker, English on screen.
import re,pathlib
R=pathlib.Path('apps')
def sub(f,pairs):
    p=R/f; s=p.read_text()
    for a,b in pairs:
        if a not in s: print('NOT FOUND',f,a[:50])
        s=s.replace(a,b)
    p.write_text(s)
for d in R.iterdir():
    p=d/'index.html'; s=p.read_text()
    s=re.sub(r'<div id="splash".*?<div id="splash-word".*?</div>\s*</div>','',s,flags=re.S)
    s=s.replace('lang="he" dir="rtl"','lang="en" dir="ltr"').replace('"serviceWorker" in navigator','false')
    s=re.sub(r'<script type="module".*?</script>','',s,flags=re.S)
    p.write_text(s)
hello='שָׁלוֹם ${esc('
bravo='כׇּל הַכָּבוֹד ${esc('
for a in ['one','one-before']: sub(a+'/js/app.js',[(hello,'Hello ${esc('),(bravo,'Well done ${esc(')])
sub('math-kids/js/app.js',[(hello,'Hello ${esc('),(bravo,'Well done ${esc('),('💡 עזרה','💡 Help'),('S.planSession(p, sessionNo)','(window.TASKS || S.planSession(p, sessionNo))')])
sub('math-kids/js/data.js',[('even: "זוּגִי", odd: "אִי־זוּגִי" };','even: "Even", odd: "Odd" };')])
sub('math-kids2/js/app.js',[(hello,'Hello ${esc('),(bravo,'Well done ${esc('),('💡 עזרה','💡 Help'),('דּוּגְמָה','EXAMPLE'),('S.planSession(p, sessionNo)','(window.TASKS || S.planSession(p, sessionNo))'),('S.planGame(p, sessionNo)','null'),('!S.hasSeen(session.p, q.t, q.lv)','false')])
sub('math-kids2/js/data.js',[('letter: "א", name','letter: "O", name'),('letter: "ע", name','letter: "T", name'),('letter: "מ", name','letter: "H", name'),('letter: "א׳", name','letter: "Th", name')])
W=[('STAR','⭐','nature'),('MOON','🌙','nature'),('CAKE','🎂','food'),('FROG','🐸','animals'),('SHIP','🚢','toys')]
with open(R/'spelling-bee/js/words.js','a') as f:
    f.write('\n(()=>{const D=Game.data;D.WORDS=%s;D.WORDS.forEach((x,i)=>x.id=i);D.ALEPHBET="ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("");D.FINALS=[];for(const c of D.ALEPHBET)D.LETTERS[c]=c;const L={animals:"Animals",food:"Food",nature:"Sky",toys:"Toys"};for(const k in L)D.CATEGORIES[k].label=L[k];})();\n' %
      ('['+','.join(f'{{w:"{w}",n:"{w}",e:"{e}",c:"{c}",lv:1,s:"{w}"}}' for w,e,c in W)+']'))
sub('spelling-bee/js/app.js',[('"איש תלוי"','"Hangman"'),('"נחשו את האותיות"','"Guess the letters"'),('"תיבת האוצר"','"Treasure chest"'),('"שומעים מילה וכותבים אותה"','"Hear a word and spell it"'),('"מה חסר?"','"What\'s missing?"'),('"מוצאים את האות החסרה"','"Find the missing letter"'),('"מיקס"','"Mix"'),('"כל המשחקים ביחד"','"All the games together"'),
 ('<span>מ</span><span class="q">?</span><span>ל</span><span>ה</span>','<span>W</span><span class="q">?</span><span>R</span><span>D</span>'),('<h1>המילה הסודית</h1>','<h1>Secret Word</h1>'),('"סיום"','"Done"'),('"המילה הבאה ←"','"Next word →"'),('${ICON.speaker} המילה','${ICON.speaker} The word'),('💬 במשפט','💬 In a sentence'),('סיימתי ✓','Done ✓'),('כתוב את המילה','Spell the word'),
 ('`<span class="gap"></span><span class="gap"></span>` +','`` +')])
c=R/'spelling-bee/css/app.css'; c.write_text(c.read_text().replace('direction: rtl','direction: ltr')+'\n.keyboard.k27{grid-template-columns:repeat(9,minmax(0,1fr))!important}.k27 .key{min-width:0!important}.tile-text{text-align:left;align-items:flex-start}\n')
