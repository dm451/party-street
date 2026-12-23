# /// script
# dependencies = ["playwright"]
# ///
"""Browser smoke test and input-driven route through the private build."""

import glob
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

url = Path("dist/Party Street.html").resolve().as_uri()
with sync_playwright() as pw:
    if os.getenv("FIREFOX"):
        b = pw.firefox.launch(executable_path=os.environ["FIREFOX"])
    else:
        b = pw.chromium.launch(
            executable_path=os.getenv("CHROMIUM")
            or next(iter(glob.glob("/nix/store/*/bin/chromium")), None)
        )
    p = b.new_page(viewport={"width": 800, "height": 480})
    errors = []
    p.on("pageerror", errors.append)
    p.goto(url + "#test")
    p.wait_for_function("!!window.test")
    E = p.evaluate
    E("Math.random=rng(1234)")
    print("Challenge, seconds and hits", E(Path("route.js").read_text()))
    # Standard Xbox mapping, including sparse slots, stick drift and unplugging.
    assert E("""()=>{
      const gp = {connected:true,axes:[0,0],buttons:Array.from({length:17},()=>({pressed:false}))};
      Object.defineProperty(navigator,'getGamepads',{configurable:true,value:()=>[null,gp]});
      function step(button=-1,x=0,y=0){
        gp.axes=[x,y];
        gp.buttons.forEach((b,i)=>b.pressed=i===button);
        poll();update();
      }
      try {
        clearInputs();title();
        step(13);step(13);
        if(!padMode || menuIndex!==1 || controls("Z X C")!=="A B X")return false;
        step();step(-1,0,-0.55);step(-1,0,-0.38);step(-1,0,-0.5);
        if(menuIndex!==0)return false;
        step();enter(290);step(15);step();
        if(state.lead!=="missy")return false;
        for(let i=0;i<65;i++)step(0);
        if(mode!=="game")return false;
        const left=state.left;
        step(2);draw();
        if(state.left!==left || !pad.c)return false;
        step();step(1,1);
        if(!state.dash || !pad.r)return false;
        step(9);step();
        if(!paused)return false;
        step(1);step();
        if(paused)return false;
        step(14);gp.connected=false;step();
        if(!paused || pad.l || padMode)return false;
        gp.connected=true;step();step(9);step();
        return !paused;
      } finally {
        delete navigator.getGamepads;
        clearInputs();poll();title();
      }
    }""")
    # The jukebox's audio update used to restart a paused track after 40 ms.
    assert E("""async()=>{
      jukeboxToggle('1');jukeboxToggle('1');
      await new Promise(resolve=>setTimeout(resolve,140));
      const stopped=bgm.paused && jukeboxPaused;
      jukeboxStop();
      return stopped && !jukeboxPaused;
    }""")
    # An older 31-second sprint save gets the full minute with or without assist,
    # and a save from the retired Classic terminal starts the search afresh.
    assert E("""()=>{
      save.airportV2=false; // Left over from the old setting, now ignored.
      for(const enabled of [true,false]){
        assist=enabled;
        enter(290,{layout:3,found:['gianni','mary'],left:31*60});
        if(state.left!==3600 || clockText(state.left)!=='1:00')return false;
      }
      enter(290,{first:1,lead:'missy',found:['mary'],pos:{x:1600,y:1680},left:900});
      if(state.left!==8*3600 || state.hero.x!==point(8,22).x || state.found.length || state.lead!=='missy')return false;
      menuKind='settings';
      if(options().some(([name])=>/airport/i.test(name)))return false;
      menuKind='';
      enter(24);
      const decor=map.layers.find(l=>l.name==='decor').tiles;
      return decor[3*map.w+12]===1269 && decor[4*map.w+12]===1289;
    }""")
    # Skipping a section is a setting that only exists after the ending.
    assert E("""()=>{
      const before={done:save.done,skip:save.skip};
      const names=()=>options().map(([n])=>n);
      const offered=()=>{
        const seen=[];
        for(const m of ['game','talk','lost']){
          mode=m;paused=m!=='lost';menuKind='';seen.push(names().includes('Skip section'));
        }
        return seen.join();
      };
      const row=()=>{menuKind='settings';return options().find(([n])=>/^Skip/.test(n));};
      try{
        enter(24);
        save.done=false;save.skip=true;
        if(offered()!=='false,false,false' || row())return false;
        save.done=true;save.skip=false;
        if(offered()!=='false,false,false' || !/Off$/.test(row()[0]))return false;
        row()[1]();
        return /On$/.test(row()[0]) && offered()==='true,true,true' && JSON.parse(localStorage.getItem(key)).skip===true;
      } finally {
        Object.assign(save,before);persist();title();
      }
    }""")
    # The film's skip hint waits for a button, and skipping takes a 1.5 second hold.
    assert E("""()=>{
      const skip=document.querySelector('#skip');
      const run=(n)=>{for(let i=0;i<n;i++)update();};
      clearInputs();enter(64);run(120);
      if(mode!=='movie' || !skip.hidden)return false;
      pressed.r=true;run(1);
      if(skip.hidden)return false;
      run(200);
      if(!skip.hidden)return false;
      input('a',true);input('a',false);run(5);
      if(skip.hidden || mode!=='movie')return false;
      skip.click();run(1);
      if(mode!=='movie')return false;
      input('a',true);run(80);input('a',false);run(1);
      if(mode!=='movie' || filmSkip)return false;
      input('a',true);run(89);
      if(mode!=='movie')return false;
      run(1);
      const skipped=mode!=='movie' && skip.hidden;
      clearInputs();title();
      return skipped;
    }""")
    # Arcade waits for the ending, however far the story has gone.
    assert E("""()=>{
      const done=save.done,furthest=save.furthest;
      const listed=()=>{title();return options().some(([n])=>n==='Arcade');};
      save.furthest=552;save.done=false;const early=listed();
      save.done=true;const late=listed();
      Object.assign(save,{done,furthest});persist();
      return !early && late;
    }""")
    # Briefings reject carried input, and the leader swaps places with a companion.
    assert E("""()=>{
      for (let [id,first,lead] of [[24,'gianni','dylan'],[290,'dylan','missy']]){
        enter(id);if(state.lead!==first)return false;keys.a=true;
        for(let i=0;i<100;i++)update();
        if(mode!=='brief')return false;
        keys.a=false;pressed.r=true;update();draw();
        if(state.lead!==lead || state.party.includes(lead) || (lead!=='dylan' && !state.party.includes('dylan')))return false;
      }
      // All close-ups hold both mattes beyond the old 55-frame cutoff.
      for(const id of [101,102,252,268,270]){
        enter(id); time=100; shown=999; fade=0; draw();
        for(const x of [0,400,799]) for(const y of [48,297,470]){
          if(g.getImageData(x,y,1,1).data.slice(0,3).join()!=="9,8,21")return false;
        }
      }
      if (!music["10"]) return false;
      enter(186);
      if(want!==musicUrl("10"))return false;
      for(let id of [...events.filter(i=>i>=189 && i<274),274,288,330,347,554,578,594]){
        enter(id);
        if(want || !bgm.paused)return false;
      }
      enter(316);
      if(cue!==320 || quests[316])return false;
      for(let id of [385,420,458]){
        enter(id);mode='game';
        if(goal(state) || !state.exit || map.w<50)return false;
        keys.c=true;update();draw();keys.c=false;
        if(!state.chart || state.clock)return false;
        update();
        if(state.clock!==1)return false;
      }
      return true;
    }""")
    # The opening plays in full however often confirm is pressed.
    assert E("""()=>{
      startIntro();
      for(let i=0;i<INTRO_TOTAL_FRAMES-1;i++){pressed.a=true;update();}
      if(mode!=='intro')return false;
      update();
      return mode==='talk' && cue===16;
    }""")
    # Compare the flight artwork independently of the dialogue and prompts.
    assert E("""()=>{
      function frame(id,t) {
        enter(id);
        fade=0;time=t;draw();
        return g.getImageData(40,48,720,240).data;
      }
      const same=(a,b)=>a.every((v,i)=>v===b[i]);
      const still=frame(320,30);
      for(const id of [320,321,322]){
        if(!same(still,frame(id,900)))return false;
      }
      // Two banks of seats, with the central aisle clear all the way through.
      for(let x=6;x<=21;x++){
        if(map.block[6*map.w+x])return false;
        for(const y of [4,5,7,8])if(!map.block[y*map.w+x])return false;
      }
      return same(still,frame(323,0)) &&
        [323,324,325].every(id=>!same(still,frame(id,30)));
    }""")
    # Both the visible counter front and the aisle immediately below it matter.
    assert E("""()=>{
      enter(24);
      for(let x=4;x<=9;x++){
        if(!map.block[4*map.w+x] || map.block[5*map.w+x])return false;
      }
      for(let stage=0;stage<4;stage++){
        enter(366,{stage});
        for(const f of state.flags){
          const center=(f.y>>5)*map.w+(f.x>>5);
          for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){
            const i=center+dy*map.w+dx;
            if(map.block[i] || map.layers.some(l=>l.above && l.tiles[i]))return false;
          }
        }
      }
      return true;
    }""")
    # Run a flood fill for the continuous yard and the airport.
    assert E("""()=>{
      enter(186);
      const index=p=>(p.y>>5)*map.w+(p.x>>5);
      const seen=new Set([index(state.hero)]);
      for(const a of seen){
        for(const b of [a+1,a-1,a+map.w,a-map.w]){
          if(map.block[b]===0 && Math.abs(a%map.w-b%map.w)<=1)seen.add(b);
        }
      }
      if([...state.items,...state.bonuses,point(13,7)].some(p=>!seen.has(index(p))))return false;
      mode='game';
      Object.assign(state.hero,state.bonuses[0]);
      update();
      let phase=state.hazardTime;
      update();
      if(!state.freeze||state.hazardTime!==phase)return false;
      // No gate can be bypassed via a shop or lounge. Each new court
      // requires both waves and the complete conversation.
      enter(290);
      mode='game';
      const idx=p=>(p.y>>5)*map.w+(p.x>>5);
      function reachable(){
        const seen=new Set([idx(state.hero)]);
        for(const a of seen) for(const b of [a+1,a-1,a+map.w,a-map.w]){
          if(map.block[b]===0 && Math.abs(a%map.w-b%map.w)<=1)seen.add(b);
        }
        return seen;
      }
      for (const g of v2Gates) {
        const seen=reachable();
        if (!seen.has(idx(counterSpot(g.shop))) || seen.has(idx(point(g.x+1,22))))return false;
        Object.assign(state.hero,point(g.triggerX+1,22));
        update();
        if (!state.foes.length)return false;
        saveAirportV2(state);
        enter(290, save.progress);mode='game';update();
        if (!state.foes.length || state.gatesOpen.has(g.id))return false;
        state.foes=[];update();
        if (!state.foes.length || !state.reinforced)return false;
        state.foes=[];update();
        if (!state.cleared.has(g.id) || state.gatesOpen.has(g.id))return false;
        Object.assign(state.hero,counterSpot(g.shop));pressed.a=true;update();
        if (!state.dialog || state.gatesOpen.has(g.id))return false;
        const left=state.left;
        for(let i=0;i<3;i++){pressed.a=true;update()}
        if(state.dialog || state.left!==left || !state.gatesOpen.has(g.id))return false;
      }
      if(state.targets.some(t=>!reachable().has(idx(t))))return false;
      Object.assign(state.hero,point(31,20));
      const bx=state.hero.x;update();
      if(state.hero.x>=bx)return false;
      for(const t of state.targets) {
        Object.assign(state.hero,t);pressed.a=true;update();
        for(let i=0;i<4 && state.dialog;i++){pressed.a=true;update()}
      }
      if(!state.returnMode || state.left!==3600)return false;
      state.left=1;Object.assign(state.hero,point(48,22));update();
      if(mode!=='lost')return false;
      restart();
      if(!state.returnMode || state.left!==3600 || state.hero.x<170*32)return false;
      for(let stage=0;stage<streetBlocks.length;stage++){
        enter(146,{stage});
        if(state.round!==stage || !state.foes.length || map.block[idx(state.hero)])return false;
      }
      return true;
    }""")
    # Exercise the road reward and spider-web interaction independently of the route.
    assert E("""()=>{
      enter(349);mode='game';
      for(const gate of state.gates.slice(0,3)){
        state.distance=gate.z-0.1;
        state.car=gate.lane;state.speed=1;
        update();
      }
      if(!state.slipstream||!state.inv||state.rings!==0)return false;
      enter(420);mode='game';
      Object.assign(state.hero,state.webs[0]);keys.a=true;update();keys.a=false;
      return state.webs[0].cut;
    }""")
    # Pausing stops the clock and saves the search. Running out of time keeps
    # whoever was found, and Arcade leaves the story checkpoint alone.
    assert E("""()=>{
      for(const index of [0,1]){
        enter(290);mode='game';
        const p=state.targets[index];
        for(const g of v2Gates){state.gatesOpen.add(g.id);state.cleared.add(g.id);setV2GateBlocked(g,false)}
        Object.assign(state.hero,p);pressed.a=true;update();
        for(let i=0;i<4 && state.dialog;i++){pressed.a=true;update()}
        if(state.dialog || !state.party.includes(p.n))return false;
        pause();
        const time=state.left;
        for(let i=0;i<120;i++)update();
        if(state.left!==time)return false;
        title();select(0);
        if(!state.party.includes(p.n)||state.left!==time)return false;
        mode='game';state.left=1;update();
        if(mode!=='lost')return false;
        select(0);
        if(state.left!==8*3600||!state.party.includes(p.n))return false;
      }
      const checkpoint=save.cue;
      title();list('arcade');select(0);draw();
      if(!practice||save.cue!==checkpoint)return false;
      title();
      return true;
    }""")
    # Check every dialogue placement, except explicitly seated characters.
    assert E("""()=>{
      for(const id of events){
        if(!data.script[id])continue;
        enter(id);
        for(const t of [0,15,35]){
          time=t;
          for(const a of cast().people){
            const x=a.x>>5,y=a.y>>5;
            if(current==="home" && y===13 && (x===4||x===8))continue;
            if(current==="plane"){
              const seat=["dylan","missy","mary","gianni"].indexOf(a.n);
              const tiles=map.layers.find(l=>l.name==="walls").tiles;
              if(seat<0 || y!==5 || x!==11+2*seat || a.d!==2 ||
                 tiles[y*map.w+x]!==2010+2*seat)throw Error("Wrong cabin seat for "+a.n);
              continue;
            }
            if(map.block[y*map.w+x]!==0)throw Error("Blocked actor at "+id);
          }
        }
      }
      return true;
    }""")
    E("enter(64)")
    p.wait_for_function("video.currentTime>0.1")
    assert 84 < E("video.duration") < 85
    E("video.currentTime=video.duration-.2")
    p.wait_for_function("test.cue===77")
    p.goto(url)
    p.wait_for_function("typeof mode!=='undefined'&&!!ground")
    p.keyboard.press("Enter")
    p.wait_for_function("mode==='talk'")
    p.keyboard.press("Escape")
    p.wait_for_function("paused")
    p.keyboard.press("Escape")
    p.wait_for_function("!paused")
    assert not errors, errors
    print("All checks passed")
    b.close()
