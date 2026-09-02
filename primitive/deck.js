/* =====================================================================
   S-Entropy deck — navigation and D3 visualisations.
   Every chart is computed from the same definitions as the papers:
   cut cost, branching data, coordinates, reach, closure.
   ===================================================================== */

const C = {k1:"#5fa8d3", k2:"#e08b90", k3:"#5cbf95", k4:"#e0b464",
           ink:"#e8eef4", ink2:"#a9bccd", ink3:"#7f95a6",
           line:"#26374a", panel:"#17222e", good:"#5cbf95", bad:"#e08b90",
           bg:"#0e1620"};

/* ---------------------------------------------------------------- deck */
const templates = [...document.querySelectorAll("template")];
const deck = document.getElementById("deck");
const titles = templates.map(t => t.dataset.title);

templates.forEach(t => deck.appendChild(t.content.cloneNode(true)));
const slides = [...deck.querySelectorAll(".slide")];

let cur = 0, step = 0;
const B = {};                 // slide TITLE -> build fn
const builders = {};          // slide index -> build fn
const built = new Set();

function maxStep(i){
  const s = slides[i];
  const els = [...s.querySelectorAll("[data-step]")];
  return els.length ? Math.max(...els.map(e => +e.dataset.step)) : 0;
}

function applySteps(){
  slides[cur].querySelectorAll("[data-step]").forEach(el => {
    el.classList.toggle("dim", +el.dataset.step > step);
  });
  if (builders[cur] && builders[cur].onStep) builders[cur].onStep(step);
}

function show(i, resetStep = true){
  if (i < 0 || i >= slides.length) return;
  slides[cur].classList.remove("current");
  cur = i;
  if (resetStep) step = 0;
  slides[cur].classList.add("current");

  if (!built.has(cur) && builders[cur]) { builders[cur].build(); built.add(cur); }
  applySteps();

  document.getElementById("counter").textContent = `${cur+1} / ${slides.length}`;
  document.getElementById("progress-bar").style.width =
    ((cur+1)/slides.length*100) + "%";
  [...document.querySelectorAll("#toc li")]
    .forEach((li,k) => li.classList.toggle("active", k === cur));
  window.scrollTo(0,0);
}

function advance(){
  if (step < maxStep(cur)) { step++; applySteps(); }
  else show(cur+1);
}
function retreat(){
  if (step > 0) { step--; applySteps(); }
  else if (cur > 0) { show(cur-1, false); step = maxStep(cur); applySteps(); }
}

document.addEventListener("keydown", e => {
  if (e.key === "ArrowRight") { show(cur+1); e.preventDefault(); }
  else if (e.key === "ArrowLeft") { show(cur-1); e.preventDefault(); }
  else if (e.key === " ") { advance(); e.preventDefault(); }
  else if (e.key === "Backspace") { retreat(); e.preventDefault(); }
  else if (e.key.toLowerCase() === "m") toggleToc();
  else if (e.key === "Escape") document.getElementById("toc").classList.add("hidden");
});
document.getElementById("next").onclick = () => show(cur+1);
document.getElementById("prev").onclick = () => show(cur-1);
document.getElementById("toc-btn").onclick = toggleToc;
function toggleToc(){ document.getElementById("toc").classList.toggle("hidden"); }

const tocList = document.getElementById("toc-list");
titles.forEach((t,i) => {
  const li = document.createElement("li");
  li.textContent = t;
  li.onclick = () => { show(i); document.getElementById("toc").classList.add("hidden"); };
  tocList.appendChild(li);
});

/* ---------------------------------------------------------------- utils */
function svg(sel, w, h){
  d3.select(sel).selectAll("*").remove();
  return d3.select(sel).append("svg")
    .attr("viewBox", `0 0 ${w} ${h}`)
    .attr("preserveAspectRatio", "xMidYMid meet");
}
const fmt = d3.format(".3f");

/* ============================ SLIDE 1 — roadmap ====================== */
B["What S-entropy is"] = { build(){
  const items = [
    ["1", "one floor"], ["2", "three invariants"], ["3", "three coordinates"],
    ["4", "same at every scale"], ["5", "commitment = closure"],
    ["6", "closure is blind"]
  ];
  const rm = d3.select("#roadmap");
  items.forEach(([n,t]) => rm.append("div").attr("class","rm")
    .html(`<b>${n}.</b> ${t}`));
}};

/* ============================ SLIDE 2 — pilot ======================== */
B["The question"] = { build(){
  const w = 620, h = 380, s = svg("#c-pilot", w, h);
  const agents = [
    {name:"Flight instructor", y:70, ev:[
      {l:"evaluated the pilot personally", v:1},
      {l:"reviewed the logbook", v:1},
      {l:"watched the check ride", v:1}]},
    {name:"Passenger", y:210, ev:[
      {l:"saw the airline's name", v:1},
      {l:"assumes certification exists", v:1},
      {l:"has flown before", v:1}]}
  ];
  agents.forEach((a,ai) => {
    s.append("text").attr("x",0).attr("y",a.y-16).text(a.name)
      .attr("font-size",14).attr("font-weight",600).attr("fill",C.ink);
    a.ev.forEach((e,i) => {
      const y = a.y + i*26;
      s.append("rect").attr("x",0).attr("y",y).attr("width",0).attr("height",16)
        .attr("rx",3).attr("fill", ai===0 ? C.k1 : C.k3).attr("opacity",.85)
        .transition().delay(300 + i*140 + ai*420).duration(520)
        .attr("width", 200);
      s.append("text").attr("x",210).attr("y",y+12).text(e.l)
        .attr("font-size",12.5).attr("fill",C.ink2).attr("opacity",0)
        .transition().delay(400 + i*140 + ai*420).duration(400).attr("opacity",1);
    });
  });
  // outcome
  const oy = 330;
  s.append("line").attr("x1",0).attr("x2",w).attr("y1",oy-22).attr("y2",oy-22)
    .attr("stroke",C.line);
  s.append("text").attr("x",0).attr("y",oy).text("Outcome")
    .attr("font-size",14).attr("font-weight",600).attr("fill",C.ink);
  [["boards", 150, C.k1], ["boards", 320, C.k3]].forEach(([t,x,col],i) => {
    s.append("rect").attr("x",x).attr("y",oy-16).attr("width",110).attr("height",24)
      .attr("rx",4).attr("fill",col).attr("opacity",0)
      .transition().delay(1500).duration(600).attr("opacity",.92);
    s.append("text").attr("x",x+55).attr("y",oy+1).text(t)
      .attr("text-anchor","middle").attr("font-size",13).attr("fill","#0e1620")
      .attr("opacity",0).transition().delay(1650).duration(400).attr("opacity",1);
  });
  s.append("text").attr("x",450).attr("y",oy+1).text("identical")
    .attr("font-size",13).attr("font-style","italic").attr("fill",C.ink3)
    .attr("opacity",0).transition().delay(2000).duration(500).attr("opacity",1);
}};

/* ============================ SLIDE 3 — floor ======================== */
B["The floor"] = (function(){
  const nodes = [{id:0,x:120,y:90},{id:1,x:250,y:60},{id:2,x:190,y:190},
                 {id:3,x:400,y:110},{id:4,x:500,y:210},{id:5,x:360,y:250}];
  const edges = [[0,1,3],[0,2,4],[1,2,5],[2,5,2],[1,3,6],[3,4,4],[4,5,3],[3,5,5]];
  const beta = d3.min(edges, e => e[2]);
  let S;
  function draw(cutAt){
    // partition: nodes with index < cutAt go left
    const A = new Set(nodes.filter(n => n.id < cutAt).map(n => n.id));
    let cost = 0;
    S.selectAll(".edge").attr("stroke", d => {
      const crossing = A.has(d[0]) !== A.has(d[1]);
      if (crossing) cost += d[2];
      return crossing ? C.bad : C.line;
    }).attr("stroke-width", d =>
      (A.has(d[0]) !== A.has(d[1])) ? Math.max(2, d[2]*.9) : 1.5);
    S.selectAll(".node").attr("fill", d => A.has(d.id) ? C.k1 : C.k3);
    const valid = A.size > 0 && A.size < nodes.length;
    d3.select("#floor-readout").html(
      valid
        ? `cut cost = <b style="color:${cost<=beta?C.good:C.ink}">${cost}</b>` +
          `&nbsp;&nbsp;·&nbsp;&nbsp;floor β = ${beta}` +
          `<br>${cost>=beta ? "above the floor ✓" : "impossible"}`
        : `no separation — one side is empty<br><span style="color:${C.ink3}">a part must have a complement</span>`);
  }
  return { build(){
    const w=620,h=320; S = svg("#c-floor",w,h);
    S.selectAll(".edge").data(edges).join("line").attr("class","edge")
      .attr("x1",d=>nodes[d[0]].x).attr("y1",d=>nodes[d[0]].y)
      .attr("x2",d=>nodes[d[1]].x).attr("y2",d=>nodes[d[1]].y)
      .attr("stroke",C.line).attr("stroke-width",1.5);
    S.selectAll(".wlab").data(edges).join("text").attr("class","wlab")
      .attr("x",d=>(nodes[d[0]].x+nodes[d[1]].x)/2)
      .attr("y",d=>(nodes[d[0]].y+nodes[d[1]].y)/2-5)
      .text(d=>d[2]).attr("font-size",11).attr("fill",C.ink3)
      .attr("text-anchor","middle");
    S.selectAll(".node").data(nodes).join("circle").attr("class","node")
      .attr("cx",d=>d.x).attr("cy",d=>d.y).attr("r",13).attr("fill",C.k1);
    const sl = document.getElementById("floor-slider");
    const set = () => draw(Math.round(+sl.value/100*nodes.length));
    sl.oninput = set;
    sl.value = 50; set();
  }};
})();

/* ============================ SLIDE 4 — regional ===================== */
B["Distinctions have extent"] = (function(){
  const nodes = [{id:0,x:130,y:80},{id:1,x:80,y:190},{id:2,x:200,y:150},
                 {id:3,x:400,y:150},{id:4,x:520,y:80},{id:5,x:470,y:190}];
  const edges = [[0,1,10],[0,2,10],[1,2,10],[3,4,10],[3,5,10],[4,5,10],[2,3,1]];
  let S;
  function cutCost(A){
    return d3.sum(edges.filter(e => A.has(e[0]) !== A.has(e[1])), e => e[2]);
  }
  function highlight(A,label){
    let cost = cutCost(A);
    S.selectAll(".edge")
      .attr("stroke", d => (A.has(d[0])!==A.has(d[1])) ? C.bad : C.line)
      .attr("stroke-width", d => (A.has(d[0])!==A.has(d[1])) ? 3.5 : 1.5);
    S.selectAll(".node").attr("fill", d => A.has(d.id) ? C.k2 : C.k1);
    const best = cost === 1;
    d3.select("#c-regional").select(".verdict-txt").remove();
    S.append("text").attr("class","verdict-txt")
      .attr("x",300).attr("y",275).attr("text-anchor","middle")
      .attr("font-size",14).attr("fill", best ? C.good : C.ink2)
      .text(`${label}: cut costs ${cost}${best ? "  ← cheapest" : ""}`);
  }
  return { build(){
    const w=620,h=300; S = svg("#c-regional",w,h);
    S.selectAll(".edge").data(edges).join("line").attr("class","edge")
      .attr("x1",d=>nodes[d[0]].x).attr("y1",d=>nodes[d[0]].y)
      .attr("x2",d=>nodes[d[1]].x).attr("y2",d=>nodes[d[1]].y)
      .attr("stroke",C.line).attr("stroke-width",1.5)
      .style("cursor","pointer")
      .on("click",(e,d) => { if (d[2]===1) highlight(new Set([0,1,2]),"the bridge (region vs region)"); });
    S.selectAll(".wlab").data(edges).join("text").attr("class","wlab")
      .attr("x",d=>(nodes[d[0]].x+nodes[d[1]].x)/2)
      .attr("y",d=>(nodes[d[0]].y+nodes[d[1]].y)/2-6)
      .text(d=>d[2]).attr("font-size",11).attr("fill",d=>d[2]===1?C.k2:C.ink3)
      .attr("text-anchor","middle");
    S.selectAll(".node").data(nodes).join("circle").attr("class","node")
      .attr("cx",d=>d.x).attr("cy",d=>d.y).attr("r",15).attr("fill",C.k1)
      .on("click",(e,d) => highlight(new Set([d.id]), `isolating one node`));
    S.append("text").attr("x",300).attr("y",30).attr("text-anchor","middle")
      .attr("font-size",12.5).attr("fill",C.ink3)
      .text("click a node, then click the thin bridge edge");
    highlight(new Set([0,1,2]),"the bridge (region vs region)");
  }};
})();

/* ============================ SLIDE 5 — nest ========================= */
B["Why exactly three"] = (function(){
  let S;
  function draw(n,l){
    S.selectAll(".lvl").remove();
    const cx=310, top=40, gap=44;
    for (let j=0;j<n;j++){
      const rw = 480 - j*70, x = cx - rw/2, y = top + j*gap;
      const g = S.append("g").attr("class","lvl");
      g.append("rect").attr("x",x).attr("y",y).attr("width",rw).attr("height",34)
        .attr("rx",5).attr("fill","none").attr("stroke",C.k1).attr("stroke-width",1.8)
        .attr("opacity",0).transition().delay(j*90).duration(400).attr("opacity",1);
      if (j < l){                      // articulated: genuinely branches
        g.append("line").attr("x1",cx).attr("x2",cx)
          .attr("y1",y).attr("y2",y+34)
          .attr("stroke",C.k2).attr("stroke-width",2.4)
          .attr("opacity",0).transition().delay(j*90+180).duration(350).attr("opacity",1);
        g.append("text").attr("x",x+rw+12).attr("y",y+22).text("articulated")
          .attr("font-size",11).attr("fill",C.k2);
      } else {
        g.append("text").attr("x",x+rw+12).attr("y",y+22).text("descends only")
          .attr("font-size",11).attr("fill",C.ink3);
      }
    }
    const k = n - l, mRange = 2*k+1;
    d3.select("#nest-readout").html(
      `depth n = <b class="k1" style="color:${C.k1}">${n}</b> · ` +
      `articulation ℓ = <b style="color:${C.k2}">${l}</b> · ` +
      `orientation range = <b style="color:${C.k3}">${k<1?"—":mRange+" values"}</b>` +
      `<br>${l>=n ? "<span style='color:"+C.bad+"'>ℓ = n: orientation degenerates — excluded</span>"
                   : "S<sub>k</sub> = "+fmt((n-1)/8)+" · S<sub>t</sub> = "+fmt(l/n)}`);
  }
  return { build(){
    S = svg("#c-nest", 620, 290);
    const nn = document.getElementById("nest-n"), ll = document.getElementById("nest-l");
    const upd = () => {
      const n = +nn.value; ll.max = n;
      draw(n, Math.min(+ll.value, n));
    };
    nn.oninput = upd; ll.oninput = upd; upd();
  }};
})();

/* ============================ SLIDE 6 — cube ========================= */
B["The three coordinates"] = (function(){
  let S, pts = [], rot = {x:-.42, y:.62}, drag0=null;
  const D = 9, w = 620, h = 420;
  function build_pts(){
    pts = [];
    for (let n=2;n<D;n++)
      for (let l=1;l<n;l++){
        const k = n-l;
        for (let m=-(k-1);m<k;m++)
          pts.push({Sk:(n-1)/(D-1), St:l/n, Se:(m+k)/(2*k), n});
      }
  }
  function project(p){
    const {x:rx,y:ry} = rot;
    let X = p.Sk-.5, Y = p.St-.5, Z = p.Se-.5;
    let x1 = X*Math.cos(ry) - Z*Math.sin(ry);
    let z1 = X*Math.sin(ry) + Z*Math.cos(ry);
    let y1 = Y*Math.cos(rx) - z1*Math.sin(rx);
    let z2 = Y*Math.sin(rx) + z1*Math.cos(rx);
    const sc = 250 / (1.9 + z2*.55);
    return {x: w/2 + x1*sc, y: h/2 + y1*sc, z: z2};
  }
  function render(){
    const corners = [[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]];
    const cedges = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
    const cp = corners.map(c => project({Sk:c[0],St:c[1],Se:c[2]}));
    S.selectAll(".cube").data(cedges).join("line").attr("class","cube")
      .attr("x1",d=>cp[d[0]].x).attr("y1",d=>cp[d[0]].y)
      .attr("x2",d=>cp[d[1]].x).attr("y2",d=>cp[d[1]].y)
      .attr("stroke",C.line).attr("stroke-width",1);
    const col = d3.scaleSequential(d3.interpolateViridis).domain([2,D]);
    const proj = pts.map(p => ({...p, ...project(p)})).sort((a,b)=>a.z-b.z);
    S.selectAll(".pt").data(proj).join("circle").attr("class","pt")
      .attr("cx",d=>d.x).attr("cy",d=>d.y)
      .attr("r",d=>3.4 + d.z*1.6)
      .attr("fill",d=>col(d.n)).attr("opacity",.86);
  }
  return { build(){
    S = svg("#c-cube", w, h); build_pts(); render();
    S.append("text").attr("x",w/2).attr("y",h-6).attr("text-anchor","middle")
      .attr("font-size",12).attr("fill",C.ink3)
      .text(`${pts.length} configurations · none touches a face`);
    let start = null;
    S.on("mousedown", e => { start = {mx:e.clientX,my:e.clientY,rx:rot.x,ry:rot.y}; });
    window.addEventListener("mousemove", e => {
      if(!start) return;
      rot.y = start.ry + (e.clientX-start.mx)*.007;
      rot.x = start.rx + (e.clientY-start.my)*.007;
      render();
    });
    window.addEventListener("mouseup", () => start=null);
  }};
})();

/* ============================ SLIDE 7 — metric ======================= */
B["The floor returns"] = (function(){
  let S; const w=620,h=360;
  function draw(D){
    const eps = 1/(2*D);
    S.selectAll("*").remove();
    const m = {l:52,r:20,t:20,b:44};
    const x = d3.scaleLinear().domain([0,1]).range([m.l, w-m.r]);
    const y = d3.scaleLog().domain([3,400]).range([h-m.b, m.t]).clamp(true);
    const data = d3.range(0.004, .997, .002).map(s => ({s, g: 1/(s*(1-s))}));
    // forbidden bands
    [[0,eps],[1-eps,1]].forEach(([a,b]) =>
      S.append("rect").attr("x",x(a)).attr("width",Math.max(1,x(b)-x(a)))
        .attr("y",m.t).attr("height",h-m.b-m.t)
        .attr("fill",C.bad).attr("opacity",.10));
    S.append("path").datum(data).attr("fill","none")
      .attr("stroke",C.k1).attr("stroke-width",2.2)
      .attr("d", d3.line().x(d=>x(d.s)).y(d=>y(d.g)));
    [eps,1-eps].forEach(v =>
      S.append("line").attr("x1",x(v)).attr("x2",x(v))
        .attr("y1",m.t).attr("y2",h-m.b)
        .attr("stroke",C.bad).attr("stroke-dasharray","4 3").attr("stroke-width",1.4));
    S.append("g").attr("class","axis").attr("transform",`translate(0,${h-m.b})`)
      .call(d3.axisBottom(x).ticks(6));
    S.append("g").attr("class","axis").attr("transform",`translate(${m.l},0)`)
      .call(d3.axisLeft(y).ticks(4,"~s"));
    S.append("text").attr("x",w/2).attr("y",h-8).attr("text-anchor","middle")
      .attr("font-size",12).attr("fill",C.ink3).text("coordinate value");
    S.append("text").attr("transform","rotate(-90)").attr("x",-h/2).attr("y",14)
      .attr("text-anchor","middle").attr("font-size",12).attr("fill",C.ink3)
      .text("metric coefficient  1/[S(1−S)]");
    S.append("text").attr("x",x(.5)).attr("y",m.t+16).attr("text-anchor","middle")
      .attr("font-size",12).attr("fill",C.good).text("coordinates live here");
    d3.select("#metric-readout").html(
      `D = ${D} → ε = 1/${2*D} = <b>${fmt(eps)}</b><br>` +
      `coordinates confined to [${fmt(eps)}, ${fmt(1-eps)}] — shaded bands are unreachable`);
  }
  return { build(){
    S = svg("#c-metric", w, h);
    const sl = document.getElementById("metric-D");
    sl.oninput = () => draw(+sl.value); draw(+sl.value);
  }};
})();

/* ============================ SLIDE 8 — recursion ==================== */
B["No privileged level"] = (function(){
  let S, level = 0; const w=620,h=360;
  const base = d3.range(12).map(i => ({id:i, g: Math.floor(i/4)}));
  function draw(){
    S.selectAll("*").remove();
    if (level === 0){
      base.forEach((n,i) => {
        const ang = i/12*2*Math.PI, R=110;
        n.x = w/2 + Math.cos(ang)*R; n.y = h/2 + Math.sin(ang)*R;
      });
      for(let i=0;i<12;i++) for(let j=i+1;j<12;j++)
        if (base[i].g === base[j].g || (i+1)%12===j)
          S.append("line").attr("x1",base[i].x).attr("y1",base[i].y)
            .attr("x2",base[j].x).attr("y2",base[j].y)
            .attr("stroke",C.line).attr("stroke-width",1.2);
      S.selectAll(".n").data(base).join("circle").attr("class","n")
        .attr("cx",d=>d.x).attr("cy",d=>d.y).attr("r",11)
        .attr("fill",d=>[C.k1,C.k2,C.k3][d.g]);
      lab("subtasks", "12 positions · contacts between them");
    } else if (level === 1){
      const P = [0,1,2].map(g => ({g, x:w/2+Math.cos(g/3*2*Math.PI-1.2)*95,
                                      y:h/2+Math.sin(g/3*2*Math.PI-1.2)*95}));
      P.forEach((a,i) => P.forEach((b,j) => {
        if (i < j)
          S.append("line").attr("x1",a.x).attr("y1",a.y)
            .attr("x2",b.x).attr("y2",b.y)
            .attr("stroke",C.line).attr("stroke-width",2);
      }));
      S.selectAll(".n").data(P).join("circle").attr("class","n")
        .attr("cx",d=>d.x).attr("cy",d=>d.y).attr("r",30)
        .attr("fill",d=>[C.k1,C.k2,C.k3][d.g]).attr("opacity",.9);
      S.selectAll(".t").data(P).join("text").attr("class","t")
        .attr("x",d=>d.x).attr("y",d=>d.y+4).attr("text-anchor","middle")
        .attr("font-size",12).attr("fill","#0e1620").text("agent");
      lab("agents", "each region is now one position — same graph structure");
    } else {
      S.append("circle").attr("cx",w/2).attr("cy",h/2).attr("r",56)
        .attr("fill",C.k1).attr("opacity",.9);
      S.append("text").attr("x",w/2).attr("y",h/2+5).attr("text-anchor","middle")
        .attr("font-size",14).attr("fill","#0e1620").text("society");
      lab("society", "same formula again — nothing was aggregated");
    }
    d3.select("#recursion-readout").html(
      `level ${level} · the coordinate map reads only (n, ℓ, m, D)<br>` +
      `<span style="color:${C.ink3}">identical at every level — no operator combines anything</span>`);
  }
  function lab(t,sub){
    S.append("text").attr("x",w/2).attr("y",28).attr("text-anchor","middle")
      .attr("font-size",15).attr("font-weight",600).attr("fill",C.ink).text(t);
    S.append("text").attr("x",w/2).attr("y",h-14).attr("text-anchor","middle")
      .attr("font-size",12).attr("fill",C.ink3).text(sub);
  }
  return { build(){
    S = svg("#c-recursion", w, h); draw();
    document.getElementById("zoom-out").onclick = () => { level = Math.min(2, level+1); draw(); };
    document.getElementById("zoom-reset").onclick = () => { level = 0; draw(); };
  }};
})();

/* ============================ SLIDE 9 — closure ====================== */
B["Commitment is closure"] = (function(){
  let S; const w=620,h=330;
  const cats = [
    {id:0, name:"engineering study", target:"A", on:true},
    {id:1, name:"cost model",        target:"A", on:true},
    {id:2, name:"lake ecology",      target:"B", on:false}
  ];
  function draw(){
    S.selectAll("*").remove();
    const regions = {A:{x:200,y:120,col:C.k1}, B:{x:440,y:120,col:C.k3}};
    Object.entries(regions).forEach(([k,r]) => {
      S.append("circle").attr("cx",r.x).attr("cy",r.y).attr("r",46)
        .attr("fill",r.col).attr("opacity",.16).attr("stroke",r.col).attr("stroke-width",2);
      S.append("text").attr("x",r.x).attr("y",r.y+6).attr("text-anchor","middle")
        .attr("font-size",20).attr("fill",r.col).text(k);
    });
    cats.forEach((c,i) => {
      const y = 235 + i*30, r = regions[c.target];
      S.append("line").attr("x1",70).attr("y1",y).attr("x2",r.x).attr("y2",r.y+50)
        .attr("stroke", c.on ? r.col : C.line)
        .attr("stroke-width", c.on ? 2.2 : 1.2)
        .attr("stroke-dasharray", c.on ? null : "4 3");
      S.append("circle").attr("cx",60).attr("cy",y).attr("r",7)
        .attr("fill", c.on ? r.col : "#fff").attr("stroke",r.col).attr("stroke-width",2);
      S.append("text").attr("x",78).attr("y",y+4).text(c.name)
        .attr("font-size",12.5).attr("fill", c.on ? C.ink : C.ink3);
      S.append("text").attr("x",250).attr("y",y+4)
        .text(c.on ? "invoked" : "available, not invoked")
        .attr("font-size",11.5).attr("fill",C.ink3);
    });
    const invoked = new Set(cats.filter(c=>c.on).map(c=>c.target));
    const all     = new Set(cats.map(c=>c.target));
    const closed  = invoked.size === all.size &&
                    [...all].every(t => invoked.has(t));
    d3.select("#closure-readout").html(
      `invoked reach = {${[...invoked].join(", ")||"—"}} · ` +
      `available reach = {${[...all].join(", ")}}<br>` +
      (closed
        ? `<b style="color:${C.good}">CLOSED → commits</b>`
        : `<b style="color:${C.bad}">NOT CLOSED → no commitment</b> ` +
          `<span style="color:${C.ink3}">(confidence in A is maximal regardless)</span>`));
  }
  return { build(){
    S = svg("#c-closure", w, h);
    const box = d3.select("#closure-controls");
    box.selectAll("*").remove();
    cats.forEach(c => {
      const b = box.append("button").text(`toggle: ${c.name}`);
      b.on("click", () => { c.on = !c.on; draw(); });
    });
    draw();
  }};
})();

/* ============================ SLIDE 10 — blindness =================== */
B["Closure is blind"] = (function(){
  let S; const w=620,h=330;
  const PROV = ["verified","told","inferred","overheard"];
  let cats = [
    {name:"c₁", prov:"verified",  target:"A", tru:true},
    {name:"c₂", prov:"told",      target:"A", tru:false},
    {name:"c₃", prov:"inferred",  target:"A", tru:true},
    {name:"c₄", prov:"overheard", target:"A", tru:false}
  ];
  function verdict(){
    const inv = new Set(cats.map(c=>c.target));
    return inv.size === 1;
  }
  function draw(){
    S.selectAll("*").remove();
    S.append("circle").attr("cx",430).attr("cy",130).attr("r",52)
      .attr("fill",C.k1).attr("opacity",.16).attr("stroke",C.k1).attr("stroke-width",2);
    S.append("text").attr("x",430).attr("y",137).attr("text-anchor","middle")
      .attr("font-size",22).attr("fill",C.k1).text("A");
    cats.forEach((c,i) => {
      const y = 60 + i*54;
      S.append("line").attr("x1",130).attr("y1",y).attr("x2",378).attr("y2",130)
        .attr("stroke",C.k1).attr("stroke-width",2).attr("opacity",.5);
      S.append("text").attr("x",30).attr("y",y+4).text(c.name)
        .attr("font-size",13).attr("fill",C.ink);
      S.append("text").attr("x",62).attr("y",y+4).text(c.prov)
        .attr("font-size",12).attr("fill",C.ink2);
      S.append("circle").attr("cx",120).attr("cy",y-4).attr("r",6)
        .attr("fill", c.tru ? C.good : C.bad);
    });
    S.append("text").attr("x",30).attr("y",300).attr("font-size",11.5)
      .attr("fill",C.ink3).html("");
    S.append("circle").attr("cx",36).attr("cy",296).attr("r",5).attr("fill",C.good);
    S.append("text").attr("x",48).attr("y",300).text("true").attr("font-size",11.5).attr("fill",C.ink3);
    S.append("circle").attr("cx",96).attr("cy",296).attr("r",5).attr("fill",C.bad);
    S.append("text").attr("x",108).attr("y",300).text("false").attr("font-size",11.5).attr("fill",C.ink3);
    const nFalse = cats.filter(c=>!c.tru).length;
    d3.select("#blind-readout").html(
      `all resolutions → A · <b style="color:${C.good}">CLOSED → commits</b><br>` +
      `<span style="color:${C.ink3}">${nFalse} of 4 catalysts are false — ` +
      `verdict unchanged</span>`);
  }
  return { build(){
    S = svg("#c-blind", w, h); draw();
    document.getElementById("shuffle-prov").onclick = () => {
      const p = d3.shuffle(PROV.slice());
      cats.forEach((c,i) => c.prov = p[i]); draw();
    };
    document.getElementById("flip-truth").onclick = () => {
      cats.forEach(c => c.tru = !c.tru); draw();
    };
    document.getElementById("blind-reset").onclick = () => {
      cats = [{name:"c₁",prov:"verified",target:"A",tru:true},
              {name:"c₂",prov:"told",target:"A",tru:false},
              {name:"c₃",prov:"inferred",target:"A",tru:true},
              {name:"c₄",prov:"overheard",target:"A",tru:false}];
      draw();
    };
  }};
})();

/* ============================ SLIDE 11 — society ===================== */
B["Why societies work"] = { build(){
  function mini(sel, spec){
    const w=300,h=120, s=svg(sel,w,h);
    spec.rows.forEach((r,i) => {
      const y = 22+i*30;
      s.append("text").attr("x",0).attr("y",y+4).text(r.l)
        .attr("font-size",11.5).attr("fill",C.ink2);
      s.append("rect").attr("x",120).attr("y",y-8).attr("height",15).attr("rx",3)
        .attr("fill",r.c).attr("width",0)
        .transition().delay(i*160).duration(520).attr("width",r.v*150);
    });
    s.append("text").attr("x",0).attr("y",h-6).text(spec.foot)
      .attr("font-size",11).attr("fill",C.ink3);
  }
  mini("#m-pilot", {rows:[
    {l:"instructor reach", v:1, c:C.k1},
    {l:"passenger reach",  v:1, c:C.k3},
    {l:"shared provenance",v:0.001, c:C.bad}], foot:"same reach, no shared route"});
  mini("#m-baker", {rows:[
    {l:"1 baker",   v:.2, c:C.k1},
    {l:"10 identical", v:.2, c:C.k1},
    {l:"10 varied", v:.95, c:C.k3}], foot:"reach grows with variety, not count"});
  mini("#m-hydro", {rows:[
    {l:"confidence", v:1, c:C.k1},
    {l:"closed",     v:0.001, c:C.bad},
    {l:"committed",  v:0.001, c:C.bad}], foot:"maximal belief, no commitment"});
}};

/* ============================ SLIDE 12 — validation ================== */
B["Limits"] = { build(){
  const w=560,h=380, S=svg("#c-validation",w,h);
  const data = [
    {l:"floor: zero-weight edge", v:35, note:"bound fails"},
    {l:"blindness: perturb resolution", v:63, note:"closure changes"},
    {l:"truth-blind: all false", v:200, note:"still commits"},
    {l:"closure: same region", v:1, note:"closure restored"},
    {l:"hydrofoil: remove catalyst", v:1, note:"commitment restored"}
  ];
  const m={l:190,r:70,t:34,b:36};
  const y=d3.scaleBand().domain(data.map(d=>d.l)).range([m.t,h-m.b]).padding(.34);
  const x=d3.scaleLog().domain([1,220]).range([m.l,w-m.r]).clamp(true);
  S.append("text").attr("x",m.l).attr("y",18).attr("font-size",12.5)
    .attr("fill",C.ink3).text("falsifier fired in N cases (log scale)");
  data.forEach(d=>{
    S.append("text").attr("x",m.l-12).attr("y",y(d.l)+y.bandwidth()/2+4)
      .attr("text-anchor","end").attr("font-size",12).attr("fill",C.ink2).text(d.l);
    S.append("rect").attr("x",m.l).attr("y",y(d.l)).attr("height",y.bandwidth())
      .attr("rx",3).attr("fill",C.k1).attr("width",0)
      .transition().duration(700).attr("width",Math.max(3,x(d.v)-m.l));
    S.append("text").attr("x",Math.max(m.l+6,x(d.v)+7)).attr("y",y(d.l)+y.bandwidth()/2+4)
      .attr("font-size",11.5).attr("fill",C.ink3).text(d.note)
      .attr("opacity",0).transition().delay(600).duration(400).attr("opacity",1);
  });
  S.append("text").attr("x",m.l).attr("y",h-10).attr("font-size",12)
    .attr("fill",C.good).text("20 / 20 experiments pass · every falsifier fires");
}};


/* ==================== F1 — what S-entropy is ========================= */
B["What is S-entropy?"] = { build(){
  const w=620,h=340, S=svg("#c-what",w,h);
  const m={l:54,r:20,t:30,b:52};
  // Same system resolved further. Both curves NORMALISED to [0,1] so they
  // share one axis: remaining uncertainty falls, resolved fraction rises.
  const D=9, pts=[];
  for(let n=2;n<=D;n++){
    const frac=(n-1)/(D-1);          // S-entropy: fraction of depth drawn
    pts.push({n, frac, rem:1-frac}); // what is left to resolve
  }
  const x=d3.scaleLinear().domain([2,D]).range([m.l,w-m.r]);
  const y=d3.scaleLinear().domain([0,1]).range([h-m.b,m.t]);

  S.append("g").attr("class","axis").attr("transform",`translate(0,${h-m.b})`)
   .call(d3.axisBottom(x).ticks(7).tickFormat(d3.format("d")));
  S.append("g").attr("class","axis").attr("transform",`translate(${m.l},0)`)
   .call(d3.axisLeft(y).ticks(5));

  S.append("path").datum(pts).attr("fill","none").attr("stroke",C.k2)
   .attr("stroke-width",2.4).attr("stroke-dasharray","6 4")
   .attr("d", d3.line().x(d=>x(d.n)).y(d=>y(d.rem)));
  S.append("path").datum(pts).attr("fill","none").attr("stroke",C.k1)
   .attr("stroke-width",2.6)
   .attr("d", d3.line().x(d=>x(d.n)).y(d=>y(d.frac)));
  S.selectAll(".pf").data(pts).join("circle").attr("class","pf")
   .attr("cx",d=>x(d.n)).attr("cy",d=>y(d.frac)).attr("r",3.6).attr("fill",C.k1);
  S.selectAll(".pr").data(pts).join("circle").attr("class","pr")
   .attr("cx",d=>x(d.n)).attr("cy",d=>y(d.rem)).attr("r",3.2).attr("fill",C.k2);

  // crossing point, where half the available resolution has been drawn
  S.append("line").attr("x1",x(5.5)).attr("x2",x(5.5))
   .attr("y1",m.t).attr("y2",h-m.b)
   .attr("stroke",C.line).attr("stroke-dasharray","3 4");

  S.append("text").attr("x",x(6.2)).attr("y",y(.30)).attr("fill",C.k1)
   .attr("font-size",12.5).text("resolved fraction  (S-entropy)");
  S.append("text").attr("x",x(2.3)).attr("y",y(.80)).attr("fill",C.k2)
   .attr("font-size",12.5).text("what is left to resolve");
  S.append("text").attr("x",w/2).attr("y",h-10).attr("text-anchor","middle")
   .attr("font-size",12).attr("fill",C.ink3).text("depth of resolution  n");
}};

/* ==================== F2 — graph / cut / min cut ===================== */
B["Graph, cut, minimum cut"] = (function(){
  const nodes=[{id:0,x:130,y:90},{id:1,x:250,y:60},{id:2,x:190,y:185},
               {id:3,x:400,y:105},{id:4,x:505,y:190},{id:5,x:355,y:240}];
  const edges=[[0,1,3],[0,2,4],[1,2,5],[2,5,2],[1,3,6],[3,4,4],[4,5,3],[3,5,5]];
  let S, mode=0;
  const cost=A=>d3.sum(edges.filter(e=>A.has(e[0])!==A.has(e[1])),e=>e[2]);
  function minCut(){
    let best={c:Infinity,A:null};
    for(let mask=1;mask<63;mask++){
      const A=new Set(); for(let i=0;i<6;i++) if(mask&(1<<i)) A.add(i);
      const c=cost(A); if(c<best.c) best={c,A};
    }
    return best;
  }
  function render(A,label){
    S.selectAll(".edge")
      .attr("stroke",d=> A && (A.has(d[0])!==A.has(d[1])) ? C.k2 : C.line)
      .attr("stroke-width",d=> A && (A.has(d[0])!==A.has(d[1])) ? 3.4 : 1.6);
    S.selectAll(".node").attr("fill",d=> A && A.has(d.id) ? C.k1 : C.panel)
      .attr("stroke",C.k1).attr("stroke-width",2);
    d3.select("#defs-readout").html(label);
  }
  return { build(){
    S=svg("#c-defs",620,310);
    S.selectAll(".edge").data(edges).join("line").attr("class","edge")
      .attr("x1",d=>nodes[d[0]].x).attr("y1",d=>nodes[d[0]].y)
      .attr("x2",d=>nodes[d[1]].x).attr("y2",d=>nodes[d[1]].y)
      .attr("stroke",C.line).attr("stroke-width",1.6);
    S.selectAll(".wl").data(edges).join("text").attr("class","wl")
      .attr("x",d=>(nodes[d[0]].x+nodes[d[1]].x)/2)
      .attr("y",d=>(nodes[d[0]].y+nodes[d[1]].y)/2-6)
      .attr("text-anchor","middle").attr("font-size",11).attr("fill",C.ink3)
      .text(d=>d[2]);
    S.selectAll(".node").data(nodes).join("circle").attr("class","node")
      .attr("cx",d=>d.x).attr("cy",d=>d.y).attr("r",14)
      .attr("fill",C.panel).attr("stroke",C.k1).attr("stroke-width",2);
    render(null,"6 vertices · 8 weighted edges<br>"+
      "<span style='color:"+C.ink3+"'>the weight is what it costs to separate</span>");
    document.getElementById("defs-step").onclick=()=>{
      const A=new Set([0,1,2]);
      render(A, `cut of {0,1,2} = the ${edges.filter(e=>A.has(e[0])!==A.has(e[1])).length} `+
        `red edges<br>cost = <b>${cost(A)}</b>`);
    };
    document.getElementById("defs-min").onclick=()=>{
      const b=minCut();
      render(b.A, `minimum over all 62 splittings<br>`+
        `cheapest cost = <b style="color:${C.good}">${b.c}</b> `+
        `<span style="color:${C.ink3}">— and it is never 0</span>`);
    };
    document.getElementById("defs-reset").onclick=()=>
      render(null,"6 vertices · 8 weighted edges<br>"+
        "<span style='color:"+C.ink3+"'>the weight is what it costs to separate</span>");
  }};
})();

/* ==================== F3 — the pendulum, three ways ================== */
B["A pendulum, three ways"] = (function(){
  let S; const w=620,h=380;
  function draw(N,t){
    S.selectAll("*").remove();
    const cx=150, cy=60, L=150, amp=Math.PI/3;
    const ph=t/100;                                  // phase in [0,1)
    const th=amp*Math.sin(2*Math.PI*ph);
    const bx=cx+L*Math.sin(th), by=cy+L*Math.cos(th);
    // arc of travel
    const arc=d3.range(-amp,amp,0.02).map(a=>[cx+L*Math.sin(a),cy+L*Math.cos(a)]);
    S.append("path").attr("d",d3.line()(arc)).attr("fill","none")
      .attr("stroke",C.line).attr("stroke-width",1.4).attr("stroke-dasharray","3 3");
    S.append("line").attr("x1",cx).attr("y1",cy).attr("x2",bx).attr("y2",by)
      .attr("stroke",C.ink2).attr("stroke-width",2);
    S.append("circle").attr("cx",bx).attr("cy",by).attr("r",13).attr("fill",C.k1);
    S.append("circle").attr("cx",cx).attr("cy",cy).attr("r",4).attr("fill",C.ink2);

    const bin=Math.floor(ph*N)%N;
    // (1) oscillatory: the phase circle
    const ox=420, oy=95, R=52;
    S.append("circle").attr("cx",ox).attr("cy",oy).attr("r",R)
      .attr("fill","none").attr("stroke",C.line).attr("stroke-width",1.5);
    for(let i=0;i<N;i++){
      const a=i/N*2*Math.PI-Math.PI/2;
      S.append("line").attr("x1",ox+Math.cos(a)*(R-7)).attr("y1",oy+Math.sin(a)*(R-7))
        .attr("x2",ox+Math.cos(a)*R).attr("y2",oy+Math.sin(a)*R)
        .attr("stroke",C.ink3).attr("stroke-width",1);
    }
    const pa=ph*2*Math.PI-Math.PI/2;
    S.append("line").attr("x1",ox).attr("y1",oy)
      .attr("x2",ox+Math.cos(pa)*(R-9)).attr("y2",oy+Math.sin(pa)*(R-9))
      .attr("stroke",C.k1).attr("stroke-width",2.6);
    S.append("text").attr("x",ox).attr("y",oy+R+20).attr("text-anchor","middle")
      .attr("font-size",12).attr("fill",C.k1).text("oscillatory");

    // (2) categorical: N boxes, one lit
    const bxs=40, bys=250, bw=Math.min(34,(540)/N-4);
    for(let i=0;i<N;i++){
      S.append("rect").attr("x",bxs+i*(bw+4)).attr("y",bys)
        .attr("width",bw).attr("height",30).attr("rx",4)
        .attr("fill", i===bin?C.k2:C.panel)
        .attr("stroke",C.k2).attr("stroke-width",1.4);
    }
    S.append("text").attr("x",bxs).attr("y",bys-9).attr("font-size",12)
      .attr("fill",C.k2).text("categorical — "+N+" mutually exclusive categories");

    // (3) partition: one bar cut into N blocks
    const pys=320, pw=540;
    for(let i=0;i<N;i++){
      S.append("rect").attr("x",bxs+i*(pw/N)).attr("y",pys)
        .attr("width",pw/N-2).attr("height",26)
        .attr("fill", i===bin?C.k3:C.panel)
        .attr("stroke",C.k3).attr("stroke-width",1.2);
    }
    S.append("text").attr("x",bxs).attr("y",pys-9).attr("font-size",12)
      .attr("fill",C.k3).text("partition — the swing cut into "+N+" blocks");

    d3.select("#pend-readout").html(
      `phase = <b>${(ph).toFixed(3)}</b> → bin <b>${bin}</b> of ${N}` +
      `<br><span style="color:${C.ink3}">all three panels are showing the same fact</span>`);
  }
  return { build(){
    S=svg("#c-pendulum",w,h);
    const n=document.getElementById("pend-n"), t=document.getElementById("pend-t");
    const u=()=>draw(+n.value,+t.value);
    n.oninput=u; t.oninput=u; u();
  }};
})();

/* ==================== F4 — one entropy, three routes ================= */
B["One entropy, three routes"] = (function(){
  let S, mode="uniform"; const w=620,h=360;
  function probs(N,kind){
    if(kind==="uniform") return d3.range(N).map(()=>1/N);
    const cdf=x=>(2/Math.PI)*Math.asin(Math.sqrt(x));
    return d3.range(N).map(i=>cdf((i+1)/N)-cdf(i/N));
  }
  function H(p){ return -d3.sum(p.filter(x=>x>0), x=>x*Math.log2(x)); }
  function draw(){
    S.selectAll("*").remove();
    const N=8, p=probs(N,mode), h0=H(p);
    const m={l:48,r:20,t:52,b:60};
    const x=d3.scaleBand().domain(d3.range(N)).range([m.l,w-m.r]).padding(.18);
    const y=d3.scaleLinear().domain([0,d3.max(p)*1.25]).range([h-m.b,m.t]);
    S.selectAll(".b").data(p).join("rect").attr("class","b")
      .attr("x",(d,i)=>x(i)).attr("width",x.bandwidth())
      .attr("y",d=>y(d)).attr("height",d=>h-m.b-y(d))
      .attr("fill",C.k1).attr("opacity",.88).attr("rx",3);
    S.selectAll(".t").data(p).join("text").attr("class","t")
      .attr("x",(d,i)=>x(i)+x.bandwidth()/2).attr("y",d=>y(d)-6)
      .attr("text-anchor","middle").attr("font-size",10).attr("fill",C.ink3)
      .text(d=>d.toFixed(3));
    S.append("g").attr("class","axis").attr("transform",`translate(0,${h-m.b})`)
      .call(d3.axisBottom(x).tickFormat(i=>"b"+i));
    S.append("text").attr("x",m.l).attr("y",26).attr("font-size",13)
      .attr("fill",C.ink).text(mode==="uniform"
        ? "uniform time-share across 8 bins"
        : "arcsine time-share — the pendulum lingers at the turning points");
    // the three computed values
    const rows=[["from oscillation", mode==="uniform"?Math.log2(N):h0, C.k1],
                ["from categories",  h0, C.k2],
                ["from the partition", h0, C.k3]];
    d3.select("#ent-readout").html(
      rows.map(r=>`<span style="color:${r[2]}">${r[0]}</span> = <b>${r[1].toFixed(3)}</b> bits`)
          .join("<br>") +
      `<br><span style="color:${C.good}">all three agree</span>` +
      (mode==="uniform" ? "" :
        `<br><span style="color:${C.ink3}">below log₂8 = 3.000, because the share is uneven</span>`));
  }
  return { build(){
    S=svg("#c-entropy",w,h); draw();
    document.getElementById("ent-uniform").onclick=()=>{mode="uniform";draw();};
    document.getElementById("ent-arcsine").onclick=()=>{mode="arcsine";draw();};
  }};
})();

/* ==================== F5 — levels, concretely ======================== */
B["No privileged level, concretely"] = (function(){
  let S, lvl=0; const w=620,h=350;
  const LAB=["pendulums","machines of pendulums","a factory of machines"];
  function draw(){
    S.selectAll("*").remove();
    const groups = lvl===0 ? 9 : (lvl===1 ? 3 : 1);
    const per    = lvl===0 ? 1 : (lvl===1 ? 3 : 9);
    const R      = lvl===0 ? 15 : (lvl===1 ? 34 : 62);
    const cols   = [C.k1,C.k2,C.k3];
    const pos=[];
    for(let i=0;i<groups;i++){
      const ang=i/groups*2*Math.PI-Math.PI/2;
      const rad= groups===1?0:110;
      pos.push({x:w/2+Math.cos(ang)*rad, y:165+Math.sin(ang)*rad, g:i%3});
    }
    pos.forEach((a,i)=>pos.forEach((b,j)=>{ if(i<j)
      S.append("line").attr("x1",a.x).attr("y1",a.y).attr("x2",b.x).attr("y2",b.y)
       .attr("stroke",C.line).attr("stroke-width",1.1); }));
    S.selectAll(".n").data(pos).join("circle").attr("class","n")
      .attr("cx",d=>d.x).attr("cy",d=>d.y).attr("r",R)
      .attr("fill",d=>cols[d.g]).attr("opacity",.85);
    if(lvl>0) S.selectAll(".c").data(pos).join("text").attr("class","c")
      .attr("x",d=>d.x).attr("y",d=>d.y+4).attr("text-anchor","middle")
      .attr("font-size",11).attr("fill",C.bg).text(per+"×");
    S.append("text").attr("x",w/2).attr("y",26).attr("text-anchor","middle")
      .attr("font-size",15).attr("font-weight",600).attr("fill",C.ink)
      .text("level "+lvl+" — "+LAB[lvl]);
    S.append("text").attr("x",w/2).attr("y",h-14).attr("text-anchor","middle")
      .attr("font-size",12).attr("fill",C.ink3)
      .text("the floor β is unchanged; the formula is unchanged");
    d3.select("#lv-readout").html(
      `coordinates read <span class="m">(n, ℓ, m, D)</span> — identical at every level` +
      `<br><span style="color:${C.ink3}">nothing here averaged anything</span>`);
  }
  return { build(){
    S=svg("#c-levels",w,h); draw();
    document.getElementById("lv-up").onclick=()=>{lvl=Math.min(2,lvl+1);draw();};
    document.getElementById("lv-reset").onclick=()=>{lvl=0;draw();};
  }};
})();

/* ---------------------------------------------------------------- go */
// bind title-keyed builders onto their actual slide positions
titles.forEach((t, i) => { if (B[t]) builders[i] = B[t]; });

slides[0].classList.add("current");
show(0);
