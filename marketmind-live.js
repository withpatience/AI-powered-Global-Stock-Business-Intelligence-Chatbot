/* Live MarketMind panels. The API key remains on the FastAPI server, never in browser code. */
(() => {
  const apiBase = (() => {
    const configured = document.querySelector('meta[name="marketmind-api-base"]')?.content?.trim();
    if (configured) return configured.replace(/\/$/, "");
    const host = location.hostname;
    if (host.endsWith(".app.github.dev") && /-5500\./.test(host)) {
      return location.protocol + "//" + host.replace("-5500.", "-8000.");
    }
    return "http://127.0.0.1:8000";
  })();
  const state = { market: "US", newsMarket: "US" };
  const esc = value => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const fmt = (value, digits=2) => value == null ? "—" : Number(value).toLocaleString(undefined,{maximumFractionDigits:digits});
  const marketLabel = m => ({US:"United States",CHINA:"China & Hong Kong",INDIA:"India"}[m] || m);
  const request = async path => {
    const response = await fetch(apiBase + path);
    const body = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(body?.detail?.message || body?.detail || ("API error " + response.status));
    return body;
  };
  const css = `
  #mm-live{margin:0 22px 24px;padding:18px;background:#0e1318;border:1px solid #252d36;border-radius:8px;color:#e5eaf0;font:12px Inter,system-ui,sans-serif}
  #mm-live *{box-sizing:border-box}#mm-live h2{font-size:15px;margin:0 0 12px}#mm-live h3{font-size:12px;margin:0 0 10px}
  #mm-live .mm-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}#mm-live .mm-panel{background:#11171e;border:1px solid #252d36;border-radius:6px;padding:14px;min-width:0}
  #mm-live input,#mm-live select{background:#0b1016;border:1px solid #34404c;color:#e5eaf0;padding:8px;border-radius:5px;min-width:0}
  #mm-live button{background:#1a2a3d;border:1px solid #35506d;color:#b8d4f6;padding:8px 10px;border-radius:5px;cursor:pointer}
  #mm-live .mm-controls{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}#mm-live .mm-controls input{flex:1;min-width:120px}
  #mm-live .mm-table{width:100%;border-collapse:collapse;font:11px 'DM Mono',monospace}#mm-live .mm-table th,#mm-live .mm-table td{padding:8px 6px;border-bottom:1px solid #25303a;text-align:left}
  #mm-live .mm-table th{color:#83909d;font-size:9px;text-transform:uppercase}#mm-live .mm-up{color:#20b889}#mm-live .mm-down{color:#e15b64}
  #mm-live .mm-news{padding:10px 0;border-bottom:1px solid #25303a}#mm-live .mm-news a{color:#d9e5f2;text-decoration:none;line-height:1.5}#mm-live .mm-news small{display:block;color:#8492a0;margin-top:5px}
  #mm-live .mm-status{color:#91a0ae;font-size:10px;margin:8px 0}#mm-live .mm-error{color:#ff9c9c}#mm-live .mm-muted{color:#82909e;font-size:10px}
  #mm-live .mm-full{grid-column:1/-1}#mm-live .mm-result{padding:8px 0;border-bottom:1px solid #26313c;cursor:pointer}
  @media(max-width:760px){#mm-live{margin:0 10px 18px;padding:12px}#mm-live .mm-grid{grid-template-columns:1fr}#mm-live .mm-full{grid-column:auto}}
  `;
  function mount() {
    if (document.getElementById("mm-live")) return;
    const style=document.createElement("style");style.textContent=css;document.head.appendChild(style);
    const root=document.createElement("section");root.id="mm-live";
    root.innerHTML=`
      <div class="mm-controls"><h2 style="margin:auto auto auto 0">Global market data</h2><select id="mm-market"><option value="US">US</option><option value="CHINA">China & Hong Kong</option><option value="INDIA">India</option></select></div>
      <div class="mm-grid">
        <section class="mm-panel"><h3>Broad stock search</h3><div class="mm-controls"><input id="mm-search" placeholder="Search ticker or company name"><button id="mm-search-btn">Search</button></div><div id="mm-search-status" class="mm-status">Search the provider-supported stock directory.</div><div id="mm-search-results"></div></section>
        <section class="mm-panel"><h3>Financial news</h3><div class="mm-controls"><select id="mm-news-market"><option value="US">United States</option><option value="CHINA">China & Hong Kong</option><option value="INDIA">India</option></select><button id="mm-news-refresh">Refresh news</button></div><div id="mm-news-status" class="mm-status">Headlines link to the original publisher.</div><div id="mm-news-results"></div></section>
        <section class="mm-panel mm-full"><h3>Stock screener</h3><div class="mm-controls"><input id="mm-min-price" type="number" min="0" placeholder="Min price"><input id="mm-max-price" type="number" min="0" placeholder="Max price"><input id="mm-min-change" type="number" step="0.1" placeholder="Min % change"><input id="mm-max-change" type="number" step="0.1" placeholder="Max % change"><button id="mm-screen-btn">Screen stocks</button></div><div id="mm-screen-status" class="mm-status">Screens a bounded page of the selected market.</div><div style="overflow:auto"><table class="mm-table"><thead><tr><th>Symbol</th><th>Company</th><th>Exchange</th><th>Price</th><th>Change %</th><th>Volume</th></tr></thead><tbody id="mm-screen-results"></tbody></table></div></section>
      </div><p class="mm-muted">Provider data coverage, delays, API quotas and public display rights depend on your provider plan. No sample prices are shown in these live panels.</p>`;
    const layout=document.querySelector(".layout");if(layout)layout.insertAdjacentElement("afterend",root);else document.body.appendChild(root);
    document.getElementById("mm-market").addEventListener("change",e=>{state.market=e.target.value;screen();});
    document.getElementById("mm-search-btn").addEventListener("click",search);
    document.getElementById("mm-search").addEventListener("keydown",e=>{if(e.key==="Enter")search();});
    document.getElementById("mm-news-market").addEventListener("change",e=>{state.newsMarket=e.target.value;news();});
    document.getElementById("mm-news-refresh").addEventListener("click",news);
    document.getElementById("mm-screen-btn").addEventListener("click",screen);
    news();const demo=document.querySelector(".demo");if(demo)demo.textContent="SAMPLE UI · LIVE DATA PANELS BELOW";
  }
  async function search(){
    const query=document.getElementById("mm-search").value.trim(),status=document.getElementById("mm-search-status"),out=document.getElementById("mm-search-results");
    if(!query){status.textContent="Enter a ticker or company name.";return;}
    status.textContent="Searching "+marketLabel(state.market)+"…";out.innerHTML="";
    try{
      const data=await request("/api/stocks/search?market="+state.market+"&query="+encodeURIComponent(query));
      status.textContent=data.results.length+" matching instruments · "+data.source;
      out.innerHTML=data.results.map(row=>`<div class="mm-result" data-symbol="${esc(row.symbol)}" data-exchange="${esc(row.exchange)}"><b>${esc(row.symbol)}</b> · ${esc(row.name)} <span class="mm-muted">· ${esc(row.exchange)} · ${esc(row.currency)}</span></div>`).join("")||'<p class="mm-muted">No matching supported instruments.</p>';
      out.querySelectorAll("[data-symbol]").forEach(el=>el.addEventListener("click",()=>selectStock(el.dataset.symbol,el.dataset.exchange)));
    }catch(error){status.innerHTML='<span class="mm-error">'+esc(error.message)+'</span>';}
  }
  async function selectStock(symbol,exchange){
    const status=document.getElementById("mm-search-status"),providerSymbol=exchange?symbol+":"+exchange:symbol;status.textContent="Loading quote for "+providerSymbol+"…";
    try{
      const quote=await request("/api/stock/"+encodeURIComponent(providerSymbol));
      status.textContent=`${quote.symbol} · ${quote.currency||""} ${fmt(quote.price)} · ${fmt(quote.change_percent)}% · ${quote.as_of||"timestamp unavailable"} · ${quote.source}`;
      const name=document.getElementById("name");if(name)name.textContent=quote.name||quote.symbol;
      const price=document.getElementById("price");if(price)price.textContent=fmt(quote.price);
      const change=document.getElementById("change");if(change){change.textContent=fmt(quote.change)+" ("+fmt(quote.change_percent)+"%)";change.className=(quote.change_percent||0)>=0?"up":"down";}
      loadChart(providerSymbol);
    }catch(error){status.innerHTML='<span class="mm-error">'+esc(error.message)+'</span>';}
  }
  async function loadChart(symbol){
    try{
      const data=await request("/api/stock/"+encodeURIComponent(symbol)+"/chart?interval=1day&outputsize=90");
      if(!window.LightweightCharts||!data.values?.length)return;
      const el=document.getElementById("graph");if(!el)return;el.innerHTML="";
      const chart=LightweightCharts.createChart(el,{width:el.clientWidth,height:el.clientHeight,layout:{background:{color:"#0b0f13"},textColor:"#82909e"},grid:{vertLines:{color:"#18212a"},horzLines:{color:"#18212a"}},timeScale:{borderColor:"#26313c"}});
      chart.addCandlestickSeries({upColor:"#20b889",downColor:"#e15b64",borderUpColor:"#20b889",borderDownColor:"#e15b64",wickUpColor:"#20b889",wickDownColor:"#e15b64"}).setData(data.values.map(v=>({time:v.time,open:v.open,high:v.high,low:v.low,close:v.close})));
      chart.timeScale().fitContent();new ResizeObserver(()=>chart.applyOptions({width:el.clientWidth})).observe(el);
    }catch(_){/* Search/quotes remain usable if historical data is not included in the plan. */}
  }
  async function news(){
    const status=document.getElementById("mm-news-status"),out=document.getElementById("mm-news-results");status.textContent="Loading headlines…";out.innerHTML="";
    try{
      const data=await request("/api/news?market="+state.newsMarket+"&limit=15");status.textContent=data.count+" headlines · "+data.source;
      out.innerHTML=data.results.map(item=>`<article class="mm-news"><a href="${esc(item.url)}" target="_blank" rel="noopener noreferrer">${esc(item.title)}</a><small>${esc(item.source)} · ${esc(item.published_at||"Publication time unavailable")}</small></article>`).join("")||'<p class="mm-muted">No headlines returned.</p>';
    }catch(error){status.innerHTML='<span class="mm-error">'+esc(error.message)+'</span>';}
  }
  async function screen(){
    const status=document.getElementById("mm-screen-status"),out=document.getElementById("mm-screen-results");status.textContent="Screening a bounded symbol page…";out.innerHTML="";
    const params=new URLSearchParams({market:state.market,limit:"20"});
    for(const [id,key] of [["mm-min-price","min_price"],["mm-max-price","max_price"],["mm-min-change","min_change_percent"],["mm-max-change","max_change_percent"]]){const value=document.getElementById(id).value;if(value!=="")params.set(key,value);}
    try{
      const data=await request("/api/screener?"+params.toString());status.textContent=data.count+" matching quotes · "+data.source+" · "+data.note;
      out.innerHTML=data.results.map(row=>`<tr><td><b>${esc(row.symbol)}</b></td><td>${esc(row.name)}</td><td>${esc(row.exchange)}</td><td>${esc(row.currency)} ${fmt(row.price)}</td><td class="${(row.change_percent||0)>=0?"mm-up":"mm-down"}">${fmt(row.change_percent)}%</td><td>${fmt(row.volume,0)}</td></tr>`).join("")||'<tr><td colspan="6">No quotes matched the filters.</td></tr>';
    }catch(error){status.innerHTML='<span class="mm-error">'+esc(error.message)+'</span>';}
  }
  window.addEventListener("load",mount);
})();