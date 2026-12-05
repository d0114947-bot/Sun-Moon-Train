"""筆記本任務頁：現在該做的／有空再做的（摺起來）＋收藏頁"""
from playwright.sync_api import sync_playwright
from PIL import Image
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
def board(ids): return "".join(f"state.discoveredLifeforms.push('{i}');state.passengers['{i}']={{stage:2,talks:1,records:[],aboard:true,left:false,boardedJourney:6,zone:PASSENGERS['{i}'].zone}};" for i in ids)
S=("document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.storyFlags.metDragon=1;state.storyFlags.dutyLearned=1;state.storyFlags.sealSeen=1;state.carSeen=TRAIN.slice();state.annSeen='x';state.currentPhase='docked';"
   "state.journeyCount=8;state.currentLocation='dawnForest';state.currentCarriage='cab';state.visitedLocations=['dawnForest','starIslands','reverseRealm','boundlessCorridor'];"
   "state.chap={said:{},arr:{},ended:[1,2,3],shown:[1,2,3],legacy:0,heart:{1:1,2:1,3:1},deep:{treeling:1,skywhale:1},nick:{treeling:1,skywhale:1}};state.storyFlags.dragonLore=['dl_wall','dl_ferry','dl_dimming','dl_name'];"
   +board(['treeling','skywhale','sirenora','felinia','cinder','frost'])+"state.req={felinia:{st:'on',j:7},cinder:{st:'on',j:7}};state.req2={frost:{st:'on',j:7}};state.pods=[{p:'dewmoss',st:2,j:6},null,null,null];state.trainMoon=true;TAINT.add(22);save();PANO.active=null;RUNNING=true;render()")
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':800}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.add_init_script("window.LOCK_TEST=1;window.CHAP_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1200); ev=pg.evaluate
    ev(S); pg.wait_for_timeout(900); ev(CLR)
    ev("notebookPanel('quest')"); pg.wait_for_timeout(1200)
    txt=pg.inner_text('#layer .ov.jr.notebook')
    ok('1 task page shows "現在該做的"','現在該做的' in txt)
    ok('2 current chapter is there, finished chapters are not','倒著長的森林' in txt and '界壁的另一邊' not in txt,txt[:300])
    ok('3 "有空再做的" is folded by default (requests not shown)','有空再做的' in txt and '羽貓獸：' not in txt)
    pg.screenshot(path='nb_now.png')
    ev("document.querySelector('[data-qlater]').click()"); pg.wait_for_timeout(700); txt2=pg.inner_text('#layer .ov.jr.notebook')
    ok('4 unfolding shows requests, small stories, growing','羽貓獸' in txt2 and '燼風帆獸' in txt2 and ('培育艙' in txt2),txt2[-400:])
    pg.screenshot(path='nb_later.png')
    ok('5 notebook has a 收藏 tab',ev("[...document.querySelectorAll('#layer .ov.jr.notebook button, #layer .ov.jr.notebook [role=tab]')].some(b=>b.innerText.trim()==='收藏')"))
    ev("[...document.querySelectorAll('#layer .ov.jr.notebook button, #layer .ov.jr.notebook [role=tab]')].find(b=>b.innerText.trim()==='收藏').click()"); pg.wait_for_timeout(1200)
    txt3=pg.inner_text('#layer .ov.jr.notebook')
    ok('6 收藏 page: chapters, train memories, moon notes, the ferryman','章節' in txt3 and '拾光的記憶' in txt3 and '月界的事' in txt3 and '那位渡守' in txt3,txt3[:500])
    ok('7 task page no longer has those','拾光的記憶' not in txt2 and '月界的事' not in txt2)
    pg.screenshot(path='nb_coll.png')
    ev(CLR+";notebookPanel('quest')"); pg.wait_for_timeout(900); ok('8 reopening: folded again',"羽貓獸：" not in pg.inner_text('#layer .ov.jr.notebook'))
    ok('9 no errors',not errs,errs[:3])
    ims=[Image.open(f) for f in ['nb_now.png','nb_later.png','nb_coll.png']]; W=Image.new('RGB',(1280*3//2,800//2)); [W.paste(im.resize((640,400)),(i*640,0)) for i,im in enumerate(ims)]; W.save('nb_sheet.png')
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
