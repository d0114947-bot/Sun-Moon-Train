"""筆記本重新排：任務／支線／乘客筆記，每一類是下拉；故事資料搬到回憶水晶"""
from playwright.sync_api import sync_playwright
from PIL import Image
R=[]; ok=lambda n,c,x='': (R.append((n,bool(c))),print(('PASS ' if c else 'FAIL ')+n,'' if c else x,flush=True))
CLR="closeAll();document.querySelectorAll('#layer .dlg,#layer .cine,#layer .ov,#announce,.toast').forEach(e=>e.remove())"
def board(ids): return "".join(f"state.discoveredLifeforms.push('{i}');state.passengers['{i}']={{stage:2,talks:1,records:[],aboard:true,left:false,boardedJourney:6,zone:PASSENGERS['{i}'].zone}};" for i in ids)
S=("document.querySelector('#mainscreen,#mainscreen-out')?.remove();closeAll();state=freshState();state.introDone=true;state.prologueDone=true;state.storyFlags.metDragon=1;state.storyFlags.dutyLearned=1;state.storyFlags.sealSeen=1;state.carSeen=TRAIN.slice();state.annSeen='x';state.currentPhase='docked';"
   "state.journeyCount=8;state.currentLocation='dawnForest';state.currentCarriage='cab';state.visitedLocations=['dawnForest','starIslands','reverseRealm','boundlessCorridor'];"
   "state.chap={said:{},arr:{},ended:[1,2,3],shown:[1,2,3],legacy:0,heart:{1:1,2:1,3:1},deep:{treeling:1,skywhale:1},nick:{treeling:1,skywhale:1}};state.storyFlags.dragonLore=['dl_wall','dl_ferry','dl_dimming','dl_name'];"
   +board(['treeling','skywhale','sirenora','felinia','cinder','frost'])+"state.req={felinia:{st:'on',j:7},cinder:{st:'on',j:7}};state.req2={frost:{st:'on',j:7}};state.pods=[{p:'dewmoss',st:2,j:6},null,null,null];state.trainMoon=true;TAINT.add(22);"
   "state.notes={felinia:[0,1],treeling:[0]};state.clues=['clue_dragon'];state.storyFlags.guardRead={0:1};state.crHist=[{j:5,n:'月輝潮汐',sev:'S1',cause:'x',signs:[],acts:[],pax:[]}];save();PANO.active=null;RUNNING=true;render()")
T="([...document.querySelectorAll('#layer .ov.jr.notebook')].pop()||{innerText:''}).innerText"
def tab(pg,name): pg.evaluate(f"[...document.querySelectorAll('#layer .ov.jr.notebook button, #layer .ov.jr.notebook [role=tab]')].find(b=>b.innerText.replace(/\\s/g,'')==='{name}').click()"); pg.wait_for_timeout(1000)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':800}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.add_init_script("window.LOCK_TEST=1;window.CHAP_TEST=1"); pg.goto('http://127.0.0.1:8766/'); pg.wait_for_timeout(1200); ev=pg.evaluate
    ev(S); pg.wait_for_timeout(900); ev(CLR)
    ev("notebookPanel('quest')"); pg.wait_for_timeout(1200); t=ev(T)
    tabs=ev("[...document.querySelectorAll('#layer .ov.jr.notebook button, #layer .ov.jr.notebook [role=tab]')].map(b=>b.innerText.replace(/\\s/g,'')).filter(x=>['任務','支線','乘客筆記','收藏','筆記'].includes(x)||PASSENGERS&&0)")
    ok('1 three tabs: 任務 / 支線 / 乘客筆記 (no 收藏, no tab per passenger)',set(tabs)>={'任務','支線','乘客筆記'} and '收藏' not in tabs and '羽貓獸' not in ev("[...document.querySelectorAll('#layer .ov.jr.notebook [role=tab], #layer .ov.jr.notebook .jr-tab')].map(b=>b.innerText).join()"),tabs)
    ok('2 no top bar of other books (clues / duty-room records)',not ev("[...document.querySelectorAll('#layer .booknav button')].some(b=>/線索|值勤室/.test(b.innerText))"))
    ok('3 任務: current goal, this chapter, the final-chapter prep, daily duties','現在的目標' in t and '倒著長的森林' in t and '終章的準備' in t and '列車的日常' in t,t[:400])
    ok('4 chapter progress is a folded dropdown with a count','章節進度' in t and '3／7 章' in t and '界壁的另一邊' not in t)
    ok('5 not in the notebook: crisis log, train memories, moon notes, ferryman','危機紀錄' not in t and '拾光的記憶' not in t and '月界的事' not in t and '渡守的名字，叫做拾光' not in t)
    ev("document.querySelector('[data-nbd=\"chaps\"]').click()"); pg.wait_for_timeout(600); ok('6 opening 章節進度 lists the chapters','界壁的另一邊' in ev(T))
    pg.screenshot(path='nb_now.png')
    tab(pg,'支線'); t=ev(T)
    ok('7 支線: requests (has something doable → opened), small stories folded','乘客的請求' in t and '燼風帆獸' in t and '乘客的小故事' in t,t[:500])
    ok('8 growing is a dropdown too','栽培與收集' in t)
    ev("document.querySelector('[data-nbd=\"grow\"]').click()"); pg.wait_for_timeout(600); ok('9 opening it shows the harvest line','培育艙' in ev(T))
    pg.screenshot(path='nb_later.png')
    tab(pg,'乘客筆記'); t=ev(T)
    ok('10 乘客筆記: one dropdown per passenger with counts','羽貓獸' in t and '2 則' in t and '護樹靈精' in t)
    ok('11 passengers with notes still to file start opened (notes + erase visible)','擦掉' in t and '清晨與黃昏最活躍' in t)
    n0=ev("state.notes.felinia.length"); ev("document.querySelector('[data-erase^=\"felinia\"]').click()"); pg.wait_for_timeout(500); ok('12 erase still works',ev("state.notes.felinia.length")==n0-1)
    pg.screenshot(path='nb_coll.png')
    # 回憶水晶：線索、值勤室紀錄、那位渡守
    ev(CLR+";memoryPanel()"); pg.wait_for_timeout(900)
    ok('13 memory crystal has buttons for clues, duty-room records, the ferryman',ev("!!document.querySelector('.ov.mems .mem-clue')&&!!document.querySelector('.ov.mems .mem-guard')&&!!document.querySelector('.ov.mems .mem-ferry')"))
    ev("document.querySelector('.ov.mems .mem-ferry').click()"); pg.wait_for_timeout(900); ok('14 the ferryman page opens','拾光' in ev("([...document.querySelectorAll('#layer .ov')].pop()||{}).innerText"))
    ev(CLR+";memoryPanel()"); pg.wait_for_timeout(900); ev("document.querySelector('.ov.mems .mem-clue').click()"); pg.wait_for_timeout(1200); ok('15 clues open from the crystal',ev("!!document.querySelector('#layer .ov.jr')"))
    # 第三章：往事（一）（二）
    ev(CLR+";state.chap={said:{},arr:{},ended:[1,2],shown:[1,2],legacy:0,heart:{1:1,2:1}};state.storyFlags.dragonLore=['dl_wall','dl_ferry'];")
    L=ev("chapSteps(3).filter(x=>x.k==='lore').map(x=>x.t)"); ok('16 chapter 3: 往事（一） and 往事（二）',L==['聽曦淵說列車的往事（一）','聽曦淵說列車的往事（二）'],L)
    ev("notebookPanel('quest')"); pg.wait_for_timeout(900); ok('17 the numbering shows in the notebook','往事（一）' in ev(T) and '往事（二）' in ev(T))
    ok('18 no errors',not errs,errs[:3])
    ims=[Image.open(f) for f in ['nb_now.png','nb_later.png','nb_coll.png']]; Wd=Image.new('RGB',(1920,400)); [Wd.paste(im.resize((640,400)),(i*640,0)) for i,im in enumerate(ims)]; Wd.save('nb_sheet.png')
    print('SUMMARY',sum(1 for r in R if r[1]),'/',len(R)); b.close()
