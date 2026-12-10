SEED = r"""async (withBlob) => {
  const S = window.__hufcStore; const st = JSON.parse(S.getItem('hufc-settings') || '{}'); const g = st.group || (st.groups||[])[0] || 'U18';
  const luId = 'lutest1', mid = 'mvtest1';
  const lu = {kind:'lineup', v:1, id:luId, group:g, savedAt:Date.now()-5000, meta:{date:'29/11/2026', opponent:'Oakleigh Cannons', squad:g}, squad:[{id:'p1', name:'Jack Smith', num:'7'},{id:'p2', name:'Leo Papas', num:'10'}], length:45};
  S.setItem('hufc-lineup:' + luId, JSON.stringify(lu));
  const R = (t, us, them, unit) => ({type:t, unit:unit||'count', us:{v:us, p1:Math.floor(us/2), p2:us-Math.floor(us/2)}, them:{v:them, p1:Math.floor(them/2), p2:them-Math.floor(them/2)}});
  const team = [R('football_goal_total',2,1), R('football_possession_percentage',58,42,'percent'), R('football_attempts_total',9,5), R('football_shots_total',7,4), R('football_save_total',3,4), R('football_passes_completed_total',310,220), R('football_corner_total',5,2), R('football_foul_total',8,11)];
  const sh = [[0,1,800,400,1,7,40],[0,1,700,600,0,10,60],[1,1,200,500,0,9,80],[0,2,850,500,1,7,130],[1,2,150,450,1,11,160],[0,2,750,300,0,8,200]];
  const gl = [[0,1,7,40],[0,2,7,130],[1,2,11,160]];
  const sv = [[1,1,950,500,61]];
  const ps = []; for(let i=0;i<60;i++) ps.push([i%3?0:1, i<30?1:2, 300+i*7, 200+i*9, 400+i*7, 250+i*9, i%4?1:0, 7]);
  const po = {0:{1:[5,9,4,6,12,7,3,8,2],2:[4,8,3,7,10,6,2,9,3]},1:{1:[3,5,2,4,6,3,1,2,1],2:[2,4,3,5,7,2,2,3,1]}};
  const m = {kind:'match', v:1, id:mid, title:'', them:'Oakleigh Cannons', luId:luId, group:g, savedAt:Date.now()-4000, analysis:{file:{name:'match.mp4'}, ko:10, h2:100, h1e:95, h2e:250, tags:[], types:[],
     veo:{at:Date.now(), slug:'x', team:team, players:[], names:{}, periods:[]}, veoEv:{v:1, fl:{1:0,2:1}, sh:sh, sv:sv, ps:ps, po:po, oo:[], gl:gl},
     clips:[{id:'c1', name:'Press on their keeper', start:30, end:45, pids:['p1','p2'], note:'Front two cut the angles', at:Date.now()-86400000*2, virtual:true, phase:'press', tags:['press']},
            {id:'c2', name:'Switch of play', start:70, end:80, pids:[], note:'', at:Date.now()-3600000, virtual:true}]}};
  S.setItem('hufc-match:' + mid, JSON.stringify(m));
  if(withBlob){
    const blob = await (await fetch('/_t_match.mp4')).blob();
    await new Promise((res, rej) => { const r = indexedDB.open('hufc-media', 1); r.onupgradeneeded = () => r.result.createObjectStore('clips'); r.onsuccess = () => { const t = r.result.transaction('clips','readwrite'); t.objectStore('clips').put(blob, 'mvf-' + mid); t.oncomplete = res; t.onerror = rej; }; r.onerror = rej; });
  }
  await new Promise(r => setTimeout(r, 1500));
  return g;
}"""
